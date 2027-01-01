import json
import sqlite3
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from neb.adapters.mock_desktop import MockDesktop
from neb.contracts import ActionSpec, Budget, CapabilitySpec, Effect, RunSpec, RunState, TaskSpec
from neb.governance.policy import Policy
from neb.kernel.ports import Capability
from neb.kernel.runtime import Kernel
from neb.observability.journal import Journal


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.desktop = MockDesktop()
        self.journal = Journal()
        self.addCleanup(self.journal.close)
        self.grants = frozenset(("mock.read_text", "mock.set_text"))
        self.spec = RunSpec("run", TaskSpec("task", "synthetic goal", Budget(0, 4, 5),
                                            tuple(sorted(self.grants))))
        self.policy = Policy(self.grants, True)

    def action(self, capability="mock.set_text", payload='{"text":"hello"}', id="write", run="run"):
        return ActionSpec(id, run, capability, payload)

    def execute(self, actions, policy=None, verifier=lambda: True, capabilities=None, **kwargs):
        return Kernel(self.desktop.capabilities() if capabilities is None else capabilities,
                      self.policy if policy is None else policy,
                      self.journal).run(self.spec, tuple(actions), verifier, **kwargs)

    def test_happy_path_verified_and_replayed(self):
        result = self.execute([self.action(), self.action("mock.read_text", "{}", "read")],
                              verifier=lambda: self.desktop.text == "hello")
        self.assertEqual(result.state, RunState.SUCCEEDED)
        self.assertEqual((result.tool_calls, result.verified_actions), (2, 2))
        self.assertEqual(self.journal.replay("run"), RunState.SUCCEEDED)
        events = self.journal.events("run")
        self.assertEqual([e.kind for e in events],
                         ["transition", "intent", "result", "intent", "result", "transition", "transition"])
        self.assertEqual([e.sequence for e in events], list(range(1, 8)))

    def test_default_deny_and_no_effect(self):
        result = self.execute([self.action()], policy=Policy())
        self.assertEqual((result.reason, result.tool_calls, self.desktop.text), ("denied", 0, ""))

    def test_mutation_not_implicit(self):
        result = self.execute([self.action()], policy=Policy(self.grants))
        self.assertEqual(result.reason, "denied")
        self.assertEqual(self.desktop.text, "")

    def test_requested_capabilities_are_not_trusted_grants(self):
        result = self.execute([self.action()], policy=Policy(frozenset({"mock.read_text"}), True))
        self.assertEqual(result.reason, "denied")
        self.assertEqual(self.desktop.text, "")

    def test_trusted_grant_also_needs_task_scope(self):
        self.spec = RunSpec("run", TaskSpec("t", "goal", Budget(0, 2, 5), ("mock.read_text",)))
        self.assertEqual(self.execute([self.action()]).reason, "denied")

    def test_wrong_run_id(self):
        self.assertEqual(self.execute([self.action(run="other")]).reason, "denied")

    def test_unknown_capability(self):
        self.assertEqual(self.execute([self.action("unknown", "{}")]).reason, "denied")

    def test_bad_arguments(self):
        self.assertEqual(self.execute([self.action(payload='{"text":"a","extra":1}')]).reason,
                         "invalid_action")
        self.assertEqual(self.desktop.text, "")

    def test_payload_bound(self):
        self.assertEqual(self.execute([self.action(payload=json.dumps({"text": "x"*9000}))]).reason,
                         "invalid_action")

    def test_duplicate_action_not_repeated(self):
        result = self.execute([self.action(), self.action(payload='{"text":"changed"}')])
        self.assertEqual((result.reason, result.tool_calls, self.desktop.text), ("duplicate_action", 1, "hello"))

    def test_budget_intersection(self):
        policy = Policy(self.grants, True, max_tool_calls=1)
        result = self.execute([self.action(), self.action("mock.read_text", "{}", "read")], policy=policy)
        self.assertEqual((result.reason, result.tool_calls), ("budget_exhausted", 0))
        self.assertEqual(self.desktop.text, "")

    def test_task_budget(self):
        self.spec = RunSpec("run", TaskSpec("t", "goal", Budget(0, 0, 5), tuple(sorted(self.grants))))
        self.assertEqual(self.execute([self.action()]).reason, "budget_exhausted")

    def test_cancellation_before_dispatch(self):
        result = self.execute([self.action()], cancelled=lambda: True)
        self.assertEqual((result.state, result.tool_calls), (RunState.CANCELLED, 0))

    def test_deadline_before_dispatch(self):
        with patch("neb.kernel.runtime.monotonic", side_effect=[0.0, 10.0]):
            self.assertEqual(self.execute([self.action()]).reason, "deadline")

    def test_cancel_callback_error_fails_closed(self):
        def broken():
            raise RuntimeError("sensitive")
        self.assertEqual(self.execute([self.action()], cancelled=broken).reason, "internal_error")

    def test_failed_final_verification(self):
        result = self.execute([self.action()], verifier=lambda: False)
        self.assertEqual(result.state, RunState.FAILED)
        self.assertEqual(result.reason, "verification_failed")

    def test_action_verifier_requires_boolean_true(self):
        cap = Capability(CapabilitySpec("mock.set_text", Effect.MUTATING),
                         lambda _: None, lambda _: True, lambda *_: "truthy")
        self.assertEqual(self.execute([self.action()], capabilities=(cap,)).reason,
                         "verification_failed")

    def test_dispatch_unknown_outcome_stops_without_retry(self):
        called = []
        def boom(args):
            called.append(args)
            raise OSError("secret exception")
        cap = Capability(CapabilitySpec("mock.set_text", Effect.MUTATING),
                         lambda _: None, boom, lambda *_: True)
        result = self.execute([self.action()], capabilities=(cap,))
        self.assertEqual((result.reason, len(called)), ("dispatch_uncertain", 1))
        self.assertEqual(self.journal.replay("run"), RunState.FAILED)
        self.assertNotIn("secret exception", repr(self.journal.events("run")))

    def test_journal_omits_payload_and_objective(self):
        self.execute([self.action(payload='{"text":"private-payload"}')])
        rendered = repr(self.journal.events("run"))
        self.assertNotIn("private-payload", rendered)
        self.assertNotIn("synthetic goal", rendered)

    def test_duplicate_run_cannot_reexecute(self):
        self.execute([self.action()])
        with self.assertRaises(sqlite3.IntegrityError):
            self.execute([self.action(payload='{"text":"changed"}')])
        self.assertEqual(self.desktop.text, "hello")

    def test_durable_reopen_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "journal.sqlite")
            with Journal(path) as journal:
                result = Kernel(self.desktop.capabilities(), self.policy, journal).run(
                    self.spec, (self.action(),), lambda: self.desktop.text == "hello")
                self.assertEqual(result.state, RunState.SUCCEEDED)
            with Journal(path) as reopened:
                self.assertEqual(reopened.replay("run"), RunState.SUCCEEDED)
                self.assertEqual(len(reopened.events("run")), 5)

    def test_pending_intent_cannot_be_marked_success(self):
        self.journal.create("run")
        self.journal.transition("run", RunState.RUNNING, "start")
        self.journal.record("run", "intent", "dispatch")
        with self.assertRaises(ValueError):
            self.journal.transition("run", RunState.VERIFYING, "verify")
        with self.assertRaises(ValueError):
            self.journal.record("run", "intent", "dispatch")
        self.assertEqual(self.journal.replay("run"), RunState.RUNNING)

    def test_result_without_intent_rejected(self):
        self.journal.create("run")
        self.journal.transition("run", RunState.RUNNING, "start")
        with self.assertRaises(ValueError):
            self.journal.record("run", "result", "verified")

    def test_intent_write_failure_does_not_dispatch(self):
        with patch.object(self.journal, "record", side_effect=sqlite3.OperationalError("failed")):
            with self.assertRaises(sqlite3.OperationalError):
                self.execute([self.action()])
        self.assertEqual(self.desktop.text, "")
        self.assertEqual(self.journal.state("run"), RunState.RUNNING)

    def test_deadline_after_dispatch_retains_unreconciled_intent(self):
        with patch("neb.kernel.runtime.monotonic", side_effect=[0.0, 0.0, 0.0, 10.0]):
            result = self.execute([self.action()])
        self.assertEqual((result.reason, result.tool_calls, result.verified_actions),
                         ("deadline", 1, 0))
        self.assertEqual(self.journal.events("run")[-2].kind, "intent")
        self.assertEqual(self.journal.replay("run"), RunState.FAILED)

    def test_intent_written_before_dispatch(self):
        def dispatch(_):
            self.assertEqual(self.journal.events("run")[-1].kind, "intent")
            return True
        cap = Capability(CapabilitySpec("mock.set_text", Effect.MUTATING),
                         lambda _: None, dispatch, lambda *_: True)
        self.assertEqual(self.execute([self.action()], capabilities=(cap,)).state,
                         RunState.SUCCEEDED)


if __name__ == "__main__":
    unittest.main()
