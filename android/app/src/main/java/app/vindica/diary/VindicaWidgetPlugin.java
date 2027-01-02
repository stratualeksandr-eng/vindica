package app.vindica.diary;

import android.content.Context;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.net.Uri;
import android.provider.OpenableColumns;
import android.util.Base64;
import android.view.WindowManager;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;

import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;

import org.json.JSONException;

/* the page and the home-screen widgets: the shopping list goes to «Покупки», marks made there come back;
   the days ahead go to «Сегодня» and «Часы»; the day's list goes to «На сегодня», its marks come back; where the
   phone is goes to the sky, the weather and the skyline */
@CapacitorPlugin(name = "VindicaWidget", permissions = {
    @Permission(alias = "location", strings = {android.Manifest.permission.ACCESS_COARSE_LOCATION}),
    @Permission(alias = "always", strings = {android.Manifest.permission.ACCESS_BACKGROUND_LOCATION})
})
public class VindicaWidgetPlugin extends Plugin {
    private SharedPreferences prefs() {
        return getContext().getSharedPreferences(ShopWidget.PREFS, Context.MODE_PRIVATE);
    }

    /* the phone's own touch feedback: a firm one for a long press, a light one for a tap. It is the system that plays it,
       so with touch vibration turned off in the phone's settings nothing is felt */
    @PluginMethod
    public void haptic(PluginCall call) {
        final boolean firm = Boolean.TRUE.equals(call.getBoolean("firm", false));
        android.app.Activity a = getActivity();
        if (a == null) {
            call.resolve();
            return;
        }
        a.runOnUiThread(() -> {
            android.view.View v = a.getWindow().getDecorView();
            boolean ok = v.performHapticFeedback(firm ? android.view.HapticFeedbackConstants.LONG_PRESS : android.view.HapticFeedbackConstants.VIRTUAL_KEY);
            JSObject r = new JSObject();
            r.put("ok", ok);
            call.resolve(r);
        });
    }

    /* «Вибрация: Сильная»: the motor itself, whatever the phone's touch feedback is set to (VIBRATE is in the manifest) */
    @PluginMethod
    public void vibrate(PluginCall call) {
        long ms = Math.max(5, Math.min(400, call.getData().optLong("ms", 35)));
        try {
            android.os.Vibrator v = (android.os.Vibrator) getContext().getSystemService(Context.VIBRATOR_SERVICE);
            if (v != null && v.hasVibrator()) {
                if (android.os.Build.VERSION.SDK_INT >= 26) v.vibrate(android.os.VibrationEffect.createOneShot(ms, v.hasAmplitudeControl() ? 255 : android.os.VibrationEffect.DEFAULT_AMPLITUDE));
                else v.vibrate(ms);
            }
        } catch (Exception e) { /* no motor */ }
        call.resolve();
    }

    /* «Вибрация: Выключена»: the alarm's channel of the timer goes without it as well */
    @PluginMethod
    public void novib(PluginCall call) {
        Quiet.sp(getContext()).edit().putBoolean("novib", Boolean.TRUE.equals(call.getBoolean("on", false))).apply();
        call.resolve();
    }

    /* is a screen reader on: then the timer is set with buttons */
    @PluginMethod
    public void reader(PluginCall call) {
        android.view.accessibility.AccessibilityManager m = (android.view.accessibility.AccessibilityManager) getContext().getSystemService(Context.ACCESSIBILITY_SERVICE);
        JSObject r = new JSObject();
        r.put("on", m != null && m.isEnabled() && m.isTouchExplorationEnabled());
        call.resolve(r);
    }

    @PluginMethod
    public void setShop(PluginCall call) {
        JSArray items = call.getArray("items", new JSArray());
        prefs().edit()
            .putString("shop", items.toString())
            .putString("title", call.getString("title", getContext().getString(R.string.widget_shop_name)))
            .putString("empty", call.getString("empty", getContext().getString(R.string.widget_shop_empty)))
            .commit();
        ShopWidget.refreshAll(getContext());
        call.resolve();
    }

