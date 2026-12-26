"""Tasten für die Vorklimatisierung."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_VEHICLE_PASSWORD
from .coordinator import OvmsConfigEntry, OvmsCoordinator
from .entity import OvmsEntity

PARALLEL_UPDATES = 1

# Dauer in Minuten -> Homelink-Nummer der smart-EQ-Firmware
CLIMATE_BUTTONS = {5: 1, 10: 2, 15: 3}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OvmsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Tasten nur anlegen, wenn ein Fahrzeugpasswort hinterlegt ist."""
    if entry.data.get(CONF_VEHICLE_PASSWORD):
        async_add_entities(
            OvmsClimateButton(entry.runtime_data, minutes, homelink)
            for minutes, homelink in CLIMATE_BUTTONS.items()
        )


class OvmsClimateButton(OvmsEntity, ButtonEntity):
    """Startet die Vorklimatisierung für eine feste Dauer."""

    def __init__(
        self, coordinator: OvmsCoordinator, minutes: int, homelink: int
    ) -> None:
        super().__init__(coordinator, f"climate_{minutes}")
        self._homelink = homelink
        self._minutes = minutes

    async def async_press(self) -> None:
        """Befehl senden; Erfolg nur bei Bestätigung durch das Modul."""
        running = self.coordinator.data.climate_active
        await self.coordinator.async_send_command(
            f"homelink {self._homelink}",
            expect=f"Homelink #{self._homelink} activated",
        )
        # Läuft sie schon, verlängert die Firmware nicht.
        self.coordinator.climate_started(None if running else self._minutes)
