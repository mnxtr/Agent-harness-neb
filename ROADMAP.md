# NEB development roadmap

Status: proposed sequencing; completion requires reviewed implementation and test evidence.

| Phase | Deliverable | Exit gate |
| --- | --- | --- |
| 00 | Foundation, CI, documentation, license | Green CI and approved foundation |
| 01 | Versioned NEB-IR, lifecycle, event and capability contracts | Validation and transition tests |
| 02 | Deterministic kernel and durable journal | Replay, cancellation and crash recovery tests |
| 03 | Capability gateway, authorization, budgets and isolation | Denial and side-effect reconciliation tests |
| 04 | Cognition and context adapters | Governed single-agent workflow |
| 05 | Scoped knowledge and memory | Scope, provenance and retention tests |
| 06 | Bounded delegation and orchestration | Parent budget and cancellation propagation |
| 07 | Verification and evaluation | Regression and adversarial evaluation gates |
| 08 | Reviewed adaptation | Baseline comparison and rollback |
| 09 | SDK, API and operational readiness | Reviewed release and recovery runbooks |

## Phase 00

- [x] Inspect failed CI checkout logs.
- [x] Configure head-SHA checkout and disable credential persistence.
- [ ] Verify new CI run and merge integration.
- [ ] Review foundation PR.
- [ ] Maintainer selects license.
- [ ] Agree lint/type-check policy.

## Phase 01

Start with pure, dependency-light contracts and tests; no external tool execution. Work may be reviewed in a stacked branch while foundation is pending, but cannot be released before foundation approval.

MEW comparison remains blocked until repository access and reuse terms are confirmed. No MEW code is incorporated.

## Phase 02 — synthetic kernel prototype (in review)
- Implemented experimentally: bounded scripted execution, trusted capability registry, deny-by-default grants, mock desktop adapter, per-action/final verification and SQLite metadata journal with state replay.
- Validated locally: 38 unit tests, synthetic CLI demo and Python compilation (Python 3.12).
- Still pending: review of RFC-001 and RFC-002, remote CI, normative wire contract, action-level durable identifiers, crash reconciliation/resume, hard timeouts and external adapter isolation.
- This extends the contracts branch only; do not merge or release ahead of its prerequisite PRs.

## Phase 03 — scoped desktop capability (prototype in review)
- Read-only Windows foreground identity and UIA structural observation scoped to a trusted window/process.
- Deny missing/stale scope and foreign children; no model-settable target, no live input actions.
- Verified locally on Linux: 56 unit tests (18 new), compilation, synthetic CLI.
- Prior push CI run 53176733364 failed at checkout; branch checkout plus exact event-SHA assertion and Linux/Windows matrix proposed in ADR-002. Remote verification pending.
- Still required: actual Windows interactive test, action-scoped approval, hard timeout, isolation, safe real mutation and side-effect reconciliation. See RFC-003. Full Phase 03 exit gate is not met.
