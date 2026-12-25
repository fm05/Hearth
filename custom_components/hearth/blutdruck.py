"""Blutdruck: eingeben, an Garmin senden, ans Messen erinnern."""

from datetime import datetime, timedelta

from homeassistant.components.button import ButtonEntityDescription
from homeassistant.components.logbook import async_log_entry
from homeassistant.components.number import NumberEntityDescription, NumberMode
from homeassistant.components.sensor import SensorEntityDescription
from homeassistant.components.switch import SwitchEntityDescription
from homeassistant.components.time import TimeEntityDescription
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .modul import TEST_KNOPF, TEST_SENSOR, Modul

# Schlüssel: (Name, Text in der Garmin-Notiz, Symbol)
UMSTAENDE = {
    "koffein": ("Koffein", "Koffein <30 Min", "mdi:coffee"),
    "sport": ("Sport", "Sport <30 Min", "mdi:run"),
    "nicht_geruht": ("Nicht geruht", "Nicht 5 Min geruht", "mdi:timer-sand"),
    "gegessen": ("Gegessen", "Gegessen <30 Min", "mdi:silverware-fork-knife"),
    "schlecht_geschlafen": ("Schlecht geschlafen", "Schlecht geschlafen", "mdi:sleep-off"),
    "krank": ("Krank oder Schmerzen", "Krank/Schmerzen", "mdi:emoticon-sick-outline"),
    "alkohol": ("Alkohol oder Salz", "Gestern Alkohol/Salz", "mdi:glass-wine"),
    "stress": ("Stress oder Ärger", "Stress/Ärger", "mdi:emoticon-angry-outline"),
}


class Blutdruck(Modul):
    """Blutdruck einer Person."""

    STANDARD = {
        "systolisch": 120,
        "diastolisch": 80,
        "puls": 60,
        "erinnerung": False,
        "morgens": "07:00",
        "abends": "21:00",
        "letzte": None,
        **dict.fromkeys(UMSTAENDE, False),
    }
    NUMBER = tuple(
        NumberEntityDescription(
            key=key, name=name, icon=icon, mode=NumberMode.BOX,
            native_min_value=von, native_max_value=bis, native_step=1,
            native_unit_of_measurement=einheit,
        )
        for key, name, icon, von, bis, einheit in (
            ("systolisch", "Systolisch", "mdi:heart-plus", 70, 260, "mmHg"),
            ("diastolisch", "Diastolisch", "mdi:heart-minus", 40, 150, "mmHg"),
            ("puls", "Puls", "mdi:heart-pulse", 30, 220, "bpm"),
        )
    )
    SWITCH = (
        SwitchEntityDescription(key="erinnerung", name="Erinnerung", icon="mdi:bell-ring"),
        *(
            SwitchEntityDescription(key=key, name=name, icon=icon)
            for key, (name, _, icon) in UMSTAENDE.items()
        ),
    )
    TIME = (
        TimeEntityDescription(
            key="morgens", name="Erinnerung morgens", icon="mdi:weather-sunset-up"
        ),
        TimeEntityDescription(
            key="abends", name="Erinnerung abends", icon="mdi:weather-night"
        ),
    )
    SENSOR = (
        SensorEntityDescription(
            key="letzte", name="Letzte Messung", icon="mdi:clipboard-pulse-outline"
        ),
        TEST_SENSOR,
    )
    BUTTON = (
        ButtonEntityDescription(key="speichern", name="Speichern", icon="mdi:content-save-plus"),
        TEST_KNOPF,
    )

    _speichert = False

    async def starten(self) -> None:
        """Erinnerungen anmelden."""
        self._letzte_zeigen()
        for key, gruss in (("morgens", "Guten Morgen!"), ("abends", "Guten Abend!")):
            self.taeglich(key, lambda gruss=gruss: self._erinnern(gruss))

    def _letzte_zeigen(self) -> None:
        letzte = dict(self.einst["letzte"] or {})
        self.werte["letzte"] = letzte.pop("wert", None)
        self.attribute["letzte"] = letzte

    async def _erinnern(self, gruss: str) -> None:
        if self.einst["erinnerung"]:
            await self._erinnerung_senden(gruss)

    async def _erinnerung_senden(self, gruss: str) -> None:
        await self.push(
            "Blutdruck messen 🩺",
            f"{gruss} Zeit für deine Blutdruckmessung.",
            "blutdruck",
            "time-sensitive",
        )

    async def testen(self) -> None:
        """Erinnerung senden und Garmin prüfen, ohne eine Messung zu speichern."""
        await self._erinnerung_senden("Hallo!")
        if self.konfig.get("garmin") and not self.hass.services.has_service(
            "garmin_connect", "add_blood_pressure"
        ):
            self.problem("Garmin Connect kann keine Messungen annehmen")

    async def druecken(self, key: str) -> None:
        """Messung speichern; Fehler erscheinen direkt in der Oberfläche."""
        if key == "test":
            await super().druecken(key)
            return
        if self._speichert:  # Doppeltipp
            return
        self._speichert = True
        try:
            await self._speichern()
        finally:
            self._speichert = False

    async def _speichern(self) -> None:
        sys, dia, puls = (int(self.einst[k]) for k in ("systolisch", "diastolisch", "puls"))
        if dia >= sys:
            raise HomeAssistantError(
                f"Nicht gespeichert: Der untere Wert ({dia}) muss kleiner sein als der "
                f"obere ({sys})."
            )
        letzte = self.einst["letzte"]
        if (
            letzte
            and (letzte["wert"], letzte["puls"]) == (f"{sys}/{dia}", puls)
            and dt_util.now() - datetime.fromisoformat(letzte["gemessen"]) < timedelta(minutes=1)
        ):
            raise HomeAssistantError("Diese Messung wurde gerade schon gespeichert.")
        umstaende = " · ".join(
            text for key, (_, text, _) in UMSTAENDE.items() if self.einst[key]
        )
        zusatz = f" · {umstaende}" if umstaende else ""
        if garmin := self.konfig.get("garmin"):
            await self.hass.services.async_call(
                "garmin_connect",
                "add_blood_pressure",
                {
                    "entity_id": garmin,
                    "systolic": sys,
                    "diastolic": dia,
                    "pulse": puls,
                    "notes": f"Erfasst über Home Assistant{zusatz}",
                },
                blocking=True,
            )
        for key in UMSTAENDE:
            self.einst[key] = False
        self.einst["letzte"] = {
            "wert": f"{sys}/{dia}",
            "puls": puls,
            "umstaende": umstaende,
            "gemessen": dt_util.now().isoformat(timespec="seconds"),
        }
        self._letzte_zeigen()
        self.setzen("letzte", self.einst["letzte"])
        async_log_entry(
            self.hass,
            "Blutdruck",
            f"{sys}/{dia} mmHg, Puls {puls}{zusatz}",
            DOMAIN,
            er.async_get(self.hass).async_get_entity_id(
                "sensor", DOMAIN, f"{self.subentry.subentry_id}_letzte"
            ),
        )
