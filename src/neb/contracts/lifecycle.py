"""Pure lifecycle validation; the kernel will enforce evidence and persistence."""
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType

from .models import SCHEMA_VERSION, _identifier, _integer, _version


class RunState(StrEnum):
    CREATED = "created"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    VERIFYING = "verifying"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


_ALLOWED = MappingProxyType({
    RunState.CREATED: frozenset({RunState.RUNNING, RunState.FAILED, RunState.CANCELLED}),
    RunState.RUNNING: frozenset({RunState.WAITING_APPROVAL, RunState.VERIFYING, RunState.FAILED, RunState.CANCELLED}),
    RunState.WAITING_APPROVAL: frozenset({RunState.RUNNING, RunState.FAILED, RunState.CANCELLED}),
    RunState.VERIFYING: frozenset({RunState.SUCCEEDED, RunState.FAILED, RunState.CANCELLED}),
    RunState.SUCCEEDED: frozenset(),
    RunState.FAILED: frozenset(),
    RunState.CANCELLED: frozenset(),
})


def validate_transition(previous: RunState, target: RunState) -> None:
    if not isinstance(previous, RunState) or not isinstance(target, RunState):
        raise ValueError("invalid state")
    if target not in _ALLOWED[previous]:
        raise ValueError(f"invalid transition: {previous} -> {target}")


@dataclass(frozen=True, slots=True)
class TransitionEvent:
    run_id: str
    sequence: int
    previous: RunState
    target: RunState
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        _identifier(self.run_id)
        _integer(self.sequence, 1)
        _version(self.schema_version)
        validate_transition(self.previous, self.target)
