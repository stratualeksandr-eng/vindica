package app.vindica.diary;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Pattern;

/* Which coat of arms on which flag for a place, as the page's gbFind finds them: the town and the country from
   OpenStreetMap (Nominatim; on the phone the free BigDataCloud lookup when that fails), the town's arms (P94, else
   its seal P158) and the country's flag (P41) and arms from Wikidata, the pictures' addresses from Wikimedia Commons
   at 1280 pixels. A town without arms gets the country's. The memo keeps what was found per country and per town for
   a month. Plain Java and org.json, so it is also tried outside the phone (scripts/ArmsCheck.java). */
final class ArmsFind {
    static final String UA = "Vindica/1.0 (app.vindica.diary; +https://github.com/stratualeksandr-eng/vindica)";
    static final long MONTH = 30L * 86400000L;
    /* what the lookup returns for an area wider than a town: no town arms there */
    private static final Pattern WIDE = Pattern.compile("country|state|region|province|county|state_district|district|continent|archipelago|island|islet|sea|ocean");
    private static final Pattern Q = Pattern.compile("Q\\d+");
    private static final Pattern CC = Pattern.compile("[A-Z]{2}");

    interface Net {
        String get(String url) throws Exception;
    }

    private ArmsFind() {}

    static Net http() {
        return url -> {
            HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
            c.setConnectTimeout(15000);
            c.setReadTimeout(20000);
            c.setRequestProperty("User-Agent", UA);
            c.setRequestProperty("Accept-Language", "en");
            try {
                int code = c.getResponseCode();
                if (code != 200) throw new Exception("http " + code + " " + url);
                try (InputStream in = c.getInputStream()) {
                    return new String(read(in, 4000000), "UTF-8");
                }
            } finally {
                c.disconnect();
            }
        };
    }

    static byte[] read(InputStream in, int most) throws Exception {
        ByteArrayOutputStream b = new ByteArrayOutputStream();
        byte[] buf = new byte[16384];
        int k;
        while ((k = in.read(buf)) > 0) {
            b.write(buf, 0, k);
            if (b.size() > most) throw new Exception("too big");
        }
        return b.toByteArray();
    }

    static String enc(String s) {
        try {
            return URLEncoder.encode(s, "UTF-8").replace("+", "%20");
        } catch (Exception e) {
            return s;
        }
    }

    /* {country code, the town's item or "", the country's item or ""} */
    static String[] where(Net n, double lat, double lon) throws Exception {
        JSONObject j = new JSONObject(n.get(String.format(Locale.US, "https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=10"
            + "&extratags=1&addressdetails=1&accept-language=en&lat=%.4f&lon=%.4f", lat, lon)));
        JSONObject a = j.optJSONObject("address");
        String cc = a == null ? "" : a.optString("country_code", "").toUpperCase(Locale.ROOT);
        if (!CC.matcher(cc).matches()) throw new Exception("no country");
        JSONObject x = j.optJSONObject("extratags");
        String q = x == null ? "" : x.optString("wikidata", ""), t = j.optString("addresstype", "");
        return new String[]{cc, Q.matcher(q).matches() && !WIDE.matcher(t).matches() ? q : "", ""};
    }

    /* the same from BigDataCloud's areas: the smallest one named as the town, else the smallest of level 7 and below */
    static String[] whereBdc(Net n, double lat, double lon) throws Exception {
        JSONObject j = new JSONObject(n.get(String.format(Locale.US, "https://api.bigdatacloud.net/data/reverse-geocode-client"
            + "?localityLanguage=en&latitude=%.4f&longitude=%.4f", lat, lon)));
        String cc = j.optString("countryCode", "").toUpperCase(Locale.ROOT);
        if (!CC.matcher(cc).matches()) throw new Exception("no country");
        JSONObject li = j.optJSONObject("localityInfo");
        JSONArray ad = li == null ? null : li.optJSONArray("administrative");
        String city = j.optString("city", "").toLowerCase(Locale.ROOT), loc = j.optString("locality", "").toLowerCase(Locale.ROOT);
        String byName = "", byLevel = "", country = "";
        int nl = -1, ll = -1;
        if (ad != null) {
            for (int i = 0; i < ad.length(); i++) {
                JSONObject e = ad.optJSONObject(i);
                if (e == null) continue;
                String q = e.optString("wikidataId", "");
                int lv = e.optInt("adminLevel", 0);
                if (!Q.matcher(q).matches()) continue;
                if (lv == 2) {
                    if (country.isEmpty()) country = q;
                    continue;
                }
                if (lv < 2) continue;
                String nm = e.optString("name", "").toLowerCase(Locale.ROOT);
                if (!nm.isEmpty() && (nm.equals(city) || nm.equals(loc)) && lv > nl) {
                    nl = lv;
                    byName = q;
                }
                if (lv >= 7 && lv > ll) {
                    ll = lv;
                    byLevel = q;
                }
            }
        }
        return new String[]{cc, !byName.isEmpty() ? byName : byLevel, country};
    }

