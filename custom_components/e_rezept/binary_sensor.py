"""Availability of the source sensor, not a phone connectivity test."""

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import ERezeptConfigEntry
from .entity import ERezeptEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ERezeptConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([SourceAvailable(entry, "sensor_verfuegbar")])


class SourceAvailable(ERezeptEntity, BinarySensorEntity):
    """Whether HA has a usable sensor state right now."""

    _attr_icon = "mdi:cellphone-check"

    @property
    def is_on(self) -> bool:
        return self.tracker.available
