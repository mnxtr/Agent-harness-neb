"""Opt-in Windows foreground metadata provider; never reads titles, text or values."""
import ctypes
import sys
from ctypes import wintypes

from neb.adapters.desktop_observation import (
    ControlMetadata, ObservationDenied, Role, ScopedObserver, WindowIdentity,
)


class WindowsUnavailable(RuntimeError):
    pass


def foreground_identity() -> WindowIdentity | None:
    """Return only foreground HWND/PID/process creation time, or fail closed."""
    if sys.platform != "win32":
        raise WindowsUnavailable("Windows desktop observation requires Windows")
    user = ctypes.WinDLL("user32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    user.GetForegroundWindow.argtypes = []
    user.GetForegroundWindow.restype = wintypes.HWND
    user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user.GetWindowThreadProcessId.restype = wintypes.DWORD
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
    kernel.GetProcessTimes.restype = wintypes.BOOL
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    hwnd = user.GetForegroundWindow()
    if not hwnd:
        return None
    pid = wintypes.DWORD()
    if not user.GetWindowThreadProcessId(hwnd, ctypes.byref(pid)) or not pid.value:
        return None
    # Minimal process query right only; never read process memory or elevate.
    handle = kernel.OpenProcess(0x1000, False, pid.value)
    if not handle:
        return None
    try:
        created, exited, kern, usr = (wintypes.FILETIME() for _ in range(4))
        if not kernel.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                      ctypes.byref(kern), ctypes.byref(usr)):
            return None
        stamp = (created.dwHighDateTime << 32) | created.dwLowDateTime
        if not stamp:
            return None
        # Recheck handle/process after retrieving creation time.
        again = wintypes.DWORD()
        if user.GetForegroundWindow() != hwnd or not user.GetWindowThreadProcessId(
            hwnd, ctypes.byref(again)
        ) or again.value != pid.value:
            return None
        return WindowIdentity(int(hwnd), int(pid.value), int(stamp))
    finally:
        kernel.CloseHandle(handle)


def _uia_children(scope: WindowIdentity):
    """Enumerate immediate same-process UIA children, structural data only."""
    if sys.platform != "win32":
        raise WindowsUnavailable("UI Automation requires Windows")
    try:
        from pywinauto.uia_element_info import UIAElementInfo
    except ImportError as exc:
        raise WindowsUnavailable("Install the Windows optional dependency") from exc
    if foreground_identity() != scope:
        raise ObservationDenied("foreground scope changed")
    root = UIAElementInfo(scope.hwnd)
    if root.handle != scope.hwnd or root.process_id != scope.pid:
        raise ObservationDenied("UIA root does not match approved scope")
    for element in root.iter_children(process=scope.pid):
        if foreground_identity() != scope or element.process_id != scope.pid:
            raise ObservationDenied("UIA child scope changed")
        try:
            role = Role(element.control_type)
        except ValueError:
            role = Role.OTHER
        rect = element.rectangle
        yield ControlMetadata(scope.pid, role, (rect.left, rect.top, rect.right, rect.bottom),
                              bool(element.enabled))


def windows_observer(scope: WindowIdentity, max_controls: int = 32) -> ScopedObserver:
    """Create a one-window observer only after the trusted caller obtains consent."""
    if sys.platform != "win32":
        raise WindowsUnavailable("Windows desktop observation requires Windows")
    return ScopedObserver(scope, foreground_identity, _uia_children, max_controls)
