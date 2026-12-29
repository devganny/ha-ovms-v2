"""Sensoren."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
import math
from typing import Any

from homeassistant.components.sensor import (
    RestoreSensor,
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    DEGREE,
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfLength,
    UnitOfPower,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import OvmsConfigEntry, OvmsCoordinator, OvmsData
from .entity import OvmsEntity

PARALLEL_UPDATES = 0

CHARGE_STATES = [
    "charging",
    "done",
    "heating",
    "prepare",
    "stopped",
    "timerwait",
    "topoff",
]


def number(source: dict[str, Any], key: str) -> float | None:
    """Der Server liefert Zahlen als Text; leere Felder werden zu None."""
    try:
        value = float(source.get(key))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def positive(source: dict[str, Any], key: str, factor: float = 1) -> float | None:
    """Wert, bei dem das Modul 0 für 'nicht bekannt' sendet."""
    value = number(source, key)
    return round(value * factor, 3) if value is not None and value > 0 else None


def not_negative(source: dict[str, Any], key: str) -> float | None:
    """Wert, bei dem das Modul -1 für 'nicht bekannt' sendet."""
    value = number(source, key)
    return value if value is not None and value >= 0 else None


def magnitude(source: dict[str, Any], key: str) -> float | None:
    """Betrag: Je nach Fahrzeug sendet das Modul die Ladeleistung negativ."""
    value = number(source, key)
    return abs(value) if value is not None else None


def charge_state(data: OvmsData) -> str | None:
    """Ladezustand, unbekannte Bezeichnungen bleiben leer."""
    state = str(data.values.get("chargestate", "")).strip().lower()
    return state if state in CHARGE_STATES else None


@dataclass(frozen=True, kw_only=True)
class OvmsSensorDescription(SensorEntityDescription):
    """Beschreibung mit Auslesefunktion."""

    value_fn: Callable[[OvmsData], float | str | datetime | None]
    is_distance: bool = False


SENSORS: tuple[OvmsSensorDescription, ...] = (
    OvmsSensorDescription(
        key="soc",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda d: number(d.values, "soc"),
    ),
    OvmsSensorDescription(
        key="range_estimated",
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        is_distance=True,
        value_fn=lambda d: number(d.values, "estimatedrange"),
    ),
    OvmsSensorDescription(
        key="range_ideal",
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        is_distance=True,
        value_fn=lambda d: number(d.values, "idealrange"),
    ),
    OvmsSensorDescription(
        key="range_max",
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        suggested_display_precision=0,
        is_distance=True,
        value_fn=lambda d: positive(d.values, "idealrange_max"),
    ),
    OvmsSensorDescription(
        key="odometer",
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=0,
        is_distance=True,
        # Server liefert Zehntel der Entfernungseinheit
        value_fn=lambda d: positive(d.values, "odometer", 0.1),
    ),
    OvmsSensorDescription(
        key="battery_12v",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        value_fn=lambda d: positive(d.values, "vehicle12v"),
    ),
    OvmsSensorDescription(
        key="charge_state",
        device_class=SensorDeviceClass.ENUM,
        options=CHARGE_STATES,
        value_fn=charge_state,
    ),
    OvmsSensorDescription(
        key="charge_power",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: magnitude(d.values, "chargepower"),
    ),
    OvmsSensorDescription(
        key="charge_energy",
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=1,
        # Server liefert Zehntel-kWh
        value_fn=lambda d: (
            None
            if (value := not_negative(d.values, "chargekwh")) is None
            else round(value / 10, 1)
        ),
    ),
    OvmsSensorDescription(
        key="charge_time_full",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value_fn=lambda d: positive(d.values, "charge_etr_full"),
    ),
    OvmsSensorDescription(
        key="battery_health",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        suggested_display_precision=0,
        value_fn=lambda d: positive(d.values, "soh"),
    ),
    OvmsSensorDescription(
        key="battery_capacity",
        device_class=SensorDeviceClass.ENERGY_STORAGE,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        suggested_display_precision=1,
        value_fn=lambda d: positive(d.values, "batt_capacity"),
    ),
    OvmsSensorDescription(
        key="battery_cac",
        native_unit_of_measurement="Ah",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        suggested_display_precision=1,
        value_fn=lambda d: positive(d.values, "cac100"),
    ),
    OvmsSensorDescription(
        key="parking_time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=1,
        value_fn=lambda d: not_negative(d.values, "parkingtimer"),
    ),
    OvmsSensorDescription(
        key="battery_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda d: number(d.values, "temperature_battery"),
    ),
    OvmsSensorDescription(
        key="ambient_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda d: number(d.values, "temperature_ambient"),
    ),
    OvmsSensorDescription(
        key="cabin_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_registry_enabled_default=False,
        value_fn=lambda d: number(d.values, "temperature_cabin"),
    ),
    OvmsSensorDescription(
        key="battery_voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: positive(d.values, "battvoltage"),
    ),
    OvmsSensorDescription(
        key="battery_current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: number(d.values, "batt_current"),
    ),
    *(
        OvmsSensorDescription(
            key=f"tyre_{wheel}",
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.KPA,
            suggested_unit_of_measurement=UnitOfPressure.BAR,
            state_class=SensorStateClass.MEASUREMENT,
            suggested_display_precision=1,
            value_fn=lambda d, key=f"{wheel}_pressure_kpa": positive(d.tpms, key),
        )
        for wheel in ("fl", "fr", "rl", "rr")
    ),
    OvmsSensorDescription(
        key="latitude",
        native_unit_of_measurement=DEGREE,
        suggested_display_precision=6,
        value_fn=lambda d: d.position[0] if d.position else None,
    ),
    OvmsSensorDescription(
        key="longitude",
        native_unit_of_measurement=DEGREE,
        suggested_display_precision=6,
        value_fn=lambda d: d.position[1] if d.position else None,
    ),
    OvmsSensorDescription(
        key="position_time",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.position_time,
    ),
    OvmsSensorDescription(
        key="climate_end",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: d.climate_end,
    ),
    OvmsSensorDescription(
        key="last_message",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.last_message,
    ),
    OvmsSensorDescription(
        key="network_mode",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.network_mode,
    ),
    OvmsSensorDescription(
        key="network_provider",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.network_provider,
    ),
    OvmsSensorDescription(
        key="signal",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.signal,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OvmsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Sensoren anlegen."""
    async_add_entities(
        (OvmsLastValueSensor if description.key == "odometer" else OvmsSensor)(
            entry.runtime_data, description
        )
        for description in SENSORS
    )


