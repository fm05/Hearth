"""Raumklima."""

import asyncio
from datetime import timedelta
from unittest.mock import patch

import pytest

from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import (
    async_fire_time_changed,
    async_mock_service,
)

KONFIG = {
    "raum": "Raumklima", "co2": "sensor.co2", "co2_empfohlen": 1000, "co2_an": 1500,
    "co2_aus": 800, "pm25": "sensor.pm", "pm25_an": 35, "pm25_aus": 15,
    "sprecher": "notify.box", "player": "media_player.box", "ansage_lautstaerke": 5,
    "nicht_stoeren": ["media_player.tv"], "licht": "light.tv",
    "von": "07:00:00", "bis": "23:00:00",
}


@pytest.fixture
async def dienste(hass, freezer, pausen):
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-01-05 11:00:00+00:00")
    hass.states.async_set("sensor.co2", "600")
    hass.states.async_set("sensor.pm", "5")
    hass.states.async_set("media_player.box", "idle", {"volume_level": 0.3})
    hass.states.async_set("light.tv", "off")
    return {
        n: async_mock_service(hass, *n.split("."))
        for n in ("light.turn_on", "light.turn_off", "media_player.volume_set", "notify.send_message")
    }


async def _setze(hass, sensor, wert):
    hass.states.async_set(sensor, wert)
    for _ in range(5):
        await hass.async_block_till_done()


async def test_stufen_und_ansagen(hass, dienste, einrichten):
    modul = await einrichten("raumklima", KONFIG, ansage=True)
    gesagt = dienste["notify.send_message"]
    assert modul.werte["lueftung"] == "Gut"
    await _setze(hass, "sensor.co2", "1001")
    assert modul.werte["lueftung"] == "Lüften empfohlen"
    assert "empfohlen" in gesagt[0].data["message"]
    await _setze(hass, "sensor.co2", "900")
    await _setze(hass, "sensor.co2", "1100")
    assert len(gesagt) == 1  # erst wieder nach dem Lüften
    await _setze(hass, "sensor.co2", "1501")
    assert "verbraucht" in gesagt[1].data["message"]
    assert [c.data["volume_level"] for c in dienste["media_player.volume_set"]] == [0.05, 0.3] * 2
    await _setze(hass, "sensor.co2", "unavailable")
    assert modul.werte["lueften"] is True
    await _setze(hass, "sensor.co2", "799")
    assert modul.werte["lueftung"] == "Gut"


async def test_wiederholt_bis_gelueftet(hass, dienste, einrichten):
    async def _schleife():
        for _ in range(60):
            await asyncio.sleep(0)

    with patch("custom_components.hearth.raumklima.WIEDERHOLUNG", 0):
        modul = await einrichten("raumklima", KONFIG, ansage=True)
        hass.states.async_set("sensor.co2", "1600")
        await _schleife()
        assert len(dienste["notify.send_message"]) > 2
        hass.states.async_set("sensor.co2", "unavailable")
        await _schleife()
        vorher = len(dienste["notify.send_message"])
        await _schleife()
        assert len(dienste["notify.send_message"]) == vorher  # ohne Messwert still
        hass.states.async_set("sensor.co2", "700")
        await _schleife()
        assert modul._erinnerung.done()


@pytest.mark.parametrize("fall", ["weg", "nachts", "tv", "aus"])
async def test_keine_ansage(hass, freezer, dienste, einrichten, fall):
    await einrichten("raumklima", KONFIG, ansage=fall != "aus")
    if fall == "weg":
        hass.states.async_set("person.test", "not_home")
    if fall == "nachts":
        freezer.move_to("2026-01-05 22:30:00+00:00")
    if fall == "tv":
        hass.states.async_set("media_player.tv", "on")
    await _setze(hass, "sensor.co2", "1600")
    assert not dienste["notify.send_message"]


async def test_knopf_sagt_immer_an(hass, dienste, einrichten):
    modul = await einrichten("raumklima", KONFIG)
    await _setze(hass, "sensor.pm", "50")
    await hass.services.async_call(
        "button", "press", {"entity_id": "button.test_raumklima_luft_ansagen"}, blocking=True
    )
    await hass.async_block_till_done(wait_background_tasks=True)
    text = dienste["notify.send_message"][0].data["message"]
    assert "nicht lüften" in text and "Feinstaub" in text
    modul.konfig = {**KONFIG, "sprecher": None}
    with pytest.raises(HomeAssistantError):
        await modul.druecken("ansagen")


async def test_rotlicht(hass, freezer, dienste, einrichten):
    modul = await einrichten("raumklima", KONFIG, lichtsignal=True)
    await _setze(hass, "sensor.co2", "1600")
    assert len(dienste["light.turn_on"]) == 4
    assert modul.einst["rotlicht"]
    hass.states.async_set("light.tv", "on", {"color_mode": "rgb", "rgb_color": (255, 95, 75)})
    await _setze(hass, "sensor.co2", "700")
    assert len(dienste["light.turn_off"]) == 4
    assert not modul.einst["rotlicht"]

    # Von Hand ausgeschaltet: beim Lüften nicht mehr anfassen
    await _setze(hass, "sensor.co2", "1600")
    while modul._signal_laeuft:
        await asyncio.sleep(0)
    modul.setzen("rotlicht", True)
    await _setze(hass, "light.tv", "off")
    freezer.tick(timedelta(seconds=6))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert not modul.einst["rotlicht"]


async def test_feinstaub(hass, freezer, dienste, einrichten, push):
    await einrichten("raumklima", KONFIG, staub_meldung=True, ansage=True)

    async def _sechs_minuten():
        freezer.tick(timedelta(minutes=6))
        async_fire_time_changed(hass)
        await hass.async_block_till_done(wait_background_tasks=True)

    await _setze(hass, "sensor.pm", "36")
    await _setze(hass, "sensor.pm", "10")
    await _sechs_minuten()
    assert not push  # zu kurz
    await _setze(hass, "sensor.pm", "36")
    await _sechs_minuten()
    assert len(push) == 1 and len(dienste["notify.send_message"]) == 1
    await _setze(hass, "sensor.pm", "10")
    await _setze(hass, "sensor.pm", "36")
    await _sechs_minuten()
    assert len(push) == 1  # Ruhezeit


async def test_nach_neustart_kein_feinstaub_alarm(hass, freezer, dienste, einrichten, push):
    hass.states.async_set("sensor.pm", "60")
    modul = await einrichten("raumklima", KONFIG, staub_meldung=True)
    assert modul.werte["staub"] is True
    freezer.tick(timedelta(minutes=6))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert not push
