"""Zentraler Datenabruf."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
import logging
import re
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import (
    OvmsAuthError,
    OvmsClient,
    OvmsCommandError,
    OvmsError,
)
from .const import (
    CLIMATE_SCAN_INTERVAL,
    CONF_VEHICLE_ID,
    CONF_VEHICLE_PASSWORD,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    REFRESH_AFTER_COMMAND,
    REPORTING_LIMIT,
)

_LOGGER = logging.getLogger(__name__)

type OvmsConfigEntry = ConfigEntry[OvmsCoordinator]


def server_time(value: Any) -> datetime | None:
    """Zeitstempel des Servers (UTC) umwandeln."""
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return None
    return parsed.replace(tzinfo=timezone.utc)


@dataclass
class OvmsData:
    """Letzter Stand des Servers."""

    connected: bool
    values: dict[str, Any] = field(default_factory=dict)
    tpms: dict[str, Any] = field(default_factory=dict)
    location: dict[str, Any] = field(default_factory=dict)
    network: dict[str, Any] = field(default_factory=dict)
    climate_until: datetime | None = None

    @property
    def miles(self) -> bool:
        """Das Modul sendet Entfernungen in Meilen statt Kilometern."""
        return self.values.get("units") == "M"

    @property
    def last_message(self) -> datetime | None:
        """Zeitpunkt der letzten Status- oder Umgebungsmeldung (Server: UTC)."""
        times = [
            time
            for key in ("m_msgtime_s", "m_msgtime_d")
            if (time := server_time(self.values.get(key))) is not None
        ]
        return max(times, default=None)

    @property
    def reporting(self) -> bool:
        """Es kommen Daten an, auch wenn der Server keine Verbindung führt."""
        last = self.last_message
        return last is not None and dt_util.utcnow() - last < REPORTING_LIMIT

    @property
    def reachable(self) -> bool:
        """Verbunden laut Server oder laut frischer Meldung.

        Der Server meldet v_net_connected=0 auch dann, wenn das Modul verbunden
        ist und Befehle beantwortet. Allein ist das Feld kein Beleg für offline.
        """
        return self.connected or self.reporting

    @property
    def climate_active(self) -> bool | None:
        """Klimatisierung läuft laut frischer Meldung des Moduls."""
        hvac = self.network.get("hvac")
        return None if hvac is None else bool(hvac) and self.reporting

    @property
    def climate_end(self) -> datetime | None:
        """Voraussichtliches Ende; nur bekannt, wenn von hier gestartet."""
        end = self.climate_until
        if end is None or not self.climate_active or end <= dt_util.utcnow():
            return None
        return end

    @property
    def network_mode(self) -> str | None:
        """Netzart, z. B. LTE oder GSM; WLAN nur, wenn das Modul es meldet."""
        if self.network.get("type", "").lower() == "wifi":
            return "WLAN"
        # Das Modul sendet zum Beispiel "LTE;Online"
        mode = re.split(r"[;,]", self.network.get("mode", ""))[0].strip().upper()
        return mode or None

    @property
    def network_provider(self) -> str | None:
        """Mobilfunkanbieter oder Name des WLANs."""
        return self.network.get("provider") or None

    @property
    def signal(self) -> int | None:
        """Signalstärke in dBm. Gesendet wird der CSQ-Wert (1 bis 31)."""
        try:
            csq = int(self.network["csq"])
        except (KeyError, ValueError):
            return None
        # 0 sendet das Modul auch für "unbekannt", 99 ist laut GSM-Norm unbekannt.
        return 2 * csq - 113 if 0 < csq <= 31 else None

    @property
    def position(self) -> tuple[float, float] | None:
        """Zuletzt gemeldete Koordinaten (Breite, Länge)."""
        try:
            latitude = float(self.location["latitude"])
            longitude = float(self.location["longitude"])
        except (KeyError, TypeError, ValueError):
            return None
        # 0/0 sendet das Modul, solange es keine Position kennt.
        if (latitude, longitude) == (0, 0):
            return None
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            return None
        return latitude, longitude

    @property
    def position_time(self) -> datetime | None:
        """Zeitpunkt der letzten Positionsmeldung."""
        return server_time(self.location.get("m_msgtime_l"))


class OvmsCoordinator(DataUpdateCoordinator[OvmsData]):
    """Ruft ein Fahrzeug regelmäßig vom Server ab."""

    config_entry: OvmsConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: OvmsConfigEntry, client: OvmsClient
    ) -> None:
        self._normal_interval = timedelta(
            seconds=entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        )
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {entry.data[CONF_VEHICLE_ID]}",
            update_interval=self._normal_interval,
        )
        self.client = client
        self.vehicle_id: str = entry.data[CONF_VEHICLE_ID]
        self._command_lock = asyncio.Lock()
        self._cancel_refresh: CALLBACK_TYPE | None = None

    async def _is_connected(self) -> bool:
        for vehicle in await self.client.vehicles():
            if vehicle["id"] == self.vehicle_id:
                return bool(vehicle.get("v_net_connected"))
        raise OvmsError(f"Fahrzeug {self.vehicle_id} ist im Konto nicht vorhanden")

    async def _optional(self, kind: str, previous: dict[str, Any]) -> dict[str, Any]:
        """Reifen, Position und Netz dürfen fehlen, ohne alles andere zu blockieren."""
        try:
            if kind == "network":
                return await self.client.network(self.vehicle_id)
            return await self.client.record(kind, self.vehicle_id)
        except OvmsAuthError:
            raise
        except OvmsError as err:
            _LOGGER.debug("%s nicht abrufbar: %s", kind, err)
            return previous

    async def _async_update_data(self) -> OvmsData:
        previous = self.data or OvmsData(connected=False)
        try:
            connected = await self._is_connected()
            values = await self.client.record("charge", self.vehicle_id)
            values |= await self.client.record("status", self.vehicle_id)
            tpms = await self._optional("tpms", previous.tpms)
            location = await self._optional("location", previous.location)
            network = await self._optional("network", previous.network)
        except OvmsAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except OvmsError as err:
            raise UpdateFailed(str(err)) from err
        data = OvmsData(
            connected, values, tpms, location, network, previous.climate_until
        )
        self.update_interval = (
            min(CLIMATE_SCAN_INTERVAL, self._normal_interval)
            if data.climate_active
            else self._normal_interval
        )
        return data

    @callback
    def climate_started(self, minutes: int | None) -> None:
        """Start sofort anzeigen: Das Modul bestätigt erst, wenn sie läuft."""
        until = self.data.climate_until
        if minutes is not None:
            until = dt_util.utcnow() + timedelta(minutes=minutes)
        self.update_interval = min(CLIMATE_SCAN_INTERVAL, self._normal_interval)
        self.async_set_updated_data(
            replace(
                self.data,
                network={**self.data.network, "hvac": 1},
                climate_until=until,
            )
        )

    async def async_send_command(self, command: str, expect: str) -> None:
        """Befehl genau einmal senden, nie automatisch wiederholen."""
        if self._command_lock.locked():
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="command_running"
            )
        async with self._command_lock:
            try:
                if not (await self._is_connected() or self.data.reporting):
                    raise HomeAssistantError(
                        translation_domain=DOMAIN, translation_key="vehicle_offline"
                    )
                await self.client.command(
                    self.vehicle_id,
                    self.config_entry.data[CONF_VEHICLE_PASSWORD],
                    command,
                    expect,
                )
            except OvmsCommandError as err:
                raise HomeAssistantError(
                    translation_domain=DOMAIN,
                    translation_key="command_failed",
                    translation_placeholders={"error": str(err)},
                ) from err
            except OvmsError as err:
                raise HomeAssistantError(
                    translation_domain=DOMAIN,
                    translation_key="server_error",
                    translation_placeholders={"error": str(err)},
                ) from err
        self._schedule_refresh()

    @callback
    def _schedule_refresh(self) -> None:
        self.cancel_scheduled_refresh()

        async def _refresh(_now: datetime) -> None:
            self._cancel_refresh = None
            await self.async_request_refresh()

        self._cancel_refresh = async_call_later(
            self.hass, REFRESH_AFTER_COMMAND, _refresh
        )

    @callback
    def cancel_scheduled_refresh(self) -> None:
        """Geplanten Abruf nach einem Befehl verwerfen."""
        if self._cancel_refresh:
            self._cancel_refresh()
            self._cancel_refresh = None
