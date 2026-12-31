package app.vindica.diary;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Locale;

/* The weather for the live wallpaper: Open-Meteo for where the phone is (HeroPlace; Brașov on a Romanian clock
   until it is known), asked again every half hour while the wallpaper is in view and whenever the place changes,
   kept in vindica_widget. Shown as the page shows its weather, «Брашов: пасмурно, +3°», after the hour; cloud cover
   also greys the sky and hides the stars. */
final class HeroWeather {
    static final String KEY = "hero.wx";
    private static final long FRESH = 30 * 60000L, OLD = 3 * 3600000L;
    private static volatile boolean busy;
    private static volatile long tried;
    private static String lastS;
    private static Now lastN;

    private HeroWeather() {}

    static final class Now {
        long at;
        double t, cover, wind, lat = Double.NaN, lon = Double.NaN;
        int code;
    }

    static synchronized Now get(Context ctx) {
        SharedPreferences sp = ctx.getSharedPreferences(ShopWidget.PREFS, Context.MODE_PRIVATE);
        String s = sp.getString(KEY, null);
        if (s == null) return null;
        if (s.equals(lastS)) return lastN;
        lastS = s;
        lastN = null;
        try {
            JSONObject o = new JSONObject(s);
            Now n = new Now();
            n.at = o.optLong("at");
            n.t = o.optDouble("t", 0);
            n.code = o.optInt("code", 0);
            n.cover = o.optDouble("cover", 0);
            n.wind = o.optDouble("wind", 0);
            n.lat = o.optDouble("lat", Double.NaN);
            n.lon = o.optDouble("lon", Double.NaN);
            lastN = n;
            return n;
        } catch (Exception e) {
            return null;
        }
    }

    /* is the last answer for this place? (the weather of a town left behind is not shown) */
    private static boolean here(Context ctx, Now n) {
        double[] w = HeroPlace.where(ctx);
        if (w == null) return false;
        return Double.isNaN(n.lat) ? !HeroPlace.has : HeroPlace.km(n.lat, n.lon, w[0], w[1]) < 8;
    }

    static boolean stale(Context ctx, long now) {
        Now n = get(ctx);
        return n == null || now - n.at > FRESH || !here(ctx, n);
    }

    /* asks again when the last answer is older than half an hour (after a failure not sooner than in five minutes),
       or at once when asked to; done runs afterwards */
    static void refresh(Context ctx, boolean force, Runnable done) {
        final Context app = ctx.getApplicationContext();
        long now = System.currentTimeMillis();
        if (busy || (!force && (!stale(app, now) || now - tried < 5 * 60000L))) return;
        busy = true;
        tried = now;
        new Thread(() -> {
            try {
                fetch(app);
            } catch (Exception e) {
                /* no network: the last answer stays for three hours, then the weather simply is not shown */
            } finally {
                busy = false;
                if (done != null) done.run();
            }
        }, "vindica-weather").start();
    }

    private static void fetch(Context ctx) throws Exception {
        long now = System.currentTimeMillis();
        double[] w = HeroPlace.where(ctx);
        if (w == null) return;
        final boolean met = ctx.getResources().getBoolean(R.bool.store);
        String url = met ? String.format(Locale.US, "https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=%.2f&lon=%.2f", w[0], w[1]) : String.format(Locale.US, "https://api.open-meteo.com/v1/forecast?latitude=%.3f&longitude=%.3f"
            + "&current=temperature_2m,weather_code,cloud_cover,wind_speed_10m&wind_speed_unit=ms&timezone=auto", w[0], w[1]);
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(10000);
        c.setReadTimeout(10000);
        c.setRequestProperty("User-Agent", met ? "Vindica/1.0 github.com/stratualeksandr-eng/vindica" : "Vindica (app.vindica.diary)");
        try (InputStream in = c.getInputStream()) {
            ByteArrayOutputStream b = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int k;
            while ((k = in.read(buf)) > 0) b.write(buf, 0, k);
            JSONObject cur = met ? met(new JSONObject(b.toString("UTF-8")), now) : new JSONObject(b.toString("UTF-8")).getJSONObject("current");
            JSONObject o = new JSONObject();
            o.put("at", now);
            o.put("t", cur.optDouble("temperature_2m", 0));
            o.put("code", cur.optInt("weather_code", 0));
            o.put("cover", Math.max(0, Math.min(1, cur.optDouble("cloud_cover", 0) / 100)));
            o.put("wind", cur.optDouble("wind_speed_10m", 0));
            o.put("lat", w[0]);
            o.put("lon", w[1]);
            ctx.getSharedPreferences(ShopWidget.PREFS, Context.MODE_PRIVATE).edit().putString(KEY, o.toString()).apply();
        } finally {
            c.disconnect();
        }
    }

