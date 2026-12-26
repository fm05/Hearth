"""Astro."""

from datetime import datetime, timedelta, UTC

import pytest

from custom_components.hearth.astro import Himmel, bewerten, milchstrasse
from homeassistant.core import SupportsResponse
from pytest_homeassistant_custom_component.common import async_fire_time_changed

T = datetime(2026, 1, 5, 18, tzinfo=UTC)
KONFIG = {
    "wetter": "weather.a", "max_wolken": 25, "max_wind": 5, "max_mond": 35,
    "aurora": "binary_sensor.aurora", "aurora_prozent": "sensor.aurora",
}


def _stunde(i, **abweichung):
    return {
        "datetime": (T + timedelta(hours=i)).isoformat(), "cloudcover_percentage": 0,
        "transparency_percentage": 80, "precipitation_amount": 0, "fog_area_fraction": 0,
        "wind_speed": 2, "humidity": 60, "temperature": 5, **abweichung,
    }


def _himmel(mond=0):
    return Himmel(T, T + timedelta(hours=8), T + timedelta(hours=4), T + timedelta(hours=20), mond)


def _bewerten(prognose, himmel=None, jetzt=T - timedelta(hours=2)):
    return bewerten(prognose, himmel or _himmel(), jetzt, 25, 5, 35)


async def test_ampel(hass):
    await hass.config.async_set_time_zone("UTC")
    klar = [_stunde(i) for i in range(8)]
    assert _bewerten(klar) == {
        "ampel": "Gut", "klare_stunden": 8, "stunden_gesamt": 8, "fenster": "18:00–02:00",
        "hauptproblem": None, "taugefahr": False,
        "stunden": [[f"{(18 + i) % 24}:00".zfill(5), None] for i in range(8)],
    }
    assert _bewerten(klar, _himmel(90))["fenster"] == "18:00–22:00"  # Mond geht auf
    wolkig = [_stunde(i, cloudcover_percentage=0 if i in (2, 3, 6) else 90) for i in range(8)]
    e = _bewerten(wolkig)
    assert (e["ampel"], e["klare_stunden"], e["fenster"], e["hauptproblem"]) == (
        "Mittel", 3, "20:00–22:00", "Wolken",
    )
    assert e["stunden"][1:3] == [["19:00", "Wolken"], ["20:00", None]]
    assert _bewerten([_stunde(0, humidity=94)])["taugefahr"]
    assert _bewerten([])["ampel"] == "Schlecht"


async def test_mond_in_der_naechsten_nacht(hass):
    """Aufgang und Untergang gelten verschoben auch für den Folgetag."""
    await hass.config.async_set_time_zone("UTC")
    tag = timedelta(days=1)
    morgen = Himmel(T + tag, T + tag + timedelta(hours=8), *(T + timedelta(hours=h) for h in (4, 20)), 90)
    gruende = [g for _, g in _bewerten([_stunde(24 + i) for i in range(8)], morgen)["stunden"]]
    assert gruende == [None] * 5 + ["Mond"] * 3


async def test_milchstrasse(hass):
    await hass.config.async_set_time_zone("UTC")
    assert milchstrasse(50, 10, _himmel(), T) == "unter dem Horizont"
    sommer = Himmel(*(datetime(2026, 7, 1, tzinfo=UTC) + timedelta(hours=h) for h in (-2, 2, 0, 9)), 0)
    assert "max 11°" in milchstrasse(50, 10, sommer, sommer.dunkel_ab - timedelta(hours=1))


@pytest.fixture
async def modul(hass, freezer, einrichten):
    await hass.config.async_set_time_zone("UTC")
    freezer.move_to("2026-01-05 15:44:00+00:00")
    h = _himmel()
    hass.states.async_set("weather.a", "x", {
        "sun_next_setting_astro": h.dunkel_ab.isoformat(),
        "sun_next_rising_astro": h.dunkel_bis.isoformat(),
        "moon_next_rising": h.mond_auf, "moon_next_setting": h.mond_unter,
        "moon_phase": 12.3, "cloudcover_percentage": 7,
    })
    hass.services.async_register(
        "weather", "get_forecasts",
        lambda call: {"weather.a": {"forecast": [_stunde(i) for i in range(8)]}},
        supports_response=SupportsResponse.ONLY,
    )
    return await einrichten("astro", KONFIG, meldung=True, polarlicht=True)


async def test_meldung(hass, freezer, modul, push):
    state = hass.states.get("sensor.test_astro_ampel")
    assert state.attributes["naechste_nacht"]["stunden"] == []  # Vorhersage reicht nicht so weit
    assert state.state == "Gut" and state.attributes["fenster"] == "18:00–02:00"
    freezer.move_to("2026-01-05 16:00:00+00:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert "18:00–02:00 (8 h klar) · Mond 12 %" in push[0].data["message"]


async def test_keine_meldung_mit_alter_vorhersage(hass, freezer, modul, push):
    hass.states.async_set("weather.a", "unavailable")
    freezer.move_to("2026-01-06 16:00:00+00:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert not push


async def test_polarlicht(hass, freezer, modul, push):
    async def _setze(entity, state, **attr):
        hass.states.async_set(entity, state, attr)
        await hass.async_block_till_done(wait_background_tasks=True)

    hass.states.async_set("sensor.aurora", "12")
    await _setze("sun.sun", "above_horizon", elevation=1)
    await _setze("binary_sensor.aurora", "off")
    await _setze("binary_sensor.aurora", "on")
    assert not push  # noch hell
    await _setze("sun.sun", "below_horizon", elevation=-7)
    assert "12 % · Bewölkung 7 %" in push[0].data["message"]
    await _setze("binary_sensor.aurora", "off")
    await _setze("binary_sensor.aurora", "on")
    assert len(push) == 1  # Ruhezeit
    freezer.tick(timedelta(hours=3))
    await _setze("binary_sensor.aurora", "off")
    await _setze("binary_sensor.aurora", "on")
    assert len(push) == 2
