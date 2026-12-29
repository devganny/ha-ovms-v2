import logging
from datetime import timedelta

import aiohttp
import pytest
from homeassistant.util import dt as dt_util
from homeassistant.core import State
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, mock_restore_cache_with_extra_data

from custom_components.ovms_v2.const import API_BASE, COMMAND_URL, DOMAIN
from custom_components.ovms_v2.diagnostics import async_get_config_entry_diagnostics

USER, PW, VID, CARPW = "demo@example", "ge&he+im/ä?", "DEMO-CAR", "autoPW1"
T = "2026-12-24 13:20:00"
STATUS = {"soc": "66.0", "units": "K", "idealrange": "72", "estimatedrange": "53",
  "chargestate": "stopped", "soh": "94", "m_msgtime_s": T, "m_msgage_s": 60,
  "fl_dooropen": 0, "fr_dooropen": 2, "tr_open": 0, "charging": 0, "caron": 0,
  "pilotpresent": 0, "carawake": 0, "charging_12v": 0, "temperature_battery": "4",
  "temperature_ambient": "5.2", "temperature_cabin": "0", "odometer": "94090",
  "vehicle12v": "12.1", "carlocked": 8, "handbrake": 64, "parkingtimer": "7200", "m_msgtime_d": "2026-12-24 13:25:00"}
CHARGE = {**STATUS, "chargepower": "0", "chargekwh": "35", "charge_etr_full": "-1",
  "battvoltage": "362.5", "batt_capacity": "9.5", "idealrange_max": "80", "cac100": "30.02", "batt_current": "0"}
TPMS = {"fl_pressure_kpa": "0", "fr_pressure_kpa": "231", "rl_pressure_kpa": "250", "rr_pressure_kpa": "250"}
LOC = {"latitude": "50.123456", "longitude": "10.654321", "gpslock": "1", "m_msgtime_l": "2026-12-24 13:10:00"}


@pytest.fixture(autouse=True)
def _enable(enable_custom_integrations):
    yield


def server(mock, connected=1, status=200, **over):
    data = {"vehicles": [{"id": "Anderes", "v_net_connected": 0}, {"id": VID, "v_net_connected": connected}],
            f"status/{VID}": STATUS, f"charge/{VID}": CHARGE, f"tpms/{VID}": TPMS, f"location/{VID}": LOC, f"protocol/{VID}": []} | over
    q = {"username": USER, "password": PW}
    for path, body in data.items():
        if isinstance(body, int):
            mock.get(f"{API_BASE}/api/{path}", params=q, status=body, text="Fehler")
        else:
            mock.get(f"{API_BASE}/api/{path}", params=q, status=status, json=body)


async def setup(hass, carpw=CARPW):
    e = MockConfigEntry(domain=DOMAIN, title=VID, unique_id=f"{USER}_{VID}",
        data={"username": USER, "password": PW, "vehicle_id": VID, "vehicle_password": carpw})
    e.add_to_hass(hass)
    await hass.config_entries.async_setup(e.entry_id)
    await hass.async_block_till_done()
    return e


def state(hass, platform, key):
    eid = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{USER}_{VID}_{key}")
    assert eid, key
    return hass.states.get(eid)


async def test_werte(hass, aioclient_mock):
    server(aioclient_mock)
    e = await setup(hass)
    assert e.state is ConfigEntryState.LOADED
    for key, value in {"soc": 66, "range_estimated": 53, "range_ideal": 72, "odometer": 9409,
                       "battery_12v": 12.1, "charge_energy": 3.5, "battery_health": 94, "battery_capacity": 9.5, "range_max": 80, "parking_time": 2, "tyre_fr": 2.31}.items():
        assert float(state(hass, "sensor", key).state) == pytest.approx(value), key
    assert state(hass, "sensor", "odometer").attributes["unit_of_measurement"] == "km"
    assert state(hass, "sensor", "charge_state").state == "stopped"
    assert state(hass, "sensor", "last_message").state == "2026-12-24T13:25:00+00:00"
    assert state(hass, "sensor", "tyre_fl").state == "unknown"
    assert state(hass, "sensor", "charge_time_full").state == "unknown"
    assert state(hass, "binary_sensor", "connected").state == "on"
    assert state(hass, "binary_sensor", "door_fl").state == "off"
    assert state(hass, "binary_sensor", "unlocked").state == "off"
    assert state(hass, "binary_sensor", "handbrake").state == "on"
    assert state(hass, "binary_sensor", "door_fr").state == "on"
    assert state(hass, "device_tracker", "location").attributes["latitude"] == 50.123456
    assert float(state(hass, "sensor", "latitude").state) == 50.123456
    assert float(state(hass, "sensor", "longitude").state) == 10.654321
    assert state(hass, "sensor", "position_time").state == "2026-12-24T13:10:00+00:00"
    assert state(hass, "binary_sensor", "gps_fix").state == "on"
    assert len(dr.async_get(hass).devices) == 1
    # Es darf nie eine Verbindung zum Fahrzeug aufgebaut werden (/api/vehicle/<id>)
    assert not any("/api/vehicle/" in str(c[1]) for c in aioclient_mock.mock_calls)
    assert await hass.config_entries.async_unload(e.entry_id)


