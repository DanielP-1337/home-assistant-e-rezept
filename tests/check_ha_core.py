"""Optionaler Test mit HA Core 2025.1.4, ohne Verbindung zu einem echten HA."""

import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory

from homeassistant import const
from homeassistant.components.automation.config import AUTOMATION_BLUEPRINT_SCHEMA, PLATFORM_SCHEMA
from homeassistant.components.blueprint.models import Blueprint, BlueprintInputs
from homeassistant.components.homeassistant.triggers.state import (
    async_attach_trigger,
    async_validate_trigger_config,
)
from homeassistant.core import Context, HomeAssistant
from homeassistant.helpers.script import Script
from homeassistant.helpers.template import Template
from homeassistant.util.yaml import load_yaml_dict

ROOT = Path(__file__).resolve().parents[1]
PHONE = "sensor.test_last_notification"
TARGET = "input_text.e_rezept_speicher"
PUSH = "fcm_push_channel"


async def check(folder):
    hass = HomeAssistant(folder)
    bp = Blueprint(
        load_yaml_dict(ROOT / "blueprints/automation/e_rezept.yaml"),
        expected_domain="automation",
        schema=AUTOMATION_BLUEPRINT_SCHEMA,
        path="e_rezept.yaml",
    )
    assert not bp.validate()
    instance = BlueprintInputs(bp, {
        "alias": "Test",
        "use_blueprint": {
            "path": "e_rezept.yaml",
            "input": {"nachricht": PHONE, "ziel": TARGET},
        },
    })
    instance.validate()
    valid = PLATFORM_SCHEMA(instance.async_substitute())
    assert valid["trace"]["stored_traces"] == 0
    writes = []

    async def record(call):
        assert call.data["entity_id"] in (TARGET, [TARGET])
        writes.append(call.data["value"])
        hass.states.async_set(TARGET, writes[-1])

    # Den Text-Helfer nachbilden. Ereignisse, Skript und Templates laufen in HA Core.
    hass.services.async_register("input_text", "set_value", record)
    hass.states.async_set(TARGET, "")
    script = Script(hass, valid["actions"], "Test", "automation", script_mode=valid["mode"])
    cards = load_yaml_dict(ROOT / "dashboard/karte.yaml")["cards"]
    card = Template(cards[0]["content"], hass)
    assert "Noch keine Rezeptmeldung" in card.async_render()

    async def post(stamp, channel, title):
        # Gleicher Sensorzustand für alle Meldungen. Nur Attribute ändern sich.
        hass.states.async_set(PHONE, "Test", {
            "package": "de.gematik.ti.erp.app",
            "post_time": stamp,
            "android.title": title,
            "channel_id": channel,
        })
        await hass.async_block_till_done()

    async def on_change(variables, context):
        await script.async_run(variables, context=context)

    await post(1749714120000, PUSH, "Neues E-Rezept")
    await script.async_run({}, context=Context())
    assert len(writes) == 1 and writes[-1].endswith("|neu|1749714120000")
    trigger = await async_validate_trigger_config(hass, valid["triggers"][0])
    stop = await async_attach_trigger(hass, trigger, on_change, {
        "trigger_data": {"id": "0", "idx": "0"}, "variables": {},
    })
    try:
        await post(1749718120000, "MedicationPlanNotificationChannel", "Einnahmeerinnerung")
        assert len(writes) == 2 and writes[-1].endswith("|neu|1749714120000")
        assert "Neues E-Rezept erhalten" in card.async_render()
        await post(1749718120000, PUSH, "E-Rezept gelöscht")
        assert len(writes) == 2
        await post(1749719120000, PUSH, "E-Rezept bereitgestellt")
        assert len(writes) == 3 and "E-Rezept bereitgestellt" in card.async_render()
    finally:
        stop()
    print(f"HA Core {const.__version__} · Blueprint, Auslöser, Aktionen und Karte OK")


if __name__ == "__main__":
    with TemporaryDirectory() as config:
        asyncio.run(check(config))
