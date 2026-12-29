"""Lichtwecker: Sonnenaufgang vor dem Wecker, Musik zur Weckzeit."""

import asyncio
from datetime import date, datetime, time, timedelta
from functools import partial
import logging
import secrets
from typing import Any

from aiohttp import web
from yarl import URL

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntityDescription,
)
from homeassistant.components.button import ButtonEntityDescription
from homeassistant.components.http import KEY_HASS, HomeAssistantView
from homeassistant.components.number import NumberEntityDescription
from homeassistant.components.select import SelectEntityDescription
from homeassistant.components.sensor import SensorDeviceClass, SensorEntityDescription
from homeassistant.components.switch import SwitchEntityDescription
from homeassistant.components.time import TimeEntityDescription
from homeassistant.const import (
    STATE_IDLE,
    STATE_OFF,
    STATE_ON,
    STATE_PAUSED,
    STATE_PLAYING,
    STATE_UNAVAILABLE,
)
from homeassistant.core import callback
from homeassistant.helpers.event import (
    async_track_point_in_time,
    async_track_state_change_event,
)
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .modul import TEST_KNOPF, TEST_SENSOR, Modul, warten

WOCHENTAGE = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
STUFEN = 12
BEENDET = (STATE_PAUSED, STATE_IDLE, STATE_OFF)
SCHLUMMERN = timedelta(minutes=10)
NOTFALL_ANZAHL = 20  # alle 15 s, also 5 Minuten
_LOGGER = logging.getLogger(__name__)


def _zeitpunkt(wert: Any) -> datetime | None:
    """Text oder datetime in eine Zeit mit Zeitzone umwandeln."""
    if isinstance(wert, str):
        wert = dt_util.parse_datetime(wert)
    return dt_util.as_local(wert) if isinstance(wert, datetime) else None


def naechster(wecker: dict[str, Any], ab: datetime) -> datetime | None:
    """Nächstes Klingeln eines eigenen Weckers nach `ab`; ohne Tage nur an seinem Datum."""
    if not wecker["an"]:
        return None
    if wecker["tage"]:
        tage = [ab.date() + timedelta(days=i) for i in range(8)]
        tage = [t for t in tage if WOCHENTAGE[t.weekday()] in wecker["tage"]]
    else:
        tage = [date.fromisoformat(wecker["am"])]
    return _erste([(tag, wecker["zeit"]) for tag in tage], ab)


def naechste_schicht(plan: dict[str, Any] | None, ab: datetime) -> datetime | None:
    """Nächstes Klingeln im Schichtrhythmus nach `ab`; er beginnt am Datum `ab` des Plans."""
    if not plan or not plan["an"]:
        return None
    beginn = date.fromisoformat(plan["ab"])
    erster = max(beginn, ab.date())
    zeiten = []
    for i in range(len(plan["rhythmus"]) + 1):
        tag = erster + timedelta(days=i)
        schicht = plan["rhythmus"][(tag - beginn).days % len(plan["rhythmus"])]
        if schicht is not None and (zeit := plan["schichten"][schicht]["zeit"]):
            zeiten.append((tag, zeit))
    return _erste(zeiten, ab)


def _erste(zeiten: list[tuple[date, str]], ab: datetime) -> datetime | None:
    """Erste dieser Ortszeiten nach `ab`."""
    for tag, uhrzeit in zeiten:
        uhr = time.fromisoformat(uhrzeit)
        # Umweg über UTC: Zeiten, die es bei der Sommerzeit nicht gibt, rücken vor
        zeit = dt_util.as_utc(datetime.combine(tag, uhr, dt_util.get_default_time_zone()))
        if zeit > dt_util.as_utc(ab):
            return dt_util.as_local(zeit)
    return None


class StoppAnsicht(HomeAssistantView):
    """Ziel beim Antippen des Notfall-Alarms: ausschalten und zum Dashboard.

    Die App kann beim Antippen nur eine Seite öffnen, daher ein Link statt einer Aktion.
    Der Schlüssel gilt nur für einen Ablauf und ersetzt die Anmeldung.
    """

    url = "/hearth/stopp/{schluessel}"
    name = "hearth:stopp"
    requires_auth = False

    async def get(self, request: web.Request, schluessel: str) -> web.Response:
        """Passenden Lichtwecker ausschalten."""
        ziel = "/"
        for entry in request.app[KEY_HASS].config_entries.async_loaded_entries(DOMAIN):
            for modul in entry.runtime_data:
                if isinstance(modul, Lichtwecker) and modul.schluessel == schluessel:
                    await modul.druecken("stopp")
                    ziel = modul.konfig.get("link") or ziel
        # external_auth der App muss mit, sonst fragt das Dashboard nach der Anmeldung
        raise web.HTTPFound(
            URL(ziel).update_query(request.query), headers={"Cache-Control": "no-store"}
        )