    /* the country's item by its ISO code */
    static String countryQ(Net n, String cc) throws Exception {
        JSONObject j = new JSONObject(n.get("https://www.wikidata.org/w/api.php?action=query&list=search&srlimit=3&format=json&srsearch="
            + enc("haswbstatement:P297=" + cc)));
        JSONObject q = j.optJSONObject("query");
        JSONArray s = q == null ? null : q.optJSONArray("search");
        JSONObject f = s != null && s.length() > 0 ? s.optJSONObject(0) : null;
        String t = f == null ? "" : f.optString("title", "");
        if (!Q.matcher(t).matches()) throw new Exception("no country item");
        return t;
    }

    /* the best statement's file: not deprecated, preferred before normal, current (no end time) before past */
    static String claim(Net n, String q, String p) throws Exception {
        JSONObject j = new JSONObject(n.get("https://www.wikidata.org/w/api.php?action=wbgetclaims&format=json&entity=" + q + "&property=" + p));
        JSONObject cl = j.optJSONObject("claims");
        JSONArray a = cl == null ? null : cl.optJSONArray(p);
        String best = "";
        int bs = -1;
        if (a != null) {
            for (int i = 0; i < a.length(); i++) {
                JSONObject c = a.optJSONObject(i);
                if (c == null || "deprecated".equals(c.optString("rank"))) continue;
                JSONObject m = c.optJSONObject("mainsnak");
                if (m == null || !"value".equals(m.optString("snaktype"))) continue;
                JSONObject dv = m.optJSONObject("datavalue");
                Object v = dv == null ? null : dv.opt("value");
                if (!(v instanceof String) || ((String) v).isEmpty()) continue;
                JSONObject qu = c.optJSONObject("qualifiers");
                int s = ("preferred".equals(c.optString("rank")) ? 2 : 0) + (qu != null && qu.has("P582") ? 0 : 1);
                if (s > bs) {
                    bs = s;
                    best = (String) v;
                }
            }
        }
        return best;
    }

    static String arms(Net n, String q) throws Exception {
        String a = claim(n, q, "P94");
        return a.isEmpty() ? claim(n, q, "P158") : a;
    }

    /* a file's name as Commons writes it: spaces, the first letter capital */
    static String norm(String s) {
        s = s.replace('_', ' ').trim();
        return s.isEmpty() ? s : s.substring(0, 1).toUpperCase(Locale.ROOT) + s.substring(1);
    }

    private static Map<String, String> pairs(JSONArray a) {
        Map<String, String> m = new HashMap<>();
        if (a != null) {
            for (int i = 0; i < a.length(); i++) {
                JSONObject o = a.optJSONObject(i);
                if (o != null) m.put(o.optString("from"), o.optString("to"));
            }
        }
        return m;
    }

