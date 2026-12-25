package dev.neb.core;

import static dev.neb.core.Run.State.*;
import java.util.Arrays;

public final class FlowTest {
    static final class Fake implements Run.Checklist {
        int calls;
        boolean fail, missing;
        String saved;
        public void add(String item) {
            calls++;
            saved = item;
            if (fail) throw new IllegalStateException();
        }
        public boolean contains(String item) { return !missing && item.equals(saved); }
    }

    static void check(boolean ok) {
        if (!ok) throw new AssertionError();
    }

    public static void main(String[] args) {
        Fake f = new Fake();
        check(new Run("other", "A", f).decide(true) == BLOCKED);
        for (String bad : new String[]{null, "", " ", "A\nB", "a".repeat(81)}) {
            check(new Run(Run.ADD, bad, f).decide(true) == BLOCKED);
        }
        Run cancelled = new Run(Run.ADD, "A", f);
        check(cancelled.decide(false) == CANCELLED && cancelled.decide(true) == CANCELLED);
        Run run = new Run(Run.ADD, "B", f);
        check(run.state() == REVIEW && f.calls == 0);
        check(run.decide(true) == VERIFIED && run.decide(true) == VERIFIED);
        check(f.calls == 1 && "B".equals(f.saved));
        run.events().clear();
        check(run.events().equals(Arrays.asList(PROPOSED, REVIEW, EXECUTING, VERIFIED)));
        f.fail = true;
        Run uncertain = new Run(Run.ADD, "C", f);
        check(uncertain.decide(true) == UNCERTAIN && uncertain.decide(true) == UNCERTAIN);
        check(f.calls == 2);
        f.fail = false;
        f.missing = true;
        check(new Run(Run.ADD, "D", f).decide(true) == UNCERTAIN && f.calls == 3);
        System.out.println("NEB flow checks passed");
    }
}
