"""Run a local synthetic demo; no LLM, desktop control or external side effects."""
import argparse
import json
from uuid import uuid4

from neb.adapters.mock_desktop import MockDesktop
from neb.contracts import ActionSpec, Budget, RunSpec, TaskSpec, RunState
from neb.governance.policy import Policy
from neb.kernel.runtime import Kernel
from neb.observability.journal import Journal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["demo"])
    parser.add_argument("--journal", default=":memory:",
                        help="Optional local SQLite journal path (metadata only)")
    args = parser.parse_args()
    desktop = MockDesktop()
    capabilities = ("mock.read_text", "mock.set_text")
    run = RunSpec(uuid4().hex, TaskSpec("synthetic-01", "Set and verify test text",
                                      Budget(0, 2, 10), capabilities))
    actions = (ActionSpec("write", run.run_id, "mock.set_text", '{"text":"Neb is ready."}'),
               ActionSpec("read", run.run_id, "mock.read_text"))
    with Journal(args.journal) as journal:
        result = Kernel(desktop.capabilities(), Policy(frozenset(capabilities), True),
                        journal).run(run, actions, lambda: desktop.text == "Neb is ready.")
        print(json.dumps({"run_id": run.run_id, "state": result.state.value,
                          "tool_calls": result.tool_calls, "verified_actions": result.verified_actions,
                          "reason": result.reason, "journal_events": len(journal.events(run.run_id)),
                          "replay_state": journal.replay(run.run_id).value}, indent=2))
    return 0 if result.state is RunState.SUCCEEDED else 1


if __name__ == "__main__":
    raise SystemExit(main())
