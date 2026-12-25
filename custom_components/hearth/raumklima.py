"""Raumklima: ans Lüften erinnern und vor Feinstaub warnen."""

import asyncio
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntityDescription
from homeassistant.components.button import ButtonEntityDescription
from homeassistant.components.sensor import SensorDeviceClass, SensorEntityDescription
from homeassistant.components.switch import SwitchEntityDescription
from homeassistant.const import STATE_OFF, STATE_ON, STATE_PLAYING
from homeassistant.core import Event, EventStateChangedData, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.helpers.state import async_reproduce_state
from homeassistant.util import dt as dt_util
from homeassistant.util.hass_dict import HassKey

from .modul import TEST_KNOPF, TEST_SENSOR, Modul, warten

ROT = [255, 95, 75]
WIEDERHOLUNG = 45 * 60
STAUB_VERZOEGERUNG = 5 * 60
STAUB_RUHE = timedelta(minutes=30)
# Eine Ansage pro Lautsprecher, sonst merkt sich die zweite die leise Lautstärke
SPERREN: HassKey[dict[str, asyncio.Lock]] = HassKey("hearth_ansagen")


def hysterese(war_an: bool | None, wert: float, an: float, aus: float) -> bool:
    """Über `an` einschalten, erst unter `aus` wieder ausschalten."""
    return wert > an if not war_an else wert >= aus


