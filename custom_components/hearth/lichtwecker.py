"""Lichtwecker: Sonnenaufgang vor dem Wecker, Musik zur Weckzeit."""

import asyncio
from datetime import datetime, timedelta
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


def _zeitpunkt(wert: Any) -> datetime | None:
    """Text oder datetime in eine Zeit mit Zeitzone umwandeln."""
    if isinstance(wert, str):
        wert = dt_util.parse_datetime(wert)
    return dt_util.as_local(wert) if isinstance(wert, datetime) else None


class StoppAnsicht(HomeAssistantView):
    """Ziel beim Antippen der Live-Aktivität: ausschalten und zum Dashboard.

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
    """Weckt eine Person mit Licht und Musik nach ihrem eigenen Wecker."""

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
    )

    _lauf: asyncio.Task[None] | None = None
    _erledigt: datetime | None = None
    _sonnenaufgang = False
    schluessel: str | None = None

    async def starten(self) -> None:
        """Wecker beobachten und Start planen."""
        self._timer: list = []
        self.werte |= {"weckzeit": None, "start": None, "laeuft": False}
        self.bei_ende(self._timer_loeschen)
        self.bei_ende(
            async_track_state_change_event(self.hass, self.konfig["wecker"], self._planen)
        )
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
        """Neuer Vorlauf verschiebt den Start."""
        if key == "vorlauf":
            self._planen()

    @callback
    def _timer_loeschen(self) -> None:
        while self._timer:
            self._timer.pop()()

    @callback
    def _planen(self, _: Any = None) -> None:
        state = self.hass.states.get(self.konfig["wecker"])
        if state is None or state.state == STATE_UNAVAILABLE:
            return  # Ausfall der Quelle: letzten bekannten Wecker behalten
        jetzt = dt_util.now()
        weckzeit = _zeitpunkt(state.state)
        if weckzeit and weckzeit <= jetzt:
            weckzeit = None
        start = weckzeit and weckzeit - timedelta(minutes=self.einst["vorlauf"])
        self._timer_loeschen()
        if weckzeit:
            self._timer.append(
                async_track_point_in_time(self.hass, self._planen, weckzeit)
            )
            if start > jetzt and weckzeit != self._erledigt:
                self._timer.append(
                    async_track_point_in_time(self.hass, self._ausloesen, start)
                )
        self.werte |= {"weckzeit": weckzeit, "start": start}
        self.melden()

    @callback
    def _ausloesen(self, _: datetime) -> None:
        self._erledigt = self.werte["weckzeit"]
        if self.zuhause and (self.einst["licht"] or self.einst["musik"]):
            self._ablauf_starten(test=False)

    async def druecken(self, key: str) -> None:
        """Testlauf oder Stopp."""
        if key == "test":
            self._ablauf_starten(test=True)
        elif self._lauf:
            self._lauf.cancel()
            if self._sonnenaufgang:  # sonst dimmen die Lampen weiter hoch
                await self.dienst(
                    "light", "turn_off",
                    [*self.konfig.get("aufgang", []), *self.konfig.get("glimmen", [])],
                )

    @callback
    def _ablauf_starten(self, test: bool) -> None:
        if alt := self._lauf:
            alt.cancel()
        lauf = self._lauf = self.aufgabe(self._laufen(test, alt), "Lichtwecker")
        self.werte["laeuft"] = True
        self.melden()

        @callback
        def _fertig(_: Any) -> None:
            if self._lauf is lauf:
                self._lauf = None
                self.werte["laeuft"] = False
                self.melden()

        lauf.add_done_callback(_fertig)

    async def _laufen(self, test: bool, alt: asyncio.Task[None] | None) -> None:
        if alt:  # erst aufräumen lassen, sonst merkt sich dieser Lauf Lautstärke 0
            await asyncio.wait([alt])
        await (self.testlauf() if test else self._ablauf(test=False))

    async def testen(self) -> None:
        """Warnung senden, dann Licht und Musik im Zeitraffer."""
        await self._kein_wecker()
        if not (self.einst["licht"] or self.einst["musik"]):
            self.problem("Licht und Musik sind ausgeschaltet")
        await self._ablauf(test=True)

    async def _ablauf(self, test: bool) -> None:
        self.schluessel = secrets.token_urlsafe(16)
        try:
            await self._wecken(test)
        finally:
            self._sonnenaufgang = False
            self.schluessel = None
            await self.push("", "clear_notification", "ablauf")

    async def _live(self, text: str, kurz: str, icon: str, rest: float | None) -> None:
        """Live-Aktivität starten oder ändern; Handys ohne sie zeigen eine Nachricht."""
        stopp = f"/hearth/stopp/{self.schluessel}"
        daten: dict[str, Any] = {
            "live_update": True,
            "critical_text": kurz,
            "notification_icon": icon,
            "notification_icon_color": "#FF9800",
            "color": "#FF9800",
            "url": stopp,
            "clickAction": stopp,
            "push": {"interruption-level": "active", "sound": "none"},
        }
        if rest is not None:
            daten |= {"chronometer": True, "when": int(dt_util.utcnow().timestamp() + rest)}
        await self.push(
            "Lichtwecker", f"{text} Antippen zum Ausschalten.", "ablauf", **daten
        )

    async def _wecken(self, test: bool) -> None:
        uhr = self.hass.loop.time
        dauer = 60 if test else self.einst["vorlauf"] * 60
        ende = uhr() + dauer
        aufgang = self.konfig.get("aufgang", [])
        glimmen = self.konfig.get("glimmen", [])
        if self.einst["licht"]:
            self._sonnenaufgang = True
            if aufgang:
                await self.dienst(
                    "light", "turn_on", aufgang, brightness_pct=1, color_temp_kelvin=2200
                )
            if glimmen:
                await self.dienst(
                    "light", "turn_on", glimmen, brightness_pct=30, hs_color=[30, 100]
                )
            await warten(2)
            if aufgang:
                await self.dienst(
                    "light", "turn_on", aufgang,
                    brightness_pct=self.einst["helligkeit"],
                    color_temp_kelvin=3000,
                    transition=dauer - 30,
                )
        um = dt_util.now() + timedelta(seconds=ende - uhr())
        await self._live(
            f"Weckt um {um:%H:%M}.", "Licht" if self.einst["licht"] else "Wecker",
            "mdi:weather-sunset-up", ende - uhr(),
        )
        await warten(ende - uhr())
        self._sonnenaufgang = False
        if self.einst["licht"]:
            if aufgang and all(self.ist(licht, STATE_OFF) for licht in aufgang):
                self.problem("Lichter sind aus")
                return  # schon wach: Lichter wurden von Hand ausgeschaltet
            if dazu := self.konfig.get("weckzeit_lichter"):
                await self.dienst("light", "turn_on", dazu)
            if glimmen:
                await self.dienst("light", "turn_off", glimmen)
        if self.einst["musik"] and self.konfig.get("player"):
            await self._musik(test)

    async def _lautstaerke(self, wert: float) -> None:
        await self.dienst(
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
        except asyncio.CancelledError:  # Stopp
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
            await self._lautstaerke(vorher)
            return
        await warten(2)
        await self.dienst("media_player", "shuffle_set", player, shuffle=True)
        await self.dienst("media_player", "media_next_track", player)
        await warten(2)
        await self._lautstaerke(start)
        minuten = self.einst["musik_dauer"]
        rest = STUFEN * schritt + 36 if test else minuten * 60 + 30
        bis = dt_util.now() + timedelta(seconds=rest)
        await self._live(
            f"Musik läuft bis {bis:%H:%M}." if minuten else "Musik läuft.",
            "Musik", "mdi:music", rest if minuten else None,
        )
        for i in range(1, STUFEN + 1):
            await warten(schritt)
            if not self.ist(player, STATE_PLAYING):
                self.problem("Musik spielt nicht")
                return
            await self._lautstaerke(start + (ziel - start) * i / STUFEN)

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
        laut = self._pegel(0.1)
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
        state = self.hass.states.get(self.konfig["wecker"])
        if state is None or state.state == STATE_UNAVAILABLE:
            await self.push(
                "Wecker unbekannt ⏰",
                "Dein Wecker lässt sich gerade nicht abrufen. Bitte selbst nachsehen.",
                "kein_wecker",
            )
            return
        von = dt_util.start_of_local_day(jetzt.date() + timedelta(days=1))
        bis = von + timedelta(hours=12)
        alle = [state.state, *(state.attributes.get("next_alarms") or [])]
        if not any((z := _zeitpunkt(w)) and von <= z < bis for w in alle):
            await self._kein_wecker()

    async def _kein_wecker(self) -> None:
        await self.push(
            "Kein Wecker für morgen ⏰",
            "Für morgen früh ist kein Wecker gestellt.",
            "kein_wecker",
        )
