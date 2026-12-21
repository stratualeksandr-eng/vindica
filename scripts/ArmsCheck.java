package app.vindica.diary;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;

import java.awt.image.BufferedImage;

import javax.imageio.ImageIO;

/* The wallpaper's choice of arms on the real services (Nominatim, Wikidata, Commons): what ArmsFind finds for each
   place and whether both pictures really come and decode. Never asks BigDataCloud (that is for the phone itself).
     java -cp json.jar:out app.vindica.diary.ArmsCheck results/java.json "Брашов=45.65,25.61" … */
public final class ArmsCheck {
    private static BufferedImage got;

    private static String pic(JSONObject p) {
        got = null;
        if (p == null) return "-";
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(p.getString("u")).openConnection();
            c.setRequestProperty("User-Agent", ArmsFind.UA);
            int code = c.getResponseCode();
            if (code != 200) return "http " + code;
            try (InputStream in = c.getInputStream()) {
                got = ImageIO.read(in);
                return got == null ? "not a picture" : got.getWidth() + "x" + got.getHeight();
            }
        } catch (Exception e) {
            return String.valueOf(e);
        }
    }

    /* the arms as the wallpaper draws them (ArmsFind.clean), on a grey check so the transparency shows */
    private static String cleaned(String out) throws Exception {
        if (got == null) return "-";
        int w = got.getWidth(), h = got.getHeight();
        int[] p = got.getRGB(0, 0, w, h, null, 0, w);
        int[] r = ArmsFind.clean(p, w, h);
        int x0 = r == null ? 0 : r[0], y0 = r == null ? 0 : r[1], cw = r == null ? w : r[2], ch = r == null ? h : r[3];
        BufferedImage o = new BufferedImage(cw, ch, BufferedImage.TYPE_INT_ARGB);
        o.setRGB(0, 0, cw, ch, p, y0 * w + x0, w);
        BufferedImage bg = new BufferedImage(cw, ch, BufferedImage.TYPE_INT_RGB);
        java.awt.Graphics2D g = bg.createGraphics();
        for (int y = 0; y < ch; y += 24) for (int x = 0; x < cw; x += 24) { g.setColor(((x + y) / 24) % 2 == 0 ? new java.awt.Color(0x7A7A7A) : new java.awt.Color(0x5A5A5A)); g.fillRect(x, y, 24, 24); }
        g.drawImage(o, 0, 0, null);
        g.dispose();
        ImageIO.write(bg, "png", new java.io.File(out));
        return r == null ? "as is" : "cut to " + cw + "x" + ch + " from " + w + "x" + h;
    }

    /* every value of a picture property, with its rank and whether it has an end time */
    private static String all(String q, String prop) {
        try {
            JSONObject j = new JSONObject(ArmsFind.http().get("https://www.wikidata.org/w/api.php?action=wbgetclaims&format=json&entity=" + q + "&property=" + prop));
            JSONArray a = j.optJSONObject("claims") == null ? null : j.getJSONObject("claims").optJSONArray(prop);
            StringBuilder b = new StringBuilder();
            if (a != null) for (int i = 0; i < a.length(); i++) {
                JSONObject c = a.getJSONObject(i), m = c.optJSONObject("mainsnak");
                Object v = m == null || m.optJSONObject("datavalue") == null ? null : m.getJSONObject("datavalue").opt("value");
                b.append(b.length() > 0 ? "; " : "").append(v).append(" [").append(c.optString("rank")).append(c.optJSONObject("qualifiers") != null && c.getJSONObject("qualifiers").has("P582") ? ", ended" : "").append("]");
            }
            return b.toString();
        } catch (Exception e) {
            return String.valueOf(e);
        }
    }

    public static void main(String[] a) throws Exception {
        JSONObject memo = new JSONObject();
        JSONArray out = new JSONArray();
        for (int i = 1; i < a.length; i++) {
            String[] nv = a[i].split("="), ll = nv[1].split(",");
            JSONObject r;
            try {
                r = ArmsFind.run(ArmsFind.http(), Double.parseDouble(ll[0]), Double.parseDouble(ll[1]), false, memo);
                r.put("flagGot", pic(r.optJSONObject("flag")));
                r.put("armsGot", pic(r.optJSONObject("arms")));
                r.put("armsClean", cleaned(Paths.get(a[0]).getParent().resolve(nv[0] + "-arms.png").toString()));
                if (!r.optString("tq").isEmpty()) r.put("townP94", all(r.optString("tq"), "P94")).put("townP158", all(r.optString("tq"), "P158"));
                r.put("countryP94", all(r.optString("cq"), "P94"));
            } catch (Exception e) {
                r = new JSONObject().put("error", String.valueOf(e));
            }
            r.put("name", nv[0]);
            out.put(r);
            JSONObject ar = r.optJSONObject("arms"), fl = r.optJSONObject("flag");
            System.out.println("::notice title=Обои: " + nv[0] + "::" + (r.has("error") ? r.optString("error")
                : r.optString("cc") + " " + r.optString("tq") + (r.optBoolean("town") ? " герб города «" : " герб страны «") + (ar == null ? "-" : ar.optString("f"))
                + "» (" + r.optString("armsGot") + ", " + r.optString("armsClean") + ") на «" + (fl == null ? "-" : fl.optString("f")) + "» (" + r.optString("flagGot") + ")"));
            Thread.sleep(1500);
        }
        Files.write(Paths.get(a[0]), out.toString(1).getBytes(StandardCharsets.UTF_8));
    }
}