    /* «Сегодня» on the home screen: the texts of the days ahead, as the page wrote them */
    @PluginMethod
    public void setHero(PluginCall call) {
        String json = call.getString("json", null);
        if (json == null || json.isEmpty()) {
            call.reject("json");
            return;
        }
        prefs().edit().putString(HeroWidget.KEY, json).commit();
        try {
            HeroWidget.renderAll(getContext());
        } catch (RuntimeException e) {
            /* the widget looks again on its own within a minute */
        }
        call.resolve();
    }

    /* «На сегодня» on the home screen: the day's list (today and the two days after), as the page wrote it */
    @PluginMethod
    public void setToday(PluginCall call) {
        String json = call.getString("json", null);
        if (json == null || json.isEmpty()) {
            call.reject("json");
            return;
        }
        try {
            TodayWidget.put(getContext(), json);
        } catch (RuntimeException e) {
            /* the widget draws it at its next update */
        }
        call.resolve();
    }

    /* «Календарь»: how many tasks each day has, as the page counted them */
    @PluginMethod
    public void setCalendar(PluginCall call) {
        String json = call.getString("json", null);
        if (json == null || json.isEmpty()) {
            call.reject("json");
            return;
        }
        try {
            CalWidget.put(getContext(), json);
        } catch (RuntimeException e) {
            /* the widget draws it at its next update */
        }
        call.resolve();
    }

    /* the circles touched on «На сегодня» since the page last looked: [{id, k, at}] in their order */
    @PluginMethod
    public void takeToday(PluginCall call) {
        JSArray items;
        try {
            items = new JSArray(TodayWidget.take(getContext()));
        } catch (JSONException e) {
            items = new JSArray();
        }
        JSObject r = new JSObject();
        r.put("items", items);
        call.resolve(r);
    }

    /* the live wallpaper: the phone's own preview of it, with its button to set it; else the list of live wallpapers */
    @PluginMethod
    public void openWallpaper(PluginCall call) {
        android.app.Activity a = getActivity();
        if (a == null) {
            JSObject r = new JSObject();
            r.put("ok", false);
            call.resolve(r);
            return;
        }
        a.runOnUiThread(() -> {
            boolean ok = true;
            try {
                android.content.Intent i = new android.content.Intent(android.app.WallpaperManager.ACTION_CHANGE_LIVE_WALLPAPER);
                i.putExtra(android.app.WallpaperManager.EXTRA_LIVE_WALLPAPER_COMPONENT, new android.content.ComponentName(a, SkyWallpaper.class));
                a.startActivity(i);
            } catch (Exception e) {
                try {
                    a.startActivity(new android.content.Intent(android.app.WallpaperManager.ACTION_LIVE_WALLPAPER_CHOOSER));
                } catch (Exception e2) {
                    ok = false;
                }
            }
            JSObject r = new JSObject();
            r.put("ok", ok);
            call.resolve(r);
        });
    }

    @PluginMethod
    public void takeChecked(PluginCall call) {
        SharedPreferences sp = prefs();
        String c = sp.getString("checked", "[]");
        sp.edit().putString("checked", "[]").commit();
        JSArray items;
        try {
            items = new JSArray(c);
        } catch (JSONException e) {
            items = new JSArray();
        }
        JSObject r = new JSObject();
        r.put("items", items);
        call.resolve(r);
    }

    /* where the phone is, as last known: {lat, lon, name, at, perm}; lat is missing until the first fix */
    @PluginMethod
    public void getPlace(PluginCall call) {
        call.resolve(place());
    }

    private JSObject place() {
        JSObject r = new JSObject();
        HeroPlace.Place p = HeroPlace.load(getContext());
        if (p != null) {
            r.put("lat", p.lat);
            r.put("lon", p.lon);
            r.put("name", p.name);
            r.put("at", p.at);
            if (p.man) r.put("src", "man");
        }
        r.put("perm", word(getPermissionState("location")));
        r.put("always", always());
        return r;
    }

    private static String word(PermissionState s) {
        return s == PermissionState.GRANTED ? "granted" : s == PermissionState.DENIED ? "denied" : "prompt";
    }

    /* may the wallpaper look where the phone is while the app is closed? (before Android 10 the one permission is enough) */
    private String always() {
        if (getPermissionState("location") != PermissionState.GRANTED) return "prompt";
        if (android.os.Build.VERSION.SDK_INT < 29) return "granted";
        return word(getPermissionState("always"));
    }