async def test_offline_und_leer(hass, aioclient_mock):
    server(aioclient_mock, connected=0, **{f"status/{VID}": {}, f"charge/{VID}": {}, f"tpms/{VID}": 500, f"location/{VID}": {}})
    e = await setup(hass)
    assert e.state is ConfigEntryState.LOADED
    assert state(hass, "binary_sensor", "connected").state == "off"
    for k in ("soc", "odometer", "charge_state", "last_message", "tyre_fr"):
        assert state(hass, "sensor", k).state == "unknown"
    assert state(hass, "binary_sensor", "unlocked").state == "unknown"


async def test_meilen(hass, aioclient_mock):
    server(aioclient_mock, **{f"status/{VID}": STATUS | {"units": "M", "odometer": "1000"}})
    await setup(hass)
    s = state(hass, "sensor", "odometer")
    assert s.attributes["unit_of_measurement"] == "km" and float(s.state) == pytest.approx(160.93, abs=.1)


async def test_ohne_fahrzeugpasswort_keine_tasten(hass, aioclient_mock):
    server(aioclient_mock)
    await setup(hass, "")
    assert not hass.states.async_all("button")


async def press(hass, key="climate_10"):
    await hass.services.async_call("button", "press", {"entity_id": state(hass, "button", key).entity_id}, blocking=True)


async def test_klima_ok(hass, aioclient_mock):
    server(aioclient_mock); await setup(hass)
    aioclient_mock.post(COMMAND_URL, text="Homelink #2 activated\n")
    await press(hass)
    posts = [c for c in aioclient_mock.mock_calls if c[0].upper() == "POST"]
    assert len(posts) == 1
    assert posts[0][2] == {"fn.vehicleid": VID, "fn.carpass": CARPW, "fn.cmd": "homelink 2"}
    assert CARPW not in str(posts[0][1])


@pytest.mark.parametrize("answer", ["ERROR:VehicleNotFound", "Error: Could not activate homelink #2", "", "<html>Wartung</html>"])
async def test_klima_fehler(hass, aioclient_mock, answer):
    server(aioclient_mock); await setup(hass)
    aioclient_mock.post(COMMAND_URL, status=200, text=answer)
    with pytest.raises(HomeAssistantError):
        await press(hass)


async def test_klima_timeout_wird_nicht_wiederholt(hass, aioclient_mock):
    server(aioclient_mock); await setup(hass)
    aioclient_mock.post(COMMAND_URL, exc=TimeoutError())
    with pytest.raises(HomeAssistantError):
        await press(hass)
    assert sum(c[0].upper() == "POST" for c in aioclient_mock.mock_calls) == 1


async def test_klima_offline_sendet_nichts(hass, aioclient_mock):
    server(aioclient_mock, connected=0); await setup(hass)
    with pytest.raises(HomeAssistantError):
        await press(hass)
    assert not any(c[0].upper() == "POST" for c in aioclient_mock.mock_calls)


async def test_serverausfall_ohne_passwort_im_log(hass, aioclient_mock, caplog):
    caplog.set_level(logging.DEBUG, logger="custom_components.ovms_v2")
    server(aioclient_mock); e = await setup(hass)
    aioclient_mock.clear_requests()
    server(aioclient_mock, vehicles=500)
    await e.runtime_data.async_refresh(); await hass.async_block_till_done()
    assert state(hass, "sensor", "soc").state == "unavailable"
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{API_BASE}/api/vehicles", params={"username": USER, "password": PW},
        exc=aiohttp.ClientConnectionError(f"https://x?password={PW}"))
    await e.runtime_data.async_refresh()
    own = [r.getMessage() for r in caplog.records if r.name.startswith("custom_components.ovms_v2")]
    assert own and not any(PW in m for m in own)
    aioclient_mock.clear_requests(); server(aioclient_mock)
    await e.runtime_data.async_refresh(); await hass.async_block_till_done()
    assert float(state(hass, "sensor", "soc").state) == 66


async def test_reauth(hass, aioclient_mock):
    server(aioclient_mock, vehicles=401)
    e = await setup(hass)
    assert e.state is ConfigEntryState.SETUP_ERROR
    flow = hass.config_entries.flow.async_progress()[0]
    assert flow["step_id"] == "reauth_confirm"
    aioclient_mock.clear_requests(); server(aioclient_mock)
    r = await hass.config_entries.flow.async_configure(flow["flow_id"], {"password": PW})
    await hass.async_block_till_done()
    assert r["reason"] == "reauth_successful" and e.state is ConfigEntryState.LOADED


