"""Plattform switch."""

from typing import Any

from homeassistant.components.switch import SwitchEntity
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
    einrichten(entry, async_add_entities, "SWITCH", HearthSwitch)


class HearthSwitch(HearthEntity, SwitchEntity):
    """An/Aus-Einstellung."""

    @property
    def is_on(self) -> bool:
        """Aktuelle Einstellung."""
        return self.modul.einst[self.entity_description.key]

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Einschalten."""
        self.modul.setzen(self.entity_description.key, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Ausschalten."""
        self.modul.setzen(self.entity_description.key, False)
