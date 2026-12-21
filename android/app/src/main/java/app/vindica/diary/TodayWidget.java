package app.vindica.diary;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.Calendar;
import java.util.List;
import java.util.Locale;

/* «На сегодня» on the home screen: what the app asks of the day — «Утро», the parable, the ascesis, the habits due,
   the day's tasks, the week's exercise, «Равновесие», «Вечер» — as the page wrote it for today and the two days after
   («today» in vindica_widget), what is left first and what is done after it (a done task leaves, as in the app). A
   circle counts a habit on, closes a task or marks the week's exercise: the mark waits in «td.q» until the app takes it and shows at once; the app keeps the
   taken ones in «td.w» until its next list comes. A line opens the app at its place. At midnight the next day's list
   comes up by itself. */
public class TodayWidget extends AppWidgetProvider {
    static final String KEY = "today", QUEUE = "td.q", WAIT = "td.w";
    static final String ACTION_MARK = "app.vindica.diary.TODAY_MARK", ACTION_DAY = "app.vindica.diary.TODAY_DAY";
    /* the header with the bar and the paddings, and one line, in dp (lines grow with the phone's font size): how many
       lines fit */
    private static final int HEAD_DP = 72, ROW_DP = 44;

    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        for (int id : ids) update(ctx, mgr, id);
        schedule(ctx);
    }

    @Override
    public void onAppWidgetOptionsChanged(Context ctx, AppWidgetManager mgr, int id, Bundle o) {
        update(ctx, mgr, id);
    }

    @Override
    public void onDisabled(Context ctx) {
        AlarmManager am = (AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
        if (am != null) am.cancel(dayIntent(ctx));
    }

    @Override
    public void onReceive(Context ctx, Intent intent) {
        super.onReceive(ctx, intent);
        String a = intent.getAction();
        if (ACTION_MARK.equals(a)) mark(ctx, intent.getStringExtra("id"), intent.getStringExtra("k"));
        else if (ACTION_DAY.equals(a) || Intent.ACTION_TIME_CHANGED.equals(a) || Intent.ACTION_TIMEZONE_CHANGED.equals(a)
            || Intent.ACTION_MY_PACKAGE_REPLACED.equals(a)) refreshAll(ctx);
    }

    static SharedPreferences prefs(Context ctx) {
        return ctx.getSharedPreferences(ShopWidget.PREFS, Context.MODE_PRIVATE);
    }

    private static JSONObject obj(String s) {
        try {
            return s == null ? null : new JSONObject(s);
        } catch (Exception e) {
            return null;
        }
    }

    private static JSONArray arr(String s) {
        try {
            return new JSONArray(s == null ? "[]" : s);
        } catch (Exception e) {
            return new JSONArray();
        }
    }

    static String dayKey(long t) {
        Calendar c = Calendar.getInstance();
        c.setTimeInMillis(t);
        return String.format(Locale.US, "%04d-%02d-%02d", c.get(Calendar.YEAR), c.get(Calendar.MONTH) + 1, c.get(Calendar.DAY_OF_MONTH));
    }

    /* the page's new list: the marks it has taken are in it now */
    static void put(Context ctx, String json) {
        synchronized (TodayWidget.class) {
            prefs(ctx).edit().putString(KEY, json).putString(WAIT, "[]").commit();
        }
        refreshAll(ctx);
    }

    /* the marks made here since the page last looked; they stay shown until its next list */
    static String take(Context ctx) {
        synchronized (TodayWidget.class) {
            SharedPreferences sp = prefs(ctx);
            JSONArray q = arr(sp.getString(QUEUE, "[]")), w = arr(sp.getString(WAIT, "[]"));
            for (int i = 0; i < q.length(); i++) w.put(q.opt(i));
            sp.edit().putString(QUEUE, "[]").putString(WAIT, w.toString()).commit();
            return q.toString();
        }
    }

    static void mark(Context ctx, String id, String k) {
        if (id == null || id.isEmpty()) return;
        synchronized (TodayWidget.class) {
            SharedPreferences sp = prefs(ctx);
            JSONArray q = arr(sp.getString(QUEUE, "[]"));
            try {
                q.put(new JSONObject().put("id", id).put("k", k == null ? "" : k).put("at", System.currentTimeMillis()));
            } catch (Exception e) {
                return;
            }
            sp.edit().putString(QUEUE, q.toString()).commit();
        }
        refreshAll(ctx);
    }

    /* what a tap in the app does: a habit counts on and starts again after its last time, the rest turns over */
    static void apply(JSONObject it) {
        try {
            if ("hb".equals(it.optString("a"))) {
                int x = Math.max(1, it.optInt("x", 1)), n = it.optInt("n");
                n = n >= x ? 0 : n + 1;
                it.put("n", n).put("on", n >= x ? 1 : 0);
            } else {
                it.put("on", it.optInt("on") == 1 ? 0 : 1);
            }
        } catch (Exception e) {
            /* the line stays as the page wrote it */
        }
    }

    /* the day's lines as the page wrote them, with the marks made here on top */
    static List<JSONObject> items(SharedPreferences sp, JSONObject day, String dk) {
        List<JSONObject> out = new ArrayList<>();
        JSONArray a = day.optJSONArray("items");
        if (a != null) {
            for (int i = 0; i < a.length(); i++) {
                JSONObject o = a.optJSONObject(i);
                if (o == null) continue;
                try {
                    out.add(new JSONObject(o.toString()));
                } catch (Exception e) {
                    /* a broken line is left out */
                }
            }
        }
        for (String key : new String[]{WAIT, QUEUE}) {
            JSONArray q = arr(sp.getString(key, "[]"));
            for (int i = 0; i < q.length(); i++) {
                JSONObject m = q.optJSONObject(i);
                if (m == null || !dk.equals(m.optString("k"))) continue;
                for (JSONObject it : out) {
                    if (it.optString("id").equals(m.optString("id"))) {
                        apply(it);
                        break;
                    }
                }
            }
        }
        return out;
    }

    static void update(Context ctx, AppWidgetManager mgr, int wid) {
        Bundle o = mgr.getAppWidgetOptions(wid);
        int h = o == null ? 0 : o.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 0);
        if (h <= 0 && o != null) h = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, 0);
        try {
            mgr.updateAppWidget(wid, views(ctx, h > 0 ? h : 300, System.currentTimeMillis()));
        } catch (RuntimeException e) {
            /* the next update draws it again */
        }
    }

    /* the widget for a height in dp: the header (the date, done of all, the bar), then as many lines as fit, what is
       left first; «Ещё N» when they do not all fit */
    static RemoteViews views(Context ctx, int hDp, long now) {
        SharedPreferences sp = prefs(ctx);
        RemoteViews v = new RemoteViews(ctx.getPackageName(), R.layout.widget_today);
        JSONObject p = obj(sp.getString(KEY, null)), lab = p == null ? null : p.optJSONObject("lab");
        String dk = dayKey(now);
        JSONObject days = p == null ? null : p.optJSONObject("days"), day = days == null ? null : days.optJSONObject(dk);
        String title = lab != null ? lab.optString("t", "") : "", of = lab != null ? lab.optString("of", "/") : "/";
        if (title.isEmpty()) title = ctx.getString(R.string.widget_today_name);
        v.setTextViewText(R.id.td_title, title);
        PendingIntent today = ShopWidget.open(ctx, "today", 3);
        v.setOnClickPendingIntent(R.id.td_head, today);
        v.removeAllViews(R.id.td_rows);
        if (day == null) {
            String none = lab != null ? lab.optString("none", "") : "";
            v.setTextViewText(R.id.td_date, "");
            v.setTextViewText(R.id.td_count, "");
            v.setViewVisibility(R.id.td_bar, View.GONE);
            v.setTextViewText(R.id.td_empty, none.isEmpty() ? ctx.getString(R.string.widget_today_none) : none);
            v.setViewVisibility(R.id.td_empty, View.VISIBLE);
            v.setOnClickPendingIntent(R.id.td_empty, today);
            return v;
        }
        List<JSONObject> items = items(sp, day, dk), rows = new ArrayList<>();
        int done = 0;
        for (JSONObject it : items) {
            if (it.optInt("on") == 1) done++;
            else rows.add(it);
        }
        /* what is done follows, counted and ticked; a task done leaves the list, as in the app (it goes to «Выполненные») */
        for (JSONObject it : items) if (it.optInt("on") == 1 && !"tk".equals(it.optString("a"))) rows.add(it);
        int total = items.size();
        String all = lab != null ? lab.optString("all", "") : "";
        v.setTextViewText(R.id.td_date, day.optString("h", ""));
        v.setTextViewText(R.id.td_count, total == 0 ? "" : done == total && !all.isEmpty() ? all : done + " " + of + " " + total);
        v.setViewVisibility(R.id.td_bar, total > 0 ? View.VISIBLE : View.GONE);
        v.setProgressBar(R.id.td_bar, Math.max(1, total), done, false);
        float fs = Math.max(1f, Math.min(1.6f, ctx.getResources().getConfiguration().fontScale));
        int fit = Math.max(1, (int) ((hDp - HEAD_DP * fs) / (ROW_DP * fs))), show = rows.size() <= fit ? rows.size() : Math.max(0, fit - 1);
        for (int i = 0; i < show; i++) v.addView(R.id.td_rows, row(ctx, rows.get(i), dk, i, of));
        if (rows.size() > show) {
            String more = lab != null ? lab.optString("more", "+") : "+";
            RemoteViews m = new RemoteViews(ctx.getPackageName(), R.layout.widget_today_more);
            m.setTextViewText(R.id.td_more, more + " " + (rows.size() - show));
            m.setOnClickPendingIntent(R.id.td_more, today);
            v.addView(R.id.td_rows, m);
        }
        v.setViewVisibility(R.id.td_empty, total == 0 ? View.VISIBLE : View.GONE);
        if (total == 0) v.setTextViewText(R.id.td_empty, all);
        return v;
    }

    /* one line: the circle (counts or turns over where it can, else opens), the words, what they open */
    private static RemoteViews row(Context ctx, JSONObject it, String dk, int i, String of) {
        boolean on = it.optInt("on") == 1;
        RemoteViews r = new RemoteViews(ctx.getPackageName(), on ? R.layout.widget_today_item_done : R.layout.widget_today_item);
        int x = Math.max(1, it.optInt("x", 1)), n = it.optInt("n");
        String s = it.optString("s", ""), id = it.optString("id"), go = it.optString("go");
        if ("hb".equals(it.optString("a")) && x > 1) s = n + " " + of + " " + x + (s.isEmpty() ? "" : " · " + s);
        r.setTextViewText(R.id.td_item_t, it.optString("t"));
        r.setTextViewText(R.id.td_item_s, s);
        r.setViewVisibility(R.id.td_item_s, s.isEmpty() ? View.GONE : View.VISIBLE);
        r.setImageViewResource(R.id.td_mark, on ? R.drawable.ic_widget_done : n > 0 ? R.drawable.ic_widget_part : R.drawable.ic_widget_circle);
        PendingIntent open = ShopWidget.open(ctx, "td:" + go, 100 + i);
        r.setOnClickPendingIntent(R.id.td_item, open);
        if (!it.optString("a").isEmpty()) {
            Intent m = new Intent(ctx, TodayWidget.class).setAction(ACTION_MARK)
                .setData(Uri.parse("vindica-today://mark/" + Uri.encode(id) + "/" + dk))
                .putExtra("id", id).putExtra("k", dk);
            r.setOnClickPendingIntent(R.id.td_mark, PendingIntent.getBroadcast(ctx, 0, m, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        } else {
            r.setOnClickPendingIntent(R.id.td_mark, open);
        }
        return r;
    }

    static void refreshAll(Context ctx) {
        AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
        int[] ids = mgr.getAppWidgetIds(new ComponentName(ctx, TodayWidget.class));
        for (int id : ids) update(ctx, mgr, id);
        if (ids.length > 0) schedule(ctx);
    }

    private static PendingIntent dayIntent(Context ctx) {
        Intent i = new Intent(ctx, TodayWidget.class).setAction(ACTION_DAY);
        return PendingIntent.getBroadcast(ctx, 52, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    /* just after midnight the next day's list comes up; on time where the phone allows, never waking it */
    static void schedule(Context ctx) {
        AlarmManager am = (AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        Calendar c = Calendar.getInstance();
        c.add(Calendar.DAY_OF_MONTH, 1);
        c.set(Calendar.HOUR_OF_DAY, 0);
        c.set(Calendar.MINUTE, 0);
        c.set(Calendar.SECOND, 5);
        c.set(Calendar.MILLISECOND, 0);
        PendingIntent pi = dayIntent(ctx);
        boolean exact = Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms();
        try {
            if (exact) am.setExact(AlarmManager.RTC, c.getTimeInMillis(), pi);
            else am.set(AlarmManager.RTC, c.getTimeInMillis(), pi);
        } catch (SecurityException e) {
            am.set(AlarmManager.RTC, c.getTimeInMillis(), pi);
        }
    }
}
