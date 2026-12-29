from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from ebbifold.review import api, cli
from ebbifold.review.store import AttemptInput, SQLiteReviewStore


def test_review_cli_and_api_locate_fixtures_from_engine_project(tmp_path, monkeypatch):
    monkeypatch.chdir(Path(__file__).resolve().parents[1])
    db = str(tmp_path / "entrypoints.sqlite3")
    args = cli.build_parser().parse_args(["--db", db, "--script", "A", "--size", "1"])
    assert cli.run(args) == 0
    with TestClient(api.create_app(db=db)) as client:
        assert client.get("/health").is_success
        assert client.post("/sessions").json()["current_item"]["item_id"]


def test_legacy_attempt_survives_reopen_and_cli_resume(tmp_path):
    db = tmp_path / "legacy.sqlite3"
    retired_content_root = str(tmp_path / "retired-bank")
    store = SQLiteReviewStore(db)
    session_id = store.create_session(retired_content_root)
    session_url = f"/sessions/{session_id}"
    legacy_id = "bank:synthetic-retired:example:v1"
    answered_at = datetime(2020, 1, 2, 3, 4, tzinfo=UTC)
    attempt_id = store.record_attempt(
        AttemptInput(
            session_id=session_id,
            item_id=legacy_id,
            selected_label="B",
            is_correct=False,
            answered_at=answered_at,
            time_to_answer_ms=275,
            difficulty_at_attempt="hard",
            concept_at_attempt="synthetic-retired-topic",
        )
    )
    legacy_attempt = {
        "attempt_id": attempt_id,
        "item_id": legacy_id,
        "selected_label": "B",
        "is_correct": False,
        "attempt_number": 1,
        "answered_at": answered_at.isoformat(),
        "time_to_answer_ms": 275,
        "difficulty_at_attempt": "hard",
        "concept_at_attempt": "synthetic-retired-topic",
    }

    with TestClient(api.create_app(db=db)) as client:
        session = client.get(session_url)
        assert session.status_code == 200
        assert session.json()["attempts"] == [legacy_attempt]
        assert session.json()["content_root"] == retired_content_root
        current = client.get(f"{session_url}/current")
        assert current.status_code == 200
        assert current.json()["item"]["item_id"] != legacy_id
        stale = client.post(
            f"{session_url}/answers", json={"item_id": legacy_id, "selected_label": "B"}
        )
        assert stale.status_code == 409

    args = cli.build_parser().parse_args(
        ["--db", str(db), "--session", session_id, "--script", "A", "--size", "1"]
    )
    assert cli.run(args) == 0

    with TestClient(api.create_app(db=db)) as client:
        reopened = client.get(session_url)
        assert reopened.status_code == 200
        state = reopened.json()
        assert state["content_root"] == retired_content_root
        assert state["attempt_count"] == 2
        original, new = state["attempts"]
        assert original == legacy_attempt
        assert new["attempt_id"] != attempt_id
        assert new["item_id"] != legacy_id
