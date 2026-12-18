"""Event-driven tracking, independent for each source registry entry."""

from collections.abc import Callable
from dataclasses import asdict

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store

from .const import DOMAIN
from .model import Snapshot


def is_source(entry: er.RegistryEntry | None) -> bool:
    """Match the Companion sensor key, even if the entity was renamed."""
    return bool(
        entry
        and not entry.disabled
        and entry.domain == "sensor"
        and entry.platform == "mobile_app"
        and entry.unique_id.endswith("_last_notification")
    )


def storage(hass: HomeAssistant, entry_id: str) -> Store:
    """Private, atomic file with no raw notification fields."""
    return Store(hass, 1, f"{DOMAIN}.{entry_id}", private=True, atomic_writes=True)


class Tracker:
    """Track only the selected smartphone, including entity ID changes."""

    def __init__(self, hass: HomeAssistant, entry_id: str, source: str) -> None:
        self.hass = hass
        self._source = source
        self._store = storage(hass, entry_id)
        self._entity_id: str | None = None
        self._unsub_state: Callable[[], None] | None = None
        self._unsub_registry: Callable[[], None] | None = None
        self._subscribers: set[Callable[[], None]] = set()
        self.snapshot = Snapshot()
        self.available = False
        self._dirty = False

    async def async_start(self) -> None:
        self.snapshot = Snapshot.restore(await self._store.async_load())
        self._unsub_registry = self.hass.bus.async_listen(
            er.EVENT_ENTITY_REGISTRY_UPDATED, self._registry_changed
        )
        self._bind()

    @callback
    def subscribe(self, write: Callable[[], None]) -> Callable[[], None]:
        self._subscribers.add(write)
        return lambda: self._subscribers.discard(write)

    @callback
    def _registry_changed(self, event: Event) -> None:
        if self._entity_id is None or self._entity_id in (
            event.data.get("entity_id"), event.data.get("old_entity_id")
        ):
            self._bind()

    @callback
    def _bind(self) -> None:
        source = er.async_get(self.hass).async_get(self._source)
        entity_id = source.entity_id if source and is_source(source) else None
        if self._entity_id == entity_id:
            return
        if self._unsub_state is not None:
            self._unsub_state()
            self._unsub_state = None
        self._entity_id = entity_id
        if entity_id is None:
            self._process(None)
            return
        self._unsub_state = async_track_state_change_event(
            self.hass, [entity_id], self._state_changed
        )
        self._process(self.hass.states.get(entity_id))

    @callback
    def _state_changed(self, event: Event) -> None:
        if event.data["entity_id"] == self._entity_id:
            self._process(event.data["new_state"])

    @callback
    def _process(self, state: State | None) -> None:
        available = bool(
            state is not None
            and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)
            and not state.attributes.get("restored")
        )
        updated = self.snapshot
        if available and state is not None:
            updated = self.snapshot.update(state.state, state.attributes, state.last_updated)
        if updated == self.snapshot and available == self.available:
            return
        self.available = available
        if updated != self.snapshot:
            self.snapshot = updated
            self._dirty = True
            self._store.async_delay_save(lambda: asdict(self.snapshot), 1)
        for write in tuple(self._subscribers):
            write()

    @callback
    def stop(self) -> None:
        if self._unsub_registry is not None:
            self._unsub_registry()
            self._unsub_registry = None
        if self._unsub_state is not None:
            self._unsub_state()
            self._unsub_state = None
        self._entity_id = None

    async def async_flush(self) -> None:
        if self._dirty:
            await self._store.async_save(asdict(self.snapshot))
            self._dirty = False
