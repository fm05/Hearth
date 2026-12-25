"""Karten: Skript und Auskunft über die Entitäten."""

from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry


async def test_module_nennen_ihre_entitaeten(hass, einrichten, hass_ws_client):
    """Die Karte findet Eingabe, Speichern und den Garmin-Verlauf nur über die Person."""
    garmin = MockConfigEntry(domain="garmin_connect")
    garmin.add_to_hass(hass)
    registry = er.async_get(hass)
    ids = {
        key: registry.async_get_or_create(
            "sensor", "garmin_connect", f"{garmin.entry_id}_{key}", config_entry=garmin
        ).entity_id
        for key in ("schritte", "bpSystolic", "bpDiastolic", "bpPulse")
    }
    await einrichten("blutdruck", {"garmin": ids["schritte"]})
    client = await hass_ws_client()
    await client.send_json_auto_id({"type": "hearth/module"})
    (modul,) = (await client.receive_json())["result"]
    assert (modul["typ"], modul["person"]) == ("blutdruck", "person.test")
    assert modul["entitaeten"]["number.systolisch"] == "number.test_blutdruck_systolisch"
    assert modul["entitaeten"]["button.speichern"] == "button.test_blutdruck_speichern"
    assert modul["verlauf"] == {
        "systolisch": ids["bpSystolic"],
        "diastolisch": ids["bpDiastolic"],
        "puls": ids["bpPulse"],
    }


async def test_skript_wird_ausgeliefert(hass, einrichten, hass_client_no_auth):
    await einrichten("blutdruck", {})
    antwort = await (await hass_client_no_auth()).get("/hearth/karten.js")
    assert antwort.status == 200
    text = await antwort.text()
    assert "hearth-lichtwecker" in text and "hearth-blutdruck" in text
