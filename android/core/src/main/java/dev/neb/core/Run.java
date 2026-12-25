package dev.neb.core;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/** One immutable proposal and at most one synchronous, in-memory attempt. */
public final class Run {
    public enum State { PROPOSED, BLOCKED, REVIEW, CANCELLED, EXECUTING, VERIFIED, UNCERTAIN }
    public interface Checklist {
        void add(String item);
        boolean contains(String item);
    }

    public static final String ADD = "checklist.add";
    public final String item;
    private final List<State> journal = new ArrayList<>();
    private final Checklist target;
    private State state;

    public Run(String capability, String item, Checklist target) {
        this.target = Objects.requireNonNull(target);
        this.item = item;
        record(State.PROPOSED);
        // Restrict the demo to short, single-line labels that can be reviewed in full.
        boolean valid = ADD.equals(capability) && item != null
                && item.matches("[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}");
        record(valid ? State.REVIEW : State.BLOCKED);
    }

    private void record(State next) {
        state = next;
        journal.add(next);
    }

    public synchronized State state() { return state; }
    public synchronized List<State> events() { return new ArrayList<>(journal); }

    public synchronized State decide(boolean approved) {
        if (state != State.REVIEW) return state;
        if (!approved) {
            record(State.CANCELLED);
            return state;
        }
        record(State.EXECUTING);
        try {
            target.add(item);
            record(target.contains(item) ? State.VERIFIED : State.UNCERTAIN);
        } catch (RuntimeException ambiguousOutcome) {
            record(State.UNCERTAIN);
        }
        return state;
    }
}
