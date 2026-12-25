"""OVMS über den V2-Server von dexters-web.de."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .api import OvmsClient
from .const import DOMAIN
from .coordinator import OvmsConfigEntry, OvmsCoordinator

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.DEVICE_TRACKER,
    Platform.SENSOR,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

CARD_URL = "/ovms_v2/ovms-v2-card.js"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Fahrzeugkachel für Dashboards bereitstellen."""
    card = Path(__file__).parent / "frontend" / "ovms-v2-card.js"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL, str(card), cache_headers=False)]
    )
    integration = await async_get_integration(hass, DOMAIN)
    # Versionsnummer in der Adresse, damit Browser nach Updates neu laden
    add_extra_js_url(hass, f"{CARD_URL}?v={integration.version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: OvmsConfigEntry) -> bool:
    """Fahrzeug einrichten."""
    client = OvmsClient(
        async_get_clientsession(hass),
        entry.data[CONF_USERNAME],
        entry.data[CONF_PASSWORD],
    )
    coordinator = OvmsCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(coordinator.cancel_scheduled_refresh)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: OvmsConfigEntry) -> bool:
    """Fahrzeug entfernen."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
