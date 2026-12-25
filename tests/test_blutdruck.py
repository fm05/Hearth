"""Blutdruck."""

import pytest

from homeassistant.core import SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import (
    async_fire_time_changed,
    async_mock_service,
)


async def _druecken(hass):
    await hass.services.async_call(
        "button", "press", {"entity_id": "button.test_blutdruck_speichern"}, blocking=True
    )


async def test_speichern(hass, einrichten):
    garmin = async_mock_service(hass, "garmin_connect", "add_blood_pressure")
    modul = await einrichten(
        "blutdruck", {"garmin": "sensor.g"}, systolisch=130.0, diastolisch=85.0, sport=True
    )
    await _druecken(hass)
    assert garmin[0].data == {
        "entity_id": "sensor.g", "systolic": 130, "diastolic": 85, "pulse": 60,
        "notes": "Erfasst über Home Assistant · Sport <30 Min",
    }
    assert modul.einst["sport"] is False
    with pytest.raises(HomeAssistantError, match="gerade schon"):
        await _druecken(hass)
    assert len(garmin) == 1
    state = hass.states.get("sensor.test_blutdruck_letzte_messung")
    assert state.state == "130/85" and state.attributes["umstaende"] == "Sport <30 Min"
    await hass.config_entries.async_reload(modul.entry.entry_id)
    assert hass.states.get("sensor.test_blutdruck_letzte_messung").state == "130/85"


async def test_garmin_fehler_ist_sichtbar(hass, einrichten):
    async_mock_service(
        hass, "garmin_connect", "add_blood_pressure",
        raise_exception=HomeAssistantError("Login abgelaufen"),
        supports_response=SupportsResponse.NONE,
    )
    modul = await einrichten("blutdruck", {"garmin": "sensor.g"}, sport=True)
    with pytest.raises(HomeAssistantError, match="Login"):
        await _druecken(hass)
    assert modul.einst["sport"] and modul.einst["letzte"] is None


async def test_vertauschte_werte(hass, einrichten):
    await einrichten("blutdruck", {}, systolisch=80, diastolisch=120)
    with pytest.raises(HomeAssistantError, match="Nicht gespeichert"):
        await _druecken(hass)


async def test_erinnerung(hass, freezer, einrichten, push):
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-01-05 05:44:00+00:00")
    await einrichten("blutdruck", {}, erinnerung=True, morgens="06:45")
    for zeit in ("05:45:00", "05:46:00", "20:00:00"):
        freezer.move_to(f"2026-01-05 {zeit}+00:00")
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
    assert [c.data["message"].split("!")[0] for c in push] == ["Guten Morgen", "Guten Abend"]
