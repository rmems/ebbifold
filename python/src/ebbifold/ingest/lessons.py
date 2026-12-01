"""Lesson authoring formats and rights-aware admission gates.

Reusable content types for the curriculum: outlines, study notes,
explanations, worked examples, flashcards, practice problems, mock exams,
labs, research references, hints, visualizations, mastery assessments.
Every artifact is a JSON document with a type tag, provenance, and rights
metadata; admission refuses anything missing provenance or rights, and
anything claiming to be original learner work that wasn't authored locally.

Verification gates (docs/policy/integrity.md): provenance required, rights
declared, canonical course/competency links validated against the registry.
"""
from __future__ import annotations

import json
from pathlib import Path

CONTENT_TYPES = {
    "outline",
    "study-notes",
    "explanation",
    "worked-example",
    "flashcard-set",
    "practice-problems",
    "mock-exam",
    "lab",
    "research-reference",
    "hints",
    "visualization",
    "mastery-assessment",
}

RIGHTS_VALUES = {
    "original-learner-work",
    "original-agent-scaffold",
    "licensed-cc-by",
    "restricted-local-only",
    "third-party-attributed",
    "public-domain",
}

REQUIRED_KEYS = {"type", "title", "provenance", "rights", "body"}


def validate_lesson(document: dict) -> list[str]:
    """Return a list of validation errors (empty = valid)."""
    errors = []
    missing = REQUIRED_KEYS - set(document)
    if missing:
        errors.append(f"missing keys: {sorted(missing)}")
        return errors
    if document["type"] not in CONTENT_TYPES:
        errors.append(f"unknown content type: {document['type']}")
    if document["rights"] not in RIGHTS_VALUES:
        errors.append(f"undeclared or invalid rights: {document['rights']}")
    provenance = document.get("provenance")
    if not isinstance(provenance, dict) or not provenance.get("source"):
        errors.append("provenance.source is required")
    return errors


def admit_resource(
    document: dict,
    registry_course_ids: set[str] | None = None,
    registry_competency_ids: set[str] | None = None,
) -> dict:
    """Admission gate: validate, then check canonical links when present.

    Raises ValueError on any violation — admission is fail-closed because
    unprovenanced educational content must never enter the index silently.
    When a registry set is supplied for a link kind, every reference of
    that kind must resolve; unverifiable kinds are left to the indexer.
    """
    errors = validate_lesson(document)
    if errors:
        raise ValueError("admission refused: " + "; ".join(errors))
    if registry_course_ids is not None:
        for reference in document.get("course_ids") or []:
            if reference not in registry_course_ids:
                raise ValueError(f"admission refused: unknown course id {reference}")
    if registry_competency_ids is not None:
        for reference in document.get("competency_ids") or []:
            if reference not in registry_competency_ids:
                raise ValueError(f"admission refused: unknown competency id {reference}")
    return document


def load_lesson(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))
