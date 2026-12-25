"""Plattform number."""

from homeassistant.components.number import NumberEntity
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
    einrichten(entry, async_add_entities, "NUMBER", HearthNumber)


class HearthNumber(HearthEntity, NumberEntity):
    """Zahl-Einstellung."""

    @property
    def native_value(self) -> float:
        """Aktuelle Einstellung."""
        return self.modul.einst[self.entity_description.key]

    async def async_set_native_value(self, value: float) -> None:
        """Einstellung ändern."""
        self.modul.setzen(self.entity_description.key, value)
