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
