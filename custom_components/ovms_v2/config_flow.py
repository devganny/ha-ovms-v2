"""Einrichtung über die Oberfläche."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_PASSWORD, CONF_SCAN_INTERVAL, CONF_USERNAME
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import OvmsAuthError, OvmsClient, OvmsError
from .const import (
    CONF_VEHICLE_ID,
    CONF_VEHICLE_PASSWORD,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)

PASSWORD = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


class OvmsConfigFlow(ConfigFlow, domain=DOMAIN):
    """Konto anmelden, dann Fahrzeug auswählen."""

    VERSION = 1

    def __init__(self) -> None:
        self._account: dict[str, str] = {}
        self._vehicles: list[str] = []

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OvmsOptionsFlow:
        """Optionen."""
        return OvmsOptionsFlow()

    async def _load_vehicles(
        self, username: str, password: str
    ) -> tuple[list[str], str | None]:
        client = OvmsClient(async_get_clientsession(self.hass), username, password)
        try:
            vehicles = await client.vehicles()
        except OvmsAuthError:
            return [], "invalid_auth"
        except OvmsError as err:
            _LOGGER.warning("Anmeldung nicht möglich: %s", err)
            return [], "cannot_connect"
        ids = [str(vehicle["id"]) for vehicle in vehicles]
        return ids, None if ids else "no_vehicles"

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Schritt 1: Konto bei dexters-web.de."""
        errors: dict[str, str] = {}
        if user_input is not None:
            username = user_input[CONF_USERNAME].strip()
            password = user_input[CONF_PASSWORD]
            self._vehicles, error = await self._load_vehicles(username, password)
            if error is None:
                self._account = {CONF_USERNAME: username, CONF_PASSWORD: password}
                return await self.async_step_vehicle()
            errors["base"] = error
        schema = vol.Schema(
            {
                vol.Required(CONF_USERNAME): TextSelector(),
                vol.Required(CONF_PASSWORD): PASSWORD,
            }
        )
        suggested = {CONF_USERNAME: (user_input or {}).get(CONF_USERNAME)}
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
            errors=errors,
        )

    async def async_step_vehicle(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Schritt 2: Fahrzeug und optional Fahrzeugpasswort."""
        if user_input is not None:
            vehicle_id = user_input[CONF_VEHICLE_ID]
            await self.async_set_unique_id(
                f"{self._account[CONF_USERNAME]}_{vehicle_id}"
            )
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=vehicle_id,
                data={
                    **self._account,
                    CONF_VEHICLE_ID: vehicle_id,
                    CONF_VEHICLE_PASSWORD: user_input.get(CONF_VEHICLE_PASSWORD, ""),
                },
            )
        return self.async_show_form(
            step_id="vehicle",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_VEHICLE_ID, default=self._vehicles[0]
                    ): SelectSelector(
                        SelectSelectorConfig(
                            options=self._vehicles, mode=SelectSelectorMode.DROPDOWN
                        )
                    ),
                    vol.Optional(CONF_VEHICLE_PASSWORD): PASSWORD,
                }
            ),
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Das Kontopasswort wird nicht mehr akzeptiert."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Neues Kontopasswort abfragen."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            _, error = await self._load_vehicles(
                entry.data[CONF_USERNAME], user_input[CONF_PASSWORD]
            )
            if error is None:
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_PASSWORD: user_input[CONF_PASSWORD]}
                )
            errors["base"] = error
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD}),
            description_placeholders={"username": entry.data[CONF_USERNAME]},
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Fahrzeugpasswort nachtragen, ändern oder entfernen."""
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            return self.async_update_reload_and_abort(
                entry,
                data_updates={
                    CONF_VEHICLE_PASSWORD: user_input.get(CONF_VEHICLE_PASSWORD, "")
                },
            )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema({vol.Optional(CONF_VEHICLE_PASSWORD): PASSWORD}),
            description_placeholders={"vehicle": entry.data[CONF_VEHICLE_ID]},
        )


class OvmsOptionsFlow(OptionsFlowWithReload):
    """Abrufintervall."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Einziger Schritt."""
        if user_input is not None:
            return self.async_create_entry(
                data={CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL])}
            )
        current = self.config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCAN_INTERVAL, default=current): NumberSelector(
                        NumberSelectorConfig(
                            min=MIN_SCAN_INTERVAL,
                            max=MAX_SCAN_INTERVAL,
                            step=30,
                            unit_of_measurement="s",
                            mode=NumberSelectorMode.BOX,
                        )
                    )
                }
            ),
        )
