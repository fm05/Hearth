"""Lichtwecker."""

import asyncio
from datetime import timedelta
from unittest.mock import AsyncMock, patch

import pytest

from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    async_fire_time_changed,
    async_mock_service,
)

KONFIG = {
    "wecker": "sensor.wecker",
    "aufgang": ["light.a", "light.b"],
    "glimmen": ["light.g"],
    "weckzeit_lichter": ["light.bett"],
    "player": "media_player.box",
    "warntage": ["mon"],
    "link": "/x#y",
}


@pytest.fixture
async def dienste(hass, freezer):
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-01-05 20:29:30+00:00")  # Montag, 21:29:30
    for licht in ("a", "b", "g"):
        hass.states.async_set(f"light.{licht}", "on")
    hass.states.async_set(
        "media_player.box",
        "playing",
        {"volume_level": 0.2, "source_list": ["TV", "Eins", "Zwei"]},
    )
    return {
        n: async_mock_service(hass, *n.split("."))
        for n in (
            "light.turn_on", "light.turn_off", "media_player.volume_set",
            "media_player.select_source", "media_player.shuffle_set",
            "media_player.media_next_track", "media_player.media_pause",
        )
    }


async def _vor(hass, freezer, **delta):
    freezer.tick(timedelta(**delta))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


def _wecker(hass, minuten):
    zeit = dt_util.utcnow() + timedelta(minutes=minuten)
    hass.states.async_set("sensor.wecker", zeit.isoformat())
    return zeit


async def test_ganzer_ablauf(hass, freezer, dienste, pausen, einrichten, push):
    modul = await einrichten(
        "lichtwecker", KONFIG, licht=True, musik=True, lautstaerke=13, quelle="Zwei"
    )
    zeit = _wecker(hass, 60)
    await hass.async_block_till_done()
    assert modul.werte["weckzeit"] == zeit
    await _vor(hass, freezer, minutes=49, seconds=50)
    assert not dienste["light.turn_on"]
    await _vor(hass, freezer, seconds=15)

    an = [c.data for c in dienste["light.turn_on"]]
    assert [d["entity_id"] for d in an] == [
        ["light.a", "light.b"], ["light.g"], ["light.a", "light.b"], ["light.bett"]
    ]
    assert an[2]["transition"] == pytest.approx(570, abs=6)  # der Test startet 5 s zu spät
    assert dienste["media_player.select_source"][0].data["source"] == "Zwei"
    pegel = [c.data["volume_level"] for c in dienste["media_player.volume_set"]]
    assert pegel[:2] == [0, 0.01]
    assert pegel[13] == 0.13  # nach 12 Stufen
    assert pegel[-1] == 0.2  # Lautstärke von vorher
    assert dienste["media_player.media_pause"]
    assert modul.werte["laeuft"] is False
    assert not _alarme(push)
    # Zeitplan: 10 Min. Licht, dann 30 Min. Musik ab Weckzeit
    assert sum(pausen[:2]) == pytest.approx(600, abs=6)
    assert sum(pausen[4:4 + 12 + 54]) == 30 * 60


async def test_live_aktivitaet(hass, freezer, dienste, pausen, einrichten, push):
    """Restzeit für Licht und Musik auf derselben Aktivität, am Ende verschwindet sie."""
    modul = await einrichten("lichtwecker", KONFIG, licht=True, musik=True)
    zeit = _wecker(hass, 11)
    await _vor(hass, freezer, minutes=1, seconds=1)
    licht, musik, ende = (c.data for c in push)
    assert licht["message"] == "Weckt um 21:40. Antippen für Optionen."
    assert licht["data"]["when"] == pytest.approx(zeit.timestamp(), abs=3)
    assert licht["data"]["url"] == f"/x?hearth-wecker={modul.subentry.subentry_id}#y"
    assert licht["data"]["live_update"] and licht["data"]["push"]["sound"] == "none"
    assert musik["data"]["when"] == pytest.approx(dt_util.utcnow().timestamp() + 1830, abs=3)
    assert ende["message"] == "clear_notification"
    assert len({d["data"]["tag"] for d in (licht, musik, ende)}) == 1
    assert modul.schluessel is None


