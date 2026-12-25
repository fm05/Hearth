"""Gemeinsame Vorbereitungen."""

from unittest.mock import patch

import pytest

import custom_components.hearth  # noqa: F401 - vor dem Testpaket laden
from homeassistant.config_entries import ConfigSubentryData
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_mock_service,
)


@pytest.fixture(autouse=True)
async def _custom(hass, enable_custom_integrations):
    """Eigene Integration laden und am Ende entladen."""
    yield
    for entry in hass.config_entries.async_loaded_entries("hearth"):
        await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()


@pytest.fixture
def pausen():
    """Pausen überspringen und mitschreiben."""
    liste = []

    async def _warten(sekunden):
        liste.append(sekunden)

    with (
        patch("custom_components.hearth.lichtwecker.warten", _warten),
        patch("custom_components.hearth.raumklima.warten", _warten),
    ):
        yield liste


@pytest.fixture
def push(hass):
    """Push-Dienst der Person."""
    return async_mock_service(hass, "notify", "mobile_app_test")


@pytest.fixture
def einrichten(hass, push):
    """Person mit einem Modul einrichten; liefert das Modul."""

    async def _einrichten(typ, daten, **einst):
        hass.states.async_set("person.test", "home", {"friendly_name": "Test"})
        entry = MockConfigEntry(
            domain="hearth",
            title="Test",
            data={"person": "person.test", "push": ["mobile_app_test"]},
            subentries_data=[
                ConfigSubentryData(
                    data=daten, subentry_type=typ, title=typ.title(), unique_id=None
                )
            ],
        )
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        modul = entry.runtime_data[0]
        for key, wert in einst.items():
            modul.setzen(key, wert)
        return modul

    return _einrichten
