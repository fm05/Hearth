"""Testlauf aller Module."""

import asyncio

import pytest

from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import async_mock_service

DIENSTE = (
    "light.turn_on", "light.turn_off", "media_player.volume_set", "media_player.select_source",
    "media_player.shuffle_set", "media_player.media_next_track", "media_player.media_pause",
    "notify.send_message", "garmin_connect.add_blood_pressure",
)
RAUM = {
    "raum": "Bad", "co2": "sensor.co2", "co2_empfohlen": 1000, "co2_an": 1500, "co2_aus": 800,
    "pm25_an": 35, "pm25_aus": 15, "sprecher": "notify.box", "ansage_lautstaerke": 5,
    "licht": "light.a", "von": "07:00:00", "bis": "07:00:01",
}
WECKER = {"wecker": "sensor.wecker", "aufgang": ["light.a"], "player": "media_player.box"}


@pytest.fixture
def dienste(hass, pausen):
    hass.states.async_set("sensor.co2", "1600")
    hass.states.async_set("sensor.wecker", "unknown")
    hass.states.async_set("sensor.g", "120")
    hass.states.async_set("notify.box", "unknown")
    hass.states.async_set("light.a", "on")
    hass.states.async_set(
        "media_player.box", "playing", {"volume_level": 0.2, "source_list": ["Eins"]}
    )
    return {n: async_mock_service(hass, *n.split(".")) for n in DIENSTE}


async def _testen(hass, modul):
    await modul.druecken("test")
    await hass.async_block_till_done(wait_background_tasks=True)
    return hass.states.get(
        next(e for e in hass.states.async_entity_ids("sensor") if e.endswith("_testergebnis"))
    ).state


async def test_raumklima_trotz_ausgeschalteter_schalter(hass, dienste, einrichten, push):
    """Ansage, Signal und Push laufen; ein ausgeschaltetes Licht bleibt danach aus."""
    hass.states.async_set("light.a", "off")
    hass.states.async_set("person.test", "not_home")
    modul = await einrichten("raumklima", RAUM)
    modul._erinnerung.cancel()
    assert await _testen(hass, modul) == "In Ordnung"
    assert dienste["notify.send_message"] and len(dienste["light.turn_on"]) == 3
    assert push[0].data["title"].startswith("Test: ")
    assert modul.einst["rotlicht"] is False


async def test_blutdruck_speichert_nichts(hass, dienste, einrichten, push):
    modul = await einrichten("blutdruck", {"garmin": "sensor.g"})
    assert await _testen(hass, modul) == "In Ordnung"
    assert len(push) == 1 and not dienste["garmin_connect.add_blood_pressure"]
    assert modul.einst["letzte"] is None


async def test_lichtwecker(hass, dienste, einrichten, push):
    modul = await einrichten("lichtwecker", WECKER, licht=True, musik=True)
    assert await _testen(hass, modul) == "In Ordnung"
    assert dienste["media_player.media_pause"] and len(push) == 4
    hass.states.async_set("media_player.box", "idle", {"source_list": ["Eins"]})
    assert await _testen(hass, modul) == "Musik spielt nicht"


async def test_neuer_lichtwecker_test_ersetzt_den_laufenden(hass, dienste, einrichten):
    modul = await einrichten("lichtwecker", WECKER, licht=True)
    await modul.druecken("test")
    await asyncio.sleep(0)
    assert await _testen(hass, modul) == "In Ordnung"


async def test_fehler_stehen_im_ergebnis(hass, dienste, einrichten):
    hass.states.async_set("sensor.co2", "unavailable", {"friendly_name": "Luft"})
    async_mock_service(
        hass, "notify", "send_message", raise_exception=HomeAssistantError("kaputt")
    )
    modul = await einrichten("raumklima", RAUM)
    ergebnis = await _testen(hass, modul)
    assert ergebnis == "Luft nicht erreichbar · notify.send_message fehlgeschlagen"


async def test_astro_ohne_vorhersage(hass, dienste, einrichten, push):
    hass.states.async_set("weather.a", "unavailable", {"friendly_name": "Wetter"})
    modul = await einrichten(
        "astro", {"wetter": "weather.a", "max_wolken": 25, "max_wind": 5, "max_mond": 35}
    )
    assert await _testen(hass, modul) == "Wetter nicht erreichbar · Keine Astro-Vorhersage"
    assert "Polarlicht" in push[0].data["title"]
