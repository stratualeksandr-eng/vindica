package app.vindica.diary;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;

import javax.imageio.ImageIO;

/* The wallpaper's choice of arms on the real services (Nominatim, Wikidata, Commons): what ArmsFind finds for each
   place and whether both pictures really come and decode. Never asks BigDataCloud (that is for the phone itself).
     java -cp json.jar:out app.vindica.diary.ArmsCheck results/java.json "Брашов=45.65,25.61" … */
public final class ArmsCheck {
    private static String pic(JSONObject p) {
        if (p == null) return "-";
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(p.getString("u")).openConnection();
            c.setRequestProperty("User-Agent", ArmsFind.UA);
            int code = c.getResponseCode();
            if (code != 200) return "http " + code;
            try (InputStream in = c.getInputStream()) {
                java.awt.image.BufferedImage im = ImageIO.read(in);
                return im == null ? "not a picture" : im.getWidth() + "x" + im.getHeight();
            }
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
            } catch (Exception e) {
                r = new JSONObject().put("error", String.valueOf(e));
            }
            r.put("name", nv[0]);
            out.put(r);
            JSONObject ar = r.optJSONObject("arms"), fl = r.optJSONObject("flag");
            System.out.println("::notice title=Обои: " + nv[0] + "::" + (r.has("error") ? r.optString("error")
                : r.optString("cc") + " " + r.optString("tq") + (r.optBoolean("town") ? " герб города «" : " герб страны «") + (ar == null ? "-" : ar.optString("f"))
                + "» (" + r.optString("armsGot") + ") на «" + (fl == null ? "-" : fl.optString("f")) + "» (" + r.optString("flagGot") + ")"));
            Thread.sleep(1500);
        }
        Files.write(Paths.get(a[0]), out.toString(1).getBytes(StandardCharsets.UTF_8));
    }
}
