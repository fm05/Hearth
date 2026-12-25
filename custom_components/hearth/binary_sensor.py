"""Plattform binary_sensor."""

from homeassistant.components.binary_sensor import BinarySensorEntity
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
    einrichten(entry, async_add_entities, "BINARY_SENSOR", HearthBinarySensor)


class HearthBinarySensor(HearthEntity, BinarySensorEntity):
    """Zustand eines Moduls."""

    @property
    def is_on(self) -> bool | None:
        """Aktueller Wert."""
        return self.modul.werte[self.entity_description.key]