@pytest.mark.parametrize("phase", ["licht", "musik"])
async def test_antippen_schaltet_aus(
    hass, dienste, einrichten, push, hass_client_no_auth, phase
):
    """Beim Licht gehen die Lampen aus; bei der Musik bleiben sie an."""
    with patch("custom_components.hearth.lichtwecker.warten", AsyncMock()) as pause:
        halt = asyncio.Event()

        async def _warten(sekunden):
            if (sekunden > 500) if phase == "licht" else push[1:]:
                await halt.wait()

        pause.side_effect = _warten
        modul = await einrichten("lichtwecker", KONFIG, licht=True, musik=True)
        modul._ablauf_starten(test=False)
        while len(push) < (1 if phase == "licht" else 2):
            await asyncio.sleep(0)
        client = await hass_client_no_auth()
        falsch = await client.get("/hearth/stopp/falsch", allow_redirects=False)
        assert falsch.headers["Location"] == "/" and modul.werte["laeuft"]
        url = f"/hearth/stopp/{modul.schluessel}"
        antwort = await client.get(f"{url}?external_auth=1", allow_redirects=False)
        await hass.async_block_till_done()
    assert antwort.status == 302
    assert antwort.headers["Location"] == "/x?external_auth=1#y"
    assert modul.werte["laeuft"] is False
    assert push[-1].data["message"] == "clear_notification"
    aus = [c.data["entity_id"] for c in dienste["light.turn_off"]]
    if phase == "licht":
        assert aus == [["light.a", "light.b", "light.g"]]
    else:
        assert aus == [["light.g"]] and dienste["media_player.media_pause"]


async def test_nur_zuhause_und_nur_einmal(hass, freezer, dienste, pausen, einrichten):
    modul = await einrichten("lichtwecker", KONFIG, licht=True)
    hass.states.async_set("person.test", "not_home")
    _wecker(hass, 20)
    await _vor(hass, freezer, minutes=11)
    assert not dienste["light.turn_on"]
    # Kürzerer Vorlauf plant für denselben Wecker keinen zweiten Start
    hass.states.async_set("person.test", "home")
    modul.setzen("vorlauf", 5)
    await _vor(hass, freezer, minutes=5)
    assert not dienste["light.turn_on"]


async def test_abbruch_wenn_lichter_aus(hass, freezer, dienste, einrichten, push):
    async def _warten(sekunden):
        if sekunden > 500:  # während des Sonnenaufgangs von Hand ausgeschaltet
            hass.states.async_set("light.a", "off")
            hass.states.async_set("light.b", "off")

    with patch("custom_components.hearth.lichtwecker.warten", _warten):
        await einrichten("lichtwecker", KONFIG, licht=True, musik=True)
        _wecker(hass, 11)
        await _vor(hass, freezer, minutes=2)
    assert len(dienste["light.turn_on"]) == 3
    assert not dienste["media_player.volume_set"]
    assert not _alarme(push)


async def test_ausfall_behaelt_wecker_und_geloescht_loescht(
    hass, freezer, dienste, pausen, einrichten
):
    modul = await einrichten("lichtwecker", KONFIG, licht=True)
    zeit = _wecker(hass, 60)
    await hass.async_block_till_done()
    hass.states.async_set("sensor.wecker", "unavailable")
    await hass.async_block_till_done()
    assert modul.werte["weckzeit"] == zeit
    hass.states.async_set("sensor.wecker", "unknown")
    await _vor(hass, freezer, minutes=55)
    assert modul.werte["weckzeit"] is None
    assert not dienste["light.turn_on"]


async def test_lichtfehler_verhindert_musik_nicht(hass, freezer, dienste, pausen, einrichten):
    def _kaputt(call):
        raise RuntimeError("Lampe weg")

    hass.services.async_register("light", "turn_on", _kaputt)
    await einrichten("lichtwecker", KONFIG, licht=True, musik=True)
    _wecker(hass, 11)
    await _vor(hass, freezer, minutes=2)
    assert dienste["media_player.select_source"][0].data["source"] == "Eins"


def _alarme(push):
    return [c.data for c in push if c.data["title"].startswith("Aufstehen")]


