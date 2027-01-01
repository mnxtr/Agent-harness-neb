# RFC-003 — Scoped read-only desktop observation
Version: 0.1.0 | Status: implemented prototype, review pending | Owner: unassigned
Source: stacked on Phase 02 synthetic kernel.

## Goals
Begin the Phase 03 capability gateway with a single opt-in Windows observation capability. Model-originated actions cannot choose an arbitrary window, process or observation size. No real mouse, keyboard, screenshot, clipboard, file, network or mutation capability is introduced.

## Implementation
- A trusted caller supplies a single foreground window identity: native handle, process ID and process creation timestamp. The native foreground probe requires only process-query rights and no elevation.
- Before, during and after observation, the foreground scope must match. UIA root identity and immediate child process IDs must match. Foreign or malformed children cause failure, not a partial observation.
- The adapter returns bounded structural metadata: whitelisted role, process ID, bounding rectangle and enabled state. It does not deliberately read names, labels, text values, window titles or screenshots. Unknown roles map to Other. The observation is not persisted or sent to a model.
- The registered capability is read-only and takes no arguments. Existing caller grants and task requested capabilities must both permit desktop.observe; the trusted observer owns the scope and maximum output.
- The optional Windows extra uses pywinauto UIA. The cross-platform unit suite uses synthetic providers, and the interactive fixture checks its own window/pid before observing.

## Threat model and limitations
Foreground checks reduce accidental cross-window observation but do not create an OS sandbox. Focus can change and return between checks, and a window handle can be recycled within the same process. UIA providers and third-party libraries are within the trust boundary; they may internally query more than the fields explicitly requested. A provider can block; the cap bounds returned/iterated controls, not enumeration work or wall-clock time. No screenshots, OCR, protected fields, input injection, broad process discovery, background capture, real application mutations, approval or recovery/resume are enabled. Do not use sensitive or personal desktops yet. A separate reviewed design must add action-level scope, stale-state tokens, approval binding, process isolation, cancellation, and side-effect reconciliation before enabling real input.

## Manual acceptance test (Windows interactive VM)
1. Install the optional Windows extra in a controlled Windows VM: python -m pip install -e ".[windows]".
2. Run python examples/windows_observe.py.
3. Click the fixture's Inspect button. It should show either a structural result or a safe failure; check console for allowed fields only. Some UIA providers may expose no children.
4. Switch focus or close the fixture during a controlled test and verify refusal. Do not test on personal or production applications.
5. Record Windows version, Python version, provider version and observed result. Do not mark this as verified until a real interactive test passes.

## Local evidence
Python 3.12 on Linux: 56/56 unit tests pass (38 existing + 18 new); synthetic CLI demo and compilation pass. New tests cover missing/mismatched scope, PID reuse, foreign children, stale focus, bounded results, validation, denied grants, scope override, and verifier behavior. Native Windows APIs and the optional UIA dependency have not been exercised locally. Remote CI is pending, and no full Phase 03 exit gate is met.

## References
- Win32 foreground handle: https://learn.microsoft.com/windows/win32/api/winuser/nf-winuser-getforegroundwindow
- Window process identity: https://learn.microsoft.com/windows/win32/api/winuser/nf-winuser-getwindowthreadprocessid
- pywinauto UIA element interfaces: https://pywinauto.readthedocs.io/en/latest/code/pywinauto.uia_element_info.html
