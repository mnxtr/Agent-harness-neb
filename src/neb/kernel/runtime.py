"""Bounded, synchronous kernel for scripted synthetic actions.

The trusted caller supplies the policy, registered capabilities and final verifier.
An action list is untrusted; no action grants itself authority. Unknown outcomes
stop the run rather than silently retrying.
"""
from dataclasses import dataclass
import json
from time import monotonic
from types import MappingProxyType
from typing import Callable

from neb.contracts import ActionSpec, RunSpec, RunState
from neb.governance.policy import Policy
from neb.kernel.ports import Capability
from neb.observability.journal import Journal


@dataclass(frozen=True, slots=True)
class RunResult:
    state: RunState
    tool_calls: int
    verified_actions: int
    reason: str


class Kernel:
    def __init__(self, capabilities: tuple[Capability, ...], policy: Policy,
                 journal: Journal):
        table = {}
        for capability in capabilities:
            key = capability.spec.capability_id
            if key in table:
                raise ValueError("duplicate registered capability")
            table[key] = capability
        self._capabilities = MappingProxyType(table)
        self._policy = policy
        self._journal = journal

    def run(self, run: RunSpec, actions: tuple[ActionSpec, ...],
            final_verify: Callable[[], bool], *,
            cancelled: Callable[[], bool] = lambda: False) -> RunResult:
        if type(actions) is not tuple:
            raise ValueError("actions must be a finite tuple")
        self._journal.create(run.run_id)  # duplicate run ID fails, no replay of effects
        self._journal.transition(run.run_id, RunState.RUNNING, "start")
        deadline = monotonic() + min(run.task.budget.timeout_seconds,
                                     self._policy.timeout_seconds)
        budget = min(run.task.budget.max_tool_calls, self._policy.max_tool_calls)
        calls = verified = 0
        seen = set()

        def stop(state, reason):
            self._journal.transition(run.run_id, state, reason)
            return RunResult(state, calls, verified, reason)

        def interrupted():
            try:
                if cancelled():
                    return RunState.CANCELLED, "cancelled"
            except Exception:
                return RunState.FAILED, "internal_error"
            if monotonic() >= deadline:
                return RunState.FAILED, "deadline"
            return None

        # Check budget before consuming or dispatching a potentially oversized plan.
        if len(actions) > budget:
            return stop(RunState.FAILED, "budget_exhausted")
        for action in actions:
            if halted := interrupted():
                return stop(*halted)
            if not isinstance(action, ActionSpec) or len(action.arguments_json) > 8192:
                return stop(RunState.FAILED, "invalid_action")
            if action.action_id in seen:
                return stop(RunState.FAILED, "duplicate_action")
            seen.add(action.action_id)
            capability = self._capabilities.get(action.capability_id)
            if capability is None or not self._policy.authorize(run, action, capability.spec):
                return stop(RunState.FAILED, "denied")
            args = json.loads(action.arguments_json)
            try:
                capability.validate(args)
            except Exception:
                return stop(RunState.FAILED, "invalid_action")
            if halted := interrupted():
                return stop(*halted)
            # Journal intent is committed before calling the trusted adapter.
            self._journal.record(run.run_id, "intent", "dispatch")
            calls += 1
            try:
                result = capability.execute(args)
            except Exception:
                return stop(RunState.FAILED, "dispatch_uncertain")
            if halted := interrupted():
                return stop(*halted)
            try:
                passed = capability.verify(args, result) is True
            except Exception:
                passed = False
            if not passed:
                return stop(RunState.FAILED, "verification_failed")
            if halted := interrupted():
                return stop(*halted)
            self._journal.record(run.run_id, "result", "verified")
            verified += 1

        if halted := interrupted():
            return stop(*halted)
        self._journal.transition(run.run_id, RunState.VERIFYING, "verify")
        try:
            passed = final_verify() is True
        except Exception:
            passed = False
        if halted := interrupted():
            return stop(*halted)
        return stop(RunState.SUCCEEDED, "success") if passed else stop(
            RunState.FAILED, "verification_failed")
