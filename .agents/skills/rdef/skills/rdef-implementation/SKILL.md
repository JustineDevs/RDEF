---
name: rdef-implementation
description: Deliver authorized incremental software changes tied to requirements, decisions, tests, and release evidence.
---
# Implementation
## Inputs
Read project instructions/security policy, context/state, linked requirements and ADRs, standards, catalog, and implementation template. Inspect canonical tree and existing changes before editing.
## Procedure
Choose the smallest coherent authorized milestone. Define acceptance and rollback before risky changes. Preserve compatibility and unrelated work. Implement and test; inspect diff, dependency/config changes, and secret exposure. Record exact source revision, changed paths, commands, environment, exit codes, artifacts, and failures. Obtain approval for external writes, deployment, destructive actions, credentials, or permission expansion.
## Outputs
Actual code/configuration, relevant tests, R record, linked WP/QA/RG updates, and changelog where the project maintains one.
## Acceptance gate
Acceptance checks pass for the stated scope or the work is explicitly partial/blocked; implementation claims name the tested boundary and limitations.
## Completion
Update state with real paths, evidence, blockers, and next action. Never claim a commit, deployment, test, or completion that did not occur.