    /* MET Norway's answer in the words of the other one: the hour that is now, its symbol as a WMO code */
    private static JSONObject met(JSONObject a, long now) throws Exception {
        org.json.JSONArray t = a.getJSONObject("properties").getJSONArray("timeseries");
        java.text.SimpleDateFormat f = new java.text.SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US);
        f.setTimeZone(java.util.TimeZone.getTimeZone("UTC"));
        JSONObject q = t.getJSONObject(0);
        for (int i = 1; i < t.length() && f.parse(t.getJSONObject(i).getString("time")).getTime() <= now; i++) q = t.getJSONObject(i);
        JSONObject d = q.getJSONObject("data"), x = d.getJSONObject("instant").getJSONObject("details");
        JSONObject n = d.optJSONObject("next_1_hours");
        if (n == null) n = d.optJSONObject("next_6_hours");
        JSONObject o = new JSONObject();
        o.put("temperature_2m", x.optDouble("air_temperature", 0));
        o.put("cloud_cover", x.optDouble("cloud_area_fraction", 0));
        o.put("wind_speed_10m", x.optDouble("wind_speed", 0));
        o.put("weather_code", n == null ? 3 : code(n.getJSONObject("summary").optString("symbol_code")));
        return o;
    }

    static int code(String y) {
        if (y.contains("thunder")) return 95;
        if (y.startsWith("clearsky")) return 0;
        if (y.startsWith("fair")) return 1;
        if (y.startsWith("partlycloudy")) return 2;
        if (y.startsWith("cloudy")) return 3;
        if (y.startsWith("fog")) return 45;
        int h = y.startsWith("heavy") ? 2 : y.startsWith("light") ? 0 : 1;
        boolean sh = y.contains("showers");
        if (y.contains("sleet")) return h == 2 ? 69 : 68;
        if (y.contains("snow")) return sh ? (h == 2 ? 86 : 85) : new int[]{71, 73, 75}[h];
        if (y.contains("rain")) return (sh ? new int[]{80, 81, 82} : new int[]{61, 63, 65})[h];
        return 3;
    }

    /* «Пасмурно, +3°», or nothing when the last answer is more than three hours old or for another place */
    static String text(Context ctx, String lang, long now) {
        Now n = get(ctx);
        if (n == null || now - n.at > OLD || !here(ctx, n)) return "";
        long t = Math.round(n.t);
        return phrase(n.code, lang) + ", " + (t > 0 ? "+" : t < 0 ? "−" : "") + Math.abs(t) + "°";
    }

    /* rain or snow now, by the WMO code: {kind, how hard}; kind 0 nothing, 1 rain, 2 snow, 3 both (sleet, freezing
       drizzle and rain), how hard 1 to 3. Shown only while the answer is under an hour and a half old and for here */
    static int[] precip(int c) {
        if (c >= 51 && c <= 55) return new int[]{1, c == 55 ? 2 : 1};
        if (c == 56 || c == 57) return new int[]{3, 1};
        if (c == 61) return new int[]{1, 1};
        if (c == 63) return new int[]{1, 2};
        if (c == 65) return new int[]{1, 3};
        if (c == 66 || c == 67) return new int[]{3, c == 66 ? 1 : 2};
        if (c == 68 || c == 69) return new int[]{3, c == 68 ? 1 : 3};
        if (c == 71 || c == 77) return new int[]{2, 1};
        if (c == 73) return new int[]{2, 2};
        if (c == 75) return new int[]{2, 3};
        if (c >= 80 && c <= 82) return new int[]{1, c - 79};
        if (c == 85) return new int[]{2, 2};
        if (c == 86) return new int[]{2, 3};
        if (c >= 95) return new int[]{1, 3};
        return new int[]{0, 0};
    }

    static int[] precipNow(Context ctx, long now) {
        Now n = get(ctx);
        if (n == null || now - n.at > 90 * 60000L || !here(ctx, n)) return new int[]{0, 0};
        return precip(n.code);
    }

    static double cover(Context ctx, long now) {
        Now n = get(ctx);
        return n == null || now - n.at > OLD || !here(ctx, n) ? 0 : n.cover;
    }

    /* the WMO weather codes, in words: Russian, Romanian or English, as the page is */
    static String phrase(int c, String lang) {
        final boolean ro = "ro".equals(lang), en = "en".equals(lang);
        if (c == 0) return ro ? "Senin" : en ? "Clear" : "Ясно";
        if (c == 1) return ro ? "Predominant senin" : en ? "Mostly clear" : "Преимущественно ясно";
        if (c == 2) return ro ? "Parțial noros" : en ? "Partly cloudy" : "Переменная облачность";
        if (c == 3) return ro ? "Înnorat" : en ? "Overcast" : "Пасмурно";
        if (c == 45 || c == 48) return ro ? "Ceață" : en ? "Fog" : "Туман";
        if (c == 51 || c == 53 || c == 55) return ro ? "Burniță" : en ? "Drizzle" : "Морось";
        if (c == 56 || c == 57) return ro ? "Burniță înghețată" : en ? "Freezing drizzle" : "Ледяная морось";
        if (c == 61) return ro ? "Ploaie slabă" : en ? "Light rain" : "Небольшой дождь";
        if (c == 63) return ro ? "Ploaie" : en ? "Rain" : "Дождь";
        if (c == 65) return ro ? "Ploaie puternică" : en ? "Heavy rain" : "Сильный дождь";
        if (c == 66 || c == 67) return ro ? "Ploaie înghețată" : en ? "Freezing rain" : "Ледяной дождь";
        if (c == 68 || c == 69) return ro ? "Lapoviță" : en ? "Sleet" : "Мокрый снег";
        if (c == 71) return ro ? "Ninsoare slabă" : en ? "Light snow" : "Небольшой снег";
        if (c == 73) return ro ? "Ninsoare" : en ? "Snow" : "Снег";
        if (c == 75) return ro ? "Ninsoare puternică" : en ? "Heavy snow" : "Сильный снег";
        if (c == 77) return ro ? "Grăunțe de zăpadă" : en ? "Snow grains" : "Снежная крупа";
        if (c == 80 || c == 81) return ro ? "Averse" : en ? "Showers" : "Ливень";
        if (c == 82) return ro ? "Averse puternice" : en ? "Heavy showers" : "Сильный ливень";
        if (c == 85 || c == 86) return ro ? "Averse de ninsoare" : en ? "Snow showers" : "Снегопад";
        if (c == 95) return ro ? "Furtună" : en ? "Thunderstorm" : "Гроза";
        if (c == 96 || c == 99) return ro ? "Furtună cu grindină" : en ? "Thunderstorm with hail" : "Гроза с градом";
        return ro ? "Vreme" : en ? "Weather" : "Погода";
    }
}
