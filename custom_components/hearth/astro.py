"""Astro: Ampel für die Nacht, Milchstraße und Polarlicht."""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
import math
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntityDescription
from homeassistant.components.switch import SwitchEntityDescription
from homeassistant.components.time import TimeEntityDescription
from homeassistant.const import STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_change,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util

from .modul import _LOGGER, TEST_KNOPF, TEST_SENSOR, Modul

DUNKEL = -6
POLARLICHT_RUHE = timedelta(hours=2)
VERALTET = timedelta(hours=3)
TAG = timedelta(days=1)
MONDTAG = timedelta(hours=24, minutes=50)  # so viel später geht der Mond täglich auf
# Galaktisches Zentrum
RA, DEC = 266.405, math.radians(-28.936)


@dataclass
class Himmel:
    """Sonnen- und Mondzeiten der kommenden Nacht."""

    dunkel_ab: datetime
    dunkel_bis: datetime
    mond_auf: datetime
    mond_unter: datetime
    mond_prozent: float


def _z(f: dict[str, Any], key: str, ersatz: float) -> float:
    wert = f.get(key)
    return ersatz if wert is None else float(wert)


def bewerten(
    prognose: list[dict[str, Any]],
    himmel: Himmel,
    jetzt: datetime,
    max_wolken: float,
    max_wind: float,
    max_mond: float,
) -> dict[str, Any]:
    """Stunden der (restlichen) Nacht prüfen und das beste Fenster suchen."""
    ab, bis = himmel.dunkel_ab, himmel.dunkel_bis
    start = jetzt if bis < ab else ab
    mond_dauer = (himmel.mond_unter - himmel.mond_auf) % MONDTAG
    verlauf = []
    probleme = dict.fromkeys(("Wolken", "Dunst", "Regen/Nebel", "Wind", "Feuchte", "Mond"), 0)
    stunden = klar = lauf = bester = 0
    lauf_ab = fenster_ab = fenster_bis = None
    abstand = 99.0
    for f in prognose:
        t = dt_util.parse_datetime(f["datetime"])
        if t is None or not start <= t + timedelta(minutes=30) <= bis:
            continue
        stunden += 1
        mond = (t - himmel.mond_auf) % MONDTAG < mond_dauer
        feuchte = _z(f, "humidity", 0)
        schlecht = {
            "Wolken": _z(f, "cloudcover_percentage", 100) > max_wolken,
            "Dunst": _z(f, "transparency_percentage", 0) < 50,
            "Regen/Nebel": _z(f, "precipitation_amount", 0) != 0
            or _z(f, "fog_area_fraction", 0) >= 5,
            "Wind": _z(f, "wind_speed", 0) > max_wind,
            "Feuchte": feuchte >= 95,
            "Mond": mond and himmel.mond_prozent > max_mond,
        }
        for name, ist in schlecht.items():
            probleme[name] += ist
        grund = next((name for name, ist in schlecht.items() if ist), None)
        verlauf.append([f"{dt_util.as_local(t):%H:%M}", grund])
        if grund:
            lauf = 0
            continue
        if not lauf:
            lauf_ab = t
        lauf += 1
        klar += 1
        if lauf > bester:
            bester, fenster_ab = lauf, lauf_ab
            fenster_bis = min(t + timedelta(hours=1), bis)
        temp = _z(f, "temperature", 0)
        g = 17.62 * temp / (243.12 + temp) + math.log(max(feuchte or 50, 1) / 100)
        abstand = min(abstand, temp - 243.12 * g / (17.62 - g))  # Abstand zum Taupunkt

    haupt = max(probleme, key=probleme.__getitem__)
    return {
        "ampel": "Gut" if bester >= 3 else "Mittel" if bester >= 2 else "Schlecht",
        "klare_stunden": klar,
        "stunden_gesamt": stunden,
        "fenster": _spanne(max(fenster_ab, start), fenster_bis) if fenster_ab else None,
        "hauptproblem": haupt if probleme[haupt] else None,
        "taugefahr": abstand < 2,
        "stunden": verlauf,
    }


