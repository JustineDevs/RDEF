---
name: rdef-architecture
description: Select and document system architecture using requirements, evidence, threat boundaries, explicit alternatives, and reversible decisions.
---
# Architecture
## Inputs
Read context, state, security policy, requirements, linked research and source audits, `../../references/standards.md`, `../../templates/record-catalog.md`, and `../../templates/architecture.md`.
## Procedure
Define system boundaries, interfaces, data/control ownership, trust boundaries, deployment assumptions, quality attributes, failure/recovery paths, and observable acceptance. Compare feasible alternatives against explicit requirements; preserve unknowns. Record rationale, consequences, reversibility, migration, and reopening triggers. Obtain required approval before permission, cost, or irreversible scope changes.
## Outputs
ADR records, system/interface models, diagrams, and linked security/work/validation records.
## Acceptance gate
Critical choices have traceable evidence, stated assumptions, tradeoffs, failure handling, and an authorized decision or explicit PENDING status.
## Completion
Update state and report exact decisions, evidence, unresolved risks, and next action. Do not imply architecture is implemented or verified by documentation alone.
