package app.vindica.diary;

import android.app.Activity;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.webkit.WebChromeClient;
import android.widget.FrameLayout;

import androidx.activity.OnBackPressedCallback;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;

import com.getcapacitor.Bridge;
import com.getcapacitor.BridgeWebChromeClient;

/* «Видео»: the full-screen button of a player. Capacitor refuses full screen, so here the player's own view is laid
   over the whole window, turns with the phone, and goes away with the button or the «back» gesture */
class FullscreenChrome extends BridgeWebChromeClient {
    private final Activity activity;
    private FrameLayout box;
    private WebChromeClient.CustomViewCallback done;
    private int turned;
    private final OnBackPressedCallback back = new OnBackPressedCallback(false) {
        @Override
        public void handleOnBackPressed() {
            onHideCustomView();
        }
    };

    FullscreenChrome(Bridge bridge) {
        super(bridge);
        activity = bridge.getActivity();
    }

    @Override
    public void onShowCustomView(View view, WebChromeClient.CustomViewCallback callback) {
        if (box != null) {
            callback.onCustomViewHidden();
            return;
        }
        done = callback;
        turned = activity.getRequestedOrientation();
        box = new FrameLayout(activity);
        box.setBackgroundColor(Color.BLACK);
        box.addView(view, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        Window w = activity.getWindow();
        ((ViewGroup) w.getDecorView()).addView(box, new ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        box.setKeepScreenOn(true);
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(w, box);
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        c.hide(WindowInsetsCompat.Type.systemBars());
        activity.setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_FULL_SENSOR);
        /* added anew each time, so that it is asked before the page's own «back» */
        back.remove();
        ((androidx.activity.ComponentActivity) activity).getOnBackPressedDispatcher().addCallback(back);
        back.setEnabled(true);
    }

    @Override
    public void onHideCustomView() {
        if (box == null) return;
        back.setEnabled(false);
        back.remove();
        Window w = activity.getWindow();
        box.removeAllViews();
        ((ViewGroup) w.getDecorView()).removeView(box);
        box = null;
        WindowCompat.getInsetsController(w, w.getDecorView()).show(WindowInsetsCompat.Type.systemBars());
        activity.setRequestedOrientation(turned);
        WebChromeClient.CustomViewCallback d = done;
        done = null;
        if (d != null) d.onCustomViewHidden();
    }
}
