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
    assert modul["quellen"] == {
        "systolisch": ids["bpSystolic"],
        "diastolisch": ids["bpDiastolic"],
        "puls": ids["bpPulse"],
    }


async def test_raumklima_findet_temperatur_am_selben_geraet(
    hass, einrichten, hass_ws_client, device_registry
):
    fremd = MockConfigEntry(domain="x")
    fremd.add_to_hass(hass)
    geraet = device_registry.async_get_or_create(
        config_entry_id=fremd.entry_id, identifiers={("x", "1")}
    )
    ids = {
        klasse: er.async_get(hass).async_get_or_create(
            "sensor", "x", klasse, config_entry=fremd, device_id=geraet.id,
            original_device_class=klasse,
        ).entity_id
        for klasse in ("co2", "temperature", "humidity")
    }
    await einrichten("raumklima", {
        "raum": "Büro", "co2": ids["co2"], "co2_empfohlen": 1000, "co2_an": 1500, "co2_aus": 800,
    })
    client = await hass_ws_client()
    await client.send_json_auto_id({"type": "hearth/module"})
    (modul,) = (await client.receive_json())["result"]
    assert modul["quellen"] == ids
    assert modul["grenzen"] == {"co2_empfohlen": 1000, "co2_an": 1500, "co2_aus": 800}


async def test_skript_wird_ausgeliefert(hass, einrichten, hass_client_no_auth):
    await einrichten("blutdruck", {})
    antwort = await (await hass_client_no_auth()).get("/hearth/karten.js")
    assert antwort.status == 200
    text = await antwort.text()
    assert "hearth-lichtwecker" in text and "hearth-blutdruck" in text


async def test_wecker_und_schichten_speichern(hass, einrichten, hass_ws_client):
    """Nur gültige Eingaben werden gespeichert, und die Karte sieht sie am Sensor."""
    modul = await einrichten("lichtwecker", {})
    client = await hass_ws_client()
    wecker = {"zeit": "07:00", "tage": ["mon"], "an": True}
    schicht = {
        "an": True, "ab": "2099-03-01", "schichten": [{"name": "Früh", "zeit": "04:30"}],
        "rhythmus": [0, None],
    }

    async def senden(**daten):
        await client.send_json_auto_id(
            {"type": "hearth/wecker", "modul": modul.subentry.subentry_id, **daten}
        )
        return (await client.receive_json())["success"]

    assert await senden(wecker=[wecker])
    assert await senden(schicht=schicht)
    for falsch in (
        {"wecker": [{**wecker, "zeit": "24:00"}]},
        {"wecker": [{**wecker, "tage": ["x"]}]},
        {"schicht": {**schicht, "rhythmus": []}},
        {"schicht": {**schicht, "rhythmus": [1]}},
        {"schicht": {**schicht, "ab": "morgen"}},
        {"modul": "x", "wecker": []},
    ):
        assert not await senden(**falsch)
    await hass.async_block_till_done()
    attribute = hass.states.get("sensor.test_lichtwecker_weckzeit").attributes
    assert attribute["eigene"] == [wecker]
    assert attribute["schicht"] == schicht
