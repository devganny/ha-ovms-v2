"""Gemeinsame Basis aller Entitäten."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import OvmsCoordinator


class OvmsEntity(CoordinatorEntity[OvmsCoordinator]):
    """Entität eines OVMS-Fahrzeugs."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: OvmsCoordinator, key: str) -> None:
        super().__init__(coordinator)
        base = coordinator.config_entry.unique_id
        self._attr_unique_id = f"{base}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, base)},
            name=coordinator.vehicle_id,
            manufacturer="Open Vehicles",
            model="OVMS (V2)",
            configuration_url="https://dexters-web.de/",
        )