class Lichtwecker(Modul):
    """Weckt eine Person mit Licht und Musik: eigene Wecker, Schichten und ein Sensor."""

    STANDARD = {
        "licht": False,
        "musik": False,
        "warnung": False,
        "vorlauf": 10,
        "helligkeit": 80,
        "lautstaerke": 5,
        "musik_dauer": 30,
        "quelle": None,
        "warnzeit": "21:30",
        "eigene": [],
        "schicht": None,
        "erledigt": None,
    }
    SWITCH = (
        SwitchEntityDescription(key="licht", name="Licht", icon="mdi:weather-sunset-up"),
        SwitchEntityDescription(key="musik", name="Musik", icon="mdi:music"),
        SwitchEntityDescription(
            key="warnung", name="Warnung ohne Wecker", icon="mdi:bell-alert-outline"
        ),
    )
    NUMBER = (
        NumberEntityDescription(
            key="vorlauf", name="Vorlauf", icon="mdi:timer-sand",
            native_min_value=5, native_max_value=60, native_step=5,
            native_unit_of_measurement="min",
        ),
        NumberEntityDescription(
            key="helligkeit", name="Helligkeit", icon="mdi:brightness-6",
            native_min_value=10, native_max_value=100, native_step=5,
            native_unit_of_measurement="%",
        ),
        NumberEntityDescription(
            key="lautstaerke", name="Lautstärke", icon="mdi:volume-high",
            native_min_value=0, native_max_value=50, native_step=1,
            native_unit_of_measurement="%",
        ),
        NumberEntityDescription(
            key="musik_dauer", name="Musikdauer", icon="mdi:timer-music-outline",
            native_min_value=0, native_max_value=120, native_step=5,
            native_unit_of_measurement="min",
        ),
    )
    SELECT = (
        SelectEntityDescription(key="quelle", name="Musikquelle", icon="mdi:playlist-music"),
    )
    TIME = (
        TimeEntityDescription(key="warnzeit", name="Warnzeit", icon="mdi:clock-alert-outline"),
    )
    SENSOR = (
        SensorEntityDescription(
            key="weckzeit", name="Weckzeit", icon="mdi:alarm",
            device_class=SensorDeviceClass.TIMESTAMP,
        ),
        SensorEntityDescription(
            key="start", name="Start", icon="mdi:weather-sunset-up",
            device_class=SensorDeviceClass.TIMESTAMP,
        ),
        TEST_SENSOR,
    )
    BINARY_SENSOR = (
        BinarySensorEntityDescription(
            key="laeuft", name="Ablauf", device_class=BinarySensorDeviceClass.RUNNING
        ),
    )
    BUTTON = (
        TEST_KNOPF,
        ButtonEntityDescription(key="stopp", name="Stopp", icon="mdi:stop"),
        ButtonEntityDescription(
            key="weiter", name="Musik weiterlaufen lassen", icon="mdi:music"
        ),
        ButtonEntityDescription(key="schlummern", name="Schlummern", icon="mdi:alarm-snooze"),
    )

    _lauf: asyncio.Task[None] | None = None
    _fremd: datetime | None = None
    _sonnenaufgang = False
    _klingeln: asyncio.Task[None] | None = None
    _weiter = False
    _soll: float | None = None  # Lautstärke, falls die Musik jetzt weiterlaufen soll
    schluessel: str | None = None
    phase: str | None = None  # "vorher", "klingelt" oder "musik", solange ein Ablauf läuft

    async def starten(self) -> None:
        """Wecker beobachten und Start planen."""
        self._timer: list = []
        self.werte |= {"weckzeit": None, "start": None, "laeuft": False}
        self.bei_ende(self._timer_loeschen)
        if sensor := self.konfig.get("wecker"):
            self.bei_ende(async_track_state_change_event(self.hass, sensor, self._planen))
        if player := self.konfig.get("player"):
            self.bei_ende(
                async_track_state_change_event(self.hass, player, self._player_geaendert)
            )
        self.taeglich("warnzeit", self._warnen)
        self._planen()

    @callback
    def _player_geaendert(self, _: Any) -> None:
        self.melden()

    @callback
    def geaendert(self, key: str) -> None:
        """Vorlauf, eigene Wecker und Schichten verschieben den Start."""
        if key in ("vorlauf", "eigene", "schicht"):
            self._planen()

    @callback
    def _timer_loeschen(self) -> None:
        while self._timer:
            self._timer.pop()()

    @callback
    def wecker_setzen(self, liste: list[dict[str, Any]]) -> None:
        """Eigene Wecker ersetzen; einmalige bekommen das Datum ihres nächsten Klingelns."""
        jetzt = dt_util.now()
        neu = []
        for wecker in liste:
            if not wecker["tage"]:
                taeglich = {**wecker, "tage": WOCHENTAGE, "an": True}
                wecker = {**wecker, "am": naechster(taeglich, jetzt).date().isoformat()}
            neu.append(wecker)
        self.setzen("eigene", neu)

    @callback
    def _planen(self, _: Any = None) -> None:
        jetzt = dt_util.now()
        eigene = [(w, naechster(w, jetzt)) for w in self.einst["eigene"]]
        if any(w["an"] and not zeit for w, zeit in eigene):  # einmalige sind vorbei
            self.setzen("eigene", [{**w, "an": bool(zeit)} for w, zeit in eigene])
            return
        state = self.hass.states.get(self.konfig.get("wecker") or "")
        # Ausfall der Quelle: letzten bekannten Wecker behalten
        if state and state.state != STATE_UNAVAILABLE:
            self._fremd = _zeitpunkt(state.state)
        zeiten = [zeit for _, zeit in eigene if zeit]
        if schicht := naechste_schicht(self.einst["schicht"], jetzt):
            zeiten.append(schicht)
        if self._fremd and self._fremd > jetzt:
            zeiten.append(self._fremd)
        weckzeit = min(zeiten, default=None)
        start = weckzeit and weckzeit - timedelta(minutes=self.einst["vorlauf"])
        self._timer_loeschen()
        if weckzeit:
            self._timer.append(
                async_track_point_in_time(self.hass, self._planen, weckzeit)
            )
            if weckzeit.isoformat() != self.einst["erledigt"]:
                self._ausloesen_um(max(start, jetzt), weckzeit)  # kurzfristig: sofort
        self.werte |= {"weckzeit": weckzeit, "start": start}
        self.attribute["weckzeit"] = {
            key: self.einst[key] for key in ("eigene", "schicht")
        }
        self.melden()

    @callback
    def _ausloesen_um(self, wann: datetime, weckzeit: datetime) -> None:
        self._timer.append(
            async_track_point_in_time(self.hass, partial(self._ausloesen, weckzeit), wann)
        )

    @callback
    def _ausloesen(self, weckzeit: datetime, jetzt: datetime) -> None:
        if self._lauf:
            # Es weckt schon einer: nicht wieder dunkel anfangen, erst zur Weckzeit nachsehen
            kurz_vorher = weckzeit - timedelta(seconds=1)
            if jetzt < kurz_vorher:
                self._ausloesen_um(kurz_vorher, weckzeit)
                return
        self.setzen("erledigt", weckzeit.isoformat())
        if not self._lauf and self.zuhause and (self.einst["licht"] or self.einst["musik"]):
            self._ablauf_starten(test=False, weckzeit=weckzeit)

    async def druecken(self, key: str) -> None:
        """Testlauf, Stopp, Schlummern oder nur die Musik behalten."""
        if key == "test":
            self._ablauf_starten(test=True)
        elif key == "schlummern":
            if self.phase in ("klingelt", "musik"):
                self._ablauf_starten(test=False, weckzeit=dt_util.now() + SCHLUMMERN)
                if self.einst["licht"] and (dazu := self.konfig.get("weckzeit_lichter")):
                    await self.dienst("light", "turn_off", dazu)
        elif key == "weiter":
            if self.phase == "musik":
                self._weiter = True
                self._lauf.cancel()
        elif self._lauf:
            self._lauf.cancel()
            if self._sonnenaufgang:  # sonst dimmen die Lampen weiter hoch
                await self.dienst(
                    "light", "turn_off",
                    [*self.konfig.get("aufgang", []), *self.konfig.get("glimmen", [])],
                )

    @callback
    def _ablauf_starten(self, test: bool, weckzeit: datetime | None = None) -> None:
        if alt := self._lauf:
            alt.cancel()
        lauf = self._lauf = self.aufgabe(
            self._laufen(test, alt, weckzeit), "Lichtwecker"
        )
        self.werte["laeuft"] = True
        self.melden()

        @callback
        def _fertig(_: Any) -> None:
            if self._lauf is lauf:
                self._lauf = None
                self.werte["laeuft"] = False
                self.melden()

        lauf.add_done_callback(_fertig)

    async def _laufen(
        self, test: bool, alt: asyncio.Task[None] | None, weckzeit: datetime | None
    ) -> None:
        if alt:  # erst aufräumen lassen, sonst merkt sich dieser Lauf Lautstärke 0
            await asyncio.wait([alt])
        await (self.testlauf() if test else self._ablauf(False, weckzeit))

    async def testen(self) -> None:
        """Warnung senden, dann Licht und Musik im Zeitraffer."""
        await self._kein_wecker()
        if not (self.einst["licht"] or self.einst["musik"]):
            self.problem("Licht und Musik sind ausgeschaltet")
        await self._ablauf(test=True)

    async def _ablauf(self, test: bool, weckzeit: datetime | None = None) -> None:
        self.schluessel = secrets.token_urlsafe(16)
        self._klingeln = None
        self._weiter = False
        self.phase = "vorher"
        try:
            try:
                await self._wecken(test, weckzeit)
            except Exception:  # noqa: BLE001 - auch dann muss jemand wach werden
                _LOGGER.exception("Lichtwecker abgebrochen")
                self.problem("Lichtwecker abgebrochen")
                self._notfall(test)
            if self._klingeln:  # klingelt weiter, bis jemand stoppt
                await self._klingeln
        finally:
            if self._klingeln:
                self._klingeln.cancel()
            self._sonnenaufgang = False
            self.schluessel = self.phase = None
            # Beim Schlummern übernimmt der nächste Ablauf die Live-Aktivität
            if self._lauf in (None, asyncio.current_task()):
                await self.push("", "clear_notification", "ablauf")

    async def _live(self, text: str, kurz: str, icon: str, rest: float | None) -> None:
        """Live-Aktivität starten oder ändern; Handys ohne sie zeigen eine Nachricht.

        Antippen öffnet das Dashboard, dort fragt karten.js, was passieren soll.
        """
        frage = str(
            URL(self.konfig.get("link") or "/").update_query(
                {"hearth-wecker": self.subentry.subentry_id}
            )
        )
        daten: dict[str, Any] = {
            "live_update": True,
            "critical_text": kurz,
            "notification_icon": icon,
            "notification_icon_color": "#FF9800",
            "color": "#FF9800",
            "url": frage,
            "clickAction": frage,
            "push": {"interruption-level": "active", "sound": "none"},
        }
        if rest is not None:
            daten |= {"chronometer": True, "when": int(dt_util.utcnow().timestamp() + rest)}
        await self.push("Lichtwecker", f"{text} Antippen für Optionen.", "ablauf", **daten)

    @callback
    def _notfall(self, test: bool) -> None:
        """Lauten Alarm aufs Handy starten; im Testlauf genügt das Testergebnis."""
        if not test and not self._klingeln:
            self._klingeln = self.aufgabe(self._alarm(), "Notfall-Wecker")

    async def _alarm(self) -> None:
        stopp = f"/hearth/stopp/{self.schluessel}"
        for _ in range(NOTFALL_ANZAHL):
            await self.push(
                "Aufstehen! ⏰",
                "Beim Lichtwecker ist etwas schiefgegangen. Antippen zum Ausschalten.",
                "notfall",
                url=stopp,
                clickAction=stopp,
                # iPhone: klingelt auch bei lautlos und Fokus
                push={
                    "interruption-level": "critical",
                    "sound": {"name": "default", "critical": 1, "volume": 1.0},
                },
                # Android: über den Wecker-Kanal, sofort
                channel="alarm_stream",
                ttl=0,
                priority="high",
            )
            await warten(15)

    async def _wecken(self, test: bool, weckzeit: datetime | None) -> None:
        uhr = self.hass.loop.time
        dauer = 60 if test else self.einst["vorlauf"] * 60
        if weckzeit:  # kurzfristig gestellt oder Schlummern: nicht der ganze Vorlauf
            dauer = max((weckzeit - dt_util.now()).total_seconds(), 0)
        ende = uhr() + dauer
        aufgang = self.konfig.get("aufgang", [])
        glimmen = self.konfig.get("glimmen", [])
        hell = lichtfehler = False
        if self.einst["licht"]:
            self._sonnenaufgang = True
            if aufgang:
                lichtfehler |= not await self.dienst(
                    "light", "turn_on", aufgang, brightness_pct=1, color_temp_kelvin=2200
                )
            if glimmen:
                lichtfehler |= not await self.dienst(
                    "light", "turn_on", glimmen, brightness_pct=30, hs_color=[30, 100]
                )
            await warten(2)
            # gingen sie nie an, heißt "aus" zur Weckzeit nicht "schon wach"
            hell = any(self.ist(licht, STATE_ON) for licht in aufgang)
            if aufgang:
                lichtfehler |= not await self.dienst(
                    "light", "turn_on", aufgang,
                    brightness_pct=self.einst["helligkeit"],
                    color_temp_kelvin=3000,
                    transition=max(dauer - 30, 0),
                )
        um = dt_util.now() + timedelta(seconds=ende - uhr())
        await self._live(
            f"Weckt um {um:%H:%M}.", "Licht" if self.einst["licht"] else "Wecker",
            "mdi:weather-sunset-up", ende - uhr(),
        )
        await warten(ende - uhr())
        self._sonnenaufgang = False
        self.phase = "klingelt"
        if self.einst["licht"]:
            if aufgang and all(self.ist(licht, STATE_OFF) for licht in aufgang):
                self.problem("Lichter sind aus")
                if hell:
                    return  # schon wach: Lichter wurden von Hand ausgeschaltet
                lichtfehler = True
            dazu = self.konfig.get("weckzeit_lichter", [])
            if dazu:
                lichtfehler |= not await self.dienst("light", "turn_on", dazu)
            if glimmen:
                await self.dienst("light", "turn_off", glimmen)
            for licht in (*aufgang, *glimmen, *dazu):
                state = self.hass.states.get(licht)
                if state and state.state == STATE_UNAVAILABLE:
                    self.problem(f"{state.name} nicht erreichbar")
                    lichtfehler = True
            if lichtfehler:
                self._notfall(test)
        if self.einst["musik"] and self.konfig.get("player"):
            await self._musik(test)

    async def _lautstaerke(self, wert: float) -> bool:
        return await self.dienst(
            "media_player", "volume_set", self.konfig["player"], volume_level=round(wert, 2)
        )

    def _pegel(self, ersatz: float) -> float:
        state = self.hass.states.get(self.konfig["player"])
        pegel = state and state.attributes.get("volume_level")
        return ersatz if pegel is None else pegel

    async def _musik(self, test: bool) -> None:
        vorher = self._pegel(0.05)
        try:
            await self._abspielen(test, vorher)
            self.phase = "klingelt"  # falls der Notfall-Alarm noch läuft
        except asyncio.CancelledError:
            if self._weiter:  # nicht auf halber Lautstärke stehen lassen
                if self._soll is not None:
                    await self._lautstaerke(self._soll)
                raise
            # Stopp oder Schlummern
            await self.dienst("media_player", "media_pause", self.konfig["player"])
            await self._lautstaerke(vorher)
            raise

    async def _abspielen(self, test: bool, vorher: float) -> None:
        player = self.konfig["player"]
        schritt = 2.5 if test else 15
        ziel = self.einst["lautstaerke"] / 100
        start = min(0.01, ziel)
        quelle = self.auswahl("quelle")

        # Stumm laden und zu einem zufälligen Lied springen, sonst käme immer das erste
        await self._lautstaerke(0)
        if not quelle or not await self.dienst(
            "media_player", "select_source", player, source=quelle
        ):
            self.problem("Musikquelle lässt sich nicht starten")
            self._notfall(test)
            await self._lautstaerke(vorher)
            return
        await warten(2)
        await self.dienst("media_player", "shuffle_set", player, shuffle=True)
        await self.dienst("media_player", "media_next_track", player)
        await warten(2)
        if not await self._lautstaerke(start):  # sonst liefe die Musik stumm
            self._notfall(test)
        minuten = self.einst["musik_dauer"]
        rest = STUFEN * schritt + 36 if test else minuten * 60 + 30
        bis = dt_util.now() + timedelta(seconds=rest)
        await self._live(
            f"Musik läuft bis {bis:%H:%M}." if minuten else "Musik läuft.",
            "Musik", "mdi:music", rest if minuten else None,
        )
        self._soll = ziel
        self.phase = "musik"
        for i in range(1, STUFEN + 1):
            await warten(schritt)
            if not self.ist(player, STATE_PLAYING):
                self.problem("Musik spielt nicht")
                state = self.hass.states.get(player)
                # lief sie schon und ist jetzt pausiert, hat jemand selbst gestoppt
                if i == 1 or state is None or state.state == STATE_UNAVAILABLE:
                    self._notfall(test)
                return
            if not await self._lautstaerke(start + (ziel - start) * i / STUFEN):
                self._notfall(test)

        self._soll = None  # ab jetzt gilt, was am Lautsprecher eingestellt ist
        if test:
            offen = 30
        else:  # endlos: 8 Stunden, länger lebt eine Live-Aktivität nicht
            offen = (minuten or 8 * 60) * 60 - STUFEN * schritt
        while offen > 0 and not self.ist(player, *BEENDET):
            await warten(min(offen, 30))
            offen -= 30
        if not minuten:
            return
        if not self.ist(player, STATE_PLAYING):
            return
        self._soll = laut = self._pegel(0.1)
        for i in range(1, 7):
            await warten(1 if test else 5)
            if not self.ist(player, STATE_PLAYING):
                return
            await self._lautstaerke(laut * (6 - i) / 6)
        await self.dienst("media_player", "media_pause", player)
        await warten(2)
        await self._lautstaerke(vorher)

    def optionen(self, key: str) -> list[str]:
        """Favoriten des Players, ohne den TV-Eingang."""
        state = self.hass.states.get(self.konfig.get("player") or "")
        liste = (state and state.attributes.get("source_list")) or []
        gewaehlt = self.einst[key]
        return [q for q in liste if q != "TV"] or ([gewaehlt] if gewaehlt else [])

    def auswahl(self, key: str) -> str | None:
        """Gewählter Favorit; gibt es ihn nicht mehr, der erste."""
        optionen = self.optionen(key)
        if self.einst[key] in optionen:
            return self.einst[key]
        return optionen[0] if optionen else None

    async def _warnen(self) -> None:
        jetzt = dt_util.now()
        if not self.einst["warnung"] or (
            WOCHENTAGE[jetzt.weekday()] not in self.konfig.get("warntage", [])
        ):
            return
        von = dt_util.start_of_local_day(jetzt.date() + timedelta(days=1))
        bis = von + timedelta(hours=12)
        alle = [naechster(w, von - timedelta(seconds=1)) for w in self.einst["eigene"]]
        if any(z and von <= z < bis for z in alle):
            return
        plan = self.einst["schicht"]
        if plan and plan["an"] and date.fromisoformat(plan["ab"]) <= von.date():
            return  # der Schichtplan kennt den Tag, auch wenn er frei ist
        sensor = self.konfig.get("wecker")
        state = self.hass.states.get(sensor or "")
        if sensor and (state is None or state.state == STATE_UNAVAILABLE):
            await self.push(
                "Wecker unbekannt ⏰",
                "Dein Wecker lässt sich gerade nicht abrufen. Bitte selbst nachsehen.",
                "kein_wecker",
            )
            return
        alle = [state.state, *(state.attributes.get("next_alarms") or [])] if state else []
        if not any((z := _zeitpunkt(w)) and von <= z < bis for w in alle):
            await self._kein_wecker()

    async def _kein_wecker(self) -> None:
        await self.push(
            "Kein Wecker für morgen ⏰",
            "Für morgen früh ist kein Wecker gestellt.",
            "kein_wecker",
        )
