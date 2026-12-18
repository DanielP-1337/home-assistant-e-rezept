"""Shared identity and event subscription for the five entities."""

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import Entity

from . import ERezeptConfigEntry
from .const import DOMAIN


class ERezeptEntity(Entity):
    """Expose the stored snapshot even when the phone sensor goes offline."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry: ERezeptConfigEntry, key: str) -> None:
        self.tracker = entry.runtime_data
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._object_id = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def suggested_object_id(self) -> str:
        """Keep predictable suggestions regardless of the interface language."""
        return self._object_id

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.tracker.subscribe(self.async_write_ha_state))