@pytest.mark.parametrize("fehler", ["box_still", "box_weg", "quelle", "lampe", "nie_an"])
async def test_notfall_alarm(hass, freezer, dienste, pausen, einrichten, push, fehler):
    if fehler == "box_still":
        hass.states.async_set("media_player.box", "idle", {"source_list": ["Eins"]})
    elif fehler == "box_weg":
        hass.states.async_set("media_player.box", "unavailable")
    elif fehler == "quelle":
        def _kaputt(call):
            raise RuntimeError("Box weg")

        hass.services.async_register("media_player", "select_source", _kaputt)
    elif fehler == "lampe":
        hass.states.async_set("light.a", "unavailable")
    else:  # Befehl kam nie an: kein "schon wach"
        hass.states.async_set("light.a", "off")
        hass.states.async_set("light.b", "off")
    await einrichten("lichtwecker", KONFIG, licht=True, musik=True)
    _wecker(hass, 11)
    await _vor(hass, freezer, minutes=2)
    alarme = _alarme(push)
    assert len(alarme) == 20
    assert alarme[0]["data"]["push"]["sound"]["critical"] == 1
    assert alarme[0]["data"]["url"].startswith("/hearth/stopp/")


async def test_kein_alarm_wenn_musik_selbst_gestoppt(
    hass, freezer, dienste, einrichten, push
):
    async def _warten(sekunden):
        if sekunden == 15:  # nach der ersten Stufe drückt jemand Pause
            if len(dienste["media_player.volume_set"]) == 3:
                hass.states.async_set("media_player.box", "paused")

    with patch("custom_components.hearth.lichtwecker.warten", _warten):
        await einrichten("lichtwecker", KONFIG, musik=True)
        _wecker(hass, 11)
        await _vor(hass, freezer, minutes=2)
    assert len(dienste["media_player.volume_set"]) == 3
    assert not _alarme(push)


async def test_stopp_beendet_alarm(hass, dienste, einrichten, push):
    hass.states.async_set("media_player.box", "idle")
    halt = asyncio.Event()

    async def _warten(sekunden):
        if _alarme(push):
            await halt.wait()

    with patch("custom_components.hearth.lichtwecker.warten", _warten):
        modul = await einrichten("lichtwecker", KONFIG, musik=True)
        modul._ablauf_starten(test=False)
        while not _alarme(push):
            await asyncio.sleep(0)
        alarm, lauf = modul._klingeln, modul._lauf
        await modul.druecken("stopp")
        await asyncio.wait([lauf])
        await hass.async_block_till_done()
    assert alarm.cancelled() and modul.werte["laeuft"] is False


@pytest.mark.parametrize(
    ("state", "attr", "titel"),
    [
        ("unknown", {}, "Kein Wecker"),
        ("unavailable", {}, "Wecker unbekannt"),
        ("2026-01-06T06:00:00+01:00", {}, None),
        ("unknown", {"next_alarms": ["2026-01-06T11:59:00"]}, None),
        ("unknown", {"next_alarms": ["2026-01-06T13:00:00+01:00"]}, "Kein Wecker"),
    ],
)
async def test_warnung(hass, freezer, dienste, einrichten, push, state, attr, titel):
    await einrichten("lichtwecker", KONFIG, warnung=True)
    hass.states.async_set("sensor.wecker", state, attr)
    await _vor(hass, freezer, seconds=31)
    assert [c.data["title"].startswith(titel) for c in push] == ([True] if titel else [])


async def test_warnung_nur_an_gewaehlten_tagen(hass, freezer, dienste, einrichten, push):
    freezer.move_to("2026-01-09 20:29:30+00:00")  # Freitag
    await einrichten("lichtwecker", KONFIG, warnung=True)
    hass.states.async_set("sensor.wecker", "unknown")
    await _vor(hass, freezer, seconds=31)
    assert not push


