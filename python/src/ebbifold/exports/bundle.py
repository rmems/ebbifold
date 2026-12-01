"""Educational export bundles — reproducible, attributed, approval-gated.

An export bundle collects Manim renders (with valid render manifests),
simulation artifacts, and lesson references into a staged directory with a
machine-readable attribution record. Nothing is ever published by the tool:
bundles are staged locally, and the publishable form is produced ONLY when
an explicit owner-approval file exists. The approval file must be written
by the owner — never by an agent.
"""
from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

APPROVAL_FILENAME = "OWNER-APPROVED.txt"


def validate_render_manifest(path) -> dict:
    """Render manifests from the studio are required for video exports."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    required = {"scene_module", "scene_class", "quality", "inputs", "output", "started_at", "finished_at", "manim_version"}
    missing = required - set(data)
    if missing:
        raise ValueError(f"render manifest missing keys: {sorted(missing)}")
    if data["finished_at"] is None:
        raise ValueError("render manifest never finalized — incomplete render")
    return data


def stage_bundle(staging_dir, artifacts: list[dict], bundle_name: str) -> dict:
    """Stage an export locally. artifacts: [{"path", "kind", "attribution", "provenance", "references"}].

    Every artifact must carry attribution and provenance; entries missing
    either are refused. Returns the bundle record (written to staging).
    """
    staging = Path(staging_dir) / bundle_name
    staging.mkdir(parents=True, exist_ok=True)
    names = [Path(a["path"]).name for a in artifacts]
    if len(names) != len(set(names)):
        raise ValueError("artifact filename collision — rename before staging")
    stale_approval = staging / APPROVAL_FILENAME
    if stale_approval.exists():
        stale_approval.unlink()  # restaging changes contents: prior approval is void
    record_entries = []
    for artifact in artifacts:
        if not artifact.get("attribution") or not artifact.get("provenance"):
            raise ValueError(f"artifact refused — attribution and provenance required: {artifact.get('path')}")
        source = Path(artifact["path"])
        if not source.exists():
            raise ValueError(f"artifact missing: {source}")
        if artifact.get("kind") == "manim-render":
            manifest_ref = (artifact.get("provenance") or {}).get("manifest")
            if not manifest_ref:
                raise ValueError("manim-render artifacts require provenance.manifest")
            manifest_path = Path(manifest_ref)
            if not manifest_path.is_absolute():
                manifest_path = source.parent / manifest_ref
            validate_render_manifest(manifest_path)
        destination = staging / source.name
        shutil.copy2(source, destination)
        record_entries.append({
            "file": source.name,
            "kind": artifact.get("kind", "artifact"),
            "attribution": artifact["attribution"],
            "provenance": artifact["provenance"],
            "references": artifact.get("references") or {},
        })
    record = {
        "bundle": bundle_name,
        "staged_at": datetime.now(timezone.utc).isoformat(),
        "artifacts": record_entries,
        "publishable": False,
    }
    (staging / "export-record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def finalize_for_publish(staging_dir, bundle_name: str) -> dict:
    """Produce the publishable bundle record — only with owner approval.

    The owner signals approval by writing OWNER-APPROVED.txt into the staged
    bundle directory themselves. Without it, this refuses: the export stays
    local. Approval by any automated process is a policy violation.
    """
    staging = Path(staging_dir) / bundle_name
    record_path = staging / "export-record.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    approval = staging / APPROVAL_FILENAME
    if not approval.exists():
        raise PermissionError(
            f"export stays local: write {APPROVAL_FILENAME} into {staging} yourself to approve publishing"
        )
    record["publishable"] = True
    record["approved_at"] = datetime.now(timezone.utc).isoformat()
    record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record
