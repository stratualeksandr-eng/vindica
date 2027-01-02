package app.vindica.diary;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.res.Configuration;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.os.Build;
import android.os.Bundle;
import android.util.SizeF;
import android.view.View;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONObject;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.TimeZone;

/* «Календарь» on the home screen: a month (this class) or one week (CalWeekWidget), white marble by day and blue by night with gold numbers,
   today in a bronze ring. Under a day stand its tasks as dots: the main ones red, the others bronze. The page sends only
   how many there are («cal» in vindica_widget), never their words. A day opens in the app, «+» starts a new task for
   today, the arrows turn the months here on the widget, the title comes back to now. */
public class CalWidget extends AppWidgetProvider {
    static final String KEY = "cal", ACTION_TURN = "app.vindica.diary.CAL_TURN", ACTION_DAY = "app.vindica.diary.CAL_DAY";
    private static final int[] ROWS = {R.id.cal_r0, R.id.cal_r1, R.id.cal_r2, R.id.cal_r3, R.id.cal_r4, R.id.cal_r5};
    private static final int[] CELLS = {
        R.id.cal_00, R.id.cal_01, R.id.cal_02, R.id.cal_03, R.id.cal_04, R.id.cal_05, R.id.cal_06,
        R.id.cal_10, R.id.cal_11, R.id.cal_12, R.id.cal_13, R.id.cal_14, R.id.cal_15, R.id.cal_16,
        R.id.cal_20, R.id.cal_21, R.id.cal_22, R.id.cal_23, R.id.cal_24, R.id.cal_25, R.id.cal_26,
        R.id.cal_30, R.id.cal_31, R.id.cal_32, R.id.cal_33, R.id.cal_34, R.id.cal_35, R.id.cal_36,
        R.id.cal_40, R.id.cal_41, R.id.cal_42, R.id.cal_43, R.id.cal_44, R.id.cal_45, R.id.cal_46,
        R.id.cal_50, R.id.cal_51, R.id.cal_52, R.id.cal_53, R.id.cal_54, R.id.cal_55, R.id.cal_56};
    /* the same measures as in widget_cal.xml, and for a low week in widget_cal_low.xml, in dp */
    private static final float PAD = 10, HEAD = 46, NAMES = 20, LOW = 135, PAD_LOW = 6, HEAD_LOW = 36, NAMES_LOW = 15;

