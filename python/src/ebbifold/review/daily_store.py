"""Private paper, warm-up and independent-check evidence beside the review scheduler."""

from __future__ import annotations

import json
import secrets
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from datetime import date, timedelta
from pathlib import Path

from .daily_items import COMPETENCY, VARIATIONS, warmups
from .store import _validate_store_path, default_store_path

RETEST_DAYS = (1, 7, 30)
LEARNER_ROLES = ("derivation", "implementation", "interpretation", "teach_back")

_SCHEMA = """
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS study_items (
    item_id TEXT PRIMARY KEY, competency_id TEXT NOT NULL, opened_on TEXT NOT NULL,
    exercise_id TEXT, day INTEGER CHECK(day IN (1,7,30)), retry_of TEXT REFERENCES study_items
);
CREATE TABLE IF NOT EXISTS study_responses (
    item_id TEXT PRIMARY KEY REFERENCES study_items, answered_on TEXT NOT NULL,
    answer TEXT NOT NULL, explanation TEXT NOT NULL, help TEXT NOT NULL,
    contributions TEXT NOT NULL, independent INTEGER NOT NULL, correct INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS study_retests (
    competency_id TEXT NOT NULL, day INTEGER NOT NULL CHECK(day IN (1,7,30)),
    baseline TEXT NOT NULL REFERENCES study_responses, due_on TEXT NOT NULL,
    PRIMARY KEY(competency_id, day)
);
CREATE TABLE IF NOT EXISTS study_paper (
    paper_id INTEGER PRIMARY KEY, topic_id TEXT NOT NULL, recorded_on TEXT NOT NULL,
    original_id INTEGER REFERENCES study_paper, error_note TEXT, notebook TEXT,
    filename TEXT, contents BLOB,
    CHECK((original_id IS NULL) = (error_note IS NULL)),
    CHECK(notebook IS NOT NULL OR contents IS NOT NULL)
);
CREATE TABLE IF NOT EXISTS study_warmups (
    study_date TEXT PRIMARY KEY, responses TEXT NOT NULL, help TEXT NOT NULL
);
COMMIT;
"""


