package dev.neb.demo;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import dev.neb.core.Run;
import java.util.LinkedHashSet;
import java.util.Set;

/** A deterministic fixture replaces the future model. No external effects. */
public final class MainActivity extends Activity {
    private static final String ITEM = "Review Android release checklist";
    private final Set<String> items = new LinkedHashSet<>();
    private final Run.Checklist target = new Run.Checklist() {
        public void add(String item) { items.add(item); }
        public boolean contains(String item) { return items.contains(item); }
    };
    private LinearLayout column;
    private Run run;

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        ScrollView scroll = new ScrollView(this);
        scroll.setFitsSystemWindows(true);
        scroll.setBackgroundColor(Color.rgb(242, 247, 244));
        column = new LinearLayout(this);
        int pad = Math.round(24 * getResources().getDisplayMetrics().density);
        column.setPadding(pad, pad, pad, pad);
        column.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(column);
        setContentView(scroll);
        render();
    }

    private void line(String value, int size) {
        TextView label = new TextView(this);
        label.setText(value);
        label.setTextSize(size);
        label.setTextColor(Color.rgb(12, 62, 59));
        label.setPadding(0, 14, 0, 20);
        column.addView(label);
    }

    private void action(String label, View.OnClickListener listener) {
        Button button = new Button(this);
        button.setText(label);
        button.setAllCaps(false);
        button.setOnClickListener(listener);
        column.addView(button);
    }

    private void propose(String capability) {
        run = new Run(capability, ITEM, target);
        render();
    }

    private void render() {
        column.removeAllViews();
        line("NEB   /   LOCAL DEMO", 14);
        line("Review an action", 30);
        line("Simulated agent · No network. Recreating this screen clears all demo data.", 16);
        if (run != null) {
            line("Run history", 18);
            line(run.events().toString(), 16);
        }
        if (run != null && run.state() == Run.State.REVIEW) {
            Run current = run;
            line("Add to this session’s checklist?", 18);
            line(current.item, 22);
            action("Approve once", v -> { current.decide(true); render(); });
            action("Cancel", v -> { current.decide(false); render(); });
        } else {
            if (run != null && run.state() == Run.State.BLOCKED) {
                line("Blocked. This demo cannot send messages.", 16);
            }
            if (items.isEmpty()) action("Propose checklist item", v -> propose(Run.ADD));
            action("Try unsupported message.send", v -> propose("message.send"));
            if (run != null) action("Reset demo", v -> { items.clear(); run = null; render(); });
        }
        line("Session checklist", 18);
        line(items.isEmpty() ? "No items yet" : items.iterator().next(), 17);
    }
}
