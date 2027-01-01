# SPEC-001 — NEB-IR v1 contract primitives

Status: draft; initial implementation awaiting review and test evidence.
Owner: unassigned
Version: 0.1.0
Date: 2027-01-01

## Goals
Provide immutable, validated in-process representations of task intent, resource ceilings, run identity, action proposals, capability metadata and lifecycle transition events. Use Python standard library only for this first increment. Wire serialization and JSON Schema are future work.

## Contracts

| Type | Fields |
| --- | --- |
| Budget | max_model_calls, max_tool_calls (nonnegative integers), timeout_seconds (positive integer) |
| TaskSpec | task_id, nonblank objective, budget, unique requested_capabilities tuple, schema_version |
| RunSpec | run_id, task, schema_version |
| CapabilitySpec | capability_id, effect (read_only or mutating), schema_version |
| ActionSpec | action_id, run_id, capability_id, arguments_json, schema_version |
| TransitionEvent | run_id, sequence (positive integer), previous, target, schema_version |

Identifiers are ASCII, 1–128 characters, first character alphanumeric; remaining characters may also include underscore, period, colon and hyphen. Versioned types accept integer schema_version=1 only. Action arguments are canonicalized JSON objects, with duplicate keys and nonfinite numbers rejected. Canonicalization is Python-specific, not a cross-language signing format.

## Lifecycle
created -> running, failed, cancelled
running -> waiting_approval, verifying, failed, cancelled
waiting_approval -> running, failed, cancelled
verifying -> succeeded, failed, cancelled
Terminal states have no outgoing transitions. Transition validity is structural only; verification evidence must be checked by the kernel. A positive event sequence is required; ordering, uniqueness and atomic state updates are persistence-layer responsibilities.

## Trust and non-goals
Task capability requests never imply authorization. Capability metadata must come from a trusted registry; model output cannot select its own effect classification. The runtime must enforce budgets, approval, identity, capability argument schemas, payload limits and isolation. No external effects are executed here. No security or crash-recovery guarantees are implemented.

## Acceptance
Unit tests cover valid contracts, malformed identifiers and budgets, unsupported versions, duplicate capabilities, immutable tasks, invalid JSON, invalid transitions and terminal-state immutability. CI and review are required before acceptance.

## Open work
Wire format and migration rules, tool input/output schemas, identity and policy context, event envelopes and durable ordering, verification receipts and resource accounting.
