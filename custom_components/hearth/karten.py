"""Karten fürs Dashboard: Skript ausliefern und die Entitäten eines Moduls nennen."""

from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration

from .const import DOMAIN
from .modul import Modul

SKRIPT = "/hearth/karten.js"
# Schlüssel der Garmin-Sensoren für den Verlauf
VERLAUF = {"systolisch": "bpSystolic", "diastolisch": "bpDiastolic", "puls": "bpPulse"}


async def karten_anmelden(hass: HomeAssistant) -> None:
    """Skript laden lassen, ohne dass man eine Ressource eintragen muss."""
    websocket_api.async_register_command(hass, _module)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(SKRIPT, str(Path(__file__).parent / "www" / "karten.js"))]
    )
    if "frontend" in hass.config.components:
        version = (await async_get_integration(hass, DOMAIN)).version
        add_extra_js_url(hass, f"{SKRIPT}?v={version}")  # neue Version umgeht den Cache


def _beschreiben(registry: er.EntityRegistry, modul: Modul) -> dict[str, Any]:
    kennung = f"{modul.subentry.subentry_id}_"
    entitaeten = {
        f"{e.domain}.{e.unique_id.removeprefix(kennung)}": e.entity_id
        for e in er.async_entries_for_config_entry(registry, modul.entry.entry_id)
        if e.unique_id.startswith(kennung)
    }
    verlauf = {}
    garmin = registry.async_get(modul.konfig.get("garmin") or "")
    if garmin and garmin.config_entry_id:
        for name, key in VERLAUF.items():
            if entity_id := registry.async_get_entity_id(
                "sensor", garmin.platform, f"{garmin.config_entry_id}_{key}"
            ):
                verlauf[name] = entity_id
    return {
        "typ": modul.subentry.subentry_type,
        "person": modul.person,
        "entitaeten": entitaeten,
        "verlauf": verlauf,
        "warntage": modul.konfig.get("warntage", []),
        "musik": bool(modul.konfig.get("player")),
    }


@websocket_api.websocket_command({vol.Required("type"): "hearth/module"})
@callback
def _module(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Alle Module mit ihren Entitäten."""
    registry = er.async_get(hass)
    connection.send_result(
        msg["id"],
        [
            _beschreiben(registry, modul)
            for entry in hass.config_entries.async_loaded_entries(DOMAIN)
            for modul in entry.runtime_data
        ],
    )