def _spanne(von: datetime, bis: datetime) -> str:
    return f"{dt_util.as_local(von):%H:%M}–{dt_util.as_local(bis):%H:%M}"


def milchstrasse(breite: float, laenge: float, himmel: Himmel, jetzt: datetime) -> str:
    """Höhe des galaktischen Zentrums über die (restliche) Nacht."""
    ab, bis = himmel.dunkel_ab, himmel.dunkel_bis
    t = jetzt if bis < ab else ab
    lat = math.radians(breite)
    hoechste, sichtbar = -90.0, []
    while t <= bis:
        jd = t.timestamp() / 86400 + 2440587.5
        lst = (280.46061837 + 360.98564736629 * (jd - 2451545.0) + laenge) % 360
        ha = math.radians(lst - RA)
        hoehe = math.degrees(
            math.asin(
                math.sin(lat) * math.sin(DEC) + math.cos(lat) * math.cos(DEC) * math.cos(ha)
            )
        )
        hoechste = max(hoechste, hoehe)
        if hoehe >= 5:
            sichtbar.append(t)
        t += timedelta(minutes=15)
    if sichtbar:
        return f"{_spanne(sichtbar[0], sichtbar[-1])} · max {hoechste:.0f}°"
    return f"zu tief · max {hoechste:.0f}°" if hoechste > 0 else "unter dem Horizont"


