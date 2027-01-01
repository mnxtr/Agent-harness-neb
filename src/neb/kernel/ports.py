"""Trusted capability registration; model/tool content cannot register capabilities."""
from dataclasses import dataclass
from typing import Any, Callable

from neb.contracts import CapabilitySpec


@dataclass(frozen=True, slots=True)
class Capability:
    spec: CapabilitySpec
    validate: Callable[[dict[str, Any]], None]
    execute: Callable[[dict[str, Any]], Any]
    verify: Callable[[dict[str, Any], Any], bool]

    def __post_init__(self):
        if not isinstance(self.spec, CapabilitySpec) or not all(
            callable(fn) for fn in (self.validate, self.execute, self.verify)
        ):
            raise ValueError("invalid trusted capability registration")
