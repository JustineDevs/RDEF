from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/workspace_preflight.py"


def run_preflight(root: Path) -> tuple[int, dict]:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(root), "--json"],
        check=False,
        capture_output=True,
        text=True,
    )
    return result.returncode, json.loads(result.stdout)


class WorkspacePreflightTests(unittest.TestCase):
    def test_uninitialized_workspace_is_read_only_and_clear(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before = set(root.iterdir())
            code, report = run_preflight(root)
            self.assertEqual(code, 0)
            self.assertEqual(report["status"], "uninitialized")
            self.assertTrue(report["read_only"])
            self.assertEqual(set(root.iterdir()), before)

    def test_skill_installation_is_not_mistaken_for_project_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / ".agents/skills/rdef/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("---\nname: rdef\n---\n", encoding="utf-8")
            code, report = run_preflight(root)
            self.assertEqual(code, 0)
            self.assertEqual(report["status"], "initialized")
            self.assertFalse(report["project_initialized"])
            self.assertEqual(report["skill_installations"], [".agents/skills/rdef/SKILL.md"])

    def test_repository_source_tree_is_not_an_agent_install(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "skills/rdef/SKILL.md"
            source.parent.mkdir(parents=True)
            source.write_text("---\nname: rdef\n---\n", encoding="utf-8")
            code, report = run_preflight(root)
            self.assertEqual(code, 0)
            self.assertEqual(report["status"], "uninitialized")
            self.assertEqual(report["skill_installations"], [])

    def test_initialized_workspace_reuses_existing_record(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs/vision").mkdir(parents=True)
            record = root / "docs/vision/FV-001-problem.md"
            record.write_text('---\nid: "FV-001"\ntitle: "Vision"\n---\n', encoding="utf-8")
            state = {
                "version": 1,
                "project": "fixture",
                "phase": "vision",
                "release_decision": "HOLD",
                "next_action": "Continue existing work",
                "active_records": [{"id": "FV-001", "path": "docs/vision/FV-001-problem.md"}],
            }
            (root / "PROJECT-STATE.json").write_text(json.dumps(state), encoding="utf-8")
            code, report = run_preflight(root)
            self.assertEqual(code, 0)
            self.assertEqual(report["status"], "initialized")
            self.assertEqual(report["record_count"], 1)
            self.assertEqual(report["records"][0]["id"], "FV-001")
            self.assertEqual(report["missing_indexed_records"], [])

    def test_duplicate_record_ids_are_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in ("docs/vision", "docs/research/technical"):
                path = root / folder / "record.md"
                path.parent.mkdir(parents=True)
                path.write_text('---\nid: "FV-001"\ntitle: "Duplicate"\n---\n', encoding="utf-8")
            code, report = run_preflight(root)
            self.assertEqual(code, 1)
            self.assertEqual(report["status"], "conflict")
            self.assertIn("FV-001", report["duplicate_ids"])

    def test_duplicate_ids_in_state_index_are_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state = {
                "version": 1,
                "project": "fixture",
                "phase": "vision",
                "release_decision": "HOLD",
                "next_action": "Resolve duplicate index entry",
                "active_records": [
                    {"id": "FV-001", "path": "docs/vision/one.md"},
                    {"id": "FV-001", "path": "docs/vision/two.md"},
                ],
            }
            (root / "PROJECT-STATE.json").write_text(json.dumps(state), encoding="utf-8")
            code, report = run_preflight(root)
            self.assertEqual(code, 1)
            self.assertEqual(report["status"], "conflict")
            self.assertIn("FV-001", report["duplicate_index_ids"])

    def test_missing_indexed_record_is_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state = {
                "version": 1,
                "project": "fixture",
                "phase": "vision",
                "release_decision": "HOLD",
                "next_action": "Resolve stale index",
                "active_records": [{"id": "FV-001", "path": "docs/vision/missing.md"}],
            }
            (root / "PROJECT-STATE.json").write_text(json.dumps(state), encoding="utf-8")
            code, report = run_preflight(root)
            self.assertEqual(code, 1)
            self.assertEqual(report["status"], "conflict")
            self.assertEqual(report["missing_indexed_records"][0]["id"], "FV-001")


if __name__ == "__main__":
    unittest.main()
