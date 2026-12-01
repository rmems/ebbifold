"""PDF inspection for educational ingestion.

Local, configurable extraction of document structure: page counts, metadata,
embedded outlines (bookmarks), and text where the PDF actually contains a
text layer. The E078 zyBooks print exports are rasterized — text extraction
returns empty and callers must treat structure as page-level only. This
module reports exactly what it could verify and never fabricates a table
of contents.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from pypdf import PdfReader


@dataclass
class PdfStructure:
    path: str
    page_count: int
    title: str | None
    outline: list = field(default_factory=list)
    has_text_layer: bool = False
    extraction_notes: list = field(default_factory=list)


def inspect_pdf(path) -> PdfStructure:
    """Extract verifiable structure from a PDF without guessing."""
    path = Path(path)
    reader = PdfReader(str(path))
    meta = reader.metadata or {}
    title = meta.get("/Title") if hasattr(meta, "get") else None
    outline = []
    try:
        for entry in reader.outline or []:
            if isinstance(entry, list):
                continue  # nested levels flattened only when simple
            if hasattr(entry, "title"):
                outline.append(entry.title)
    except Exception as exc:  # malformed outlines are common in print exports
        outline = []
        outline_note = f"outline unreadable: {exc}"
    else:
        outline_note = None
    has_text = False
    if len(reader.pages):
        try:
            has_text = bool((reader.pages[0].extract_text() or "").strip())
        except Exception:
            has_text = False
    notes = []
    if outline_note:
        notes.append(outline_note)
    if not has_text:
        notes.append("no text layer on first page — rasterized or image-based; page-level provenance only")
    return PdfStructure(
        path=str(path),
        page_count=len(reader.pages),
        title=title or None,
        outline=outline,
        has_text_layer=has_text,
        extraction_notes=notes,
    )