class OvmsSensor(OvmsEntity, SensorEntity):
    """Messwert des Fahrzeugs."""

    entity_description: OvmsSensorDescription

    def __init__(
        self, coordinator: OvmsCoordinator, description: OvmsSensorDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Entfernungen in der Einheit, in der das Modul sendet."""
        if self.entity_description.is_distance:
            miles = self.coordinator.data.miles
            return UnitOfLength.MILES if miles else UnitOfLength.KILOMETERS
        return self.entity_description.native_unit_of_measurement

    @property
    def native_value(self) -> float | str | datetime | None:
        """Aktueller Wert."""
        return self.entity_description.value_fn(self.coordinator.data)


class OvmsLastValueSensor(OvmsSensor, RestoreSensor):
    """Kilometerstand: bleibt stehen, wenn das Modul keinen Wert kennt.

    Nach einem Neustart sendet das Modul 0, bis das Auto wieder eingeschaltet war.
    """

    _last: float | None = None

    async def async_added_to_hass(self) -> None:
        """Letzten Wert von vor dem Neustart übernehmen."""
        await super().async_added_to_hass()
        if data := await self.async_get_last_sensor_data():
            if (
                isinstance(data.native_value, (int, float))
                and data.native_unit_of_measurement == self.native_unit_of_measurement
            ):
                self._last = float(data.native_value)

    @property
    def native_value(self) -> float | str | datetime | None:
        """Aktueller Wert, sonst der letzte bekannte."""
        value = super().native_value
        if isinstance(value, float):
            self._last = value
        return self._last
