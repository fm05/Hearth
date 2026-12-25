"""Plattform select."""

from homeassistant.components.select import SelectEntity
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
    einrichten(entry, async_add_entities, "SELECT", HearthSelect)


class HearthSelect(HearthEntity, SelectEntity):
    """Auswahl-Einstellung."""

    @property
    def options(self) -> list[str]:
        """Mögliche Werte."""
        return self.modul.optionen(self.entity_description.key)

    @property
    def current_option(self) -> str | None:
        """Aktuelle Auswahl."""
        return self.modul.auswahl(self.entity_description.key)

    async def async_select_option(self, option: str) -> None:
        """Auswahl ändern."""
        self.modul.setzen(self.entity_description.key, option)