    /* the pictures' addresses at 1280 pixels (the original when it is smaller), by the files' names */
    static Map<String, JSONObject> files(Net n, List<String> names) throws Exception {
        LinkedHashSet<String> want = new LinkedHashSet<>();
        for (String s : names) if (s != null && !s.isEmpty()) want.add(norm(s));
        Map<String, JSONObject> out = new HashMap<>();
        if (want.isEmpty()) return out;
        StringBuilder t = new StringBuilder();
        for (String s : want) t.append(t.length() > 0 ? "|" : "").append("File:").append(s);
        JSONObject j = new JSONObject(n.get("https://commons.wikimedia.org/w/api.php?action=query&format=json&redirects=1&prop=imageinfo"
            + "&iiprop=url%7Csize&iiurlwidth=1280&titles=" + enc(t.toString())));
        JSONObject q = j.optJSONObject("query");
        if (q == null) return out;
        Map<String, String> nz = pairs(q.optJSONArray("normalized")), rd = pairs(q.optJSONArray("redirects"));
        Map<String, JSONObject> by = new HashMap<>();
        JSONObject pages = q.optJSONObject("pages");
        if (pages != null) {
            for (Iterator<String> it = pages.keys(); it.hasNext(); ) {
                JSONObject p = pages.optJSONObject(it.next());
                JSONArray ii = p == null ? null : p.optJSONArray("imageinfo");
                JSONObject i = ii != null && ii.length() > 0 ? ii.optJSONObject(0) : null;
                if (i == null) continue;
                String u = i.optString("thumburl", "");
                if (u.isEmpty()) u = i.optString("url", "");
                if (u.isEmpty()) continue;
                JSONObject o = new JSONObject();
                o.put("u", u);
                o.put("w", i.has("thumbwidth") ? i.optInt("thumbwidth") : i.optInt("width"));
                o.put("h", i.has("thumbheight") ? i.optInt("thumbheight") : i.optInt("height"));
                by.put(p.optString("title"), o);
            }
        }
        for (String s : want) {
            String k = "File:" + s;
            if (nz.containsKey(k)) k = nz.get(k);
            if (rd.containsKey(k)) k = rd.get(k);
            JSONObject o = by.get(k);
            if (o != null) {
                o.put("f", s);
                out.put(s, o);
            }
        }
        return out;
    }

    /* a picture of arms on an even light ground (white or grey, as some raster ones on Commons are): the ground that
       touches the edges becomes transparent (softly near its colour), then the empty margins are cut away. p: the
       pixels as ARGB, not premultiplied, changed in place. Returns {x, y, w, h} of what to keep, or null when nothing
       needs doing. The page's gbClean does the same */
    static int[] clean(int[] p, int w, int h) {
        if (w < 2 || h < 2) return null;
        int c0 = p[0], R = (c0 >> 16) & 255, G = (c0 >> 8) & 255, B = c0 & 255;
        boolean even = R + G + B >= 540;
        for (int k : new int[]{0, w - 1, (h - 1) * w, h * w - 1}) {
            int c = p[k];
            if ((c >>> 24) < 250 || Math.abs(((c >> 16) & 255) - R) + Math.abs(((c >> 8) & 255) - G) + Math.abs((c & 255) - B) > 30) even = false;
        }
        boolean changed = false;
        if (even) {
            final int T = 60;
            boolean[] seen = new boolean[w * h];
            int[] q = new int[w * h];
            int qh = 0, qt = 0;
            for (int i = 0; i < w; i++) {
                for (int n : new int[]{i, (h - 1) * w + i}) if (!seen[n]) { seen[n] = true; q[qt++] = n; }
            }
            for (int j = 0; j < h; j++) {
                for (int n : new int[]{j * w, j * w + w - 1}) if (!seen[n]) { seen[n] = true; q[qt++] = n; }
            }
            while (qh < qt) {
                int n = q[qh++], c = p[n];
                int dd = Math.abs(((c >> 16) & 255) - R) + Math.abs(((c >> 8) & 255) - G) + Math.abs((c & 255) - B);
                if (dd > T) continue;
                int a = dd <= T / 2 ? 0 : Math.min(c >>> 24, Math.round(255f * (dd - T / 2f) / (T / 2f)));
                p[n] = (a << 24) | (c & 0xFFFFFF);
                int i = n % w;
                if (i > 0 && !seen[n - 1]) { seen[n - 1] = true; q[qt++] = n - 1; }
                if (i < w - 1 && !seen[n + 1]) { seen[n + 1] = true; q[qt++] = n + 1; }
                if (n >= w && !seen[n - w]) { seen[n - w] = true; q[qt++] = n - w; }
                if (n < w * (h - 1) && !seen[n + w]) { seen[n + w] = true; q[qt++] = n + w; }
            }
            changed = true;
        }
        int x0 = w, y0 = h, x1 = -1, y1 = -1;
        for (int j = 0; j < h; j++) {
            for (int i = 0; i < w; i++) {
                if ((p[j * w + i] >>> 24) > 16) {
                    if (i < x0) x0 = i;
                    if (i > x1) x1 = i;
                    if (j < y0) y0 = j;
                    if (j > y1) y1 = j;
                }
            }
        }
        if (x1 < 0) return null;
        int m = Math.round(Math.max(x1 - x0, y1 - y0) * .01f);
        x0 = Math.max(0, x0 - m);
        y0 = Math.max(0, y0 - m);
        x1 = Math.min(w - 1, x1 + m);
        y1 = Math.min(h - 1, y1 + m);
        int cw = x1 - x0 + 1, ch = y1 - y0 + 1;
        if (!changed && cw >= w * .96f && ch >= h * .96f) return null;
        return new int[]{x0, y0, cw, ch};
    }

