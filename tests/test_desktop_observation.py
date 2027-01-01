"""Cross-platform tests use fake desktop providers exclusively."""
import unittest
from unittest.mock import patch

from neb.adapters.desktop_observation import (
    ControlMetadata, DesktopObservation, ObservationDenied, Role, ScopedObserver, WindowIdentity,
)
from neb.adapters.windows_observation import WindowsUnavailable, foreground_identity, windows_observer
from neb.contracts import ActionSpec, Budget, RunSpec, RunState, TaskSpec
from neb.governance.policy import Policy
from neb.kernel.runtime import Kernel
from neb.observability.journal import Journal


SCOPE = WindowIdentity(100, 200, 300)
OTHER = WindowIdentity(101, 201, 301)


def control(pid=200):
    return ControlMetadata(pid, Role.BUTTON, (0, 0, 10, 10), True)


class DesktopObservationTests(unittest.TestCase):
    def test_scope_validates_types(self):
        for values in [(0, 1, 1), (1, -1, 1), (1, 1, True), (1, 1, 0)]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                WindowIdentity(*values)

    def test_control_metadata_contains_no_text(self):
        item = control()
        self.assertEqual(item.role, Role.BUTTON)
        for prop in ("name", "text", "value", "title"):
            self.assertFalse(hasattr(item, prop))

    def test_geometry_validation(self):
        for bounds in [(1, 0, 0, 10), (0, 0, 1, False), (0, 2, 1, 1), (0, 0, 1)]:
            with self.subTest(bounds=bounds), self.assertRaises(ValueError):
                ControlMetadata(200, Role.BUTTON, bounds, True)

    def test_scope_mismatch_does_not_call_provider(self):
        calls = []
        agent = ScopedObserver(SCOPE, lambda: OTHER, lambda scope: calls.append(scope))
        with self.assertRaises(ObservationDenied):
            agent.observe()
        self.assertEqual(calls, [])

    def test_no_foreground_does_not_call_provider(self):
        agent = ScopedObserver(SCOPE, lambda: None, lambda scope: self.fail("provider called"))
        with self.assertRaises(ObservationDenied):
            agent.observe()

    def test_pid_reuse_denied_by_creation_time(self):
        agent = ScopedObserver(SCOPE, lambda: WindowIdentity(100, 200, 999),
                               lambda scope: self.fail("provider called"))
        with self.assertRaises(ObservationDenied):
            agent.observe()

    def test_success_scope_and_control(self):
        calls = []
        def provider(scope):
            calls.append(scope)
            yield control()
        result = ScopedObserver(SCOPE, lambda: SCOPE, provider).observe()
        self.assertEqual(result, DesktopObservation(SCOPE, (control(),), False))
        self.assertEqual(calls, [SCOPE])

    def test_foreign_process_child_rejects_observation(self):
        agent = ScopedObserver(SCOPE, lambda: SCOPE, lambda _: [control(), control(201)])
        with self.assertRaises(ObservationDenied):
            agent.observe()

    def test_focus_change_mid_iteration_rejects_observation(self):
        current = [SCOPE]
        def provider(_):
            yield control()
            current[0] = OTHER
            yield control()
        agent = ScopedObserver(SCOPE, lambda: current[0], provider)
        with self.assertRaises(ObservationDenied):
            agent.observe()

    def test_focus_change_after_empty_enumeration_rejects_observation(self):
        current = [SCOPE]
        def provider(_):
            current[0] = OTHER
            return []
        with self.assertRaises(ObservationDenied):
            ScopedObserver(SCOPE, lambda: current[0], provider).observe()

    def test_bounded_iteration(self):
        seen = []
        def provider(_):
            for i in range(1000):
                seen.append(i)
                yield control()
        result = ScopedObserver(SCOPE, lambda: SCOPE, provider, max_controls=3).observe()
        self.assertEqual(len(result.controls), 3)
        self.assertTrue(result.truncated)
        self.assertEqual(seen, [0, 1, 2, 3])

    def test_exact_limit_not_marked_truncated(self):
        result = ScopedObserver(SCOPE, lambda: SCOPE, lambda _: [control()],
                                max_controls=1).observe()
        self.assertFalse(result.truncated)

    def test_limit_cannot_expand(self):
        for limit in [0, -1, True, 65]:
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                ScopedObserver(SCOPE, lambda: SCOPE, lambda _: [], limit)

    def test_unstructured_child_denied(self):
        with self.assertRaises(ObservationDenied):
            ScopedObserver(SCOPE, lambda: SCOPE, lambda _: [{"name": "secret"}]).observe()

    def test_non_windows_fails_before_native_calls(self):
        with patch("neb.adapters.windows_observation.sys.platform", "linux"):
            with self.assertRaises(WindowsUnavailable):
                foreground_identity()
            with self.assertRaises(WindowsUnavailable):
                windows_observer(SCOPE)

    def test_kernel_grant_required_and_no_scope_override(self):
        calls = []
        def provider(_):
            calls.append(1)
            return [control()]
        observer = ScopedObserver(SCOPE, lambda: SCOPE, provider)
        for index, (policy, args, reason) in enumerate([
            (Policy(), "{}", "denied"),
            (Policy(frozenset({"desktop.observe"})), '{"hwnd":900}', "invalid_action"),
        ]):
            run = RunSpec(f"r{index}", TaskSpec("t", "observe", Budget(0, 1, 5),
                                               ("desktop.observe",)))
            with Journal() as journal:
                result = Kernel((observer.capability(),), policy, journal).run(
                    run, (ActionSpec("a", run.run_id, "desktop.observe", args),), lambda: True)
                self.assertEqual(result.reason, reason)
                self.assertEqual(result.tool_calls, 0)
        self.assertEqual(calls, [])

    def test_kernel_read_only_observation_verified(self):
        observer = ScopedObserver(SCOPE, lambda: SCOPE, lambda _: [control()])
        run = RunSpec("r", TaskSpec("t", "observe", Budget(0, 1, 5), ("desktop.observe",)))
        capability = observer.capability()
        with Journal() as journal:
            result = Kernel((capability,), Policy(frozenset({"desktop.observe"})),
                            journal).run(run, (ActionSpec("a", "r", "desktop.observe"),), lambda: True)
            self.assertEqual(result.state, RunState.SUCCEEDED)
            self.assertEqual(result.verified_actions, 1)
            self.assertNotIn("Button", repr(journal.events("r")))

    def test_forged_or_stale_result_refused(self):
        current = [SCOPE]
        observer = ScopedObserver(SCOPE, lambda: current[0], lambda _: [])
        cap = observer.capability()
        self.assertFalse(cap.verify({}, DesktopObservation(OTHER, (), False)))
        result = observer.observe()
        current[0] = OTHER
        with self.assertRaises(ObservationDenied):
            cap.verify({}, result)


if __name__ == "__main__":
    unittest.main()
