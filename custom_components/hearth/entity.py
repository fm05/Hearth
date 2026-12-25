"""Gemeinsame Basis der Entitäten."""

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import Entity, EntityDescription
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN
from .modul import HearthEntry, Modul


@callback
def einrichten(
    entry: HearthEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
    plattform: str,
    klasse: type["HearthEntity"],
) -> None:
    """Entitäten einer Plattform für alle Module anlegen."""
    for modul in entry.runtime_data:
        async_add_entities(
            [klasse(modul, desc) for desc in getattr(modul, plattform)],
            config_subentry_id=modul.subentry.subentry_id,
        )


class HearthEntity(Entity):
    """Entität, die eine Einstellung oder einen Wert eines Moduls zeigt."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, modul: Modul, desc: EntityDescription) -> None:
        """An Modul und Gerät hängen."""
        self.modul = modul
        self.entity_description = desc
        self._attr_unique_id = f"{modul.subentry.subentry_id}_{desc.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, modul.subentry.subentry_id)},
            name=f"{modul.entry.title} {modul.subentry.title}",
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        """Änderungen des Moduls übernehmen."""
        self.async_on_remove(self.modul.abonnieren(self.async_write_ha_state))
