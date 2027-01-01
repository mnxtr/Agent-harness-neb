"""Interactive Windows-only UIA smoke fixture. Inspects only its own test window."""
import ctypes
import json
import os
import sys
from ctypes import wintypes
from dataclasses import asdict

from neb.adapters.windows_observation import foreground_identity, windows_observer


def main():
    if sys.platform != "win32":
        raise SystemExit("This interactive fixture requires Windows")
    import tkinter as tk

    window = tk.Tk()
    window.title("Neb synthetic UIA fixture")
    window.geometry("420x180")
    status = tk.StringVar(value="Ready. Click Inspect when this window is active.")
    tk.Label(window, text="Synthetic desktop observation").pack(pady=12)

    def inspect():
        # Get the top-level HWND of this Tk fixture, never a user-specified app.
        user = ctypes.WinDLL("user32", use_last_error=True)
        user.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
        user.GetAncestor.restype = wintypes.HWND
        expected = user.GetAncestor(window.winfo_id(), 2)  # GA_ROOT
        scope = foreground_identity()
        if not scope or scope.hwnd != expected or scope.pid != os.getpid():
            status.set("Scope mismatch — no observation returned.")
            return
        try:
            result = windows_observer(scope, max_controls=16).observe()
        except Exception:
            status.set("Observation failed — check Windows UIA installation.")
            return
        print(json.dumps(asdict(result), indent=2))
        status.set(f"Observed {len(result.controls)} controls; see terminal.")

    tk.Button(window, text="Inspect this test window", command=inspect).pack(pady=8)
    tk.Label(window, textvariable=status, wraplength=390).pack()
    window.mainloop()


if __name__ == "__main__":
    main()
