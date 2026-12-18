"""Run against the HA libraries inside an isolated official container.

Only the test creates states. The integration itself is loaded through HA's
normal config flow. Two fresh Python processes share a disposable HA config.
"""

import asyncio
from datetime import datetime
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from examples_erp import CASES

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "e_rezept"
PACKAGE = "de.gematik.ti.erp.app"
PUSH = "fcm_push_channel"
REMINDER = "MedicationPlanNotificationChannel"
FAKE = "FAKE_PRIVATE_CONTENT"
BASE = 1749714120000


async def run(folder, step):
    from homeassistant import bootstrap, config_entries, const, loader
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers import entity_registry as er
    from homeassistant.helpers.template import Template
    from homeassistant.util.yaml import load_yaml_dict

    print(f"HA {const.__version__} / {step}", flush=True)
    cards = load_yaml_dict(ROOT / "dashboard/integration.yaml")["cards"]
    assert cards[1]["entities"][0]["url"] == "app://" + PACKAGE
    hass = HomeAssistant(str(folder))
    hass.config.skip_pip = True
    loader.async_setup(hass)
    hass.config_entries = config_entries.ConfigEntries(hass, {})
    components = await loader.async_get_custom_components(hass)
    assert DOMAIN in components, components.keys()
    await bootstrap.async_load_base_functionality(hass)
    registry = er.async_get(hass)
    entries = hass.config_entries
    await hass.async_start()
    card = Template(cards[0]["content"], hass)

    async def idle():
        await hass.async_block_till_done()

    def source(name, suffix="last_notification"):
        return registry.async_get_or_create(
            "sensor", "mobile_app", f"fake-{name}_{suffix}",
            suggested_object_id=f"{name}_{suffix}",
        ).entity_id

    async def add(phone, name="E-Rezept"):
        start = await entries.flow.async_init(DOMAIN, context={"source": "user"})
        assert start["type"] == "form", start
        result = await entries.flow.async_configure(
            start["flow_id"], {"name": name, "source": phone}
        )
        await idle()
        return result

    def state(entity_id):
        value = hass.states.get(entity_id)
        assert value is not None, (entity_id, hass.states.async_entity_ids())
        return value.state

    async def send(phone, offset, title, channel=PUSH, app=PACKAGE):
        # Identical state strings force HA to handle attribute-only changes.
        hass.states.async_set(phone, FAKE, {
            "package": app, "channel_id": channel, "android.title": title,
            "android.text": FAKE, "post_time": BASE + offset, "group_id": FAKE,
        }, timestamp=(BASE + offset + 2000) / 1000)
        await idle()

    def stamp(key):
        return round(datetime.fromisoformat(state("sensor.e_rezept_" + key)).timestamp() * 1000)

    def verify_entities(entry):
        entities = er.async_entries_for_config_entry(registry, entry.entry_id)
        assert len(entities) == 5, [(e.entity_id, e.disabled) for e in entities]
        assert all(e.unique_id.startswith(entry.entry_id) for e in entities)
        assert all(FAKE not in str(hass.states.get(e.entity_id)) for e in entities)

    status = "sensor.e_rezept_status"
    kind = "sensor.e_rezept_meldungstyp"
    availability = "binary_sensor.e_rezept_sensor_verfuegbar"
    if step == "create":
        assert "Rezeptstatus nicht verfügbar" in card.async_render()
        assert "Noch kein Empfang" in card.async_render()
        source("wrong", "battery_level")
        result = await entries.flow.async_init(DOMAIN, context={"source": "user"})
        assert result.get("reason") == "no_source", result
        phone, tablet = source("phone"), source("tablet")
        # Inspect the actual flow instead of relying on the registry filter in isolation.
        preview = await entries.flow.async_init(DOMAIN, context={"source": "user"})
        fields = {str(k): v for k, v in preview["data_schema"].schema.items()}
        assert set(fields["source"].config["include_entities"]) == {phone, tablet}
        entries.flow.async_abort(preview["flow_id"])
        await send(phone, 0, "Neues E-Rezept")
        result = await add(phone)
        assert result["type"] == "create_entry", result
        entry = result["result"]
        assert entry.state == config_entries.ConfigEntryState.LOADED, entry.state
        verify_entities(entry)
        assert state(status) == "neu"
        assert state(availability) == "on"
        assert stamp("letzte_meldung") == BASE
        assert "Neues E-Rezept erhalten" in card.async_render()
        assert stamp("letzte_uebertragung") == BASE + 2000
        first = state("sensor.e_rezept_letzte_uebertragung")
        assert (await add(phone)).get("reason") == "already_configured"
        second = (await add(tablet, "Tablet"))["result"]
        verify_entities(second)
        assert state("sensor.tablet_status") == "leer"
        await send(tablet, 50, "E-Rezept gelöscht")
        assert state("sensor.tablet_status") == "geloescht" and state(status) == "neu"
        tablet_card = Template(
            cards[0]["content"].replace("set basis = 'e_rezept'", "set basis = 'tablet'"),
            hass,
        )
        for index, (code, title, body, label) in enumerate(CASES):
            for offset, field in enumerate(("android.title", "android.text", "state")):
                # Reset to a different known status to detect a missed transition.
                other = "Neues E-Rezept" if code != "neu" else "E-Rezept gelöscht"
                now = 10000 + index * 10000 + offset * 2000
                await send(tablet, now, other)
                assert state("sensor.tablet_status") != code
                attrs = {"post_time": BASE + now + 1000, "package": PACKAGE}
                if field != "state":
                    attrs[field] = title if field == "android.title" else body
                    attrs["channel_id"] = PUSH
                hass.states.async_set(
                    tablet, body if field == "state" else FAKE, attrs,
                    timestamp=(BASE + now + 3000) / 1000,
                )
                await idle()
                assert state("sensor.tablet_status") == code, (field, code)
                assert label in tablet_card.async_render(), (field, label)
        for index, (title, expected) in enumerate((
            ("Neue Nachricht von der Apotheke", "apotheke"),
            ("Neue Apothekenrechnung", "rechnung"),
            ("Unbekannt", "sonstige"),
        )):
            await send(tablet, 80000 + index, title)
            assert state("sensor.tablet_meldungstyp") == expected
            assert state("sensor.tablet_status") == "abgerufen"
        assert state(status) == "neu"
        print("OK all six messages by title, text and fallback, both cards, neutral posts")
        await send(phone, 1000, "Einnahmeerinnerung", REMINDER)
        assert state(status) == "neu" and state(kind) == "erinnerung"
        rendered = card.async_render()
        assert "Neues E-Rezept erhalten" in rendered and "Einnahmeerinnerung" in rendered
        assert "Noch kein Empfang" not in rendered and "Zeit unbekannt" not in rendered
        assert FAKE not in rendered
        assert stamp("letzte_meldung") == BASE
        assert state("sensor.e_rezept_letzte_uebertragung") != first
        saved = state("sensor.e_rezept_letzte_uebertragung")
        for offset, package in ((1000, PACKAGE), (500, PACKAGE), (2000, "org.example")):
            await send(phone, offset, "E-Rezept gelöscht", app=package)
            assert state(status) == "neu"
            assert state("sensor.e_rezept_letzte_uebertragung") == saved
        for invalid in (None, "bad", 0, False, -42, BASE + 90000000):
            hass.states.async_set(
                phone, FAKE,
                {"post_time": invalid, "package": PACKAGE, "android.title": "E-Rezept gelöscht"},
                timestamp=(BASE + 4000) / 1000,
            )
            await idle()
            assert state(status) == "neu" and state("sensor.e_rezept_letzte_uebertragung") == saved
        hass.states.async_set(phone, "unavailable")
        await idle()
        assert state(availability) == "off" and state(status) == "neu"
        assert "Benachrichtigungssensor zurzeit nicht verfügbar" in card.async_render()
        renamed = "sensor.renamed"
        registry.async_update_entity(phone, new_entity_id=renamed)
        await idle()
        await send(renamed, 3000, "E-Rezept bereitgestellt")
        assert state(status) == "bereit" and state(availability) == "on"
        await send(renamed, 4000, "Einnahmeerinnerung", REMINDER)
        assert await entries.async_reload(entry.entry_id)
        await idle()
        assert state(status) == "bereit" and state(kind) == "erinnerung"
        assert stamp("letzte_meldung") == BASE + 3000
        await entries.async_remove(second.entry_id)
        await idle()
        assert not (folder / ".storage" / f"{DOMAIN}.{second.entry_id}").exists()
        print("OK setup, deduplication, two sources, reminders, rename, reload, removal")
    else:
        saved_entries = entries.async_entries(DOMAIN)
        assert len(saved_entries) == 1, len(saved_entries)
        entry = saved_entries[0]
        if entry.state != config_entries.ConfigEntryState.LOADED:
            assert await entries.async_setup(entry.entry_id)
        await idle()
        verify_entities(entry)
        assert state(status) == "bereit" and state(kind) == "erinnerung"
        assert stamp("letzte_meldung") == BASE + 3000
        assert state(availability) == "off"
        before = state("sensor.e_rezept_letzte_uebertragung")
        await send("sensor.renamed", 4000, "E-Rezept gelöscht")
        assert state("sensor.e_rezept_letzte_uebertragung") == before
        await send("sensor.renamed", 5000, "Die Apotheke bearbeitet Ihr E-Rezept")
        assert state(status) == "angenommen" and state(availability) == "on"
        assert stamp("letzte_meldung") == BASE + 5000
        assert "Apotheke bearbeitet das Rezept" in card.async_render()
        assert "zurzeit nicht verfügbar" not in card.async_render()
        print("OK fresh process, restored record, duplicate rejection and next message")
    await hass.async_stop(force=True)


def check():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        shutil.copytree(
            ROOT / "custom_components" / DOMAIN, folder / "custom_components" / DOMAIN,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        for step in ("create", "restore"):
            subprocess.run(
                [sys.executable, "-B", "-u", str(Path(__file__).resolve()), tmp, step],
                check=True, timeout=100, cwd=folder,
            )
            files = list((folder / ".storage").glob(f"{DOMAIN}.*"))
            assert len(files) == 1, files
            raw = files[0].read_text("utf-8")
            assert FAKE not in raw and PACKAGE not in raw and "fake-phone" not in raw
            data = json.loads(raw)["data"]
            assert set(data) == {"post_ms", "received_ms", "kind", "status", "prescription_ms"}
            assert data["status"] == ("bereit" if step == "create" else "angenommen")
        print("OK minimal storage, no raw attributes")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        check()
    else:
        assert len(sys.argv) == 3 and sys.argv[2] in {"create", "restore"}
        asyncio.run(run(Path(sys.argv[1]), sys.argv[2]))
