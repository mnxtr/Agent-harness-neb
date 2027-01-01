# RFC-002 — Synthetic runtime kernel
Version: 0.1.0 | Status: implemented prototype, review pending | Owner: unassigned
Source: stacked on Phase 01 contracts; those contracts remain experimental.

## Scope
Use the existing in-process NEB-IR, not the draft JSON wire format. The caller provides a finite action tuple, trusted capability registrations, policy, final verifier and optional cancellation callback. This is a scripted synthetic run; it is **not** a language-model planner or computer-use implementation. No real I/O capabilities, subprocesses, network or credentials are exposed. The mock editor stores text only in memory.

## Runtime invariants
- The effective capability set is the intersection of task requests, trusted grants and registry; unknown capabilities, mismatched run IDs and unauthorized mutation are denied.
- Each action validates arguments before dispatch; action IDs cannot be reused in a run. Tool calls and cooperative time limits are bounded by the smaller of task and trusted policy limits.
- The journal commits intent before dispatch and stores a verified result only after independent adapter verification. Errors/uncertain effects stop the run; no automated retry. Final success requires a separate trusted verifier.
- SQLite writes each transition and materialized state together, and replay validates transitions, sequence and intent/result pairing. Payloads, objectives, outputs and exception strings are not recorded. Run IDs are trusted opaque identifiers; do not put secrets into them.
- Cancellation/deadline checks occur at boundaries. Synchronous callbacks cannot be forcibly interrupted; cancellation after dispatch can leave an effect applied. No rollback is claimed.
- Storage failure raises and stops progress. An incomplete run cannot be resumed or automatically replayed; run ID reuse is rejected. The journal can detect unresolved intent but lacks action identity, reconciliation/resume, tamper resistance, and an external effect ledger.

## Threat model
Untrusted action tuples and arguments may request unauthorized capabilities, malformed arguments, duplicate actions, or excessive calls. The trusted caller and registered adapter/verifier implementations are inside the trust boundary and must not accept authority from untrusted content. This is not an OS sandbox, authentication or approval service. No real external adapter should be registered until resource isolation, per-resource scope, approval binding, durable operation identity and recovery semantics have been reviewed.

## Evidence
Local Python 3.12: baseline 12 tests plus 26 new runtime tests; all 38 pass. CLI synthetic two-action run succeeds; 7 journal events replay to succeeded. Compile check passes. Remote CI/Windows verification not yet run. Test cases include authorization, invalid arguments, duplicate IDs, budget, cancellation, deadline, uncertain outcome, failed verification, durable reopen, intent ordering and journal write failure.
