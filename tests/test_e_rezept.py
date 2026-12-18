"""Offline-Tests der ausgelieferten Vorlagen. Nur synthetische Eingaben."""

import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import yaml
from jinja2 import StrictUndefined
from jinja2.sandbox import ImmutableSandboxedEnvironment

ROOT = Path(__file__).resolve().parents[1]
PHONE = "sensor.test_last_notification"
TARGET = "input_text.e_rezept_speicher"
PACKAGE = "de.gematik.ti.erp.app"
REMINDER = "MedicationPlanNotificationChannel"
T0 = int(datetime(2025, 6, 12, 7, 42, tzinfo=timezone.utc).timestamp())
CASES = (
    ("neu", "Neues E-Rezept", "Sie haben ein neues E-Rezept erhalten.",
     "Neues E-Rezept erhalten"),
    ("angenommen", "Die Apotheke bearbeitet Ihr E-Rezept",
     "Die Apotheke hat Ihr E-Rezept angenommen und bearbeitet es.",
     "Apotheke bearbeitet das Rezept"),
    ("bereit", "E-Rezept bereitgestellt",
     "Ihr E-Rezept wurde von der Apotheke bereitgestellt.", "E-Rezept bereitgestellt"),
    ("abgelehnt", "E-Rezept von der Apotheke abgelehnt",
     "Die Apotheke hat Ihr E-Rezept abgelehnt.", "Apotheke hat das Rezept abgelehnt"),
    ("geloescht", "E-Rezept gelöscht", "Ein E-Rezept wurde gelöscht.", "E-Rezept gelöscht"),
    ("abgerufen", "Ihr E-Rezept wurde abgerufen",
     "Ihr E-Rezept wurde abgerufen.", "E-Rezept wurde abgerufen"),
)


class Loader(yaml.SafeLoader):
    pass


Loader.add_constructor("!input", lambda loader, n: {
    "nachricht": PHONE, "ziel": TARGET
}[loader.construct_scalar(n)])
BP = yaml.load((ROOT / "blueprints/automation/e_rezept.yaml").read_text("utf-8"), Loader=Loader)
CARDS = yaml.safe_load((ROOT / "dashboard/karte.yaml").read_text("utf-8"))["cards"]
ENV = ImmutableSandboxedEnvironment(undefined=StrictUndefined)
ENV.globals["as_timestamp"] = lambda t, default: t.timestamp() if t else default
ENV.filters["timestamp_custom"] = lambda t, fmt, local, default: datetime.fromtimestamp(
    t, ZoneInfo("Europe/Berlin") if local else timezone.utc
).strftime(fmt)
BIND, COMPUTE, CONDITION, WRITE = BP["actions"]
CALC = ENV.from_string(COMPUTE["variables"]["eintrag"])
GUARD = ENV.from_string(CONDITION["value_template"])
VALUE = ENV.from_string(WRITE["data"]["value"])
CARD = ENV.from_string(CARDS[0]["content"])


class States(dict):
    def __call__(self, entity):
        return self[entity].state if entity in self else "unknown"


def event(offset=0, title="Neues E-Rezept", body="Testtext", *,
          channel="fcm_push_channel", package=PACKAGE, delay=1):
    attrs = {"package": package, "channel_id": channel, "post_time": (T0 + offset) * 1000,
             "android.title": title, "android.text": body, "group_id": "TEST_GEHEIM"}
    return SimpleNamespace(state=body, attributes=attrs,
                           last_updated=datetime.fromtimestamp(T0 + offset + delay, timezone.utc))


class Memory:
    def __init__(self, initial=""):
        self.states = States({TARGET: SimpleNamespace(state=initial)})

    @property
    def raw(self):
        return self.states(TARGET)

    def send(self, state, manual=False):
        if manual:
            self.states[PHONE] = state
        args = {} if manual else {"trigger": SimpleNamespace(to_state=state)}
        raw = CALC.render(states=self.states, **BIND["variables"], **args)
        if GUARD.render(eintrag=raw) != "True":
            return False
        self.states[TARGET].state = VALUE.render(eintrag=raw)
        return True

    def card(self):
        return CARD.render(states=self.states)


