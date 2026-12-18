"""Local E-Rezept notifications from Home Assistant's Android Companion App."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_SOURCE
from .tracker import Tracker, storage

PLATFORMS = (Platform.SENSOR, Platform.BINARY_SENSOR)
type ERezeptConfigEntry = ConfigEntry[Tracker]


async def async_setup_entry(hass: HomeAssistant, entry: ERezeptConfigEntry) -> bool:
    """Load one tracker per config entry."""
    tracker = Tracker(hass, entry.entry_id, entry.data[CONF_SOURCE])
    entry.runtime_data = tracker
    await tracker.async_start()
    entry.async_on_unload(tracker.stop)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ERezeptConfigEntry) -> bool:
    """Detach local listeners and flush outstanding changes before reloading."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    entry.runtime_data.stop()
    await entry.runtime_data.async_flush()
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Forget this phone's local snapshot when the user removes the entry."""
    await storage(hass, entry.entry_id).async_remove()