    /* a town chosen from the list, for those who keep their location to themselves */
    @PluginMethod
    public void setPlace(PluginCall call) {
        Double la = call.getDouble("lat"), lo = call.getDouble("lon");
        if (la == null || lo == null || Math.abs(la) > 90 || Math.abs(lo) > 180) {
            call.reject("place");
            return;
        }
        try {
            HeroPlace.choose(getContext(), la, lo, call.getString("name", ""), call.getString("lang", "en"));
            call.resolve(place());
        } catch (Exception e) {
            call.reject("place");
        }
    }

    /* with an older WebView the page does not reach under the bars of the phone: what shows there takes the page's colour */
    @PluginMethod
    public void bars(PluginCall call) {
        try {
            final int c = android.graphics.Color.parseColor(call.getString("color", "#ECE7DF"));
            getActivity().runOnUiThread(() -> {
                getActivity().getWindow().getDecorView().setBackgroundColor(c);
                android.view.ViewParent p = getBridge().getWebView().getParent();
                if (p instanceof android.view.View) ((android.view.View) p).setBackgroundColor(c);
            });
            call.resolve();
        } catch (Exception e) {
            call.reject("color");
        }
    }

    /* «Удалить все данные»: the phone clears everything the app keeps, as its own settings do, and closes it */
    @PluginMethod
    public void wipe(PluginCall call) {
        android.app.ActivityManager am = (android.app.ActivityManager) getContext().getSystemService(android.content.Context.ACTIVITY_SERVICE);
        /* the widgets on the home screen keep their last picture until they are drawn again: first draw them empty */
        try {
            prefs().edit().clear().commit();
            TodayWidget.refreshAll(getContext());
            ShopWidget.refreshAll(getContext());
            CalWidget.refreshAll(getContext());
            HeroWidget.renderAll(getContext());
        } catch (Exception ignored) { }
        if (am == null || !am.clearApplicationUserData()) call.reject("wipe");
    }

    /* the wallpaper finds the town by itself: first the place while in use, then «always» (Android shows its own page) */
    @PluginMethod
    public void allowAlways(PluginCall call) {
        if (getPermissionState("location") != PermissionState.GRANTED) {
            requestPermissionForAlias("location", call, "alwaysFirst");
            return;
        }
        alwaysFirst(call);
    }

    @PermissionCallback
    private void alwaysFirst(PluginCall call) {
        if (getPermissionState("location") != PermissionState.GRANTED || android.os.Build.VERSION.SDK_INT < 29 || "granted".equals(always())) {
            call.resolve(place());
            return;
        }
        requestPermissionForAlias("always", call, "alwaysDone");
    }

    @PermissionCallback
    private void alwaysDone(PluginCall call) {
        call.resolve(place());
    }

    /* looks where the phone is: asks for the permission first when ask is set (the first time, or from the settings),
       otherwise only looks when allowed; answers once the look is done, and tells the page when the place changed */
    @PluginMethod
    public void locate(PluginCall call) {
        if (getPermissionState("location") != PermissionState.GRANTED) {
            if (Boolean.TRUE.equals(call.getBoolean("ask", false))) {
                requestPermissionForAlias("location", call, "locatePerm");
                return;
            }
            call.resolve(place());
            return;
        }
        look(call);
    }

    @PermissionCallback
    private void locatePerm(PluginCall call) {
        if (getPermissionState("location") == PermissionState.GRANTED) look(call);
        else call.resolve(place());
    }

    private void look(final PluginCall call) {
        final Context ctx = getContext();
        HeroPlace.refresh(ctx, Boolean.TRUE.equals(call.getBoolean("force", false)), call.getString("lang", ""), changed -> {
            JSObject r = place();
            if (changed) {
                notifyListeners("place", r);
                try {
                    HeroWidget.renderAll(ctx);
                } catch (RuntimeException e) {
                    /* the widget looks again on its own within a minute */
                }
            }
            call.resolve(r);
        });
    }

    /* «Видео»: the links shared to the app since the page last asked: [{text, title}] */
    @PluginMethod
    public void takeLinks(PluginCall call) {
        JSArray arr = new JSArray();
        synchronized (MainActivity.LINKS) {
            for (String[] l : MainActivity.LINKS) {
                JSObject x = new JSObject();
                x.put("text", l[0]);
                x.put("title", l[1]);
                arr.put(x);
            }
            MainActivity.LINKS.clear();
        }
        JSObject r = new JSObject();
        r.put("links", arr);
        call.resolve(r);
    }

