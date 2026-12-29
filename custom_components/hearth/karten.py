"""Karten fürs Dashboard: Skript ausliefern und die Entitäten eines Moduls nennen."""

from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.loader import async_get_integration

from .const import DOMAIN
from .lichtwecker import WOCHENTAGE, Lichtwecker
from .modul import Modul

SKRIPT = "/hearth/karten.js"
# Fremde Entitäten, die eine Karte zusätzlich zeigt
QUELLEN = {
    "wecker": "wecker", "wetter": "wetter", "polarlicht": "aurora_prozent",
    "co2": "co2", "pm25": "pm25",
}
# Schlüssel der Garmin-Sensoren für den Verlauf
VERLAUF = {"systolisch": "bpSystolic", "diastolisch": "bpDiastolic", "puls": "bpPulse"}


async def karten_anmelden(hass: HomeAssistant) -> None:
    """Skript laden lassen, ohne dass man eine Ressource eintragen muss."""
    websocket_api.async_register_command(hass, _module)
    websocket_api.async_register_command(hass, _wecker)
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
    quellen = {
        name: modul.konfig[key]
        for name, key in QUELLEN.items()
        if modul.konfig.get(key)
    }
    garmin = registry.async_get(modul.konfig.get("garmin") or "")
    if garmin and garmin.config_entry_id:
        for name, key in VERLAUF.items():
            if entity_id := registry.async_get_entity_id(
                "sensor", garmin.platform, f"{garmin.config_entry_id}_{key}"
            ):
                quellen[name] = entity_id
    # Temperatur und Feuchte misst meist dasselbe Gerät wie das CO₂
    co2 = registry.async_get(quellen.get("co2", ""))
    if co2 and co2.device_id:
        for e in er.async_entries_for_device(registry, co2.device_id):
            klasse = e.device_class or e.original_device_class
            if e.domain == "sensor" and klasse in ("temperature", "humidity"):
                quellen.setdefault(klasse, e.entity_id)
    return {
        "id": modul.subentry.subentry_id,
        "typ": modul.subentry.subentry_type,
        "person": modul.person,
        "entitaeten": entitaeten,
        "titel": modul.subentry.title,
        "quellen": quellen,
        "grenzen": {k: v for k, v in modul.konfig.items() if k.startswith("co2_")},
        "warntage": modul.konfig.get("warntage", []),
        "musik": bool(modul.konfig.get("player")),
        "phase": getattr(modul, "phase", None),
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


def _datum(wert: Any) -> str:
    """Datum als Text JJJJ-MM-TT."""
    return cv.date(wert).isoformat()


def _rhythmus(plan: dict[str, Any]) -> dict[str, Any]:
    """Jeder Tag muss auf eine vorhandene Schicht zeigen."""
    if any(tag is not None and tag >= len(plan["schichten"]) for tag in plan["rhythmus"]):
        raise vol.Invalid("unbekannte Schicht im Rhythmus")
    return plan


UHRZEIT = vol.Match(r"([01]\d|2[0-3]):[0-5]\d\Z")
WECKER = vol.All(
    [
        {
            vol.Required("zeit"): UHRZEIT,
            vol.Required("tage"): [vol.In(WOCHENTAGE)],
            vol.Required("an"): bool,
        }
    ],
    vol.Length(max=50),
)
SCHICHT = vol.All(
    {
        vol.Required("an"): bool,
        vol.Required("ab"): _datum,
        vol.Required("schichten"): vol.All(
            [
                {
                    vol.Required("name"): vol.All(str, vol.Length(min=1, max=20)),
                    vol.Required("zeit"): vol.Any(None, UHRZEIT),
                }
            ],
            vol.Length(max=10),
        ),
        # Nummer der Schicht je Tag, None ist frei
        vol.Required("rhythmus"): vol.All(
            [vol.Any(None, vol.All(int, vol.Range(min=0)))], vol.Length(min=1, max=84)
        ),
    },
    _rhythmus,
)


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hearth/wecker",
        vol.Required("modul"): str,
        vol.Optional("wecker"): WECKER,
        vol.Optional("schicht"): SCHICHT,
    }
)
@callback
def _wecker(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Eigene Wecker oder Schichtrhythmus eines Lichtweckers ersetzen."""
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        for modul in entry.runtime_data:
            if isinstance(modul, Lichtwecker) and modul.subentry.subentry_id == msg["modul"]:
                if "wecker" in msg:
                    modul.wecker_setzen(msg["wecker"])
                if "schicht" in msg:
                    modul.setzen("schicht", msg["schicht"])
                connection.send_result(msg["id"])
                return
    connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Lichtwecker nicht gefunden")
