"""Binärsensoren."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import OvmsConfigEntry, OvmsCoordinator, OvmsData
from .entity import OvmsEntity

PARALLEL_UPDATES = 0


def flag(key: str, source: str = "values") -> Callable[[OvmsData], bool | None]:
    """Bitfeld des Servers: 0 ist aus, jeder andere Wert ist an."""

    def read(data: OvmsData) -> bool | None:
        value = getattr(data, source).get(key)
        try:
            return None if value is None else int(value) != 0
        except (TypeError, ValueError):
            return None

    return read


def inverted(key: str) -> Callable[[OvmsData], bool | None]:
    """Umgekehrtes Bitfeld; fehlende Werte bleiben unbekannt."""
    read = flag(key)

    def invert(data: OvmsData) -> bool | None:
        value = read(data)
        return None if value is None else not value

    return invert


@dataclass(frozen=True, kw_only=True)
class OvmsBinaryDescription(BinarySensorEntityDescription):
    """Beschreibung mit Auslesefunktion."""

    value_fn: Callable[[OvmsData], bool | None]


DOOR = BinarySensorDeviceClass.DOOR

BINARY_SENSORS: tuple[OvmsBinaryDescription, ...] = (
    OvmsBinaryDescription(
        key="connected",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=lambda d: d.reachable,
    ),
    OvmsBinaryDescription(
        key="reporting",
        value_fn=lambda d: d.reporting,
    ),
    OvmsBinaryDescription(
        key="charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        value_fn=flag("charging"),
    ),
    OvmsBinaryDescription(
        key="plugged_in",
        device_class=BinarySensorDeviceClass.PLUG,
        value_fn=flag("pilotpresent"),
    ),
    OvmsBinaryDescription(
        key="ignition",
        device_class=BinarySensorDeviceClass.POWER,
        value_fn=flag("caron"),
    ),
    OvmsBinaryDescription(
        key="climate_active",
        device_class=BinarySensorDeviceClass.RUNNING,
        value_fn=lambda d: d.climate_active,
    ),
    OvmsBinaryDescription(
        key="door_fl", device_class=DOOR, value_fn=flag("fl_dooropen")
    ),
    OvmsBinaryDescription(
        key="door_fr", device_class=DOOR, value_fn=flag("fr_dooropen")
    ),
    OvmsBinaryDescription(key="trunk", device_class=DOOR, value_fn=flag("tr_open")),
    OvmsBinaryDescription(
        key="unlocked",
        device_class=BinarySensorDeviceClass.LOCK,
        # Home Assistant: "an" heißt hier entriegelt
        value_fn=inverted("carlocked"),
    ),
    OvmsBinaryDescription(
        key="handbrake",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=flag("handbrake"),
    ),
    OvmsBinaryDescription(
        key="gps_fix",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=flag("gpslock", "location"),
    ),
    OvmsBinaryDescription(
        key="awake",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=flag("carawake"),
    ),
    OvmsBinaryDescription(
        key="charging_12v",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=flag("charging_12v"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OvmsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Binärsensoren anlegen."""
    async_add_entities(
        OvmsBinarySensor(entry.runtime_data, description)
        for description in BINARY_SENSORS
    )


class OvmsBinarySensor(OvmsEntity, BinarySensorEntity):
    """Ja/Nein-Zustand des Fahrzeugs."""

    entity_description: OvmsBinaryDescription

    def __init__(
        self, coordinator: OvmsCoordinator, description: OvmsBinaryDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Aktueller Zustand."""
        return self.entity_description.value_fn(self.coordinator.data)