    boolean week() {
        return false;
    }

    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        for (int id : ids) update(ctx, mgr, id, week());
        schedule(ctx);
    }

    @Override
    public void onAppWidgetOptionsChanged(Context ctx, AppWidgetManager mgr, int id, Bundle o) {
        update(ctx, mgr, id, week());
    }

    @Override
    public void onDeleted(Context ctx, int[] ids) {
        SharedPreferences.Editor e = TodayWidget.prefs(ctx).edit();
        for (int id : ids) e.remove("cal.off." + id);
        e.apply();
    }

    @Override
    public void onReceive(Context ctx, Intent intent) {
        super.onReceive(ctx, intent);
        String a = intent.getAction();
        if (ACTION_TURN.equals(a)) {
            int id = intent.getIntExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, 0), d = intent.getIntExtra("d", 0);
            if (id == 0) return;
            SharedPreferences sp = TodayWidget.prefs(ctx);
            int off = d == 0 ? 0 : Math.max(-240, Math.min(240, sp.getInt("cal.off." + id, 0) + d));
            sp.edit().putInt("cal.off." + id, off).commit();
            update(ctx, AppWidgetManager.getInstance(ctx), id, week());
        } else if (ACTION_DAY.equals(a)) {
            /* a new day: every calendar is back at now */
            SharedPreferences sp = TodayWidget.prefs(ctx);
            SharedPreferences.Editor e = sp.edit();
            for (String k : sp.getAll().keySet()) if (k.startsWith("cal.off.")) e.remove(k);
            e.commit();
            refreshAll(ctx);
        } else if (Intent.ACTION_TIME_CHANGED.equals(a) || Intent.ACTION_TIMEZONE_CHANGED.equals(a)
            || Intent.ACTION_LOCALE_CHANGED.equals(a) || Intent.ACTION_MY_PACKAGE_REPLACED.equals(a)) {
            refreshAll(ctx);
        }
    }

    static void put(Context ctx, String json) {
        TodayWidget.prefs(ctx).edit().putString(KEY, json).commit();
        refreshAll(ctx);
    }

    static void refreshAll(Context ctx) {
        AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
        int[] m = mgr.getAppWidgetIds(new ComponentName(ctx, CalWidget.class)), w = mgr.getAppWidgetIds(new ComponentName(ctx, CalWeekWidget.class));
        for (int id : m) update(ctx, mgr, id, false);
        for (int id : w) update(ctx, mgr, id, true);
        if (m.length + w.length > 0) schedule(ctx);
    }

    /* each size the launcher shows it in (a folding phone has two screens) gets a picture of its own */
    static void update(Context ctx, AppWidgetManager mgr, int id, boolean week) {
        try {
            Bundle o = mgr.getAppWidgetOptions(id);
            long now = System.currentTimeMillis();
            if (Build.VERSION.SDK_INT >= 31) {
                ArrayList<SizeF> s = o.getParcelableArrayList(AppWidgetManager.OPTION_APPWIDGET_SIZES);
                if (s != null && !s.isEmpty()) {
                    Map<SizeF, RemoteViews> by = new HashMap<>();
                    for (SizeF z : s) if (by.size() < 4) by.put(z, views(ctx, id, week, z.getWidth(), z.getHeight(), now, s.size()));
                    mgr.updateAppWidget(id, new RemoteViews(by));
                    return;
                }
            }
            int w = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, 0), h = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 0);
            mgr.updateAppWidget(id, views(ctx, id, week, w > 0 ? w : 330, h > 0 ? h : week ? 130 : 330, now, 1));
        } catch (RuntimeException e) {
            /* the next update tries again */
        }
    }

    private static PendingIntent turn(Context ctx, int id, boolean week, int d) {
        Intent i = new Intent(ctx, week ? CalWeekWidget.class : CalWidget.class).setAction(ACTION_TURN)
            .putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, id).putExtra("d", d);
        return PendingIntent.getBroadcast(ctx, id * 4 + d + 1, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    static boolean dark(Context ctx, String look, long now) {
        HeroPlace.load(ctx);
        if ("dark".equals(look)) return true;
        if ("day".equals(look)) return false;
        if ("auto".equals(look)) return (ctx.getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
        return !HeroMath.isDay(now, TimeZone.getDefault());
    }

    static RemoteViews views(Context ctx, int id, boolean week, float wDp, float hDp, long now, int many) {
        SharedPreferences sp = TodayWidget.prefs(ctx);
        JSONObject o = null;
        try {
            o = new JSONObject(sp.getString(KEY, "{}"));
        } catch (Exception e) {
            /* an empty calendar */
        }
        JSONObject days = o == null ? null : o.optJSONObject("d");
        String lang = o == null ? "" : o.optString("lang", "");
        Locale loc = lang.isEmpty() ? Locale.getDefault() : new Locale(lang);
        boolean dark = dark(ctx, o == null ? "sun" : o.optString("look", "sun"), now);
        int off = sp.getInt("cal.off." + id, 0);

        Calendar c = Calendar.getInstance();
        c.setTimeInMillis(now);
        c.set(Calendar.HOUR_OF_DAY, 12);
        String today = TodayWidget.dayKey(now);
        int month = -1, rows = 1;
        String title;
        if (week) {
            c.add(Calendar.DAY_OF_MONTH, off * 7 - (c.get(Calendar.DAY_OF_WEEK) + 5) % 7);
            SimpleDateFormat f = new SimpleDateFormat("d MMM", loc);
            Calendar z = (Calendar) c.clone();
            z.add(Calendar.DAY_OF_MONTH, 6);
            title = f.format(c.getTime()) + " – " + f.format(z.getTime());
        } else {
            c.set(Calendar.DAY_OF_MONTH, 1);
            c.add(Calendar.MONTH, off);
            month = c.get(Calendar.MONTH);
            title = new SimpleDateFormat("LLLL yyyy", loc).format(c.getTime());
            title = title.substring(0, 1).toUpperCase(loc) + title.substring(1);
            int lead = (c.get(Calendar.DAY_OF_WEEK) + 5) % 7;
            rows = (lead + c.getActualMaximum(Calendar.DAY_OF_MONTH) + 6) / 7;
            c.add(Calendar.DAY_OF_MONTH, -lead);
        }

        /* sharp enough, and light enough for the home screen to take every size at once */
        android.util.DisplayMetrics dm = ctx.getResources().getDisplayMetrics();
        /* Android takes at most one and a half screens of pictures in one widget; all the sizes share less than that */
        float most = Math.min(2200000f, dm.widthPixels * (float) dm.heightPixels * .8f) / Math.max(1, Math.min(4, many));
        float d = Math.max(.7f, Math.min(Math.min(dm.density, 2.6f), (float) Math.sqrt(most / Math.max(1f, wDp * hDp))));
        int w = Math.max(40, Math.round(wDp * d)), h = Math.max(40, Math.round(hDp * d));
        Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
        Canvas g = new Canvas(b);
        HeroMath.Ink k = new HeroMath.Ink(dark);
        int num0 = dark ? HeroMath.hex("#F2CB82") : k.ink, mut = dark ? HeroMath.hex("#BDB6AB") : k.mut;
        Path p = new Path();
        p.addRoundRect(new RectF(0, 0, w, h), 24 * d, 24 * d, Path.Direction.CW);
        g.save();
        g.clipPath(p);
        HeroDraw.marbleInto(ctx, g, w, h, dark);
        g.drawColor(dark ? Color.argb(70, 13, 21, 40) : Color.argb(178, 248, 245, 239));
        g.restore();

        Paint t = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG), s = new Paint(Paint.ANTI_ALIAS_FLAG), n = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG);
        t.setTypeface(HeroDraw.forum(ctx));
        t.setTextAlign(Paint.Align.CENTER);
        s.setStyle(Paint.Style.STROKE);
        s.setStrokeCap(Paint.Cap.ROUND);
        s.setStrokeJoin(Paint.Join.ROUND);
        boolean low = week && hDp < LOW;
        float pad = (low ? PAD_LOW : PAD) * d, head = (low ? HEAD_LOW : HEAD) * d, names = (low ? NAMES_LOW : NAMES) * d, cw = (w - 2 * pad) / 7f, top = pad + head + names, rh = (h - pad - top) / rows;
        /* ‹ title ›  + */
        float mid = pad + head / 2, bx = 46 * d, a = 5.5f * d;
        s.setColor(k.brz);
        s.setStrokeWidth(1.9f * d);
        float x1 = pad + bx / 2, x2 = w - pad - bx * 1.5f;
        g.drawLines(new float[]{x1 + a / 2, mid - a, x1 - a / 2, mid, x1 - a / 2, mid, x1 + a / 2, mid + a,
            x2 - a / 2, mid - a, x2 + a / 2, mid, x2 + a / 2, mid, x2 - a / 2, mid + a}, s);
        t.setColor(num0);
        float ts = (low ? 20 : 23) * d;
        t.setTextSize(ts);
        float room = x2 - x1 - 26 * d, tw = t.measureText(title);
        if (tw > room) t.setTextSize(ts * room / tw);
        g.drawText(title, (x1 + x2) / 2, mid - (t.ascent() + t.descent()) / 2, t);
        float px = w - pad - bx / 2;
        n.setColor(Color.rgb(142, 43, 31));
        g.drawCircle(px, mid, (low ? 16 : 18) * d, n);
        s.setColor(Color.rgb(255, 244, 236));
        s.setStrokeWidth(2.2f * d);
        g.drawLine(px - 7 * d, mid, px + 7 * d, mid, s);
        g.drawLine(px, mid - 7 * d, px, mid + 7 * d, s);

        RemoteViews v = new RemoteViews(ctx.getPackageName(), low ? R.layout.widget_cal_low : R.layout.widget_cal);
        SimpleDateFormat dn = new SimpleDateFormat("EEEEEE", loc), say = new SimpleDateFormat("EEEE, d MMMM", loc);
        n.setTextAlign(Paint.Align.CENTER);
        n.setTextSize(12 * d);
        float num = Math.min((rh > 70 * d && cw > 60 * d ? 28 : 21) * d, Math.min(rh * (week ? .54f : .46f), cw * .5f)), dot = Math.max(1.6f * d, Math.min(2.9f * d, rh * .07f));
        for (int i = 0; i < rows * 7; i++) {
            int r = i / 7;
            float cx = pad + cw * (i % 7 + .5f), y0 = top + rh * r;
            if (i < 7) {
                n.setColor(mut);
                g.drawText(dn.format(c.getTime()), cx, pad + head + names * .7f, n);
            }
            String dk = TodayWidget.dayKey(c.getTimeInMillis());
            JSONArray q = days == null ? null : days.optJSONArray(dk);
            int mn = q == null ? 0 : q.optInt(0), ot = q == null ? 0 : q.optInt(1), all = Math.min(3, mn + ot);
            boolean out = !week && c.get(Calendar.MONTH) != month;
            int al = out ? 90 : 255;
            float ny = y0 + rh / 2 - dot * 1.6f;
            t.setTextSize(num);
            t.setColor(num0);
            t.setAlpha(al);
            g.drawText(String.valueOf(c.get(Calendar.DAY_OF_MONTH)), cx, ny - (t.ascent() + t.descent()) / 2, t);
            float dy = ny + num * .5f + dot * 2f, gap = dot * 3f;
            for (int j = 0; j < all; j++) {
                n.setColor(j < mn ? k.red : k.brz);
                n.setAlpha(al);
                g.drawCircle(cx + gap * (j - (all - 1) / 2f), dy, dot, n);
            }
            n.setAlpha(255);
            if (dk.equals(today)) {
                s.setColor(k.brz);
                s.setStrokeWidth(1.8f * d);
                g.drawCircle(cx, y0 + rh / 2, Math.min(Math.min(cw, rh) / 2 - 1.2f * d, num * 1.25f), s);
            }
            v.setOnClickPendingIntent(CELLS[i], ShopWidget.open(ctx, "day:" + dk, 60));
            v.setContentDescription(CELLS[i], say.format(c.getTime()) + (mn + ot > 0 ? ", " + (mn + ot) : ""));
            c.add(Calendar.DAY_OF_MONTH, 1);
        }
        for (int r = 0; r < 6; r++) v.setViewVisibility(ROWS[r], r < rows ? View.VISIBLE : View.GONE);
        v.setImageViewBitmap(R.id.cal_img, b);
        v.setOnClickPendingIntent(R.id.cal_prev, turn(ctx, id, week, -1));
        v.setOnClickPendingIntent(R.id.cal_title, turn(ctx, id, week, 0));
        v.setOnClickPendingIntent(R.id.cal_next, turn(ctx, id, week, 1));
        v.setOnClickPendingIntent(R.id.cal_add, ShopWidget.open(ctx, "deed", 61));
        v.setContentDescription(R.id.cal_title, title);
        return v;
    }

    /* just after midnight the ring moves on; never waking the phone */
    static void schedule(Context ctx) {
        AlarmManager am = (AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        Calendar c = Calendar.getInstance();
        c.add(Calendar.DAY_OF_MONTH, 1);
        c.set(Calendar.HOUR_OF_DAY, 0);
        c.set(Calendar.MINUTE, 0);
        c.set(Calendar.SECOND, 8);
        PendingIntent pi = PendingIntent.getBroadcast(ctx, 62, new Intent(ctx, CalWidget.class).setAction(ACTION_DAY), PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        try {
            if (Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms()) am.setExact(AlarmManager.RTC, c.getTimeInMillis(), pi);
            else am.set(AlarmManager.RTC, c.getTimeInMillis(), pi);
        } catch (SecurityException e) {
            am.set(AlarmManager.RTC, c.getTimeInMillis(), pi);
        }
    }
}
