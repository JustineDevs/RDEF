# Worked example: traceable feature delivery

Illustrative links only. Replace all IDs and paths with real records; this example contains no project-specific evidence.

## Record chain

1. `FV-001` records the user problem, intended outcome, constraints, and measurable goal.
2. `HYP-001` states a falsifiable assumption about that outcome; `RQ-001` defines the evidence needed to resolve an uncertainty.
3. `TR-001` compares technical approaches using dated sources and reports unknowns. `LR-001` is added only if a literature search is in scope.
4. `CR-001` evaluates a candidate; `SA-001` records source inspection at a pinned revision. Neither implies adoption.
5. `PDR-001` converts validated needs into acceptance criteria and failure scenarios. `SEC-001` captures trust boundaries and abuse cases.
6. `ADR-001` records the selected approach, alternatives, rationale, approval, and reversal conditions.
7. `WP-001` links prerequisites, owner, deliverable, risk, and verification. `DEBT-001` tracks known deferred risk separately.
8. `EXP-001` records a falsifiable test protocol before execution. `FE-001` records actual runs, raw artifacts, failures, and limits.
9. `R001` records the actual implementation revision and checks. `VS-001` and `MV-001` record scoped behavior and minimum outcome validation.
10. `QA-001` independently reviews integrated evidence. `RG-001` remains HOLD until every mandatory criterion and approval is satisfied.
11. `PUB-001` is created only when publication is in scope; each claim links to evidence and limitations.
12. `STATE-001` or `PROJECT-STATE.json` indexes current statuses, paths, blockers, gates, and the next action without replacing records.

## Evidence discipline

- Before a source, test, or artifact exists, mark it unknown, proposed, or not run.
- Link each observation to an exact source revision, path, command, environment, date, and artifact where applicable.
- Keep observations distinct from interpretation; record negative findings and failed attempts.
- Do not infer system qualification from a unit test or release authorization from a passing gate.
- If a referenced record is unavailable, state the blocker instead of inventing a link or result.
