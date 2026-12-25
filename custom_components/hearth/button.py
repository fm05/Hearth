"""Plattform button."""

from homeassistant.components.button import ButtonEntity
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
    einrichten(entry, async_add_entities, "BUTTON", HearthButton)


class HearthButton(HearthEntity, ButtonEntity):
    """Knopf eines Moduls."""

    async def async_press(self) -> None:
        """An das Modul weitergeben."""
        await self.modul.druecken(self.entity_description.key)
