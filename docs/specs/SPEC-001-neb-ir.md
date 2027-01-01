# SPEC-001 — NEB-IR v0.1

Status: proposed; not implemented or verified.
Owner: unassigned.

## Scope
Define a model-independent JSON task and action boundary. No model proposal grants authority.

## TaskSpec
Required fields: schema_version (literal "0.1"), task_id (nonempty opaque identifier), objective (nonempty string), capability_ids (unique list of nonempty strings), budget (object).
Budget requires max_steps, max_tool_calls and timeout_ms (positive integers). These are requested limits; the runtime must intersect them with trusted policy. Reject unknown fields and unsupported versions.

## ActionSpec
Required fields: schema_version, action_id, task_id, capability_id, arguments (JSON object). Arguments must additionally validate against the registered capability schema. Action identifiers are unique within a run; reuse with different payloads is rejected.

## Authority
Identity, granted capabilities, approvals and effective budgets are supplied by trusted runtime context, never inferred from TaskSpec or ActionSpec. Reject actions outside the task scope or effective grants. No dispatch before authorization and durable intent recording.

## Lifecycle
Proposed run states: pending, running, waiting_approval, recovering, succeeded, failed, cancelled. Terminal states are immutable. Recovery reconciles uncertain external effects before retry. State transitions and event schemas require a separate specification.

## Compatibility
Reject unsupported schema versions. No implicit migration. JSON serialization must reject nonfinite numbers and non-JSON values.

## Acceptance criteria
- Valid task and action round-trip through JSON.
- Missing, unknown and invalid fields are rejected.
- Invalid budget values and duplicate capability IDs are rejected.
- Unsupported schema versions are rejected.
- Action arguments are validated against capability contracts before dispatch.
- Task-supplied capabilities cannot expand trusted grants.

## Open decisions
Validation library, identifier format, event schema, approval binding, maximum payload sizes and migration policy require review.
