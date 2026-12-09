"""Run one learner-owned SQL lab from its language directory using Python 3.12+."""
import argparse
import json
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


def seed(connection):
    connection.executescript(SCHEMA.read_text(encoding="utf-8"))


def query_plan(connection, query):
    return " / ".join(row[3] for row in connection.execute("EXPLAIN QUERY PLAN " + query))


def check(connection, spec, answer):
    if not any(line.strip() and not line.lstrip().startswith("--") for line in answer.splitlines()):
        print("Unfinished. Write the task in starter.sql, then run check again.")
        return 2
    try:
        before = query_plan(connection, spec["plan"]) if "plan" in spec else None
        if spec.get("query", True):
            rows = connection.execute(answer).fetchall()
        else:
            connection.executescript(answer)
            rows = connection.execute(spec["observe"]).fetchall()
        observed = [list(row) for row in rows]
        expected = spec["rows"]
        if not spec.get("ordered"):
            observed, expected = sorted(observed, key=repr), sorted(expected, key=repr)
        if observed != expected:
            print("Check failed.", spec["feedback"], "Observed:", rows)
            return 1
        if "plan" in spec:
            after = query_plan(connection, spec["plan"])
            print("Before:", before, "\nAfter:", after)
            if after == before or "by_volts" not in after:
                print("The lookup still lacks the intended voltage index.")
                return 1
        for invalid in spec.get("reject", []):
            try:
                connection.execute(invalid)
            except sqlite3.IntegrityError:
                continue
            print("An invalid row was accepted.", spec["feedback"])
            return 1
        print("Focused check passed. Explain why the result follows from the rows and constraints.")
        return 0
    except sqlite3.Error as error:
        print(f"SQLite: {error}.", spec["feedback"])
        return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["reset", "fixture", "check"])
    args = parser.parse_args()
    if args.command == "reset":
        # This command replaces only the generated scratch DB beside the starter.
        target = Path(".attempts/practice.sqlite3")
        target.parent.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as scratch:
            temp = Path(scratch.name)
        with closing(sqlite3.connect(":memory:")) as source:
            seed(source)
            with closing(sqlite3.connect(temp)) as destination:
                source.backup(destination)
        temp.replace(target)
        print(target)
        return 0
    with closing(sqlite3.connect(":memory:")) as db:
        seed(db)
        spec = json.loads(Path("contract.json").read_text(encoding="utf-8"))
        if args.command == "fixture":
            assert db.execute("SELECT count(*) FROM station").fetchone() == (3,)
            assert db.execute("SELECT count(*) FROM reading").fetchone() == (4,)
            print("3 stations, 4 readings. Fixture ready. Learner work remains open.")
            return 0
        return check(db, spec, Path("starter.sql").read_text(encoding="utf-8"))


if __name__ == "__main__":
    raise SystemExit(main())
