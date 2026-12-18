"""Match known notifications without retaining any notification text."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from .const import PACKAGE, PUSH, REMINDER

# Match whole German titles or bodies only. The Android package alone
# cannot distinguish a prescription from a local medication reminder.
MESSAGES = {
    "neu": ("neues e-rezept", "sie haben ein neues e-rezept erhalten."),
    "angenommen": (
        "die apotheke bearbeitet ihr e-rezept",
        "die apotheke hat ihr e-rezept angenommen und bearbeitet es.",
    ),
    "bereit": (
        "e-rezept bereitgestellt",
        "ihr e-rezept wurde von der apotheke bereitgestellt.",
    ),
    "abgelehnt": (
        "e-rezept von der apotheke abgelehnt",
        "die apotheke hat ihr e-rezept abgelehnt.",
    ),
    "geloescht": ("e-rezept gelöscht", "ein e-rezept wurde gelöscht."),
    "abgerufen": (
        "ihr e-rezept wurde abgerufen",
        "ihr e-rezept wurde abgerufen.",
    ),
}
STATUSES = ("leer", *MESSAGES)
KINDS = ("keine", "rezept", "erinnerung", "apotheke", "rechnung", "sonstige")
MIN_MS = 1_000_000_000_000
MAX_MS = 253_402_300_799_000


def _text(value: object) -> str:
    if not isinstance(value, str):
        return ""
    return value.strip().casefold().replace("‑", "-").replace("‐", "-")


def _classify(state: str, attrs: Mapping[str, Any]) -> tuple[str, str | None]:
    channel = attrs.get("channel_id")
    title = _text(attrs.get("android.title"))
    if channel == REMINDER or (
        not channel and title in ("einnahmeerinnerung", "einnahmererinnerung")
    ):
        return "erinnerung", None
    if channel and channel != PUSH:
        return "sonstige", None
    body = _text(attrs.get("android.text") or state)
    for code, (expected_title, expected_body) in MESSAGES.items():
        if title == expected_title or body == expected_body:
            return "rezept", code
    if title == "neue nachricht von der apotheke":
        return "apotheke", None
    if title in ("neue apothekenrechnung", "ihre rechnung wurde aktualisiert"):
        return "rechnung", None
    return "sonstige", None


def _millis(value: object) -> int:
    if isinstance(value, str) and value.isascii() and value.isdigit() and len(value) <= 13:
        value = int(value)
    if type(value) is not int:
        return 0
    if 1_000_000_000 <= value < 10_000_000_000:
        value *= 1000
    return value if MIN_MS <= value <= MAX_MS else 0


@dataclass(frozen=True, slots=True)
class Snapshot:
    """One current record per phone. Timestamps are Unix milliseconds."""

    post_ms: int = 0
    received_ms: int = 0
    kind: str = "keine"
    status: str = "leer"
    prescription_ms: int = 0

    @classmethod
    def restore(cls, saved: object) -> "Snapshot":
        """Read only validated codes and timestamps, including after a restart."""
        if not isinstance(saved, dict):
            return cls()
        post = _millis(saved.get("post_ms"))
        received = _millis(saved.get("received_ms"))
        prescription = _millis(saved.get("prescription_ms"))
        status = saved.get("status")
        kind = saved.get("kind")
        if (
            not post
            or not received
            or post > received + 86_400_000
            or kind not in KINDS[1:]
            or status not in STATUSES
            or prescription > post
            or (status == "leer") != (prescription == 0)
            or (kind == "rezept") != (prescription == post)
        ):
            return cls()
        return cls(post, received, kind, status, prescription)

    def update(
        self, state: str, attrs: Mapping[str, Any], received: datetime
    ) -> "Snapshot":
        """Ignore duplicates, stale posts, wrong apps and unusable states."""
        if (
            state in ("unknown", "unavailable")
            or attrs.get("restored")
            or attrs.get("package") != PACKAGE
        ):
            return self
        post = _millis(attrs.get("post_time"))
        received_ms = int(received.timestamp() * 1000)
        if post <= self.post_ms or post > received_ms + 86_400_000:
            return self
        kind, status = _classify(state, attrs)
        return Snapshot(
            post,
            received_ms,
            kind,
            status or self.status,
            post if status else self.prescription_ms,
        )