async def test_einrichtung(hass, aioclient_mock):
    server(aioclient_mock, vehicles=401)
    start = lambda: hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    r = await start()
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"username": USER, "password": PW})
    assert r["errors"] == {"base": "invalid_auth"}
    aioclient_mock.clear_requests(); server(aioclient_mock)
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"username": f" {USER} ", "password": PW})
    assert r["step_id"] == "vehicle"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"vehicle_id": VID, "vehicle_password": CARPW})
    await hass.async_block_till_done()
    assert r["type"] == "create_entry" and r["title"] == VID
    e = r["result"]
    # doppelt
    r = await start()
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"username": USER, "password": PW})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"vehicle_id": VID})
    assert r["reason"] == "already_configured"
    # Optionen
    r = await hass.config_entries.options.async_init(e.entry_id)
    await hass.config_entries.options.async_configure(r["flow_id"], {"scan_interval": 600})
    await hass.async_block_till_done()
    assert e.runtime_data.update_interval == timedelta(seconds=600)
    # Fahrzeugpasswort ändern
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "reconfigure", "entry_id": e.entry_id})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"vehicle_password": "neu"})
    await hass.async_block_till_done()
    assert e.data["vehicle_password"] == "neu"
    # Diagnose
    d = str(await async_get_config_entry_diagnostics(hass, e))
    assert not any(s in d for s in (USER, PW, "neu", "50.12"))


@pytest.mark.parametrize("loc", [{"latitude": "0", "longitude": "0", "gpslock": "0"}, {"latitude": "", "longitude": None}, {"latitude": "999", "longitude": "8"}, {"latitude": "nan", "longitude": "8"}])
async def test_keine_position(hass, aioclient_mock, loc):
    server(aioclient_mock, **{f"location/{VID}": loc})
    await setup(hass)
    assert state(hass, "sensor", "latitude").state == "unknown"
    assert state(hass, "device_tracker", "location").attributes.get("latitude") is None


async def test_kachel_wird_ausgeliefert(hass, aioclient_mock, hass_client_no_auth):
    server(aioclient_mock)
    await setup(hass)
    assert "/ovms_v2/ovms-v2-card.js?v=1.7.6" in hass.data["frontend_extra_module_url"]
    client = await hass_client_no_auth()
    response = await client.get("/ovms_v2/ovms-v2-card.js?v=1.7.6")
    assert response.status == 200 and "ovms-v2-row-card" in await response.text()


@pytest.mark.parametrize(("minutes", "expected"), [(10, "on"), (24, "on"), (40, "off")])
async def test_sendet_daten_ohne_verbindung(hass, aioclient_mock, freezer, minutes, expected):
    freezer.move_to(f"2026-12-24 {13 + (25 + minutes) // 60}:{(25 + minutes) % 60:02d}:00+00:00")
    server(aioclient_mock, connected=0)
    await setup(hass)
    assert state(hass, "binary_sensor", "connected").state == expected
    assert state(hass, "binary_sensor", "reporting").state == expected
    aioclient_mock.post(COMMAND_URL, text="Homelink #2 activated")
    if expected == "on":
        await press(hass)
    else:
        with pytest.raises(HomeAssistantError):
            await press(hass)
    assert sum(c[0].upper() == "POST" for c in aioclient_mock.mock_calls) == (expected == "on")


def firmware(csq="11", mode="LTE;Online", tail="", **over):
    msg = f"3.3.006,WGEHEIM0000000001,{csq},1,SQ,Telekom.de,-1,-1,Hardware,{mode}{tail}"
    return [{"m_code": "S", "m_msg": "1,2", "m_paranoid": 0, "m_msgtime": T},
            {"m_code": "F", "m_msg": msg, "m_paranoid": 0, "m_msgtime": T} | over]


@pytest.mark.parametrize(("body", "expected"), [
    (firmware(), ("LTE", "Telekom.de", "-91")),
    (firmware("7", "GSM;Online"), ("GSM", "Telekom.de", "-99")),
    (firmware("0", ""), ("unknown", "Telekom.de", "unknown")),
    (firmware("99", tail=",wifi"), ("WLAN", "Telekom.de", "unknown")),
    (firmware(m_paranoid=1), ("unknown",) * 3),
    ([{"m_code": "F", "m_msg": None, "m_paranoid": 0}], ("unknown",) * 3),
    ([], ("unknown",) * 3), ({}, ("unknown",) * 3), (404, ("unknown",) * 3),
])
async def test_netz(hass, aioclient_mock, body, expected):
    server(aioclient_mock, **{f"protocol/{VID}": body})
    e = await setup(hass)
    assert e.state is ConfigEntryState.LOADED
    assert float(state(hass, "sensor", "soc").state) == 66
    assert tuple(state(hass, "sensor", k).state for k in ("network_mode", "network_provider", "signal")) == expected
    diagnose = str(await async_get_config_entry_diagnostics(hass, e))
    assert "WGEHEIM" not in diagnose and "Telekom" not in diagnose