class Astro(Modul):
    """Astro-Vorhersage mit eigenen Grenzwerten pro Person."""

    STANDARD = {"meldung": False, "polarlicht": False, "meldezeit": "16:00"}
    SWITCH = (
        SwitchEntityDescription(key="meldung", name="Meldung", icon="mdi:bell-ring-outline"),
        SwitchEntityDescription(
            key="polarlicht", name="Polarlicht-Meldung", icon="mdi:aurora"
        ),
    )
    TIME = (TimeEntityDescription(key="meldezeit", name="Meldezeit", icon="mdi:clock-outline"),)
    SENSOR = (
        SensorEntityDescription(
            key="ampel", name="Ampel", icon="mdi:telescope",
            device_class=SensorDeviceClass.ENUM, options=["Gut", "Mittel", "Schlecht"],
        ),
        SensorEntityDescription(
            key="milchstrasse", name="Milchstraßen-Zentrum", icon="mdi:creation"
        ),
        TEST_SENSOR,
    )
    BUTTON = (TEST_KNOPF,)

    _polarlicht_ruhe: datetime | None = None
    _stand: datetime | None = None

    async def starten(self) -> None:
        """Alle 15 Minuten rechnen, Polarlicht beobachten."""
        self.werte |= {"ampel": None, "milchstrasse": None}
        self.bei_ende(async_at_started(self.hass, self._rechnen))
        self.bei_ende(
            async_track_time_change(self.hass, self._rechnen, minute=range(0, 60, 15), second=0)
        )
        self.taeglich("meldezeit", self._gute_nacht)
        if aurora := self.konfig.get("aurora"):
            self.bei_ende(
                async_track_state_change_event(
                    self.hass, [aurora, "sun.sun"], self._aurora_geaendert
                )
            )

    def _himmel(self) -> Himmel | None:
        state = self.hass.states.get(self.konfig["wetter"])
        if state is None:
            return None
        zeiten = []
        for key in (
            "sun_next_setting_astro",
            "sun_next_rising_astro",
            "moon_next_rising",
            "moon_next_setting",
        ):
            wert = state.attributes.get(key)
            zeit = dt_util.parse_datetime(wert) if isinstance(wert, str) else wert
            if not isinstance(zeit, datetime):
                return None
            zeiten.append(zeit)
        return Himmel(*zeiten, mond_prozent=float(state.attributes.get("moon_phase") or 0))

    async def testen(self) -> None:
        """Vorhersage neu holen und beide Meldungen senden."""
        self._stand = None
        await self._rechnen()
        if self._stand:
            await self._nacht_melden()
        else:
            self.problem("Keine Astro-Vorhersage")
        await self._polarlicht_melden()

    async def _rechnen(self, _: datetime | HomeAssistant | None = None) -> None:
        wetter = self.konfig["wetter"]
        if (himmel := self._himmel()) is None:
            return
        try:
            antwort = await self.hass.services.async_call(
                "weather", "get_forecasts", {"entity_id": wetter, "type": "hourly"},
                blocking=True, return_response=True,
            )
        except Exception:  # noqa: BLE001 - letzte Ampel behalten
            _LOGGER.exception("Astro-Prognose von %s fehlgeschlagen", wetter)
            return
        prognose = (antwort or {}).get(wetter, {}).get("forecast")
        if not prognose:
            return
        jetzt = dt_util.utcnow()
        grenzen = [self.konfig[k] for k in ("max_wolken", "max_wind", "max_mond")]
        ergebnis = bewerten(prognose, himmel, jetzt, *grenzen)
        ab, bis = himmel.dunkel_ab, himmel.dunkel_bis
        naechste = replace(
            himmel, dunkel_ab=ab if bis < ab else ab + TAG, dunkel_bis=bis + TAG
        )
        self._stand = jetzt
        self.werte["ampel"] = ergebnis.pop("ampel")
        self.attribute["ampel"] = ergebnis | {
            "mond_prozent": round(himmel.mond_prozent),
            "naechste_nacht": bewerten(prognose, naechste, jetzt, *grenzen),
        }
        self.werte["milchstrasse"] = milchstrasse(
            self.hass.config.latitude, self.hass.config.longitude, himmel, jetzt
        )
        self.melden()

    async def _gute_nacht(self) -> None:
        if not self.einst["meldung"] or self.werte["ampel"] != "Gut":
            return
        if self._stand is None or dt_util.utcnow() - self._stand > VERALTET:
            return  # Wetterquelle ausgefallen: keine alte Vorhersage melden
        await self._nacht_melden()

    async def _nacht_melden(self) -> None:
        a = self.attribute["ampel"]
        text = (
            f"Am besten {a['fenster'] or 'gar nicht'} ({a['klare_stunden']} h klar) · "
            f"Mond {a['mond_prozent']} %\n"
            f"Milchstraßen-Zentrum: {self.werte['milchstrasse']}"
        )
        if a["taugefahr"]:
            text += "\nTau-Gefahr – Objektivheizung mitnehmen!"
        await self.push("🌌 Heute Nacht: gute Astro-Bedingungen", text, "astro")

    @callback
    def _aurora_geaendert(self, event: Event[EventStateChangedData]) -> None:
        alt, neu = event.data["old_state"], event.data["new_state"]
        if alt is None or neu is None:
            return
        if neu.entity_id == "sun.sun":
            ausloeser = (
                alt.attributes.get("elevation", -90) >= DUNKEL
                > neu.attributes.get("elevation", 90)
            )
        else:
            ausloeser = neu.state == STATE_ON and alt.state not in (
                STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN,
            )
        sonne = self.hass.states.get("sun.sun")
        jetzt = dt_util.utcnow()
        if (
            not ausloeser
            or not self.einst["polarlicht"]
            or not self.ist(self.konfig["aurora"], STATE_ON)
            or sonne is None
            or sonne.attributes.get("elevation", 90) >= DUNKEL
            or (self._polarlicht_ruhe and jetzt < self._polarlicht_ruhe)
        ):
            return
        self._polarlicht_ruhe = jetzt + POLARLICHT_RUHE
        self.aufgabe(self._polarlicht_melden(), "Polarlicht")

    async def _polarlicht_melden(self) -> None:
        teile = []
        chance = self.hass.states.get(self.konfig.get("aurora_prozent") or "")
        if chance:
            teile.append(f"NOAA-Wahrscheinlichkeit {chance.state} %")
        wetter = self.hass.states.get(self.konfig["wetter"])
        if wetter and (wolken := wetter.attributes.get("cloudcover_percentage")) is not None:
            teile.append(f"Bewölkung {wolken} %")
        teile_text = " · ".join(teile)
        await self.push(
            "🟢 Polarlicht möglich!",
            f"{teile_text}\nRichtung Norden schauen – die Kamera sieht mehr als das Auge "
            "(Testbild mit 5–10 s, ISO 3200).",
            "polarlicht",
            "time-sensitive",
        )
