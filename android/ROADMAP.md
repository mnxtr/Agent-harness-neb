# NEB Android · From local review to a governed SDK

**Product decision** Give native app teams an embeddable action review component. Start with one in-app checklist write. A user can see what an agent proposes, decline it, or approve it once and inspect evidence. The sample app is the integration reference.

**Planning estimate** 12 weeks to a production decision with one Android engineer and one runtime engineer working in parallel, with independent review at release. Re-estimate after the server contract milestone. No release date is committed.

## Weeks 1–2 · Native proof | Android lead

- [x] Create the Java core and native sample. Run JVM checks on the local state machine.
- [ ] Pin a verified Gradle wrapper. Run core checks, lint and a debug build in CI. Install on API 26, 35 and a current device. Record build ID and test results.
- [ ] Automate the README scenarios. Cover rotation, large text, TalkBack and repeated taps. Ensure controls remain reachable under system bars.

Exit when all four scenarios pass on each target and no action occurs without an explicit decision. Keep adapters local until then.

## Weeks 3–4 · Shared contract | Runtime and Android

- [ ] Review ADR 001 against the Python foundation work. Agree on NEB-IR v1, task limits, typed errors, identity scope, expiry and cancellation semantics.
- [ ] Build a Python fake and Kotlin client against versioned fixtures. Include denied, expired, modified, cancelled, duplicated and unknown-version proposals.
- [ ] Run identical fixtures in both languages. Freeze v1 only after every expected transition agrees. Block integration on any mismatch.

## Weeks 5–6 · One connected workflow | Runtime lead

- [ ] Implement a sandbox kernel, authenticated endpoints, policy checks, operation ledger and independent receipt lookup. Start with one tool call per run and a 30-second execution deadline.
- [ ] Inject a disconnect after dispatch and before acknowledgment. Reconcile by operation ID. Demonstrate one effect per operation and no cross-workspace reads or writes.
- [ ] Introduce one server-side model behind a feature flag only after deterministic fixtures pass. Validate model proposals against the same schema. Keep provider keys off the phone.

Exit with an end-to-end trace from proposal to verified receipt, plus a trace of an unresolved outcome that never retries blindly.

## Weeks 7–8 · Recovery and embedding | Android lead

- [ ] Add a Kotlin repository, StateFlow and ViewModel. Store scoped run IDs and last-seen status in Room. Clear on sign-out. Use WorkManager only for deferred status refresh.
- [ ] Test process death before approval, after dispatch and after verification. Disable approval offline. Require renewed review after proposal changes.
- [ ] Integrate into a second Kotlin app with optional Compose UI. Time setup from a clean checkout. Target under 30 minutes with no core edits.

Exit when both hosts recover the same server state and neither replays a decision on resume.

## Weeks 9–10 · Internal pilot | Both leads

- [ ] Publish a versioned candidate to a private [Maven repository](https://developer.android.com/build/publish-library/upload-library). Verify a minified consumer build and previous-client compatibility.
- [ ] Pilot with synthetic data in two apps. Record version, outcome, latency and opaque correlation IDs only. Inspect logs for sensitive payloads and document retention and deletion.
- [ ] Run 1,000 scripted flows across the device matrix, including 100 disconnects. Require zero unauthorized or duplicate writes. Target p95 review rendering under 300 ms after payload receipt on the named reference device.

Exit with a signed-off test report. Treat any unauthorized effect, leaked payload or unexplained duplicate as a release blocker.

## Weeks 11–12 · Release decision | Release owner

- [ ] Resolve license and distribution rights, verify current Android and Play requirements, review privacy disclosures, dependencies and signing, and publish a migration guide. Keep distribution internal pending approval.
- [ ] Rehearse disabling the capability server-side, retaining read-only status and reconciling pending runs. Test the previous SDK against the current server.
- [ ] Expose the feature to 5%, 25%, then 100% of eligible pilot users. Require at least 24 hours and 100 runs per stage. Hold if sample size is insufficient. Pause for any policy breach, duplicate write, data exposure or over 1% unresolved runs after five minutes.

If a stop condition fires, the on-call runtime owner disables new writes, preserves evidence and reconciles outstanding operations. The Android owner disables the UI entry and pins the last compatible SDK for the next host build. Resume after root-cause review and a passing regression.

**Deferred** Always-on services, cross-app control, background execution of model actions, unbounded tool chains and local inference. Prioritize the next capability only after two host teams demonstrate a repeated need.
