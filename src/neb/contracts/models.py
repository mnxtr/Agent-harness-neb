"""Proposed v1 in-process contracts; not an authorization boundary."""
from dataclasses import dataclass
from enum import StrEnum
import json
import re

SCHEMA_VERSION = 1


def _identifier(value: str) -> None:
    if not isinstance(value, str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", value) is None:
        raise ValueError("invalid identifier")


def _integer(value: int, minimum: int = 0) -> None:
    if type(value) is not int or value < minimum:
        raise ValueError(f"expected integer >= {minimum}")


def _version(value: int) -> None:
    _integer(value, 1)
    if value != SCHEMA_VERSION:
        raise ValueError("unsupported schema version")


def _reject_constant(value: str):
    raise ValueError(f"non-finite JSON constant: {value}")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


@dataclass(frozen=True, slots=True)
class Budget:
    max_model_calls: int
    max_tool_calls: int
    timeout_seconds: int

    def __post_init__(self):
        _integer(self.max_model_calls)
        _integer(self.max_tool_calls)
        _integer(self.timeout_seconds, 1)


@dataclass(frozen=True, slots=True)
class TaskSpec:
    task_id: str
    objective: str
    budget: Budget
    requested_capabilities: tuple[str, ...] = ()
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        _identifier(self.task_id)
        _version(self.schema_version)
        if not isinstance(self.objective, str) or not self.objective.strip():
            raise ValueError("objective is required")
        if not isinstance(self.budget, Budget):
            raise ValueError("budget is required")
        if type(self.requested_capabilities) is not tuple:
            raise ValueError("capabilities must be a tuple")
        for capability in self.requested_capabilities:
            _identifier(capability)
        if len(set(self.requested_capabilities)) != len(self.requested_capabilities):
            raise ValueError("duplicate capability")


@dataclass(frozen=True, slots=True)
class RunSpec:
    run_id: str
    task: TaskSpec
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        _identifier(self.run_id)
        _version(self.schema_version)
        if not isinstance(self.task, TaskSpec):
            raise ValueError("task is required")


class Effect(StrEnum):
    READ_ONLY = "read_only"
    MUTATING = "mutating"


@dataclass(frozen=True, slots=True)
class CapabilitySpec:
    capability_id: str
    effect: Effect
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        _identifier(self.capability_id)
        _version(self.schema_version)
        if not isinstance(self.effect, Effect):
            raise ValueError("invalid effect classification")


@dataclass(frozen=True, slots=True)
class ActionSpec:
    action_id: str
    run_id: str
    capability_id: str
    arguments_json: str = "{}"
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        for value in (self.action_id, self.run_id, self.capability_id):
            _identifier(value)
        _version(self.schema_version)
        if not isinstance(self.arguments_json, str):
            raise ValueError("arguments must be JSON text")
        try:
            parsed = json.loads(
                self.arguments_json,
                parse_constant=_reject_constant,
                object_pairs_hook=_unique_object,
            )
            if not isinstance(parsed, dict):
                raise ValueError("arguments must be a JSON object")
            canonical = json.dumps(
                parsed, sort_keys=True, separators=(",", ":"), allow_nan=False
            )
        except (ValueError, RecursionError) as exc:
            raise ValueError("invalid action arguments") from exc
        object.__setattr__(self, "arguments_json", canonical)
