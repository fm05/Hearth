"""Einrichtung über die Oberfläche."""

from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType

RAUM = {
    "raum": "Büro", "co2": "sensor.co2", "co2_empfohlen": 1000, "co2_an": 1500, "co2_aus": 800,
    "pm25_an": 35, "pm25_aus": 15, "ansage_lautstaerke": 5, "von": "07:00:00", "bis": "23:00:00",
}


async def _modul(hass, entry, typ, daten):
    flows = hass.config_entries.subentries
    r = await flows.async_init((entry.entry_id, typ), context={"source": SOURCE_USER})
    if r["type"] is FlowResultType.ABORT:
        return r
    r = await flows.async_configure(r["flow_id"], daten)
    await hass.async_block_till_done()
    return r


async def test_zwei_personen_mit_modulen(hass, push):
    eintraege = []
    for name in ("Eins", "Zwei"):
        hass.states.async_set(f"person.{name.lower()}", "home", {"friendly_name": name})
        r = await hass.config_entries.flow.async_init("hearth", context={"source": SOURCE_USER})
        r = await hass.config_entries.flow.async_configure(
            r["flow_id"], {"person": f"person.{name.lower()}", "push": ["mobile_app_test"]}
        )
        assert r["type"] is FlowResultType.CREATE_ENTRY and r["title"] == name
        eintraege.append(r["result"])
    for entry in eintraege:
        assert (await _modul(hass, entry, "blutdruck", {}))["type"] is FlowResultType.CREATE_ENTRY
    assert (await _modul(hass, eintraege[0], "blutdruck", {}))["reason"] == "schon_vorhanden"
    r = await _modul(hass, eintraege[0], "raumklima", RAUM | {"co2_aus": 1200})
    assert r["errors"] == {"base": "co2_reihenfolge"}
    for raum in ("Büro", "Bad"):
        r = await _modul(hass, eintraege[0], "raumklima", RAUM | {"raum": raum})
        assert r["type"] is FlowResultType.CREATE_ENTRY

    # Jede Person hat eigene Werte
    await hass.services.async_call(
        "number", "set_value",
        {"entity_id": "number.eins_blutdruck_systolisch", "value": 140}, blocking=True,
    )
    assert hass.states.get("number.eins_blutdruck_systolisch").state == "140.0"
    assert hass.states.get("number.zwei_blutdruck_systolisch").state == "120"
    assert hass.states.get("switch.eins_bad_ansage").state == "off"

    # Ändern
    sub = next(s for s in eintraege[0].subentries.values() if s.title == "Bad")
    r = await hass.config_entries.subentries.async_init(
        (eintraege[0].entry_id, "raumklima"),
        context={"source": SOURCE_RECONFIGURE, "subentry_id": sub.subentry_id},
    )
    r = await hass.config_entries.subentries.async_configure(
        r["flow_id"], RAUM | {"raum": "Bad", "co2_an": 1400}
    )
    assert r["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert eintraege[0].subentries[sub.subentry_id].data["co2_an"] == 1400
    assert hass.states.get("number.eins_blutdruck_systolisch").state == "140.0"
