"""Pick a single registered Android Last Notification sensor."""

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.helpers import entity_registry as er, selector

from .const import CONF_SOURCE, DOMAIN
from .tracker import is_source


class ERezeptConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Use a registry ID, never the Companion webhook identifier, for deduplication."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        registry = er.async_get(self.hass)
        errors = {}
        if user_input is not None:
            source = registry.async_get(user_input[CONF_SOURCE])
            name = user_input[CONF_NAME].strip()
            if source is None or not is_source(source):
                errors[CONF_SOURCE] = "invalid_source"
            elif not name or len(name) > 60:
                errors[CONF_NAME] = "invalid_name"
            else:
                await self.async_set_unique_id(source.id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=name, data={CONF_SOURCE: source.id})

        choices = sorted(
            item.entity_id for item in registry.entities.values() if is_source(item)
        )
        if not choices:
            return self.async_abort(reason="no_source")
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SOURCE): selector.EntitySelector(
                        selector.EntitySelectorConfig(include_entities=choices)
                    ),
                    vol.Required(CONF_NAME, default="E-Rezept"): str,
                }
            ),
            errors=errors,
        )
