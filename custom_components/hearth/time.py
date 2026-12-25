"""Plattform time."""

from datetime import time

from homeassistant.components.time import TimeEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import HearthEntity, einrichten
from .modul import HearthEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HearthEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Entitäten anlegen."""
    einrichten(entry, async_add_entities, "TIME", HearthTime)


class HearthTime(HearthEntity, TimeEntity):
    """Uhrzeit-Einstellung."""

    @property
    def native_value(self) -> time:
        """Aktuelle Einstellung."""
        return time.fromisoformat(self.modul.einst[self.entity_description.key])

    async def async_set_value(self, value: time) -> None:
        """Uhrzeit ändern (minutengenau)."""
        self.modul.setzen(self.entity_description.key, value.strftime("%H:%M"))