async def test_kilometerstand_bleibt_stehen(hass, aioclient_mock):
    server(aioclient_mock)
    e = await setup(hass)
    aioclient_mock.clear_requests()
    leer = {"odometer": "0"}
    server(aioclient_mock, **{f"status/{VID}": STATUS | leer, f"charge/{VID}": CHARGE | leer})
    await e.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert float(state(hass, "sensor", "odometer").state) == 9409


async def test_kilometerstand_nach_neustart(hass, aioclient_mock):
    entity_id = er.async_get(hass).async_get_or_create("sensor", DOMAIN, f"{USER}_{VID}_odometer").entity_id
    mock_restore_cache_with_extra_data(hass, [(State(entity_id, "9409"),
        {"native_value": 9409.0, "native_unit_of_measurement": "km"})])
    leer = {"odometer": "0"}
    server(aioclient_mock, **{f"status/{VID}": STATUS | leer, f"charge/{VID}": CHARGE | leer})
    await setup(hass)
    assert float(state(hass, "sensor", "odometer").state) == 9409


def umgebung(doors5):
    return {"m_code": "D", "m_paranoid": 0, "m_msg": f"64,8,4,0,0,8,0,94090,0,60,5,2,1,1,12.5,0,12.6,{doors5},0,0,0"}


async def test_klimatisierung_laeuft(hass, aioclient_mock):
    frisch = {"m_msgtime_s": dt_util.utcnow().strftime("%Y-%m-%d %H:%M:%S")}
    basis = {f"status/{VID}": STATUS | frisch, f"charge/{VID}": CHARGE | frisch}
    server(aioclient_mock, **basis, **{f"protocol/{VID}": [umgebung(0x90)]})
    e = await setup(hass)
    assert state(hass, "binary_sensor", "climate_active").state == "on"
    assert e.runtime_data.update_interval.total_seconds() == 60
    for body, expected in (([umgebung(0x10)], "off"), ([], "unknown")):
        aioclient_mock.clear_requests()
        server(aioclient_mock, **basis, **{f"protocol/{VID}": body})
        await e.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert state(hass, "binary_sensor", "climate_active").state == expected
        assert e.runtime_data.update_interval.total_seconds() == 300


async def test_klimatisierung_alte_meldung(hass, aioclient_mock):
    alt = {"m_msgtime_s": "2026-01-01 00:00:00", "m_msgtime_d": "2026-01-01 00:00:00"}
    server(aioclient_mock, **{f"status/{VID}": STATUS | alt, f"charge/{VID}": CHARGE | alt, f"protocol/{VID}": [umgebung(0x80)]})
    await setup(hass)
    assert state(hass, "binary_sensor", "climate_active").state == "off"


async def test_klima_restzeit(hass, aioclient_mock):
    frisch = {"m_msgtime_s": dt_util.utcnow().strftime("%Y-%m-%d %H:%M:%S")}
    basis = {f"status/{VID}": STATUS | frisch, f"charge/{VID}": CHARGE | frisch}
    server(aioclient_mock, **basis, **{f"protocol/{VID}": [umgebung(0)]})
    e = await setup(hass)
    assert state(hass, "sensor", "climate_end").state == "unknown"
    aioclient_mock.post(COMMAND_URL, text="Homelink #2 activated\n")
    await press(hass)
    assert state(hass, "binary_sensor", "climate_active").state == "on"
    ende = state(hass, "sensor", "climate_end").state
    assert 590 < (dt_util.parse_datetime(ende) - dt_util.utcnow()).total_seconds() <= 600
    await press(hass)  # läuft schon: Ende bleibt
    assert state(hass, "sensor", "climate_end").state == ende
    await e.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert state(hass, "binary_sensor", "climate_active").state == "off"
    assert state(hass, "sensor", "climate_end").state == "unknown"


def test_charge_power_is_positive() -> None:
    """Das Modul sendet die Ladeleistung je nach Fahrzeug mit Minus."""
    from custom_components.ovms_v2.sensor import magnitude

    assert magnitude({"chargepower": "-1.37"}, "chargepower") == 1.37
    assert magnitude({"chargepower": "1.37"}, "chargepower") == 1.37
    assert str(magnitude({"chargepower": "-0.00"}, "chargepower")) == "0.0"
    assert magnitude({}, "chargepower") is None
