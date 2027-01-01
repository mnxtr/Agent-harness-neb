"""Trusted, deny-by-default policy for the in-process synthetic prototype."""
from dataclasses import dataclass

from neb.contracts import ActionSpec, Budget, CapabilitySpec, Effect, RunSpec


@dataclass(frozen=True, slots=True)
class Policy:
    grants: frozenset[str] = frozenset()
    allow_mutation: bool = False
    max_tool_calls: int = 20
    timeout_seconds: int = 30

    def __post_init__(self):
        if type(self.grants) is not frozenset or any(
            not isinstance(value, str) for value in self.grants
        ):
            raise ValueError("grants must be a frozenset of strings")
        if type(self.allow_mutation) is not bool:
            raise ValueError("allow_mutation must be boolean")
        Budget(0, self.max_tool_calls, self.timeout_seconds)

    def authorize(self, run: RunSpec, action: ActionSpec, spec: CapabilitySpec) -> bool:
        return (
            action.run_id == run.run_id
            and action.capability_id == spec.capability_id
            and spec.capability_id in self.grants
            and spec.capability_id in run.task.requested_capabilities
            and (spec.effect is Effect.READ_ONLY or self.allow_mutation)
        )