class Raumklima(Modul):
    """Überwacht die Luft in einem Raum."""

    STANDARD = {
        "ansage": False,
        "lichtsignal": False,
        "staub_meldung": False,
        "rotlicht": False,
    }
    SWITCH = (
        SwitchEntityDescription(key="ansage", name="Ansage", icon="mdi:account-voice"),
        SwitchEntityDescription(
            key="lichtsignal", name="Lichtsignal", icon="mdi:alarm-light-outline"
        ),
        SwitchEntityDescription(
            key="staub_meldung", name="Feinstaub-Meldung", icon="mdi:bell-badge-outline"
        ),
    )
    BINARY_SENSOR = (
        BinarySensorEntityDescription(
            key="lueften", name="Lüften nötig", icon="mdi:window-open-variant"
        ),
        BinarySensorEntityDescription(
            key="staub", name="Feinstaub hoch", icon="mdi:blur"
        ),
    )

    SENSOR = (
        SensorEntityDescription(
            key="lueftung", name="Lüftung", icon="mdi:air-filter",
            device_class=SensorDeviceClass.ENUM,
            options=["Gut", "Lüften empfohlen", "Lüften nötig"],
        ),
        TEST_SENSOR,
    )
    BUTTON = (
        ButtonEntityDescription(
            key="ansagen", name="Luft ansagen", icon="mdi:bullhorn-outline"
        ),
        TEST_KNOPF,
    )

    _erinnerung: asyncio.Task[None] | None = None
    _staub_timer: Callable[[], None] | None = None
    _staub_ruhe: datetime | None = None
    _signal_laeuft = False
    _empfohlen: bool | None = None

    async def starten(self) -> None:
        """Sensoren beobachten."""
        self._gelueftet = asyncio.Event()
        self.werte |= {"lueften": None, "staub": None, "lueftung": None}
        sensoren = [s for k in ("co2", "pm25") if (s := self.konfig.get(k))]
        self.bei_ende(async_track_state_change_event(self.hass, sensoren, self._messen))
        if licht := self.konfig.get("licht"):
            self.bei_ende(
                async_track_state_change_event(self.hass, licht, self._licht_geaendert)
            )
        self.bei_ende(self._staub_timer_loeschen)
        self._messen()

    def _zahl(self, key: str) -> float | None:
        state = self.hass.states.get(self.konfig.get(key) or "")
        try:
            return float(state.state) if state else None
        except ValueError:
            return None

    @callback
    def _messen(self, _: Any = None) -> None:
        if (co2 := self._zahl("co2")) is not None:
            vorher = self.werte["lueften"]
            an = hysterese(vorher, co2, self.konfig["co2_an"], self.konfig["co2_aus"])
            self.werte["lueften"] = an
            war_empfohlen = self._empfohlen
            self._empfohlen = hysterese(
                war_empfohlen, co2, self.konfig["co2_empfohlen"], self.konfig["co2_aus"]
            )
            self.werte["lueftung"] = (
                "Lüften nötig" if an else "Lüften empfohlen" if self._empfohlen else "Gut"
            )
            if self._empfohlen and war_empfohlen is False and not an and self._ansprechbar:
                self.aufgabe(self._ansagen(self._luft_text()), "Lüften empfohlen")
            if an and not vorher:
                self._gelueftet.clear()
                if self._erinnerung is None or self._erinnerung.done():
                    self._erinnerung = self.aufgabe(self._erinnern(), "Lüften")
            elif not an and vorher is not False:
                self._gelueftet.set()
                if self.einst["rotlicht"] and not self._signal_laeuft:
                    self.aufgabe(self._rotlicht_aus(), "Rotlicht aus")
        if (pm := self._zahl("pm25")) is not None:
            vorher = self.werte["staub"]
            an = hysterese(vorher, pm, self.konfig["pm25_an"], self.konfig["pm25_aus"])
            self.werte["staub"] = an
            if not an:
                self._staub_timer_loeschen()
            elif vorher is False:  # nicht direkt nach einem Neustart melden
                self._staub_timer = async_call_later(
                    self.hass, STAUB_VERZOEGERUNG, self._staub_melden
                )
        self.melden()

    @callback
    def _staub_timer_loeschen(self) -> None:
        if self._staub_timer:
            self._staub_timer()
            self._staub_timer = None

    @property
    def _ansprechbar(self) -> bool:
        return self.zuhause and self.uhrzeit_zwischen(self.konfig["von"], self.konfig["bis"])

    def _luft_text(self) -> str:
        """Ansage, ob und warum gelüftet werden soll."""
        raum = self.subentry.title
        if (co2 := self._zahl("co2")) is None:
            text = f"{raum}: Der CO2-Wert ist gerade nicht verfügbar."
        elif self.werte["lueften"]:
            text = (
                f"{raum}: Die Luft ist verbraucht, der CO2-Wert liegt bei {co2:.0f} ppm. "
                "Bitte lüfte kurz für fünf bis zehn Minuten."
            )
        elif self._empfohlen:
            text = f"{raum}: Lüften ist empfohlen, der CO2-Wert liegt bei {co2:.0f} ppm."
        else:
            text = (
                f"{raum}: Die Luft ist gut, du musst nicht lüften. "
                f"Der CO2-Wert liegt bei {co2:.0f} ppm."
            )
        if self.werte["staub"]:
            text += (
                " Außerdem ist viel Feinstaub im Raum. "
                "Lüfte nur, wenn die Luft draußen besser ist."
            )
        return text

    async def druecken(self, key: str) -> None:
        """Auf Wunsch ansagen, auch wenn automatische Ansagen aus sind."""
        if key == "test":
            await super().druecken(key)
            return
        if not self.konfig.get("sprecher"):
            raise HomeAssistantError("Für diesen Raum ist kein Sprachausgabegerät eingestellt.")
        self.aufgabe(self._ansagen(self._luft_text(), auf_wunsch=True), "Luft ansagen")

    async def testen(self) -> None:
        """Ansage, Lichtsignal und Feinstaub-Meldung einmal ausführen."""
        await self._ansagen(self._luft_text(), auf_wunsch=True)
        await self._signal(test=True)
        await self._staub_push()

    async def _erinnern(self) -> None:
        while self.werte["lueften"]:
            if self._ansprechbar and self._zahl("co2") is not None:
                await asyncio.gather(
                    self._signal(),
                    self._ansagen(self._luft_text()),
                )
            try:
                async with asyncio.timeout(WIEDERHOLUNG):
                    await self._gelueftet.wait()
            except TimeoutError:
                continue

    async def _staub_melden(self, _: datetime) -> None:
        self._staub_timer = None
        jetzt = dt_util.utcnow()
        if not self.einst["staub_meldung"] or (
            self._staub_ruhe and jetzt < self._staub_ruhe
        ):
            return
        self._staub_ruhe = jetzt + STAUB_RUHE
        await self._staub_push()
        if self._ansprechbar:
            wert = f"{self._zahl('pm25') or 0:.0f}"
            self.aufgabe(
                self._ansagen(
                    f"Achtung, viel Feinstaub in {self.subentry.title}. Der PM 2,5 Wert liegt bei {wert} "
                    "Mikrogramm. Bitte lüften, außer draußen ist die Luft gerade schlechter."
                ),
                "Feinstaub-Ansage",
            )

    async def _staub_push(self) -> None:
        wert = f"{self._zahl('pm25') or 0:.0f}"
        await self.push(
            f"🟠 Feinstaub: {self.subentry.title}",
            f"PM2,5 liegt bei {wert} µg/m³ (WHO-Tagesrichtwert: 15).\n"
            "Ursache prüfen (Kochen, Kerzen, Staubsaugen) und lüften – außer draußen "
            "ist die Luft gerade schlechter, z. B. an Silvester.",
            "feinstaub",
            "time-sensitive",
        )

    async def _ansagen(self, text: str, auf_wunsch: bool = False) -> None:
        sprecher = self.konfig.get("sprecher")
        if not sprecher or not (auf_wunsch or self.einst["ansage"]):
            return
        player = self.konfig.get("player")
        sperre = self.hass.data.setdefault(SPERREN, {}).setdefault(
            player or sprecher, asyncio.Lock()
        )
        async with sperre:
            stumm_wenn = [*self.konfig.get("nicht_stoeren", []), player]
            if not auf_wunsch and any(self.ist(p, STATE_ON, STATE_PLAYING) for p in stumm_wenn):
                return
            state = self.hass.states.get(player) if player else None
            vorher = state and state.attributes.get("volume_level")
            try:
                if player:
                    await self.dienst(
                        "media_player", "volume_set", player,
                        volume_level=self.konfig["ansage_lautstaerke"] / 100,
                    )
                    await warten(2)
                await self.dienst("notify", "send_message", sprecher, message=text)
                await warten(12)  # bis die Ansage zu Ende gesprochen ist
            finally:
                if player:
                    await self.dienst(
                        "media_player", "volume_set", player,
                        volume_level=0.05 if vorher is None else vorher,
                    )

    async def _signal(self, test: bool = False) -> None:
        licht = self.konfig.get("licht")
        vorher = self.hass.states.get(licht) if licht else None
        if vorher is None or self._signal_laeuft or not (test or self.einst["lichtsignal"]):
            return
        war_an = vorher.state == STATE_ON and not self.einst["rotlicht"]
        self._signal_laeuft = True
        try:
            for _ in range(3):
                await self.dienst(
                    "light", "turn_on", licht,
                    brightness_pct=70, rgb_color=ROT, transition=0.4,
                )
                await warten(1)
                await self.dienst("light", "turn_off", licht, transition=0.4)
                await warten(0.7)
            if war_an:
                await async_reproduce_state(self.hass, vorher)
            elif self.werte["lueften"] and (not test or self.einst["rotlicht"]):
                await self.dienst(
                    "light", "turn_on", licht, brightness_pct=30, rgb_color=ROT, transition=1
                )
                self.setzen("rotlicht", True)
            else:
                self.setzen("rotlicht", False)  # während des Signals fertig gelüftet
        finally:
            self._signal_laeuft = False

    async def _rotlicht_aus(self) -> None:
        self.setzen("rotlicht", False)
        await self.dienst("light", "turn_off", self.konfig["licht"], transition=2)

    @callback
    def _licht_geaendert(self, event: Event[EventStateChangedData]) -> None:
        """Hat jemand das Rotlicht selbst übernommen, nicht mehr anfassen."""
        neu = event.data["new_state"]
        if not self.einst["rotlicht"] or self._signal_laeuft or neu is None:
            return
        if neu.attributes.get("color_mode") == "color_temp":
            self.setzen("rotlicht", False)
        elif neu.state == STATE_OFF:

            @callback
            def _noch_aus(_: datetime) -> None:
                if not self._signal_laeuft and self.ist(neu.entity_id, STATE_OFF):
                    self.setzen("rotlicht", False)

            self.bei_ende(async_call_later(self.hass, 5, _noch_aus))
