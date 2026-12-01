"""Learning event model: what counts as evidence, and of what.

Five distinct event types, deliberately separated — conflating them is how
mastery inflation happens. Only independent evidence counts toward
demonstrated mastery: viewing material and assisted practice are growth
activities, not proof. See docs/policy/human-learning-boundary.md.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

EVENT_TYPES = (
    "material_viewed",
    "assisted_practice",
    "independent_implementation",
    "delayed_recall",
    "demonstrated_mastery",
)

#: Events that may count as evidence of the learner's own understanding.
INDEPENDENT_EVIDENCE = frozenset({
    "independent_implementation",
    "delayed_recall",
    "demonstrated_mastery",
})

SCHEMA = """
CREATE TABLE IF NOT EXISTS learning_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    subject_ref TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    details TEXT
);
"""


def default_store_path() -> Path:
    return Path(".tmp") / "learning-events.sqlite3"


class EventStore:
    """Local sqlite event log — learner records never leave the machine."""

    def __init__(self, path=None):
        self.path = Path(path) if path else default_store_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.path))
        self.db.executescript(SCHEMA)

    def record(self, event_type: str, subject_ref: str, details: dict | None = None, occurred_at: str | None = None):
        if event_type not in EVENT_TYPES:
            raise ValueError(f"unknown event type: {event_type}")
        self.db.execute(
            "INSERT INTO learning_events (event_type, subject_ref, occurred_at, details) VALUES (?, ?, ?, ?)",
            (event_type, subject_ref, occurred_at or datetime.now(timezone.utc).isoformat(), json.dumps(details or {})),
        )
        self.db.commit()

    def events(self, subject_ref: str | None = None) -> list[dict]:
        query = "SELECT event_type, subject_ref, occurred_at, details FROM learning_events"
        args: tuple = ()
        if subject_ref:
            query += " WHERE subject_ref = ?"
            args = (subject_ref,)
        rows = self.db.execute(query + " ORDER BY occurred_at", args).fetchall()
        return [
            {"event_type": r[0], "subject_ref": r[1], "occurred_at": r[2], "details": json.loads(r[3])}
            for r in rows
        ]

    def close(self):
        self.db.close()
