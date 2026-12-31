package app.vindica.diary;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;

import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.util.Locale;

/* The wallpaper's background, as in the app: the coat of arms of the town where the phone is on its country's flag
   (ArmsFind says which), the pictures kept in the app's files (arms/), a veil over them by the time of day so the
   words stay readable. Found anew when the place moves by the hundredth of a degree it is kept in, after a month, or
   after a failure not sooner than in ten minutes; meanwhile the last picture stays, and with none at all the sky. */
final class HeroArms {
    private static final String PREFS = "vindica_arms";
    private static volatile boolean busy;
    private static volatile long failAt;
    private static volatile String failKey = "";
    private static String lastS;
    private static JSONObject last;
    private static Bitmap flag, arms;
    private static String bmKey = "";

    private HeroArms() {}

    private static SharedPreferences prefs(Context ctx) {
        return ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    /* the picture now: {pk, cc, tq, town, flag {f, u, w, h}, arms {…}, ff, af, img, at}, or null */
    static synchronized JSONObject now(Context ctx) {
        String s = prefs(ctx).getString("now", null);
        if (s == null) return null;
        if (s.equals(lastS)) return last;
        lastS = s;
        try {
            last = new JSONObject(s);
        } catch (Exception e) {
            last = null;
        }
        return last;
    }

    /* what tells the pictures apart, for the wallpaper's own key */
    static String key(Context ctx) {
        JSONObject o = now(ctx);
        return o == null ? "" : o.optString("img");
    }

    private static File dir(Context ctx) {
        return new File(ctx.getFilesDir(), "arms");
    }

    private static boolean kept(Context ctx, JSONObject o) {
        File d = dir(ctx);
        String ff = o.optString("ff"), af = o.optString("af");
        return !ff.isEmpty() && new File(d, ff).length() > 0 && (af.isEmpty() || new File(d, af).length() > 0);
    }

    /* looks again when the place moved, the picture is a month old or its files are gone; changed runs when a new
       picture is ready. Runs on a thread of its own. */
    static void refresh(Context ctx, final Runnable changed) {
        if (ctx.getResources().getBoolean(R.bool.store)) return;
        final Context app = ctx.getApplicationContext();
        final double[] w = HeroPlace.where(app);
        if (w == null || busy) return;
        final String pk = String.format(Locale.US, "%.2f,%.2f", w[0], w[1]);
        long t = System.currentTimeMillis();
        JSONObject cur = now(app);
        if (cur != null && pk.equals(cur.optString("pk")) && t - cur.optLong("at") < ArmsFind.MONTH && kept(app, cur)) return;
        if (pk.equals(failKey) && t - failAt < 10 * 60000L) return;
        busy = true;
        /* the phone's own place (not Brașov by the clock) may also be asked of BigDataCloud */
        final boolean device = HeroPlace.load(app) != null;
        new Thread(() -> {
            boolean ok = false;
            try {
                SharedPreferences sp = prefs(app);
                JSONObject memo;
                try {
                    memo = new JSONObject(sp.getString("memo", "{}"));
                } catch (Exception e) {
                    memo = new JSONObject();
                }
                JSONObject r = ArmsFind.run(ArmsFind.http(), w[0], w[1], device, memo);
                File d = dir(app);
                if (!d.isDirectory() && !d.mkdirs()) throw new Exception("no folder");
                JSONObject f = r.getJSONObject("flag"), a = r.optJSONObject("arms");
                String ff = fetch(f.getString("u"), d), af = a == null ? "" : fetch(a.getString("u"), d);
                r.put("pk", pk).put("ff", ff).put("af", af).put("img", ff + "|" + af);
                sp.edit().putString("memo", memo.toString()).putString("now", r.toString()).apply();
                prune(d, ff, af);
                ok = true;
            } catch (Exception e) {
                failKey = pk;
                failAt = System.currentTimeMillis();
            } finally {
                busy = false;
                if (ok && changed != null) changed.run();
            }
        }, "vindica-arms").start();
    }

    private static String sha1(String s) throws Exception {
        byte[] h = MessageDigest.getInstance("SHA-1").digest(s.getBytes("UTF-8"));
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < 10; i++) b.append(String.format(Locale.US, "%02x", h[i]));
        return b.toString();
    }

