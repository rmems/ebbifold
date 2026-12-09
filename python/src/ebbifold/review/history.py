"""Read existing private history without initializing or migrating its database."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path

from ebbifold.workspaces import ExerciseIndex


def review_history(path: Path, index: ExerciseIndex) -> list[dict]:
    if not path.exists():
        return []
    with closing(
        sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    ) as conn:
        conn.row_factory = sqlite3.Row
        tables = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        records = []
        for table in ("attempts", "archived_attempts"):
            if table in tables:
                for row in conn.execute(f"SELECT * FROM {table}"):
                    record = dict(row)
                    records.append(
                        {
                            "record": record,
                            "archived": table == "archived_attempts",
                            **index.location(
                                record["item_id"], record.get("concept_at_attempt")
                            ),
                        }
                    )
    return sorted(
        records,
        key=lambda entry: (
            entry["record"]["answered_at"],
            entry["record"]["attempt_id"],
        ),
    )


def lab_history(path: Path, index: ExerciseIndex) -> dict:
    record = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(record, dict) or not isinstance(record.get("exercise_id"), str):
        raise TypeError("local lab attempt needs a string exercise_id")
    return {"record": record, **index.location(record["exercise_id"])}