def _text(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Supply {label}.")
    return value.strip()


def _contributions(
    help_used: str, agent_roles: list[str], learner_roles: list[str]
) -> dict:
    if (set(agent_roles) | set(learner_roles)) - set(LEARNER_ROLES):
        raise ValueError("Unknown contribution role.")
    if set(agent_roles) & set(learner_roles):
        raise ValueError("A role can have only one declared author.")
    helped = help_used.casefold() != "none"
    if agent_roles and not helped:
        raise ValueError("Describe the agent help used for this attempt.")
    # An answer and an explanation are required. Code and teach-back are
    # recorded only when the learner explicitly reports those contributions.
    owners = {key: "agent" for key in ("scaffold", "fixtures", "tests")}
    for role in LEARNER_ROLES:
        if role in agent_roles:
            owners[role] = "agent-created-or-edited"
        elif role in ("derivation", "interpretation") or role in learner_roles:
            owners[role] = "learner-with-help" if helped else "learner"
        else:
            owners[role] = "not-submitted"
    return owners


def _responses(conn: sqlite3.Connection, day: int) -> list[dict]:
    records = conn.execute(
        """SELECT i.item_id, i.exercise_id, i.retry_of, r.answered_on, r.help, r.independent, r.correct
           FROM study_items i JOIN study_responses r USING(item_id)
           WHERE i.competency_id=? AND i.day=? ORDER BY r.answered_on, r.rowid""",
        (COMPETENCY, day),
    )
    return [dict(row) for row in records]


def _status(attempts: list[dict], due: date, today: date) -> str:
    if any(row["independent"] for row in attempts):
        return "independently-completed"
    if attempts:
        return "assisted"
    if today > due:
        return "missed"
    return "due" if today == due else "pending"


def _plan(conn: sqlite3.Connection, today: date) -> list[dict]:
    result = []
    for slot in conn.execute(
        "SELECT * FROM study_retests WHERE competency_id=? ORDER BY day", (COMPETENCY,)
    ):
        due = date.fromisoformat(slot["due_on"])
        attempts = _responses(conn, slot["day"])
        status = _status(attempts, due, today)
        for record in attempts:
            record["timing"] = (
                "late" if record["answered_on"] > slot["due_on"] else "on-time"
            )
        result.append(
            {
                **dict(slot),
                "status": status,
                "overdue_for_independent_check": today > due
                and status != "independently-completed",
                "attempts": attempts,
            }
        )
    return result


def _retry(conn: sqlite3.Connection, parent: str, day: int | None) -> sqlite3.Row:
    previous = conn.execute(
        "SELECT i.* FROM study_items i JOIN study_responses USING(item_id) WHERE item_id=?",
        (parent,),
    ).fetchone()
    if not previous:
        raise ValueError("An assisted retry needs a previously submitted check.")
    if day is not None and day != previous["day"]:
        raise ValueError("The retry belongs to the original check's review day.")
    return previous


def _reserve(
    conn: sqlite3.Connection,
    today: date,
    day: int | None,
    retry_of: str | None,
    exercise_id: str | None,
) -> dict:
    existing = conn.execute(
        """SELECT i.item_id, i.exercise_id FROM study_items i LEFT JOIN study_responses r USING(item_id)
           WHERE i.competency_id=? AND i.day IS ? AND i.retry_of IS ? AND r.item_id IS NULL""",
        (COMPETENCY, day, retry_of),
    ).fetchone()
    if existing:
        if exercise_id is not None and exercise_id != existing["exercise_id"]:
            raise ValueError(
                "An open check already has a recorded implementation. Resume without --exercise."
            )
        return {**dict(existing), "resumed": True}
    used = {row[0] for row in conn.execute("SELECT item_id FROM study_items")}
    fresh = sorted(VARIATIONS.keys() - used)
    if not fresh:
        raise ValueError(
            "All variations have been issued. A new item collection is needed."
        )
    item_id = secrets.choice(fresh)
    conn.execute(
        "INSERT INTO study_items VALUES(?,?,?,?,?,?)",
        (item_id, COMPETENCY, today.isoformat(), exercise_id, day, retry_of),
    )
    return {"item_id": item_id, "exercise_id": exercise_id, "resumed": False}


def _open_response(
    conn: sqlite3.Connection, item_id: str, today: date, independent: bool
) -> sqlite3.Row:
    item = conn.execute(
        """SELECT i.* FROM study_items i LEFT JOIN study_responses r USING(item_id)
           WHERE i.item_id=? AND r.item_id IS NULL""",
        (item_id,),
    ).fetchone()
    if item is None:
        raise ValueError("Choose an open check. Submitted responses are permanent.")
    if today.isoformat() < item["opened_on"]:
        raise ValueError("An answer cannot predate its prompt.")
    if item["retry_of"] is not None and independent:
        raise ValueError("Describe the help received for this assisted retry.")
    return item


def _schedule(conn: sqlite3.Connection, item_id: str, today: date) -> None:
    slots = [
        (COMPETENCY, day, item_id, (today + timedelta(days=day)).isoformat())
        for day in RETEST_DAYS
    ]
    conn.executemany("INSERT OR IGNORE INTO study_retests VALUES(?,?,?,?)", slots)


class DailyStudy:
    def __init__(
        self, path: Path | None = None, clock: Callable[[], date] = date.today
    ):
        self.path = _validate_store_path(default_store_path() if path is None else path)
        self.clock = clock
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as conn:
            conn.executescript(_SCHEMA)

    @contextmanager
    def connection(self, *, write: bool = False) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.path)) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys=ON")
            with conn:
                if write:
                    conn.execute("BEGIN IMMEDIATE")
                yield conn

    def plan(self) -> list[dict]:
        with self.connection() as conn:
            return _plan(conn, self.clock())

    def start(
        self,
        *,
        day: int | None = None,
        retry_of: str | None = None,
        exercise_id: str | None = None,
    ) -> dict:
        today = self.clock()
        with self.connection(write=True) as conn:
            if retry_of is not None:
                previous = _retry(conn, retry_of, day)
                day = previous["day"]
                exercise_id = exercise_id or previous["exercise_id"]
            else:
                day = self._select_day(conn, today, day)
            item = _reserve(conn, today, day, retry_of, exercise_id)
        return {
            **item,
            "competency_id": COMPETENCY,
            "day": day,
            "retry_of": retry_of,
            "prompt": VARIATIONS[item["item_id"]].prompt,
        }

    @staticmethod
    def _select_day(
        conn: sqlite3.Connection, today: date, day: int | None
    ) -> int | None:
        slots = _plan(conn, today)
        if not slots and day is None:
            return None
        for slot in slots:
            if day is not None and slot["day"] != day:
                continue
            if (
                slot["due_on"] <= today.isoformat()
                and slot["status"] != "independently-completed"
            ):
                return slot["day"]
        raise ValueError(
            "No independent retest is due for that selection. Use the plan to see the dates."
        )

    def submit(
        self,
        item_id: str,
        *,
        answer: str,
        explanation: str,
        help_used: str,
        agent_roles: tuple[str, ...] = (),
        learner_roles: tuple[str, ...] = (),
    ) -> dict:
        answer = _text(answer, "an answer")
        explanation = _text(explanation, "your explanation")
        help_used = _text(help_used, "the actual help received, or 'none'")
        roles = _contributions(help_used, list(agent_roles), list(learner_roles))
        today = self.clock()
        independent = help_used.casefold() == "none"
        with self.connection(write=True) as conn:
            item = _open_response(conn, item_id, today, independent)
            feedback = VARIATIONS[item_id].feedback(answer)
            conn.execute(
                "INSERT INTO study_responses VALUES(?,?,?,?,?,?,?,?)",
                (
                    item_id,
                    today.isoformat(),
                    answer,
                    explanation,
                    help_used,
                    json.dumps(roles),
                    independent,
                    feedback["correct"],
                ),
            )
            if item["day"] is None and independent:
                _schedule(conn, item_id, today)
        # Only the committed response may unlock feedback.
        return {"item_id": item_id, "independent": independent, **feedback}

    def feedback(self, item_id: str, *, worked: bool = False) -> dict:
        with self.connection() as conn:
            row = conn.execute(
                "SELECT answer FROM study_responses WHERE item_id=?", (item_id,)
            ).fetchone()
        if row is None:
            raise ValueError("Submit your answer and explanation first.")
        return VARIATIONS[item_id].feedback(row["answer"], worked=worked)

    def save_paper(
        self,
        topic_id: str,
        *,
        notebook: str | None = None,
        file: Path | None = None,
        original_id: int | None = None,
        error_note: str | None = None,
    ) -> int:
        notebook = (
            _text(notebook, "a notebook locator") if notebook is not None else None
        )
        if notebook is None and file is None:
            raise ValueError("Supply a notebook page or select a local file.")
        if original_id is not None:
            error_note = _text(error_note, "a sentence explaining the error")
        elif error_note is not None:
            raise ValueError("Choose an original for this correction.")
        contents = file.read_bytes() if file is not None else None
        today = self.clock().isoformat()
        with self.connection(write=True) as conn:
            if original_id is not None:
                parent = conn.execute(
                    "SELECT * FROM study_paper WHERE paper_id=? AND original_id IS NULL",
                    (original_id,),
                ).fetchone()
                if (
                    not parent
                    or parent["topic_id"] != topic_id
                    or parent["recorded_on"] > today
                ):
                    raise ValueError("Choose an earlier original for this topic.")
            row = conn.execute(
                """INSERT INTO study_paper(topic_id,recorded_on,original_id,error_note,notebook,filename,contents)
                   VALUES(?,?,?,?,?,?,?)""",
                (
                    topic_id,
                    today,
                    original_id,
                    error_note,
                    notebook,
                    file.name if file is not None else None,
                    contents,
                ),
            )
            return row.lastrowid

    def papers(self, topic_id: str) -> list[dict]:
        with self.connection() as conn:
            rows = conn.execute(
                """SELECT paper_id, topic_id, recorded_on, original_id, error_note, notebook, filename
                   FROM study_paper WHERE topic_id=? ORDER BY recorded_on,paper_id""",
                (topic_id,),
            )
            return [dict(row) for row in rows]

    def export_paper(self, paper_id: int, destination: Path) -> None:
        with self.connection() as conn:
            row = conn.execute(
                "SELECT contents FROM study_paper WHERE paper_id=?", (paper_id,)
            ).fetchone()
        if not row or row["contents"] is None:
            raise ValueError("This entry has no file attachment.")
        with destination.open("xb") as output:
            output.write(row["contents"])

    def save_warmup(
        self, day: date, responses: list[tuple[str, str]], help_used: str
    ) -> None:
        help_used = _text(help_used, "the actual help received, or 'none'")
        items = warmups(day)
        if len(responses) != len(items):
            raise ValueError("Complete all three warm-up prompts.")
        for item, (answer, reason) in zip(items, responses, strict=True):
            _text(reason, "your prediction or reasoning")
            item.check(_text(answer, "your answer"))
        with self.connection(write=True) as conn:
            if conn.execute(
                "SELECT 1 FROM study_warmups WHERE study_date=?", (day.isoformat(),)
            ).fetchone():
                raise ValueError("Today's warm-up has already been submitted.")
            conn.execute(
                "INSERT INTO study_warmups VALUES(?,?,?)",
                (day.isoformat(), json.dumps(responses), help_used),
            )

    def warmup_feedback(self, day: date) -> list[dict]:
        with self.connection() as conn:
            row = conn.execute(
                "SELECT responses FROM study_warmups WHERE study_date=?",
                (day.isoformat(),),
            ).fetchone()
        if not row:
            raise ValueError(
                "Submit your answers and reasoning before revealing the warm-up checks."
            )
        return [
            {
                "kind": item.kind,
                "correct": item.check(answer),
                "check": item.expected,
                "next_action": item.next_action,
            }
            for item, (answer, _) in zip(
                warmups(day), json.loads(row["responses"]), strict=True
            )
        ]
