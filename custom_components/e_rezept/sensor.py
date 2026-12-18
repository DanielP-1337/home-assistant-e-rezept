"""Prescription status and notification metadata."""

from collections.abc import Callable
from datetime import UTC, datetime

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import ERezeptConfigEntry
from .entity import ERezeptEntity
from .model import KINDS, STATUSES, Snapshot


def _timestamp(ms: int) -> datetime | None:
    return datetime.fromtimestamp(ms / 1000, UTC) if ms else None


async def async_setup_entry(
    hass: HomeAssistant, entry: ERezeptConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities(
        [
            ERezeptSensor(entry, "status", lambda item: item.status, STATUSES),
            ERezeptSensor(
                entry, "letzte_meldung", lambda item: _timestamp(item.prescription_ms)
            ),
            ERezeptSensor(
                entry, "letzte_uebertragung", lambda item: _timestamp(item.received_ms)
            ),
            ERezeptSensor(entry, "meldungstyp", lambda item: item.kind, KINDS),
        ]
    )


class ERezeptSensor(ERezeptEntity, SensorEntity):
    """Only provide a fixed enum or a timezone-aware timestamp."""

    def __init__(
        self,
        entry: ERezeptConfigEntry,
        key: str,
        read: Callable[[Snapshot], str | datetime | None],
        options: tuple[str, ...] | None = None,
    ) -> None:
        super().__init__(entry, key)
        self._read = read
        if options is None:
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
        else:
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = list(options)
            self._attr_icon = "mdi:prescription" if key == "status" else "mdi:bell-outline"

    @property
    def native_value(self) -> str | datetime | None:
        return self._read(self.tracker.snapshot)