    /* what to show at a place: {cc, cq, tq, town, flag {f, u, w, h}, arms {…} or none, at}. device: the place is the
       phone's own, so BigDataCloud may be asked when Nominatim fails. memo, in and out: {cc: {RO: {q, flag, arms, at}},
       tw: {Q…: {arms, at}}} */
    static JSONObject run(Net n, double lat, double lon, boolean device, JSONObject memo) throws Exception {
        long now = System.currentTimeMillis();
        String[] w;
        try {
            w = where(n, lat, lon);
        } catch (Exception e) {
            if (!device) throw e;
            w = whereBdc(n, lat, lon);
        }
        String cc = w[0], tq = w[1];
        JSONObject ccs = memo.optJSONObject("cc"), tws = memo.optJSONObject("tw");
        if (ccs == null) memo.put("cc", ccs = new JSONObject());
        if (tws == null) memo.put("tw", tws = new JSONObject());
        JSONObject C = ccs.optJSONObject(cc);
        if (C == null || now - C.optLong("at") > MONTH || C.optJSONObject("flag") == null) {
            String q = !w[2].isEmpty() ? w[2] : C != null && Q.matcher(C.optString("q", "")).matches() ? C.optString("q") : countryQ(n, cc);
            String fl = claim(n, q, "P41"), ar = arms(n, q);
            C = new JSONObject().put("q", q).put("at", now);
            if (!fl.isEmpty()) C.put("flag", new JSONObject().put("f", fl));
            if (!ar.isEmpty()) C.put("arms", new JSONObject().put("f", ar));
        }
        JSONObject T = tq.isEmpty() ? null : tws.optJSONObject(tq);
        if (!tq.isEmpty() && (T == null || now - T.optLong("at") > MONTH)) {
            String a = arms(n, tq);
            T = new JSONObject().put("at", now);
            if (!a.isEmpty()) T.put("arms", new JSONObject().put("f", a));
        }
        JSONObject[] pics = {C.optJSONObject("flag"), C.optJSONObject("arms"), T == null ? null : T.optJSONObject("arms")};
        List<String> need = new ArrayList<>();
        for (JSONObject p : pics) if (p != null && p.optString("u", "").isEmpty()) need.add(p.optString("f"));
        if (!need.isEmpty()) {
            Map<String, JSONObject> F = files(n, need);
            for (JSONObject p : pics) {
                if (p == null || !p.optString("u", "").isEmpty()) continue;
                JSONObject f = F.get(norm(p.optString("f")));
                if (f != null) {
                    p.put("u", f.optString("u"));
                    p.put("w", f.optInt("w"));
                    p.put("h", f.optInt("h"));
                }
            }
        }
        ccs.put(cc, C);
        if (T != null) tws.put(tq, T);
        JSONObject flag = pics[0];
        if (flag == null || flag.optString("u", "").isEmpty()) throw new Exception("no flag for " + cc);
        boolean town = pics[2] != null && !pics[2].optString("u", "").isEmpty();
        JSONObject arms = town ? pics[2] : pics[1] != null && !pics[1].optString("u", "").isEmpty() ? pics[1] : null;
        JSONObject r = new JSONObject().put("cc", cc).put("cq", C.optString("q")).put("tq", tq).put("town", town).put("flag", flag).put("at", now);
        if (arms != null) r.put("arms", arms);
        return r;
    }
}
