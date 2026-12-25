"""Diagnosedaten ohne Zugangsdaten und Position."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant

from .const import CONF_VEHICLE_ID, CONF_VEHICLE_PASSWORD
from .coordinator import OvmsConfigEntry

REDACT = {
    CONF_USERNAME,
    CONF_PASSWORD,
    CONF_VEHICLE_ID,
    CONF_VEHICLE_PASSWORD,
    "latitude",
    "longitude",
    "provider",  # kann der Name des eigenen WLANs sein
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: OvmsConfigEntry
) -> dict[str, Any]:
    """Diagnose für Fehlersuche."""
    data = entry.runtime_data.data
    return {
        "entry": async_redact_data(dict(entry.data), REDACT),
        "options": dict(entry.options),
        "connected": data.connected,
        "reporting": data.reporting,
        "values": data.values,
        "tpms": data.tpms,
        "location": async_redact_data(data.location, REDACT),
        "network": async_redact_data(data.network, REDACT),
    }
