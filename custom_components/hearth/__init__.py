"""Hearth: Lichtwecker, Raumklima, Astro und Blutdruck pro Person."""

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from .astro import Astro
from .blutdruck import Blutdruck
from .const import DOMAIN, PLATFORMS
from .karten import karten_anmelden
from .lichtwecker import Lichtwecker, StoppAnsicht
from .modul import HearthEntry, Modul
from .raumklima import Raumklima

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

MODULE: dict[str, type[Modul]] = {
    "lichtwecker": Lichtwecker,
    "raumklima": Raumklima,
    "astro": Astro,
    "blutdruck": Blutdruck,
}


def _store(hass: HomeAssistant, entry: HearthEntry) -> Store[dict[str, dict[str, Any]]]:
    return Store(hass, 1, f"{DOMAIN}.{entry.entry_id}", private=True)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Karten und die Adresse zum Ausschalten des Lichtweckers anmelden."""
    hass.http.register_view(StoppAnsicht())
    await karten_anmelden(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HearthEntry) -> bool:
    """Eine Person mit ihren Modulen einrichten."""
    store = _store(hass, entry)
    gespeichert = await store.async_load() or {}
    entry.runtime_data = [
        MODULE[sub.subentry_type](hass, entry, sub, store, gespeichert)
        for sub in entry.subentries.values()
    ]
    for modul in entry.runtime_data:
        await modul.starten()

    async def _sichern() -> None:
        await store.async_save(gespeichert)

    entry.async_on_unload(_sichern)
    entry.async_on_unload(entry.add_update_listener(_neu_laden))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _neu_laden(hass: HomeAssistant, entry: HearthEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: HearthEntry) -> bool:
    """Entladen."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: HearthEntry) -> None:
    """Gespeicherte Einstellungen löschen."""
    await _store(hass, entry).async_remove()
