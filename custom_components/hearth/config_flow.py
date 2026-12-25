"""Einrichtung: eine Person pro Eintrag, Module als Untereinträge."""

from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    SubentryFlowResult,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    TextSelector,
    TimeSelector,
)

from .const import DOMAIN
from .lichtwecker import WOCHENTAGE


def _entitaet(domain: str, mehrere: bool = False, **filter_: Any) -> EntitySelector:
    return EntitySelector(EntitySelectorConfig(domain=domain, multiple=mehrere, **filter_))


def _zahl(von: float, bis: float, einheit: str, schritt: float = 1) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=von, max=bis, step=schritt, unit_of_measurement=einheit,
            mode=NumberSelectorMode.BOX,
        )
    )


LINK = {vol.Optional("link"): TextSelector()}

SCHEMATA: dict[str, dict[vol.Marker, Any]] = {
    "lichtwecker": {
        vol.Required("wecker"): _entitaet("sensor", device_class="timestamp"),
        vol.Optional("aufgang"): _entitaet("light", True),
        vol.Optional("glimmen"): _entitaet("light", True),
        vol.Optional("weckzeit_lichter"): _entitaet("light", True),
        vol.Optional("player"): _entitaet("media_player"),
        vol.Optional("warntage", default=["sun", "mon", "tue", "wed", "thu"]): SelectSelector(
            SelectSelectorConfig(
                options=WOCHENTAGE, multiple=True, translation_key="wochentage"
            )
        ),
        **LINK,
    },
    "raumklima": {
        vol.Required("raum"): TextSelector(),
        vol.Required("co2"): _entitaet("sensor", device_class="carbon_dioxide"),
        vol.Required("co2_empfohlen", default=1000): _zahl(400, 5000, "ppm"),
        vol.Required("co2_an", default=1500): _zahl(400, 5000, "ppm"),
        vol.Required("co2_aus", default=800): _zahl(400, 5000, "ppm"),
        vol.Optional("pm25"): _entitaet("sensor", device_class="pm25"),
        vol.Required("pm25_an", default=35): _zahl(1, 500, "µg/m³"),
        vol.Required("pm25_aus", default=15): _zahl(0, 500, "µg/m³"),
        vol.Optional("sprecher"): _entitaet("notify"),
        vol.Optional("player"): _entitaet("media_player"),
        vol.Required("ansage_lautstaerke", default=5): _zahl(1, 100, "%"),
        vol.Optional("nicht_stoeren"): _entitaet("media_player", True),
        vol.Optional("licht"): _entitaet("light"),
        vol.Required("von", default="07:00:00"): TimeSelector(),
        vol.Required("bis", default="23:00:00"): TimeSelector(),
        **LINK,
    },
    "astro": {
        vol.Required("wetter"): _entitaet("weather", integration="astroweather"),
        vol.Required("max_wolken", default=25): _zahl(0, 100, "%"),
        vol.Required("max_wind", default=5): _zahl(1, 30, "m/s", 0.5),
        vol.Required("max_mond", default=35): _zahl(0, 100, "%"),
        vol.Optional("aurora"): _entitaet("binary_sensor", integration="aurora"),
        vol.Optional("aurora_prozent"): _entitaet("sensor", integration="aurora"),
        **LINK,
    },
    "blutdruck": {
        vol.Optional("garmin"): _entitaet("sensor", integration="garmin_connect"),
        **LINK,
    },
}
TITEL = {"lichtwecker": "Lichtwecker", "astro": "Astro", "blutdruck": "Blutdruck"}


def _pruefen(daten: Mapping[str, Any]) -> dict[str, str]:
    """Ausschaltwerte müssen unter den Einschaltwerten liegen."""
    if "co2_aus" not in daten:
        return {}
    if not daten["co2_aus"] < daten["co2_empfohlen"] <= daten["co2_an"]:
        return {"base": "co2_reihenfolge"}
    if not daten["pm25_aus"] < daten["pm25_an"]:
        return {"base": "pm25_reihenfolge"}
    return {}


class ModulFlow(ConfigSubentryFlow):
    """Ein Modul hinzufügen oder ändern."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Formular des gewählten Moduls."""
        typ = self._subentry_type
        aendern = self.source == SOURCE_RECONFIGURE
        if not aendern and typ in TITEL and any(
            sub.subentry_type == typ for sub in self._get_entry().subentries.values()
        ):
            return self.async_abort(reason="schon_vorhanden")
        fehler: dict[str, str] = {}
        if user_input is not None and not (fehler := _pruefen(user_input)):
            titel = TITEL.get(typ) or user_input["raum"]
            if aendern:
                return self.async_update_and_abort(
                    self._get_entry(), self._get_reconfigure_subentry(),
                    title=titel, data=user_input,
                )
            return self.async_create_entry(title=titel, data=user_input)
        schema = vol.Schema(SCHEMATA[typ])
        vorschlag = user_input or (
            self._get_reconfigure_subentry().data if aendern else {}
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, vorschlag),
            errors=fehler,
        )

    async_step_reconfigure = async_step_user


def _push_auswahl(hass: HomeAssistant, gewaehlt: list[str]) -> SelectSelector:
    dienste = hass.services.async_services_for_domain("notify")
    handys = {d for d in dienste if d.startswith("mobile_app_")}
    return SelectSelector(
        SelectSelectorConfig(options=sorted(handys | set(gewaehlt)), multiple=True)
    )


class HearthFlow(ConfigFlow, domain=DOMAIN):
    """Eine Person hinzufügen."""

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Module einer Person."""
        return dict.fromkeys(SCHEMATA, ModulFlow)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Person und Handys wählen."""
        if user_input is not None:
            await self.async_set_unique_id(user_input["person"])
            self._abort_if_unique_id_configured()
            state = self.hass.states.get(user_input["person"])
            return self.async_create_entry(
                title=state.name if state else user_input["person"], data=user_input
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required("person"): _entitaet("person"),
                    vol.Optional("push", default=[]): _push_auswahl(self.hass, []),
                }
            ),
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handys einer Person ändern."""
        entry = self._get_reconfigure_entry()
        push = entry.data.get("push", [])
        if user_input is not None:
            return self.async_update_and_abort(entry, data_updates=user_input)
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema(
                {vol.Optional("push", default=push): _push_auswahl(self.hass, push)}
            ),
        )
