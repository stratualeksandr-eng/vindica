package app.vindica.diary;

import android.app.Activity;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.os.Bundle;
import android.util.DisplayMetrics;
import android.widget.FrameLayout;
import android.widget.ImageView;

import org.json.JSONObject;

/* Debug builds only: draws the live wallpaper's picture (SkyScene) full screen for the emulator's screenshots in CI
   (scripts/widget-shot.sh), and below it, at a quarter of the width, the «Сегодня» widget's own background.
   Extras: bg — stoa or marble; t — the moment, ms; look — sun, day or dark. */
public class SkyShot extends Activity {
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        String bg = getIntent().getStringExtra("bg"), look = getIntent().getStringExtra("look");
        long t = getIntent().getLongExtra("t", System.currentTimeMillis());
        try {
            JSONObject o = new JSONObject();
            o.put("v", 1);
            o.put("lang", "ru");
            o.put("look", look == null ? "sun" : look);
            o.put("bg", bg == null ? "stoa" : bg);
            getSharedPreferences(ShopWidget.PREFS, Context.MODE_PRIVATE).edit().putString(HeroWidget.KEY, o.toString()).commit();
        } catch (Exception e) {
            /* the scene falls back on its own words */
        }
        DisplayMetrics dm = getResources().getDisplayMetrics();
        int w = dm.widthPixels, h = dm.heightPixels;
        Bitmap pic = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
        Canvas c = new Canvas(pic);
        new SkyScene().draw(this, c, w, h, t);
        boolean dark = "dark".equals(look) || (!"day".equals(look) && !HeroMath.isDay(t, java.util.TimeZone.getDefault()));
        if ("marble".equals(bg)) {
            Bitmap m = HeroDraw.marble(this, w / 2, h / 4, dark);
            c.drawBitmap(m, null, new android.graphics.RectF(w * .7f, h * .78f, w * .95f, h * .78f + w * .25f * h / 4f / (w / 2f)), null);
        }
        ImageView iv = new ImageView(this);
        iv.setImageBitmap(pic);
        iv.setScaleType(ImageView.ScaleType.FIT_XY);
        FrameLayout host = new FrameLayout(this);
        host.addView(iv, new FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));
        setContentView(host);
    }
}
