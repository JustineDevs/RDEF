<div align="center">
  <h1>Research-Driven Engineering Framework</h1>
  <p><strong>Traceable engineering from vision and research through implementation, validation, and release.</strong></p>
  <p>
    [![skills.sh](https://skills.sh/b/justinedevs/rdef)](https://skills.sh/justinedevs/rdef)
  </p>
</div>

A portable framework for traceable software and systems work. It combines AI-agent procedures with durable human-readable records, scoped evidence, and explicit authority boundaries.

## Start a project

Copy `starter/` into a project root. Replace starter prompts with confirmed context and constraints; do not overwrite existing records. Read `starter/AGENTS.md`, `starter/SECURITY.md`, `starter/CONTEXT.md`, and `starter/PROJECT-STATE.json`. Use `rdef-orchestrator` for broad requests or a specialist skill for focused work. Skills do not grant tools, credentials, network access, or execution authority.

## Framework map

- `references/standards.md` defines evidence, provenance, identifiers, lifecycle, authority, and quality rules.
- `templates/record-catalog.md` maps record families to purposes, ID prefixes, and canonical locations.
- `templates/` contains family-specific records; `skills/` provides procedures and acceptance checks.
- `starter/` contains project state, governance, context, roadmap, and canonical record directories.
- `examples/` contains conversational YAML structures and a linked traceability walkthrough. Examples are illustrative, not evidence.
- `schemas/` defines JSON Schema contracts for shared record metadata, project state, and indexed records.
- `scripts/validate.py` checks framework structure and project-state indexes without third-party Python dependencies.

## Record workflow

Create one durable record per material claim, decision, experiment, implementation milestone, or qualification outcome. Use stable IDs, explicit scope and status, sourced evidence, limitations, cross-links, and revision history. Keep project state as an index rather than a substitute for records. Preserve failures and historical records; mark missing inputs explicitly. A release remains on hold until all mandatory gates pass and an authorized approver decides.

## Validation

Run `python3 scripts/validate.py` from this package to check manifests, templates, examples, schemas, and starter state. Run `python3 scripts/validate.py --project /path/to/project` to check a project's state index and referenced record paths. YAML syntax can also be checked with an available parser:

```bash
ruby -e 'require "yaml"; Dir.glob("examples/*.yaml").each { |f| YAML.parse_file(f) }'
```

Structural validation does not prove research quality, security, or product behavior.
