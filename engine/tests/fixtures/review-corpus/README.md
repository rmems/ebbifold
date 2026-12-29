# Synthetic review corpus

These fixtures exercise scheduling and provenance. All 34 JSON files are
synthetic.

Run `uv run --locked --project engine pytest engine/tests/test_corpus.py`
from the repository root to exercise the admission suite.

See the [content license](../../../../LICENSE-CONTENT.md) for rights and
attribution.

## Source labels

The [generator](../../../../scripts/generate_synthetic_corpus.py) writes the
fixture questions and cards. Its `PASSAGES` strings populate the `quote`
fields in [the question-bank registry](open-content/question-bank/sources.json).
Each entry uses the locator `synthetic`. The OpenStax title and URL identify
the reference. The passage strings are summaries written in the generator.
The module registries identify Ebbifold synthetic
mathematics notes.

Saved attempts refer to questions by stable item ID. The compatibility
bank's release fingerprints also include the `publicUsmle` provenance
envelope and legacy logical source paths. The current bank files live under
`open-content/question-bank/` within this fixture directory.

## Entry points

From the repository root, use the commands below to see the demo options.
Pass `--db` with a disposable SQLite path when exercising the demo. Both
commands load this fixture bank from the source checkout by default.
A wheel-only installation needs `--content` pointing to a compatible source
checkout or to `<bundle>/open-content`. For a standalone bundle, put the review
schemas in `<bundle>/schemas/` beside `open-content/`. Keep the `open-content`
directory name because release fingerprints depend on the logical source paths.

```sh
uv run --locked --project engine ebbifold-review --help
uv run --locked --project engine ebbifold-review-api --help
```

For daily practice, use `python -m ebbifold.study daily` in the engine
environment. The optional dashboard at `python -m ebbifold.dashboard.api`
opens that daily study route and its independent checks. For practice with the
E078 study corpus, use `python -m ebbifold.review.learning_cli`.

## Resuming older demo sessions

Use the original database and session ID with the CLI's `--db` and `--session`
options. The API's `GET /sessions/{session_id}` reports non-archived attempts
with their stored item IDs, including item IDs absent from the loaded bank.
When reopening an older database, the store archives extra rows for the same
session and item. The saved content root remains
part of the session record. Resuming selects questions
from the bank loaded by the current invocation. An absent item stays readable
as an attempt record, but its original question text cannot be reconstructed
or presented for another answer from that bank.
