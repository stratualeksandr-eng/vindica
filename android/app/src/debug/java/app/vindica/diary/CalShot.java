package app.vindica.diary;

import android.app.Activity;
import android.appwidget.AppWidgetHost;
import android.appwidget.AppWidgetHostView;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.graphics.Color;
import android.os.Bundle;
import android.util.SizeF;
import android.view.Gravity;
import android.widget.FrameLayout;

import java.util.ArrayList;

/* Debug builds only: a small home screen of its own for «Календарь», so the emulator checks the real thing: the launcher's
   sizes, the arrows, the taps (needs «adb shell appwidget grantbind --package app.vindica.diary --user 0»).
   Extras: week — the narrow one; w, h — its size in dp; w2, h2 — the size on the phone's other screen. */
public class CalShot extends Activity {
    private AppWidgetHost host;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        boolean week = getIntent().getBooleanExtra("week", false);
        int w = getIntent().getIntExtra("w", 340), h = getIntent().getIntExtra("h", 340);
        int w2 = getIntent().getIntExtra("w2", 0), h2 = getIntent().getIntExtra("h2", 0);
        AppWidgetManager mgr = AppWidgetManager.getInstance(this);
        host = new AppWidgetHost(getApplicationContext(), 77);
        host.deleteHost();
        host = new AppWidgetHost(getApplicationContext(), 77);
        host.startListening();
        int id = host.allocateAppWidgetId();
        boolean ok = mgr.bindAppWidgetIdIfAllowed(id, new ComponentName(this, week ? CalWeekWidget.class : CalWidget.class));
        FrameLayout f = new FrameLayout(this);
        f.setBackgroundColor(ok ? Color.rgb(58, 70, 84) : Color.RED);
        if (ok) {
            AppWidgetHostView v = host.createView(getApplicationContext(), id, mgr.getAppWidgetInfo(id));
            ArrayList<SizeF> s = new ArrayList<>();
            s.add(new SizeF(w, h));
            if (w2 > 0) s.add(new SizeF(w2, h2));
            v.updateAppWidgetSize(new Bundle(), s);
            float d = getResources().getDisplayMetrics().density;
            f.addView(v, new FrameLayout.LayoutParams(Math.round(w * d), Math.round(h * d), Gravity.CENTER));
        }
        setContentView(f);
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        host.stopListening();
    }
}
