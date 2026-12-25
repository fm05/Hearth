"""Basis für alle Module (Lichtwecker, Raumklima, Astro, Blutdruck)."""

import asyncio
from collections.abc import Callable, Coroutine
import logging
from typing import Any

from homeassistant.components.button import ButtonEntityDescription
from homeassistant.components.sensor import SensorEntityDescription
from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.const import STATE_HOME, STATE_UNAVAILABLE, EntityCategory
from homeassistant.core import HomeAssistant, callback, valid_entity_id
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

TEST_KNOPF = ButtonEntityDescription(key="test", name="Testlauf", icon="mdi:play")
TEST_SENSOR = SensorEntityDescription(
    key="test", name="Testergebnis", icon="mdi:clipboard-check-outline",
    entity_category=EntityCategory.DIAGNOSTIC,
)

type HearthEntry = ConfigEntry[list[Modul]]


async def warten(sekunden: float) -> None:
    """Pause im Ablauf (eigene Funktion, damit Tests sie überspringen können)."""
    await asyncio.sleep(max(sekunden, 0))


class Modul:
    """Ein Baustein einer Person: Einstellungen, Messwerte und Logik."""

    STANDARD: dict[str, Any] = {}
    BINARY_SENSOR: tuple[EntityDescription, ...] = ()
    BUTTON: tuple[EntityDescription, ...] = ()
    NUMBER: tuple[EntityDescription, ...] = ()
    SELECT: tuple[EntityDescription, ...] = ()
    SENSOR: tuple[EntityDescription, ...] = ()
    SWITCH: tuple[EntityDescription, ...] = ()
    TIME: tuple[EntityDescription, ...] = ()

    def __init__(
        self,
        hass: HomeAssistant,
        entry: HearthEntry,
        subentry: ConfigSubentry,
        store: Store[dict[str, dict[str, Any]]],
        gespeichert: dict[str, dict[str, Any]],
    ) -> None:
        """Gespeicherte Einstellungen über die Standardwerte legen."""
        self.hass = hass
        self.entry = entry
        self.subentry = subentry
        self.konfig = subentry.data
        self.person: str = entry.data["person"]
        self.einst = self.STANDARD | gespeichert.get(subentry.subentry_id, {})
        self.werte: dict[str, Any] = {"test": None}
        self.attribute: dict[str, dict[str, Any]] = {}
        self._store = store
        self._gespeichert = gespeichert
        self._zuhoerer: list[Callable[[], None]] = []
        self._test: asyncio.Task[Any] | None = None
        self._probleme: list[str] = []

    async def starten(self) -> None:
        """Auslöser anmelden."""

    async def druecken(self, key: str) -> None:
        """Ein Knopf wurde gedrückt."""
        if key == "test":
            self.aufgabe(self.testlauf(), "Testlauf")

    async def testen(self) -> None:
        """Alles einmal ausführen, unabhängig von Schaltern, Uhrzeit und Anwesenheit."""

    async def testlauf(self) -> None:
        """Testen und das Ergebnis im Sensor zeigen."""
        if self._test:  # Doppeltipp
            return
        self._test = asyncio.current_task()
        self._probleme = []
        ergebnis = "Abgebrochen"
        self.werte["test"] = "Läuft"
        self.melden()
        try:
            self._geraete_pruefen()
            await self.testen()
            ergebnis = " · ".join(self._probleme)[:255] or "In Ordnung"
        finally:
            self._test = None
            self.werte["test"] = ergebnis
            self.melden()

    @property
    def im_test(self) -> bool:
        """Läuft dieser Code gerade im Testlauf?"""
        return self._test is not None and asyncio.current_task() is self._test

    def problem(self, text: str) -> None:
        """Im Testlauf ein Problem für das Ergebnis merken."""
        if self.im_test and text not in self._probleme:
            self._probleme.append(text)

    def _geraete_pruefen(self) -> None:
        for key, wert in self.konfig.items():
            if key in ("raum", "link"):
                continue
            for entity_id in wert if isinstance(wert, list) else [wert]:
                if not isinstance(entity_id, str) or not valid_entity_id(entity_id):
                    continue
                state = self.hass.states.get(entity_id)
                if state is None or state.state == STATE_UNAVAILABLE:
                    self.problem(f"{state.name if state else entity_id} nicht erreichbar")

    def optionen(self, key: str) -> list[str]:
        """Auswahlmöglichkeiten eines Select."""
        return []

    def auswahl(self, key: str) -> str | None:
        """Aktuelle Auswahl eines Select."""
        return self.einst[key]

    @callback
    def setzen(self, key: str, wert: Any) -> None:
        """Einstellung ändern und dauerhaft speichern."""
        self.einst[key] = wert
        self._gespeichert[self.subentry.subentry_id] = self.einst
        self._store.async_delay_save(lambda: self._gespeichert, 1)
        self.geaendert(key)
        self.melden()

    @callback
    def geaendert(self, key: str) -> None:
        """Auf eine geänderte Einstellung reagieren."""

    @callback
    def abonnieren(self, zuhoerer: Callable[[], None]) -> Callable[[], None]:
        """Entität bei Änderungen benachrichtigen."""
        self._zuhoerer.append(zuhoerer)
        return lambda: self._zuhoerer.remove(zuhoerer)

    @callback
    def melden(self) -> None:
        """Alle Entitäten des Moduls neu schreiben."""
        for zuhoerer in self._zuhoerer:
            zuhoerer()

    @property
    def zuhause(self) -> bool:
        """Ist die Person zu Hause?"""
        return self.hass.states.is_state(self.person, STATE_HOME)

    def ist(self, entity_id: str | None, *zustaende: str) -> bool:
        """Hat die Entität einen der Zustände?"""
        state = self.hass.states.get(entity_id) if entity_id else None
        return state is not None and state.state in zustaende

    def bei_ende(self, abmelden: Callable[[], None]) -> None:
        """Beim Entladen abmelden."""
        self.entry.async_on_unload(abmelden)

    def aufgabe(self, coro: Coroutine[Any, Any, None], name: str) -> asyncio.Task[None]:
        """Ablauf starten, der beim Entladen abgebrochen wird."""
        return self.entry.async_create_background_task(
            self.hass, coro, f"hearth {name}", eager_start=False
        )

    def taeglich(self, key: str, aktion: Callable[[], Coroutine[Any, Any, None]]) -> None:
        """Aktion täglich zur Uhrzeit aus der Einstellung `key` ausführen."""

        async def _pruefen(jetzt) -> None:
            if jetzt.strftime("%H:%M") == self.einst[key]:
                await aktion()

        self.bei_ende(async_track_time_change(self.hass, _pruefen, second=0))

    async def dienst(
        self, domain: str, name: str, entity_id: str | list[str], **daten: Any
    ) -> bool:
        """Aktion ausführen; ein Fehler darf den restlichen Ablauf nicht stoppen."""
        try:
            await self.hass.services.async_call(
                domain, name, {"entity_id": entity_id, **daten}, blocking=True
            )
        except Exception:  # noqa: BLE001 - fremde Integrationen werfen Beliebiges
            _LOGGER.exception("%s.%s für %s fehlgeschlagen", domain, name, entity_id)
            self.problem(f"{domain}.{name} fehlgeschlagen")
            return False
        return True

    async def push(
        self, titel: str, text: str, tag: str, stufe: str = "active", **mehr: Any
    ) -> None:
        """Push-Nachricht an alle Handys der Person."""
        daten: dict[str, Any] = {
            "tag": f"{self.subentry.subentry_id}_{tag}",
            "push": {"interruption-level": stufe, "sound": "default"},
        }
        if link := self.konfig.get("link"):
            daten |= {"url": link, "clickAction": link}
        daten |= mehr
        if self.im_test:
            titel = f"Test: {titel}"
        if not self.entry.data.get("push"):
            self.problem("Kein Handy ausgewählt")
        for ziel in self.entry.data.get("push", []):
            try:
                await self.hass.services.async_call(
                    "notify",
                    ziel,
                    {"title": titel, "message": text, "data": daten},
                    blocking=True,
                )
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Push an notify.%s fehlgeschlagen", ziel)
                self.problem(f"Push an {ziel} fehlgeschlagen")

    def uhrzeit_zwischen(self, von: str, bis: str) -> bool:
        """Liegt die lokale Uhrzeit im Fenster (auch über Mitternacht)?"""
        jetzt = dt_util.now().strftime("%H:%M:%S")
        if von <= bis:
            return von <= jetzt < bis
        return jetzt >= von or jetzt < bis
