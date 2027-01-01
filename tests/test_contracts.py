import unittest
from dataclasses import FrozenInstanceError

from neb.contracts import (
    ActionSpec, Budget, CapabilitySpec, Effect, RunSpec, RunState,
    TaskSpec, TransitionEvent, validate_transition,
)


class ContractTests(unittest.TestCase):
    def test_valid_task_and_run(self):
        task = TaskSpec("task-1", "Summarize", Budget(1, 0, 30), ("search",))
        self.assertEqual(RunSpec("run-1", task).task, task)
        with self.assertRaises(FrozenInstanceError):
            task.objective = "changed"

    def test_budget_rejects_invalid_values(self):
        for args in [(-1, 0, 1), (True, 0, 1), (1, 0, 0), (1, 1.5, 1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Budget(*args)

    def test_task_rejects_invalid_fields(self):
        budget = Budget(1, 1, 1)
        for args in [("", "ok", budget), ("t", " ", budget), ("t", "ok", None),
                     ("t", "ok", budget, ("a", "a")), ("t", "ok", budget, ["a"]),
                     ("t", "ok", budget, (), 2), ("t", "ok", budget, (), True)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                TaskSpec(*args)

    def test_run_rejects_invalid_task(self):
        with self.assertRaises(ValueError):
            RunSpec("r", None)

    def test_action_canonical_json(self):
        action = ActionSpec("a", "r", "search", '{"z": 1, "a": 2}')
        self.assertEqual(action.arguments_json, '{"a":2,"z":1}')

    def test_action_rejects_invalid_json(self):
        for payload in ("[]", "{", '{"x":NaN}', '{"x":1e999}', '{"x":1,"x":2}'):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                ActionSpec("a", "r", "search", payload)

    def test_capability_effect(self):
        self.assertEqual(CapabilitySpec("search", Effect.READ_ONLY).effect, Effect.READ_ONLY)
        with self.assertRaises(ValueError):
            CapabilitySpec("search", "read_only")

    def test_lifecycle_happy_path(self):
        states = [RunState.CREATED, RunState.RUNNING, RunState.WAITING_APPROVAL,
                  RunState.RUNNING, RunState.VERIFYING, RunState.SUCCEEDED]
        for sequence, (previous, target) in enumerate(zip(states, states[1:]), 1):
            self.assertEqual(TransitionEvent("r", sequence, previous, target).sequence, sequence)

    def test_success_requires_verifying_state(self):
        with self.assertRaises(ValueError):
            validate_transition(RunState.RUNNING, RunState.SUCCEEDED)

    def test_terminal_states_immutable(self):
        for terminal in (RunState.SUCCEEDED, RunState.FAILED, RunState.CANCELLED):
            for target in RunState:
                with self.subTest(terminal=terminal, target=target), self.assertRaises(ValueError):
                    validate_transition(terminal, target)

    def test_event_rejects_invalid_sequence(self):
        with self.assertRaises(ValueError):
            TransitionEvent("r", 0, RunState.CREATED, RunState.RUNNING)
