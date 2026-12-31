#!/usr/bin/env python3
"""Validate the portable framework and, optionally, a project's state index."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PREFIXES = {
    "vision": "FV", "hypothesis": "HYP", "research_question": "RQ",
    "technical_research": "TR", "market_research": "MR",
    "literature_review": "LR", "candidate_evaluation": "CR",
    "source_audit": "SA", "architecture_decision": "ADR",
    "experiment_protocol": "EXP", "functional_experiment": "FE",
    "product_design": "PDR", "minimum_validation": "MV",
    "validation_scenario": "VS", "work_package": "WP",
    "engineering_debt": "DEBT", "security_assessment": "SEC",
    "implementation_release": "R", "qualification_report": "QA",
    "release_gate": "RG", "publication": "PUB",
    "continuation_checkpoint": "STATE", "master_plan": "WP",
}
REQUIRED_FRONTMATTER = {
    "id", "title", "record_type", "status", "provenance", "evidence_class",
    "created", "updated", "owner", "related_ids", "canonical_path",
}
ALLOWED_STATUS = {
    "identified", "draft", "proposed", "ready", "in_progress", "implemented",
    "verified", "qualified", "released", "partial", "blocked", "hold",
    "failed", "unavailable", "reconstructed", "superseded",
}
SKILL_TEMPLATES = {
    "rdef-architecture": "architecture.md",
    "rdef-continuation": "continuation.md",
    "rdef-experiment": "experiment.md",
    "rdef-implementation": "implementation.md",
    "rdef-market-research": "market-research.md",
    "rdef-master-plan": "master-plan.md",
    "rdef-product-design": "product-design.md",
    "rdef-publication": "publication.md",
    "rdef-qualification": "qualification.md",
    "rdef-research": "research.md",
    "rdef-security": "security.md",
    "rdef-source-audit": "source-audit.md",
    "rdef-vision": "vision.md",
}


def fail(message: str) -> None:
    raise ValueError(message)


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail(f"{path}: missing YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        fail(f"{path}: unterminated YAML frontmatter")
    result: dict[str, str] = {}
    for line_no, line in enumerate(text[4:end].splitlines(), 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.match(r"^([a-z][a-z0-9_]*):(?:\s+(.*))?$", line)
        if not match:
            fail(f"{path}:{line_no}: unsupported or malformed frontmatter field")
        key, value = match.group(1), (match.group(2) or "").strip()
        if key in result:
            fail(f"{path}:{line_no}: duplicate frontmatter key {key}")
        result[key] = value.strip('"\'')
    missing = REQUIRED_FRONTMATTER - result.keys()
    if missing:
        fail(f"{path}: missing frontmatter fields: {', '.join(sorted(missing))}")
    if result["status"] not in ALLOWED_STATUS:
        fail(f"{path}: unknown status {result['status']!r}")
    if result["evidence_class"] not in {f"E{i}" for i in range(7)}:
        fail(f"{path}: invalid evidence class")
    if result["provenance"] not in {"repository", "external", "historical", "conversation", "reconstructed", "unavailable"}:
        fail(f"{path}: invalid provenance")
    if not result["related_ids"].startswith("[") or not result["related_ids"].endswith("]"):
        fail(f"{path}: related_ids must be a YAML flow list")
    return result


def validate_state(path: Path, project_mode: bool) -> int:
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"Cannot read project state {path}: {exc}")
    expected = {"version", "project", "phase", "next_action", "release_decision"}
    missing = expected - state.keys()
    if missing:
        fail(f"{path}: missing required state fields: {', '.join(sorted(missing))}")
    if state["version"] != 1:
        fail(f"{path}: unsupported state version")
    if state["release_decision"] not in {"HOLD", "PASS"}:
        fail(f"{path}: release_decision must be HOLD or PASS")
    if not isinstance(state["next_action"], (str, dict)):
        fail(f"{path}: next_action must be a string or object")
    for key in ("work_packages", "blockers", "evidence"):
        if key in state and not isinstance(state[key], list):
            fail(f"{path}: {key} must be a list")
    project_root = path.parent
    for field in ("active_records", "records", "release_gates"):
        entries = state.get(field, [])
        if not isinstance(entries, list):
            fail(f"{path}: {field} must be a list")
        seen: set[str] = set()
        for entry in entries:
            if not isinstance(entry, dict):
                fail(f"{path}: entries in {field} must be objects")
            record_id = entry.get("id")
            if record_id:
                if record_id in seen:
                    fail(f"{path}: duplicate ID {record_id!r} in {field}")
                seen.add(record_id)
            record_path = entry.get("path") or entry.get("canonical_path")
            if project_mode and record_path:
                candidate = (project_root / record_path).resolve()
                try:
                    candidate.relative_to(project_root.resolve())
                except ValueError:
                    fail(f"{path}: record path escapes project root: {record_path}")
                if not candidate.is_file():
                    fail(f"{path}: referenced record does not exist: {record_path}")
    return len(state.get("active_records", state.get("records", [])))


def validate_installed_bundle(bundle_root: Path, project: Path | None) -> int:
    errors: list[str] = []
    required = (
        "SKILL.md", "references/standards.md", "templates/record-catalog.md",
        "examples/traceability.md", "schemas/project-state.schema.json",
        "schemas/record-index-entry.schema.json", "schemas/record-frontmatter.schema.json",
        "scripts/validate.py", "scripts/workspace_preflight.py", "tests/test_workspace_preflight.py", "skills.sh.json", "starter/PROJECT-STATE.json",
        "starter/AGENTS.md", "starter/SECURITY.md", "starter/CONTEXT.md", "starter/ROADMAP.md",
    )
    for relative in required:
        if not (bundle_root / relative).is_file():
            errors.append(f"Installed bundle is missing {relative}")
    for directory in ("templates", "examples", "schemas", "skills", "starter"):
        path = bundle_root / directory
        if not path.is_dir() or not any(path.iterdir()):
            errors.append(f"Installed bundle has no {directory}/ contents")
    if not (bundle_root / "skills.sh.json").is_file():
        errors.append("Installed bundle is missing registry visibility config")
    skill_files = sorted((bundle_root / "skills").glob("rdef-*/SKILL.md"))
    if len(skill_files) != 14:
        errors.append(f"Installed bundle must include 14 specialist references, found {len(skill_files)}")
    if not (bundle_root / "tests/test_workspace_preflight.py").is_file():
        errors.append("Installed bundle is missing workspace preflight tests")
    for schema in (bundle_root / "schemas").glob("*.json"):
        try:
            json.loads(schema.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"Invalid installed schema {schema}: {exc}")
    state_path = project / "PROJECT-STATE.json" if project else bundle_root / "starter/PROJECT-STATE.json"
    try:
        active_count = validate_state(state_path, bool(project))
    except (ValueError, OSError) as exc:
        errors.append(str(exc))
        active_count = 0
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: installed unified RDEF bundle, {len(skill_files)} internal specialist procedures, schemas, and project state ({active_count} indexed records)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Project root to validate")
    args = parser.parse_args()
    script_root = Path(__file__).resolve().parents[1]
    if (script_root / "SKILL.md").is_file() and (script_root / "references/standards.md").is_file():
        return validate_installed_bundle(script_root, args.project)
    package_root = script_root
    errors: list[str] = []
    skills = sorted((package_root / "skills").glob("*/SKILL.md"))
    for skill in skills:
        skill_name = skill.parent.name
        content = skill.read_text(encoding="utf-8")
        match = re.match(r"^---\nname: ([a-z0-9-]+)\ndescription: .+\n---\n", content)
        if not match or match.group(1) != skill_name:
            errors.append(f"{skill}: invalid skill manifest")
        if skill_name in SKILL_TEMPLATES and not (package_root / "templates" / SKILL_TEMPLATES[skill_name]).is_file():
            errors.append(f"{skill}: missing mapped template {SKILL_TEMPLATES[skill_name]}")
        for reference in re.findall(r"`\.\./\.\./(templates|references)/([^`]+)`", content):
            if not (package_root / reference[0] / reference[1]).is_file():
                errors.append(f"{skill}: dangling framework reference {reference[0]}/{reference[1]}")
    unified_root = package_root / "skills/rdef"
    internal_skills = sorted(unified_root.glob("skills/rdef-*/SKILL.md"))
    if len(skills) != 1 or not skills[0].is_relative_to(unified_root):
        errors.append(f"Expected one public unified skill, found {len(skills)}")
    if len(internal_skills) != 14:
        errors.append(f"Expected 14 internally bundled specialist procedures, found {len(internal_skills)}")
    config_path = package_root / "skills.sh.json"
    try:
        registry_config = json.loads(config_path.read_text(encoding="utf-8"))
        hidden = set(registry_config.get("hidden", []))
        specialist_slugs = {p.parent.name for p in internal_skills}
        if specialist_slugs != hidden:
            errors.append("skills.sh.json hidden slugs must exactly match the internally bundled specialist procedures")
        if "rdef" in hidden:
            errors.append("The unified rdef skill must remain visible")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"Invalid or missing skills.sh.json: {exc}")
    unified_required = [
        "SKILL.md", "references/standards.md", "templates/record-catalog.md",
        "examples/traceability.md", "schemas/project-state.schema.json",
        "schemas/record-index-entry.schema.json", "schemas/record-frontmatter.schema.json",
        "scripts/validate.py", "scripts/workspace_preflight.py", "tests/test_workspace_preflight.py", "starter/PROJECT-STATE.json", "starter/AGENTS.md",
        "starter/SECURITY.md", "starter/CONTEXT.md", "starter/ROADMAP.md", "skills.sh.json",
    ]
    for relative in unified_required:
        if not (unified_root / relative).is_file():
            errors.append(f"Unified RDEF skill is missing {relative}")
    for group in ("templates", "examples", "schemas", "skills", "starter"):
        group_path = unified_root / group
        if not group_path.is_dir() or not any(group_path.iterdir()):
            errors.append(f"Unified RDEF skill has no bundled {group}/ contents")
    bundle_pairs = [(source, unified_root / source.relative_to(package_root)) for source in (package_root / "references/standards.md", *sorted((package_root / "templates").glob("*.md")), *sorted((package_root / "examples").glob("*")), *sorted((package_root / "schemas").glob("*.json")), package_root / "scripts/validate.py", package_root / "scripts/workspace_preflight.py", package_root / "tests/test_workspace_preflight.py", package_root / "starter/AGENTS.md", package_root / "README.md")]
    for source in internal_skills:
        content = source.read_text(encoding="utf-8")
        name_match = re.match(r"^---\nname: ([a-z0-9-]+)\ndescription: .+\n---\n", content)
        if not name_match or name_match.group(1) != source.parent.name:
            errors.append(f"{source}: invalid internal specialist manifest")
    bundle_pairs.append((config_path, unified_root / "skills.sh.json"))
    for source, bundled in bundle_pairs:
        relative = source.relative_to(package_root)
        if not bundled.is_file():
            errors.append(f"Unified RDEF bundle missing canonical file {relative}")
        elif source.read_bytes() != bundled.read_bytes():
            errors.append(f"Unified RDEF bundle is out of sync: {relative}")

    templates = sorted(p for p in (package_root / "templates").glob("*.md") if p.name != "record-catalog.md")
    for template in templates:
        try:
            metadata = parse_frontmatter(template)
            expected_prefix = PREFIXES.get(metadata["record_type"])
            if not expected_prefix:
                fail(f"{template}: unknown record_type {metadata['record_type']!r}")
            if expected_prefix == "R":
                valid_id = re.fullmatch(r"R(?:\d{3,}|NNN)", metadata["id"]) is not None
            else:
                valid_id = metadata["id"].startswith(expected_prefix + "-")
            if not valid_id:
                fail(f"{template}: ID must use the {expected_prefix} family format")
            if template.name != "record-catalog.md" and not re.search(r"^## Revision history$", template.read_text(encoding="utf-8"), re.IGNORECASE | re.MULTILINE):
                fail(f"{template}: missing revision history section")
        except (ValueError, OSError) as exc:
            errors.append(str(exc))
    for schema_name in ("project-state.schema.json", "record-index-entry.schema.json", "record-frontmatter.schema.json"):
        schema_path = package_root / "schemas" / schema_name
        try:
            json.loads(schema_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"Invalid or missing schema {schema_path}: {exc}")
    catalog = package_root / "templates/record-catalog.md"
    if not catalog.is_file():
        errors.append("Missing templates/record-catalog.md")
    else:
        catalog_text = catalog.read_text(encoding="utf-8")
        if len(re.findall(r"^\| [^|]+ \| [A-Z]+ \|", catalog_text, re.MULTILINE)) < 20:
            errors.append("Record catalog does not enumerate expected record families")
        for template in templates:
            try:
                metadata = parse_frontmatter(template)
                prefix = PREFIXES[metadata["record_type"]]
                if not re.search(rf"^\| [^|]+ \| {re.escape(prefix)} \|", catalog_text, re.MULTILINE):
                    errors.append(f"{template}: record family {prefix} is missing from catalog")
            except (ValueError, KeyError):
                pass
    for relative in (
        "docs/vision", "docs/research/hypotheses", "docs/research/questions",
        "docs/research/technical", "docs/research/market", "docs/research/literature",
        "docs/candidates/registry", "docs/candidates/source-audits",
        "docs/architecture/decisions", "docs/product/design-records",
        "docs/experiments/functional", "docs/planning/work-packages",
        "docs/planning/engineering-debt", "docs/security", "docs/releases",
        "docs/publications", "docs/validation/minimum", "validation/scenarios",
        "experiments/protocols", "qualification", "qualification/release-gates",
    ):
        if not (package_root / "starter" / relative).is_dir():
            errors.append(f"Missing starter record directory: {relative}")

    state_path = (args.project / "PROJECT-STATE.json") if args.project else (package_root / "starter/PROJECT-STATE.json")
    try:
        active_count = validate_state(state_path, bool(args.project))
    except (ValueError, OSError) as exc:
        errors.append(str(exc))
        active_count = 0

    preflight_path = package_root / "scripts/workspace_preflight.py"
    if not preflight_path.is_file():
        errors.append("Missing scripts/workspace_preflight.py")
    if not (package_root / "tests/test_workspace_preflight.py").is_file():
        errors.append("Missing tests/test_workspace_preflight.py")
    unified_skill_text = (package_root / "skills/rdef/SKILL.md").read_text(encoding="utf-8")
    if "Mandatory first-lane workspace preflight" not in unified_skill_text or "read and reuse the existing state and records" not in unified_skill_text:
        errors.append("Unified RDEF skill must require preflight-first, idempotent workspace use")
    if "workspace_preflight.py" not in (package_root / "README.md").read_text(encoding="utf-8"):
        errors.append("README must document the workspace preflight")

    example_files = sorted((package_root / "examples").glob("*.yaml"))
    required_examples = {
        "project_state.yaml", "research_record.yaml", "decision_record.yaml",
        "experiment_protocol.yaml", "functional_experiment.yaml", "work_package.yaml",
        "qualification_gate.yaml", "release_gate.yaml", "continuation_plan.yaml",
        "continuation_checkpoint.yaml", "vision.yaml", "hypothesis.yaml",
        "research_question.yaml", "market_research.yaml", "literature_review.yaml",
        "candidate_evaluation.yaml", "source_audit.yaml", "product_design.yaml",
        "minimum_validation.yaml", "validation_scenario.yaml", "engineering_debt.yaml",
        "release_record.yaml", "publication.yaml", "master_plan.yaml", "security_assessment.yaml",
    }
    missing_examples = required_examples - {p.name for p in example_files}
    if missing_examples:
        errors.append(f"Missing YAML examples: {', '.join(sorted(missing_examples))}")
    for example in example_files:
        text = example.read_text(encoding="utf-8")
        if not text.strip() or "<Tell me" not in text and "<Give" not in text and "<Name" not in text:
            errors.append(f"{example}: expected conversational placeholders")

    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(skills)} public unified skill, {len(internal_skills)} internal procedures, {len(templates)} family templates, catalog, {len(example_files)} YAML examples, synchronized bundle, and project state ({active_count} indexed records)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
