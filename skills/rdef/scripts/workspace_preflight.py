#!/usr/bin/env python3
"""Read-only RDEF workspace inventory to prevent duplicate initialization and work."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

STATE_NAMES = ("PROJECT-STATE.json",)
RECORD_SUFFIXES = {".md", ".yaml", ".yml", ".json"}
SKIP_DIRS = {".git", ".hg", ".svn", ".agents", "node_modules", ".venv", "venv", "vendor", "dist", "build", "target", ".next", ".turbo", ".cache", "examples", "templates", "starter", "skills"}
ID_RE = re.compile(r"(?m)^id:\s*[\"']?([A-Z][A-Z0-9]*-[A-Z0-9-]+|R\d{3,})[\"']?\s*$")


def iter_records(root: Path):
    for current, directories, filenames in os.walk(root, topdown=True):
        directories[:] = sorted(name for name in directories if name not in SKIP_DIRS)
        base = Path(current)
        relative_dir = base.relative_to(root)
        parts = set(relative_dir.parts)
        if not parts.intersection({"docs", "experiments", "qualification", "releases", "records"}):
            continue
        for filename in sorted(filenames):
            path = base / filename
            if path.suffix.lower() not in RECORD_SUFFIXES:
                continue
            relative = path.relative_to(root)
            if path.suffix.lower() == ".md":
                try:
                    first = path.read_text(encoding="utf-8", errors="replace")[:4096]
                except OSError:
                    continue
                if not first.startswith("---\n"):
                    continue
                match = ID_RE.search(first.split("\n---\n", 1)[0])
            else:
                try:
                    text = path.read_text(encoding="utf-8", errors="replace")[:65536]
                except OSError:
                    continue
                match = ID_RE.search(text)
            if match:
                yield match.group(1), relative.as_posix()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", nargs="?", type=Path, default=Path.cwd(), help="Workspace root (default: current directory)")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()
    root = args.workspace.resolve()
    if not root.is_dir():
        print(f"Workspace is not a directory: {root}", file=sys.stderr)
        return 2

    state_paths = [p for p in (root / name for name in STATE_NAMES) if p.is_file()]
    project_markers = [name for name in ("AGENTS.md", "CONTEXT.md", "SECURITY.md") if (root / name).is_file()]
    skill_candidates = (
        ".agents/skills/rdef/SKILL.md", ".claude/skills/rdef/SKILL.md",
        ".cursor/skills/rdef/SKILL.md", ".github/skills/rdef/SKILL.md",
        ".codex/skills/rdef/SKILL.md", "skills/rdef/SKILL.md",
    )
    skill_installations = [relative for relative in skill_candidates if (root / relative).is_file()]
    records = sorted(iter_records(root))
    ids: dict[str, list[str]] = {}
    for record_id, path in records:
        ids.setdefault(record_id, []).append(path)
    duplicate_ids = {record_id: paths for record_id, paths in ids.items() if len(paths) > 1}

    states = []
    malformed_state = []
    missing_indexed_records = []
    indexed_id_mismatches = []
    duplicate_index_ids: dict[str, list[str]] = {}
    duplicate_index_paths: dict[str, list[str]] = {}
    for path in state_paths:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                malformed_state.append(path.relative_to(root).as_posix())
                continue
            entries = []
            for field in ("active_records", "records", "work_packages", "release_gates", "evidence"):
                candidate_entries = data.get(field, [])
                if isinstance(candidate_entries, list):
                    entries.extend(candidate_entries)
                elif candidate_entries is not None:
                    malformed_state.append(path.relative_to(root).as_posix())
            states.append({"path": path.relative_to(root).as_posix(), "project": data.get("project"), "version": data.get("version"), "active_records": len(entries), "release_decision": data.get("release_decision")})
            if entries:
                actual_by_path = {path: record_id for record_id, path in records}
                seen_index_ids: dict[str, list[str]] = {}
                seen_index_paths: dict[str, list[str]] = {}
                for entry in entries:
                    if not isinstance(entry, dict):
                        continue
                    record_path = entry.get("path") or entry.get("canonical_path")
                    record_id = entry.get("id")
                    if record_id:
                        seen_index_ids.setdefault(record_id, []).append(record_path or "<no path>")
                    if record_path:
                        seen_index_paths.setdefault(record_path, []).append(record_id or "<no id>")
                        indexed_path = (root / record_path).resolve()
                        try:
                            indexed_path.relative_to(root)
                        except ValueError:
                            indexed_id_mismatches.append({"id": record_id, "path": record_path, "reason": "path escapes workspace"})
                            continue
                        if not indexed_path.is_file():
                            missing_indexed_records.append({"id": record_id, "path": record_path})
                        else:
                            rel_path = indexed_path.relative_to(root).as_posix()
                            observed_id = actual_by_path.get(rel_path)
                            if observed_id and record_id and observed_id != record_id:
                                indexed_id_mismatches.append({"id": record_id, "path": record_path, "observed_id": observed_id})
                duplicate_index_ids.update({key: value for key, value in seen_index_ids.items() if len(value) > 1})
                duplicate_index_paths.update({key: value for key, value in seen_index_paths.items() if len(value) > 1})
        except (OSError, json.JSONDecodeError, AttributeError):
            malformed_state.append(path.relative_to(root).as_posix())

    project_initialized = bool(state_paths or records)
    initialized = project_initialized or bool(skill_installations)
    conflicts = bool(duplicate_ids or duplicate_index_ids or duplicate_index_paths or malformed_state or missing_indexed_records or indexed_id_mismatches)
    report = {
        "workspace": str(root),
        "status": "conflict" if conflicts else "initialized" if initialized else "uninitialized",
        "read_only": True,
        "state_files": states,
        "malformed_state_files": malformed_state,
        "project_markers": project_markers,
        "skill_installations": skill_installations,
        "project_initialized": project_initialized,
        "record_count": len(records),
        "records": [{"id": record_id, "path": path} for record_id, path in records],
        "duplicate_ids": duplicate_ids,
        "duplicate_index_ids": duplicate_index_ids,
        "duplicate_index_paths": duplicate_index_paths,
        "missing_indexed_records": missing_indexed_records,
        "indexed_id_mismatches": indexed_id_mismatches,
        "next_step": "Resolve malformed state, duplicate IDs, or state-to-record mismatches before changing records." if conflicts else "Reuse the existing state and records; add only missing work." if project_initialized else "RDEF is installed but this workspace has no project records/state; inspect existing project context and initialize only if the request requires it." if skill_installations else "Initialize RDEF only if this task requires it; create no unrelated records.",
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Workspace: {root}\nRDEF status: {report['status']}\nProject records initialized: {'yes' if project_initialized else 'no'}\nRDEF skill installed: {'yes' if skill_installations else 'no'}\nRead-only: yes\nState files: {len(states)}\nRecord files: {len(records)}")
        if project_markers:
            print("Project markers: " + ", ".join(project_markers))
        if skill_installations:
            print("RDEF skill installations: " + ", ".join(skill_installations))
        if malformed_state:
            print("Malformed state: " + ", ".join(malformed_state))
        if duplicate_ids:
            print("Duplicate IDs:")
            for record_id, paths in sorted(duplicate_ids.items()):
                print(f"  {record_id}: {', '.join(paths)}")
        if duplicate_index_ids:
            print("Duplicate IDs in state index: " + ", ".join(sorted(duplicate_index_ids)))
        if duplicate_index_paths:
            print("Duplicate paths in state index: " + ", ".join(sorted(duplicate_index_paths)))
        if missing_indexed_records:
            print(f"Missing indexed records: {len(missing_indexed_records)}")
        if indexed_id_mismatches:
            print(f"State-to-record ID/path mismatches: {len(indexed_id_mismatches)}")
        print("Next step: " + report["next_step"])
    return 1 if conflicts else 0


if __name__ == "__main__":
    raise SystemExit(main())
