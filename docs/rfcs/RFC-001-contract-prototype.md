# RFC-001 — In-process contract prototype

Status: draft; not normative or approved.
Owner: unassigned.

Preserve the foundation's [SPEC-001](../specs/SPEC-001-neb-ir.md) unchanged. The implementation in this PR is an experimental in-process representation, not a conforming implementation of the proposed JSON wire contract.

| Area | SPEC-001 draft | Prototype |
| --- | --- | --- |
| Version | string "0.1" | integer 1 |
| Budget | max_steps, max_tool_calls, timeout_ms | max_model_calls, max_tool_calls, timeout_seconds |
| Task capability field | capability_ids list | requested_capabilities tuple |
| Action identity | task_id | run_id |
| Arguments | JSON object | canonical JSON object text |
| State | pending and recovering included | created and verifying included; recovering absent |

Keep wire and in-process representations separate if useful, but define explicit conversion, units, schema versioning, unknown-field handling and migration before acceptance. Reconcile lifecycle and recovery through a dedicated specification.

Structural validation and unit tests only. Trusted identity, registry argument schemas, budgets, authorization, approval binding, durable events and effect reconciliation remain unimplemented. Do not use with sensitive workloads.

Exit gate: resolve discrepancies in a reviewed ADR; implement wire parsing and validation; run contract and integration tests; verify CI. No release or merge before evidence and review.
