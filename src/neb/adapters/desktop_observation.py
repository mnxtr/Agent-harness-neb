"""Read-only, foreground-scoped observation contracts (no desktop input actions)."""
from dataclasses import dataclass
from enum import StrEnum
from typing import Callable, Iterable

from neb.contracts import CapabilitySpec, Effect
from neb.kernel.ports import Capability


class ObservationDenied(RuntimeError):
    """Scope is absent, stale or inconsistent; do not return an observation."""


class Role(StrEnum):
    BUTTON = "Button"
    CHECKBOX = "CheckBox"
    COMBOBOX = "ComboBox"
    EDIT = "Edit"
    LIST = "List"
    LIST_ITEM = "ListItem"
    MENU = "Menu"
    MENU_ITEM = "MenuItem"
    PANE = "Pane"
    TAB = "Tab"
    TAB_ITEM = "TabItem"
    TEXT = "Text"
    TREE = "Tree"
    WINDOW = "Window"
    OTHER = "Other"


@dataclass(frozen=True, slots=True)
class WindowIdentity:
    hwnd: int
    pid: int
    process_created: int  # Windows FILETIME; distinguishes recycled process IDs

    def __post_init__(self):
        if any(type(v) is not int or v <= 0 for v in
               (self.hwnd, self.pid, self.process_created)):
            raise ValueError("invalid window identity")


@dataclass(frozen=True, slots=True)
class ControlMetadata:
    pid: int
    role: Role
    bounds: tuple[int, int, int, int]
    enabled: bool

    def __post_init__(self):
        if type(self.pid) is not int or self.pid <= 0 or not isinstance(self.role, Role):
            raise ValueError("invalid control metadata")
        if type(self.bounds) is not tuple or len(self.bounds) != 4 or any(
            type(v) is not int for v in self.bounds
        ):
            raise ValueError("invalid bounds")
        left, top, right, bottom = self.bounds
        if right < left or bottom < top or type(self.enabled) is not bool:
            raise ValueError("invalid control metadata")


@dataclass(frozen=True, slots=True)
class DesktopObservation:
    window: WindowIdentity
    controls: tuple[ControlMetadata, ...]
    truncated: bool


class ScopedObserver:
    """Trusted caller selects one window; model cannot change scope or budget."""

    def __init__(self, scope: WindowIdentity,
                 foreground: Callable[[], WindowIdentity | None],
                 children: Callable[[WindowIdentity], Iterable[ControlMetadata]],
                 max_controls: int = 32):
        if not isinstance(scope, WindowIdentity):
            raise ValueError("trusted window scope is required")
        if type(max_controls) is not int or not 1 <= max_controls <= 64:
            raise ValueError("max_controls must be between 1 and 64")
        self._scope = scope
        self._foreground = foreground
        self._children = children
        self._limit = max_controls

    def _check_scope(self):
        if self._foreground() != self._scope:
            raise ObservationDenied("foreground scope changed or unavailable")

    def observe(self) -> DesktopObservation:
        self._check_scope()
        collected = []
        # Extra item detects truncation. The provider itself may materialize results;
        # this is an output/iteration cap, not an OS-level execution timeout.
        stream = iter(self._children(self._scope))
        truncated = False
        for _ in range(self._limit + 1):
            self._check_scope()
            try:
                item = next(stream)
            except StopIteration:
                break
            self._check_scope()
            if not isinstance(item, ControlMetadata) or item.pid != self._scope.pid:
                raise ObservationDenied("child outside approved process or invalid")
            if len(collected) == self._limit:
                truncated = True
                break
            collected.append(item)
        self._check_scope()
        return DesktopObservation(self._scope, tuple(collected), truncated)

    def capability(self) -> Capability:
        def validate(args):
            if args:
                raise ValueError("desktop.observe takes no arguments")

        def verify(_, result):
            self._check_scope()
            return isinstance(result, DesktopObservation) and (
                result.window == self._scope and
                len(result.controls) <= self._limit and
                all(c.pid == self._scope.pid for c in result.controls)
            )

        return Capability(CapabilitySpec("desktop.observe", Effect.READ_ONLY),
                          validate, lambda _: self.observe(), verify)
