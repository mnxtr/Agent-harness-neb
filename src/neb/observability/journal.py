"""SQLite event journal. Stores metadata only; never action payloads or outputs."""
from dataclasses import dataclass
from datetime import datetime, timezone
import sqlite3

from neb.contracts import RunState, validate_transition


@dataclass(frozen=True, slots=True)
class Event:
    sequence: int
    kind: str
    state: RunState
    detail: str
    timestamp: str


# Fixed codes prevent accidental inclusion of arguments, objectives or exceptions.
_CODES = {
    "transition": {"start", "verify", "success", "denied", "invalid_action",
                   "duplicate_action", "budget_exhausted", "deadline", "cancelled",
                   "dispatch_uncertain", "verification_failed", "internal_error"},
    "intent": {"dispatch"},
    "result": {"verified"},
}


class Journal:
    def __init__(self, database: str = ":memory:"):
        self._db = sqlite3.connect(database)
        self._db.execute("PRAGMA foreign_keys=ON")
        self._db.execute("PRAGMA synchronous=FULL")
        self._db.executescript("""
            CREATE TABLE IF NOT EXISTS runs (
                run_id TEXT PRIMARY KEY, state TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
                run_id TEXT NOT NULL REFERENCES runs(run_id),
                sequence INTEGER NOT NULL, kind TEXT NOT NULL,
                state TEXT NOT NULL, detail TEXT NOT NULL, timestamp TEXT NOT NULL,
                PRIMARY KEY (run_id, sequence)
            );
        """)

    def close(self):
        self._db.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def create(self, run_id: str):
        with self._db:
            self._db.execute("INSERT INTO runs VALUES (?, ?)", (run_id, RunState.CREATED))

    def state(self, run_id: str) -> RunState:
        row = self._db.execute("SELECT state FROM runs WHERE run_id=?", (run_id,)).fetchone()
        if row is None:
            raise KeyError("unknown run")
        return RunState(row[0])

    def _append(self, run_id, kind, state, detail):
        if detail not in _CODES.get(kind, ()):
            raise ValueError("unsupported journal event code")
        row = self._db.execute(
            "SELECT COALESCE(MAX(sequence), 0) + 1 FROM events WHERE run_id=?", (run_id,)
        ).fetchone()
        self._db.execute(
            "INSERT INTO events VALUES (?, ?, ?, ?, ?, ?)",
            (run_id, row[0], kind, state, detail,
             datetime.now(timezone.utc).isoformat()),
        )

    def transition(self, run_id: str, target: RunState, detail: str):
        # Event and state update share one transaction. BEGIN IMMEDIATE serializes writers.
        self._db.execute("BEGIN IMMEDIATE")
        with self._db:
            previous = self.state(run_id)
            validate_transition(previous, target)
            if target in (RunState.VERIFYING, RunState.SUCCEEDED) and self._pending(run_id):
                raise ValueError("unreconciled intent")
            self._append(run_id, "transition", target, detail)
            self._db.execute("UPDATE runs SET state=? WHERE run_id=?", (target, run_id))

    def _pending(self, run_id: str) -> bool:
        row = self._db.execute(
            "SELECT kind FROM events WHERE run_id=? AND kind IN ('intent', 'result') "
            "ORDER BY sequence DESC LIMIT 1", (run_id,)
        ).fetchone()
        return row is not None and row[0] == "intent"

    def record(self, run_id: str, kind: str, detail: str):
        if kind not in {"intent", "result"}:
            raise ValueError("record only accepts intent/result")
        self._db.execute("BEGIN IMMEDIATE")
        with self._db:
            current = self.state(run_id)
            if current is not RunState.RUNNING:
                raise ValueError("action events require running state")
            if (kind == "intent") == self._pending(run_id):
                raise ValueError("invalid intent/result ordering")
            self._append(run_id, kind, current, detail)

    def events(self, run_id: str) -> tuple[Event, ...]:
        self.state(run_id)
        rows = self._db.execute(
            "SELECT sequence, kind, state, detail, timestamp FROM events "
            "WHERE run_id=? ORDER BY sequence", (run_id,)
        )
        return tuple(Event(seq, kind, RunState(state), detail, ts)
                     for seq, kind, state, detail, ts in rows)

    def replay(self, run_id: str) -> RunState:
        state = RunState.CREATED
        pending = False
        for index, event in enumerate(self.events(run_id), 1):
            if event.sequence != index or event.detail not in _CODES.get(event.kind, ()):
                raise ValueError("invalid journal sequence or code")
            if event.kind == "transition":
                validate_transition(state, event.state)
                if pending and event.state in (RunState.VERIFYING, RunState.SUCCEEDED):
                    raise ValueError("unreconciled intent")
                state = event.state
            elif event.state is not state or state is not RunState.RUNNING:
                raise ValueError("event state mismatch")
            elif event.kind == "intent":
                if pending:
                    raise ValueError("unreconciled intent")
                pending = True
            elif event.kind == "result":
                if not pending:
                    raise ValueError("result without intent")
                pending = False
        if state is not self.state(run_id):
            raise ValueError("materialized state mismatch")
        return state
