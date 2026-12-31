---
name: rdef-qualification
description: Independently evaluate scoped integrated behavior and release gates using current reproducible evidence, explicit failures, and human authorization boundaries.
---
# Qualification
## Inputs
Read exact source/artifact identity, requirements, threat model, release record, standards, catalog, qualification and gate templates, prior runs, and environment constraints.
## Procedure
Set scope, platform/configuration, evaluator independence, preconditions, mandatory/negative criteria, and evidence inputs before testing. Run relevant functional, integration, security, performance, recovery, compatibility, and operational checks as applicable. Record exact commands, identity, outcomes, logs, and limitations. Distinguish passed, failed, skipped, blocked, timed out, and not run. Preserve failures; resume only against matching revision/environment.
## Outputs
QA report and RG decision with requirement/threat coverage and linked evidence. Release authorization remains a separate human decision.
## Acceptance gate
Every mandatory criterion has current, scope-matched evidence independently reviewed. Any critical failure, missing proof, scope mismatch, or unapproved risk holds promotion.
## Completion
Update state and report exact outcomes, blockers, residual risk, reviewer, approval boundary, and next action.