class BlueprintTest(unittest.TestCase):
    def test_connections(self):
        self.assertEqual(BP["blueprint"]["domain"], "automation")
        self.assertEqual(set(BP["blueprint"]["input"]), {"nachricht", "ziel"})
        self.assertEqual(BP["triggers"], [{"trigger": "state", "entity_id": PHONE}])
        self.assertEqual(BP["mode"], "queued")
        self.assertEqual(BP["trace"]["stored_traces"], 0)
        self.assertEqual(WRITE["action"], "input_text.set_value")
        self.assertEqual(WRITE["target"]["entity_id"], TARGET)
        self.assertEqual(CARDS[1]["entities"][0]["url"], "app://" + PACKAGE)

    def test_all_statuses_by_title_body_and_fallback(self):
        for code, title, body, label in CASES:
            for field in ("android.title", "android.text", "state"):
                with self.subTest(code=code, field=field):
                    e = event(title=title if field == "android.title" else "")
                    if field == "android.text":
                        e.attributes[field] = body
                    if field == "state":
                        e.state = body
                        e.attributes.pop("android.text")
                    m = Memory()
                    self.assertTrue(m.send(e))
                    self.assertEqual(m.raw, f"{T0*1000}|{T0+1}|{code}|{T0*1000}")
                    self.assertIn(label, m.card())
                    self.assertIn("12.06.2025 · 09:42 Uhr", m.card())

    def test_first_reminder(self):
        m = Memory("unknown")
        self.assertTrue(m.send(event(channel=REMINDER)))
        self.assertTrue(m.raw.endswith("|leer|0"))
        self.assertIn("Noch keine Rezeptmeldung", m.card())
        self.assertIn("09:42:01 Uhr", m.card())

    def test_reminder_preserves_both_recipe_fields(self):
        m = Memory()
        m.send(event())
        m.send(event(3600, channel=REMINDER, delay=12))
        self.assertEqual(m.raw, f"{(T0+3600)*1000}|{T0+3612}|neu|{T0*1000}")
        self.assertIn("09:42 Uhr", m.card())
        self.assertIn("10:42:12 Uhr", m.card())

    def test_neutral_messages(self):
        m = Memory()
        m.send(event())
        for i, t in enumerate(("Neue Nachricht von der Apotheke", "Neue Apothekenrechnung",
                               "Neue Nachricht", "Unbekannt"), 1):
            self.assertTrue(m.send(event(i, t, "Sie haben kein neues E-Rezept erhalten.")))
            self.assertTrue(m.raw.endswith(f"|neu|{T0*1000}"))

    def test_only_the_selected_app(self):
        m = Memory()
        self.assertFalse(m.send(event(package="org.example")))
        self.assertEqual(m.raw, "")

    def test_wrong_channel_cannot_change_status(self):
        m = Memory()
        m.send(event())
        self.assertTrue(m.send(event(10, "E-Rezept gelöscht", channel=REMINDER)))
        self.assertTrue(m.raw.endswith(f"|neu|{T0*1000}"))

    def test_queued_event_uses_snapshot_not_newer_sensor_state(self):
        m = Memory()
        m.states[PHONE] = event(2, "E-Rezept gelöscht")
        m.send(event())
        self.assertEqual(m.raw, f"{T0*1000}|{T0+1}|neu|{T0*1000}")

    def test_duplicate_older_and_repeated_title(self):
        m = Memory()
        self.assertTrue(m.send(event()))
        self.assertFalse(m.send(event(delay=120)))
        self.assertFalse(m.send(event(-2, "E-Rezept gelöscht")))
        self.assertEqual(m.raw, f"{T0*1000}|{T0+1}|neu|{T0*1000}")
        self.assertTrue(m.send(event(90)))
        self.assertTrue(m.raw.endswith(f"|neu|{(T0+90)*1000}"))

    def test_replacement(self):
        m = Memory()
        m.send(event())
        self.assertTrue(m.send(event(20, "E-Rezept bereitgestellt")))
        self.assertIn("E-Rezept bereitgestellt", m.card())
        self.assertNotIn("Neues E-Rezept erhalten", m.card())

    def test_missing_channel_seconds_normalization(self):
        e = event(title="  NEUES E‑REZEPT  ")
        e.attributes.pop("channel_id")
        e.attributes["post_time"] = str(T0)
        m = Memory()
        self.assertTrue(m.send(e))
        self.assertTrue(m.raw.endswith(f"|neu|{T0*1000}"))

    def test_bad_timestamps(self):
        for stamp in ("broken", None, 0, -1, 123, (T0+100000)*1000):
            with self.subTest(stamp=stamp):
                e = event()
                e.attributes["post_time"] = stamp
                self.assertFalse(Memory().send(e))

    def test_sensor_unavailable(self):
        for s in (None, event(body="unknown"), event(body="unavailable")):
            self.assertFalse(Memory().send(s))

    def test_manual_run_and_restored_state(self):
        m = Memory()
        self.assertTrue(m.send(event(), manual=True))
        restored = Memory(m.raw)
        self.assertFalse(restored.send(event(delay=7200), manual=True))
        self.assertEqual(restored.raw, m.raw)
        self.assertTrue(restored.send(event(9000, channel=REMINDER)))
        self.assertIn("Neues E-Rezept erhalten", restored.card())

    def test_missing_helper(self):
        self.assertIn("Speicher nicht verfügbar", CARD.render(states=States()))
        self.assertFalse(Memory("unavailable").send(event()))
        self.assertIn("Noch kein Empfang", Memory().card())

    def test_privacy(self):
        m = Memory()
        m.send(event(body="<script>TEST_GEHEIM</script>"))
        m.send(event(10, "TEST_GEHEIM", "TEST_GEHEIM"))
        for secret in ("TEST_GEHEIM", "<script>", PACKAGE, PHONE, "group_id"):
            self.assertNotIn(secret, m.raw + m.card())
        self.assertLessEqual(len(m.raw), 64)
        self.assertNotIn("TEST_GEHEIM", Memory("1|2|TEST_GEHEIM|3").card())


if __name__ == "__main__":
    unittest.main()