async def test_einstellungen_ueberleben_neustart(hass, dienste, einrichten):
    modul = await einrichten("lichtwecker", KONFIG)
    ids = {s.entity_id for s in hass.states.async_all() if "lichtwecker" in s.entity_id}
    assert len(ids) == 17
    await hass.services.async_call(
        "number", "set_value",
        {"entity_id": "number.test_lichtwecker_vorlauf", "value": 25}, blocking=True,
    )
    await hass.services.async_call(
        "select", "select_option",
        {"entity_id": "select.test_lichtwecker_musikquelle", "option": "Zwei"}, blocking=True,
    )
    await hass.config_entries.async_reload(modul.entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("number.test_lichtwecker_vorlauf").state == "25.0"
    assert hass.states.get("select.test_lichtwecker_musikquelle").state == "Zwei"


async def test_neue_favoriten_erscheinen_sofort(hass, dienste, einrichten, caplog):
    """Ändert der Player seine Favoriten, zieht die Auswahl nach."""
    await einrichten("lichtwecker", KONFIG)
    hass.states.async_set("media_player.box", "playing", {"source_list": ["TV", "Neu"]})
    await hass.async_block_till_done()
    auswahl = hass.states.get(hass.states.async_entity_ids("select")[0])
    assert auswahl.attributes["options"] == ["Neu"]
    assert "Traceback" not in caplog.text


async def test_stopp_beendet_musik_und_stellt_lautstaerke_her(hass, dienste, einrichten):
    """Stopp mitten im Laden lässt den Lautsprecher nicht stumm zurück."""
    modul = await einrichten("lichtwecker", KONFIG, musik=True, quelle="Eins")
    lauf = hass.async_create_task(modul._musik(test=True))
    modul._lauf = lauf
    while not dienste["media_player.select_source"]:
        await asyncio.sleep(0)
    await modul.druecken("stopp")
    await hass.async_block_till_done()
    assert dienste["media_player.media_pause"]
    assert dienste["media_player.volume_set"][-1].data["volume_level"] == 0.2


@pytest.fixture
async def musik_laeuft(hass, dienste, einrichten, push):
    """Ein Ablauf, der bei der ersten Musikstufe wartet; Schlummern danach beim Licht."""
    dauern = []

    async def _warten(sekunden):
        dauern.append(sekunden)
        if sekunden == 15 or sekunden > 60:
            await asyncio.Event().wait()

    with patch("custom_components.hearth.lichtwecker.warten", _warten):
        modul = await einrichten(
            "lichtwecker", KONFIG, licht=True, musik=True, lautstaerke=13, vorlauf=5
        )
        modul._ablauf_starten(test=False, weckzeit=dt_util.now())
        while modul.phase != "musik":
            await asyncio.sleep(0)
        yield modul, dauern
        await modul.druecken("stopp")
        await hass.async_block_till_done()


async def test_musik_weiterlaufen_lassen(hass, dienste, musik_laeuft, push):
    """Der Ablauf endet, die Musik spielt in der Ziellautstärke weiter."""
    modul, _ = musik_laeuft
    await modul.druecken("weiter")
    await asyncio.wait([modul._lauf], timeout=2)
    assert modul.werte["laeuft"] is False and modul.phase is None
    assert not dienste["media_player.media_pause"]
    assert dienste["media_player.volume_set"][-1].data["volume_level"] == 0.13
    assert push[-1].data["message"] == "clear_notification"


async def test_schlummern(hass, dienste, musik_laeuft, push):
    """Musik aus, dunkel, in zehn Minuten wieder; auch bei kürzerem Vorlauf."""
    modul, dauern = musik_laeuft
    vorher = len(push)
    await modul.druecken("schlummern")
    while len(push) == vorher:
        await asyncio.sleep(0)
    assert dienste["media_player.media_pause"]
    assert dienste["media_player.volume_set"][-1].data["volume_level"] == 0.2
    assert dienste["light.turn_off"][-1].data["entity_id"] == ["light.bett"]
    assert push[-1].data["message"].startswith("Weckt um 21:39.")  # kein clear dazwischen
    assert modul.phase == "vorher" and modul.werte["laeuft"]
    while dauern[-1] < 60:
        await asyncio.sleep(0)
    assert dauern[-1] == pytest.approx(600, abs=3)
    await modul.druecken("schlummern")  # zählt nur, wenn es klingelt
    await modul.druecken("weiter")
    assert modul.werte["laeuft"]


def _eigener(zeit, *tage, an=True):
    return {"zeit": zeit, "tage": list(tage), "an": an}


def _um(modul):
    zeit = modul.werte["weckzeit"]
    return zeit and f"{dt_util.as_local(zeit):%d.%m. %H:%M}"


async def test_eigene_wecker(hass, freezer, dienste, pausen, einrichten):
    """Ohne Sensor: der früheste zählt, einmalige schalten sich danach ab."""
    konfig = {k: v for k, v in KONFIG.items() if k != "wecker"}
    modul = await einrichten("lichtwecker", konfig, licht=True)  # Montag, 21:29:30
    assert _um(modul) is None
    modul.wecker_setzen([
        _eigener("07:00", "wed"), _eigener("22:00"), _eigener("21:45", "mon", an=False)
    ])
    assert _um(modul) == "05.01. 22:00"
    await _vor(hass, freezer, minutes=20, seconds=40)
    assert len(dienste["light.turn_on"]) == 4
    await _vor(hass, freezer, minutes=10)
    assert _um(modul) == "07.01. 07:00"
    assert [w["an"] for w in modul.einst["eigene"]] == [True, False, False]
    assert len(dienste["light.turn_on"]) == 4


async def test_eigener_und_sensor(hass, freezer, dienste, pausen, einrichten):
    """Der frühere gewinnt, danach ist der andere dran; ein Ausfall des Sensors stört nicht."""
    modul = await einrichten("lichtwecker", KONFIG, licht=True)
    _wecker(hass, 60)  # 22:29:30
    modul.wecker_setzen([_eigener("22:00")])
    await hass.async_block_till_done()
    assert _um(modul) == "05.01. 22:00"
    hass.states.async_set("sensor.wecker", "unavailable")
    await _vor(hass, freezer, minutes=21)
    await _vor(hass, freezer, minutes=10)
    assert _um(modul) == "05.01. 22:29"
    await _vor(hass, freezer, minutes=20)
    assert len(dienste["light.turn_on"]) == 8


async def test_kurzfristig_gestellt(hass, freezer, dienste, pausen, einrichten):
    """Weniger Zeit als der Vorlauf: Licht sofort, pünktlich zur Weckzeit hell."""
    modul = await einrichten("lichtwecker", KONFIG, licht=True)
    modul.wecker_setzen([_eigener("21:33")])
    await _vor(hass, freezer, seconds=1)
    assert sum(pausen[:2]) == pytest.approx(210, abs=5)
    modul.setzen("vorlauf", 15)  # neu geplant, weckt aber nicht doppelt
    await _vor(hass, freezer, seconds=1)
    assert len(dienste["light.turn_on"]) == 4


async def test_zeitumstellung(hass, freezer, dienste, einrichten):
    """02:30 gibt es am 29.03.2026 nicht: klingelt um 03:30 statt gar nicht."""
    modul = await einrichten("lichtwecker", KONFIG)
    freezer.move_to("2026-03-28 12:00:00+00:00")
    modul.wecker_setzen([_eigener("02:30", "sun"), _eigener("07:00", "mon")])
    assert _um(modul) == "29.03. 03:30"


async def test_schichtrhythmus(hass, freezer, dienste, einrichten, push):
    """Beginnt am eingestellten Tag, wiederholt sich, freie Tage bleiben still."""
    modul = await einrichten("lichtwecker", KONFIG, warnung=True)
    plan = {
        "an": True,
        "ab": "2026-01-07",
        "schichten": [{"name": "F", "zeit": "04:30"}, {"name": "N", "zeit": "18:00"},
                      {"name": "X", "zeit": None}],
        "rhythmus": [0, 1, 2, None],
    }
    modul.setzen("schicht", plan)
    gesehen = []
    for _ in range(4):
        gesehen.append(_um(modul))
        freezer.move_to(modul.werte["weckzeit"] + timedelta(seconds=1))
        modul._planen()
    assert gesehen == ["07.01. 04:30", "08.01. 18:00", "11.01. 04:30", "12.01. 18:00"]
    # Montag 12.01.: morgen ist Tag 3 ohne Weckzeit, das ist geplant und keine Warnung wert
    await modul._warnen()
    assert not push
    modul.setzen("schicht", {**plan, "an": False})
    assert _um(modul) is None
    await modul._warnen()
    assert push


async def test_warnung_kennt_eigene_wecker(hass, dienste, einrichten, push):
    hass.states.async_set("sensor.wecker", "unavailable")
    modul = await einrichten("lichtwecker", KONFIG, warnung=True)
    modul.wecker_setzen([_eigener("07:00", "tue")])
    await modul._warnen()
    assert not push
    modul.wecker_setzen([_eigener("07:00", "wed")])
    await modul._warnen()
    assert push