    /* a picture into the folder once, under a name from its address; it must decode */
    private static String fetch(String url, File d) throws Exception {
        String name = sha1(url) + ".img";
        File f = new File(d, name);
        if (f.length() > 0) return name;
        File tmp = new File(d, name + ".part");
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(15000);
        c.setReadTimeout(30000);
        c.setRequestProperty("User-Agent", ArmsFind.UA);
        try {
            int code = c.getResponseCode();
            if (code != 200) throw new Exception("http " + code);
            try (InputStream in = c.getInputStream(); FileOutputStream out = new FileOutputStream(tmp)) {
                out.write(ArmsFind.read(in, 12000000));
            }
        } finally {
            c.disconnect();
        }
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inJustDecodeBounds = true;
        BitmapFactory.decodeFile(tmp.getPath(), o);
        if (o.outWidth <= 0 || o.outHeight <= 0 || !tmp.renameTo(f)) {
            //noinspection ResultOfMethodCallIgnored
            tmp.delete();
            throw new Exception("not a picture");
        }
        return name;
    }

    /* keeps the two pictures in use and the ten newest others, for going back and forth between towns */
    private static void prune(File d, String ff, String af) {
        File[] all = d.listFiles();
        if (all == null) return;
        java.util.Arrays.sort(all, (a, b) -> Long.compare(b.lastModified(), a.lastModified()));
        int others = 0;
        for (File f : all) {
            String n = f.getName();
            if (n.equals(ff) || n.equals(af)) continue;
            //noinspection ResultOfMethodCallIgnored
            if (n.endsWith(".part") || ++others > 10) f.delete();
        }
    }

    private static Bitmap decode(Context ctx, String name, int most) {
        if (name == null || name.isEmpty()) return null;
        String p = new File(dir(ctx), name).getPath();
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inJustDecodeBounds = true;
        BitmapFactory.decodeFile(p, o);
        if (o.outWidth <= 0) return null;
        int s = 1;
        while (Math.max(o.outWidth, o.outHeight) / (s * 2) >= most) s *= 2;
        o = new BitmapFactory.Options();
        o.inSampleSize = s;
        return BitmapFactory.decodeFile(p, o);
    }

    /* arms on an even light ground: the ground made transparent and the margins cut (ArmsFind.clean) */
    private static Bitmap clean(Bitmap b) {
        if (b == null) return null;
        int w = b.getWidth(), h = b.getHeight();
        int[] p = new int[w * h];
        b.getPixels(p, 0, w, 0, 0, w, h);
        int[] r = ArmsFind.clean(p, w, h);
        if (r == null) return b;
        Bitmap o = Bitmap.createBitmap(r[2], r[3], Bitmap.Config.ARGB_8888);
        o.setPixels(p, r[1] * w + r[0], w, 0, 0, r[2], r[3]);
        b.recycle();
        return o;
    }

    /* the veil: by day lighter, by night darker; in the light scheme a light one. The page's gbVeil */
    static int veil(boolean dark, double night) {
        return dark ? HeroMath.alpha(HeroMath.hex("#0E0C0A"), .5 + .16 * night) : HeroMath.alpha(HeroMath.hex("#F8F5EF"), .52);
    }

    /* the flag over the whole picture, the arms in the middle (at most three quarters of the width and two fifths of
       the height), the veil over both; false while there is no picture yet. night: 0 by day to 1 deep in the night */
    static boolean draw(Context ctx, Canvas c, int w, int h, boolean dark, double night) {
        JSONObject cur = now(ctx);
        if (cur == null) return false;
        String img = cur.optString("img");
        synchronized (HeroArms.class) {
            if (!img.equals(bmKey) || flag == null) {
                Bitmap f = decode(ctx, cur.optString("ff"), 2048);
                if (f == null) return false;
                Bitmap a = clean(decode(ctx, cur.optString("af"), 1100));
                flag = f;
                arms = a;
                bmKey = img;
            }
            Paint p = new Paint(Paint.FILTER_BITMAP_FLAG | Paint.DITHER_FLAG | Paint.ANTI_ALIAS_FLAG);
            c.drawBitmap(flag, null, new RectF(0, 0, w, h), p);
            if (arms != null) {
                float r = arms.getWidth() / (float) Math.max(1, arms.getHeight());
                boolean port = h >= w * .9f;
                float dp = ctx.getResources().getDisplayMetrics().density;
                float bw = port ? Math.min(w * .74f, 560 * dp) : w * .42f, bh = port ? h * .42f : h * .62f;
                float aw = bw, ah = aw / r;
                if (ah > bh) {
                    ah = bh;
                    aw = ah * r;
                }
                float cx = w / 2f, cy = h * .48f;
                c.drawBitmap(arms, null, new RectF(cx - aw / 2, cy - ah / 2, cx + aw / 2, cy + ah / 2), p);
            }
        }
        Paint v = new Paint();
        v.setColor(veil(dark, night));
        c.drawRect(0, 0, w, h, v);
        return true;
    }
}
