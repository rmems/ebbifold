# Open educational content

The [Calculus II corpus](calculus/README.md) contains the E078 study items. From `engine/`, run `uv run --locked python -m ebbifold.review.learning_cli --audit` to inspect its coverage. The [course registry](../docs/course-registry.md) connects practice to topics. Private source files, Knowt materials and learner records belong in their respective private workspaces.

The review CLI and API use the [synthetic scheduler fixtures](../engine/tests/fixtures/review-corpus/README.md)
by default. The daily study CLI and dashboard use the study route, and the
Calculus II learning CLI loads the E078 study corpus.

The repository [content license](../LICENSE-CONTENT.md) preserves inherited
credits and per-source terms.
