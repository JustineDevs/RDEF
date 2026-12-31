# Record catalog and lifecycle map

Use these families to select a template and canonical location. Paths are relative to the project root. A record may link across families; it must not merge claims that need independent evidence or approval.

| Family | ID | Canonical location | Purpose and required focus |
|---|---|---|---|
| Project state | STATE | `PROJECT-STATE.json` | Current phase, scope, active records, blockers, evidence, gates, and next action; index only |
| Vision | FV | `docs/vision/` | Problem, audience, outcomes, constraints, non-goals, measurable objectives |
| Hypothesis | HYP | `docs/research/hypotheses/` | Falsifiable assumption, rationale, test, evidence, decision impact |
| Research question | RQ | `docs/research/questions/` | Bounded question, importance, method, owner, closure condition |
| Technical research | TR | `docs/research/technical/` | Reproducible technical research, sources, comparisons, uncertainty |
| Market research | MR | `docs/research/market/` | Segment, job, alternatives, demand evidence, assumptions and sensitivity |
| Literature review | LR | `docs/research/literature/` | Search protocol, inclusion criteria, source register, synthesis and gaps |
| Candidate evaluation | CR | `docs/candidates/registry/` | Candidate identity, revision/license, weighted evidence-based evaluation, blockers |
| Source audit | SA | `docs/candidates/source-audits/` | Pinned source, architecture/data/control flow, security/license, adoption decision |
| Architecture decision | ADR | `docs/architecture/decisions/` | Context, constraints, options, decision authority, consequences, reversal triggers |
| Product/design record | PDR | `docs/product/design-records/` | Personas/journeys, requirements, accessibility, edge cases, MVP exclusions |
| Experiment protocol | EXP | `experiments/protocols/` | Hypothesis, baseline, variables, environment, metrics, exact reproducible procedure |
| Functional experiment | FE | `docs/experiments/functional/` | Actual execution, raw results, deviations, validity threats, conclusion |
| Minimum validation | MV | `docs/validation/minimum/` | Minimum observable product/system criteria and verification evidence |
| Validation scenario | VS | `docs/validation/scenarios/` | Preconditions, actions, expected/observed results, environment and artifacts |
| Work package | WP | `docs/planning/work-packages/` | Deliverables, owner, dependencies, acceptance, risk and ready next step |
| Engineering debt | DEBT | `docs/planning/engineering-debt/` | Debt evidence, impact, risk, owner, mitigation and retirement criterion |
| Security record | SEC | `docs/security/` | Assets, actors, trust boundaries, abuse cases, controls, residual risk |
| Implementation release | R | `docs/releases/` | Exact change, source revision, artifacts, tests, migration/rollback, limitations |
| Qualification report | QA | `qualification/` | Independent scope-matched evaluation, test matrix, evidence, failures and gaps |
| Release gate | RG | `qualification/release-gates/` | Mandatory criteria, evidence inputs, reviewer, decision and authorization boundary |
| Publication | PUB | `docs/publications/` | Audience, claim-to-evidence map, citations, ethics, reproducibility and publication state |

## Record lifecycle
Use the least-strong status supported by evidence. Typical progression is `identified → draft → proposed → ready → in_progress → implemented → verified → qualified → released`; not every family uses every state. `partial`, `blocked`, `hold`, `failed`, `unavailable`, `reconstructed`, and `superseded` express non-linear outcomes. Add evidence and a revision entry for every material transition.

A record is not complete merely because it exists. Its family-specific acceptance criteria must be met, links resolved or explicitly unavailable, and remaining limitations stated. Release decisions are controlled by mandatory gates, independent evidence review, and authorized human approval.

## Shared frontmatter contract

```yaml
---
id: "TR-001"
title: "<Tell me the record title.>"
record_type: technical_research
status: draft
provenance: conversation
evidence_class: E0
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
owner: unassigned
related_ids: []
canonical_path: "docs/research/technical/TR-001-example.md"
---
```

Use each family template for body sections and additional fields. Do not copy source-project names or unverifiable claims into examples. Keep IDs unique in the active project and validate links and state indexes before closing work.
