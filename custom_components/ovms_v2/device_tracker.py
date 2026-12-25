"""Fahrzeugposition."""

from __future__ import annotations

from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import OvmsConfigEntry
from .entity import OvmsEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OvmsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Position anlegen."""
    async_add_entities([OvmsTracker(entry.runtime_data, "location")])


class OvmsTracker(OvmsEntity, TrackerEntity):
    """Zuletzt gemeldete Position."""

    _attr_source_type = SourceType.GPS

    @property
    def latitude(self) -> float | None:
        """Breitengrad."""
        position = self.coordinator.data.position
        return position[0] if position else None

    @property
    def longitude(self) -> float | None:
        """Längengrad."""
        position = self.coordinator.data.position
        return position[1] if position else None
