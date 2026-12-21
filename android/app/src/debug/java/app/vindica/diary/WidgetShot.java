package app.vindica.diary;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.util.Base64;
import android.view.Gravity;
import android.view.View;
import android.widget.FrameLayout;

import java.nio.charset.StandardCharsets;

/* Debug builds only: draws «На сегодня» the way the home screen does (the same RemoteViews), for the emulator's
   screenshots in CI (scripts/widget-shot.sh). Extras: b64 — the page's list as base64 JSON; marks — "id|day;id|day"
   touched on the widget; w, h — the widget's size in dp. */
public class WidgetShot extends Activity {
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        String b64 = getIntent().getStringExtra("b64");
        if (b64 != null) TodayWidget.put(this, new String(Base64.decode(b64, Base64.DEFAULT), StandardCharsets.UTF_8));
        String marks = getIntent().getStringExtra("marks");
        if (marks != null) {
            for (String m : marks.split(";")) {
                String[] p = m.split("\\|");
                if (p.length == 2) TodayWidget.mark(this, p[0], p[1]);
            }
        }
        int w = getIntent().getIntExtra("w", 330), h = getIntent().getIntExtra("h", 430);
        FrameLayout host = new FrameLayout(this);
        host.setBackgroundColor(Color.rgb(58, 70, 84));
        View v = TodayWidget.views(this, h, System.currentTimeMillis()).apply(this, host);
        float d = getResources().getDisplayMetrics().density;
        host.addView(v, new FrameLayout.LayoutParams(Math.round(w * d), Math.round(h * d), Gravity.CENTER));
        setContentView(host);
    }
}