    /* «Книги»: the files opened «with» the app or shared to it, read now while the app may still read them */
    private static final long BOOK_MAX = 60L * 1048576;

    @PluginMethod
    public void takeBooks(PluginCall call) {
        final List<Uri> list;
        synchronized (MainActivity.BOOKS) {
            list = new ArrayList<>(MainActivity.BOOKS);
            MainActivity.BOOKS.clear();
        }
        final Context ctx = getContext();
        new Thread(() -> {
            JSArray arr = new JSArray();
            long total = 0;
            for (Uri u : list) {
                try {
                    String name = "book";
                    long size = -1;
                    try (Cursor c = ctx.getContentResolver().query(u, new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE}, null, null, null)) {
                        if (c != null && c.moveToFirst()) {
                            int i = c.getColumnIndex(OpenableColumns.DISPLAY_NAME);
                            if (i >= 0 && !c.isNull(i)) name = c.getString(i);
                            int j = c.getColumnIndex(OpenableColumns.SIZE);
                            if (j >= 0 && !c.isNull(j)) size = c.getLong(j);
                        }
                    } catch (Exception e) { /* the name stays plain */ }
                    if (size > BOOK_MAX) continue;
                    ByteArrayOutputStream out = new ByteArrayOutputStream();
                    try (InputStream in = ctx.getContentResolver().openInputStream(u)) {
                        if (in == null) continue;
                        byte[] buf = new byte[65536];
                        int n;
                        while ((n = in.read(buf)) > 0) {
                            out.write(buf, 0, n);
                            if (out.size() > BOOK_MAX) break;
                        }
                    }
                    if (out.size() == 0 || out.size() > BOOK_MAX) continue;
                    total += out.size();
                    if (total > 2 * BOOK_MAX) break;
                    JSObject x = new JSObject();
                    x.put("name", name);
                    x.put("data", Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP));
                    arr.put(x);
                } catch (Exception e) { /* a file that cannot be read is left out */ }
            }
            JSObject r = new JSObject();
            r.put("books", arr);
            call.resolve(r);
        }).start();
    }

    /* the screen stays on while a book is open or read aloud */
    @PluginMethod
    public void keepScreen(PluginCall call) {
        final boolean on = Boolean.TRUE.equals(call.getBoolean("on", false));
        getActivity().runOnUiThread(() -> {
            if (on) getActivity().getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            else getActivity().getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        });
        call.resolve();
    }

    /* «Таймер решимости»: тишина — «Не беспокоить», пока идёт тень; the permission is the phone's own screen */
    @PluginMethod
    public void quietState(PluginCall call) {
        Context c = getContext();
        JSObject r = new JSObject();
        r.put("api", true);
        r.put("granted", Quiet.granted(c));
        r.put("mine", Quiet.mine(c));
        r.put("filter", Quiet.filter(c));
        call.resolve(r);
    }

    @PluginMethod
    public void quietAsk(PluginCall call) {
        try {
            android.content.Intent i = new android.content.Intent(android.provider.Settings.ACTION_NOTIFICATION_POLICY_ACCESS_SETTINGS);
            i.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(i);
            call.resolve();
        } catch (RuntimeException e) {
            call.reject("settings");
        }
    }

    /* the time of the bell comes as a whole number of milliseconds, too big for an int: read as a long */
    @PluginMethod
    public void quietStart(PluginCall call) {
        long until = call.getData().optLong("until", 0L);
        String name = call.getString("name", "");
        JSObject r = new JSObject();
        if (until > System.currentTimeMillis()) r.put("on", Quiet.start(getContext(), until, name));
        else {
            Quiet.channel(getContext(), name);
            r.put("on", 0);
        }
        call.resolve(r);
    }

    @PluginMethod
    public void quietStop(PluginCall call) {
        Quiet.stop(getContext());
        call.resolve();
    }

    @PluginMethod
    public void takeOpen(PluginCall call) {
        SharedPreferences sp = prefs();
        String o = sp.getString("open", "");
        sp.edit().remove("open").commit();
        JSObject r = new JSObject();
        r.put("open", o);
        call.resolve(r);
    }
}
