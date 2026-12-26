"""Plattform sensor."""

from typing import Any

from homeassistant.components.sensor import SensorEntity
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
    einrichten(entry, async_add_entities, "SENSOR", HearthSensor)


class HearthSensor(HearthEntity, SensorEntity):
    """Wert eines Moduls."""

    _unrecorded_attributes = frozenset({"stunden", "naechste_nacht", "eigene", "schicht"})

    @property
    def native_value(self) -> Any:
        """Aktueller Wert."""
        return self.modul.werte[self.entity_description.key]

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Zusatzangaben."""
        return self.modul.attribute.get(self.entity_description.key)
