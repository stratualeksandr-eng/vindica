package app.vindica.diary;

import android.content.Intent;
import android.content.pm.ShortcutInfo;
import android.content.pm.ShortcutManager;
import android.graphics.drawable.Icon;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    /* «Книги»: files opened «with» the app or shared to it, waiting for the page to take them */
    static final List<Uri> BOOKS = new ArrayList<>();
    /* «Видео»: links shared to the app, {text, title}, waiting for the page to take them */
    static final List<String[]> LINKS = new ArrayList<>();
    private boolean restoring;
    private boolean ready;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        /* the system brings back the old intent when it recreates the screen: the widget's request was already handled then */
        restoring = savedInstanceState != null;
        registerPlugin(VindicaWidgetPlugin.class);
        super.onCreate(savedInstanceState);
        nightBehind();
        if (getBridge() != null) getBridge().getWebView().setWebChromeClient(new FullscreenChrome(getBridge()));
        /* opened by a widget from cold: the page picks the request up once its data is in */
        if (!restoring) {
            keepOpen(getIntent());
            keepBook(getIntent());
            keepLink(getIntent());
        }
        restoring = false;
        ready = true;
        noteShortcut();
    }

    /* until the page draws itself, and behind it, its own colour of the hour: no light or black flash at night */
    private void nightBehind() {
        try {
            String cal = getSharedPreferences(ShopWidget.PREFS, MODE_PRIVATE).getString(CalWidget.KEY, "{}");
            boolean dark = CalWidget.dark(this, new org.json.JSONObject(cal).optString("look", "sun"), System.currentTimeMillis());
            int c = dark ? 0xFF0E1628 : 0xFFF4F0E9;
            getWindow().getDecorView().setBackgroundColor(c);
            if (getBridge() != null) getBridge().getWebView().setBackgroundColor(c);
        } catch (Exception e) {
            /* the colour from the settings stays */
        }
    }

    /* «Заметка» in the menu under a long press on the app's icon: a clean note, the way a widget asks for its page.
       Set from here, not from a file: the two versions of the app have different ids, and the name follows the phone's language */
    private void noteShortcut() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.N_MR1) return;
        try {
            ShortcutManager m = getSystemService(ShortcutManager.class);
            if (m == null) return;
            Intent i = new Intent(this, MainActivity.class).setAction(Intent.ACTION_MAIN).putExtra(ShopWidget.EXTRA_OPEN, "note");
            m.setDynamicShortcuts(Collections.singletonList(new ShortcutInfo.Builder(this, "note")
                .setShortLabel(getString(R.string.shortcut_note))
                .setIcon(Icon.createWithResource(this, R.drawable.ic_shortcut_note))
                .setIntent(i)
                .build()));
        } catch (Exception e) {
            /* a launcher without shortcuts, or too many calls: the app works the same */
        }
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        if (restoring) return;
        /* the app was already running: tell the page right away */
        if (keepBook(intent) && ready && getBridge() != null) getBridge().triggerWindowJSEvent("vindicabook");
        if (keepLink(intent) && ready && getBridge() != null) getBridge().triggerWindowJSEvent("vindicalink");
        if (!keepOpen(intent)) return;
        if (ready && getBridge() != null) getBridge().triggerWindowJSEvent("vindicawidget");
    }

    /* a book opened «with» the app from the downloads, or shared to it: kept until the page asks for it */
    @SuppressWarnings("deprecation")
    private boolean keepBook(Intent intent) {
        if (intent == null) return false;
        String a = intent.getAction();
        List<Uri> got = new ArrayList<>();
        if (Intent.ACTION_VIEW.equals(a)) {
            Uri u = intent.getData();
            if (u != null && "content".equals(u.getScheme())) got.add(u);
        } else if (Intent.ACTION_SEND.equals(a)) {
            Uri u = intent.getParcelableExtra(Intent.EXTRA_STREAM);
            if (u != null) got.add(u);
        } else if (Intent.ACTION_SEND_MULTIPLE.equals(a)) {
            ArrayList<Uri> us = intent.getParcelableArrayListExtra(Intent.EXTRA_STREAM);
            if (us != null) got.addAll(us);
        }
        if (got.isEmpty()) return false;
        synchronized (BOOKS) {
            BOOKS.addAll(got);
        }
        intent.setAction(Intent.ACTION_MAIN);
        intent.setData(null);
        intent.removeExtra(Intent.EXTRA_STREAM);
        return true;
    }

    /* a link shared to the app (YouTube, Instagram, a message with a link): kept until the page asks for it.
       A shared file was already taken by keepBook, which clears the action */
    private boolean keepLink(Intent intent) {
        if (intent == null || !Intent.ACTION_SEND.equals(intent.getAction())) return false;
        CharSequence t = intent.getCharSequenceExtra(Intent.EXTRA_TEXT);
        if (t == null || t.length() == 0) return false;
        CharSequence s = intent.getCharSequenceExtra(Intent.EXTRA_SUBJECT);
        String text = t.length() > 20000 ? t.subSequence(0, 20000).toString() : t.toString();
        synchronized (LINKS) {
            LINKS.add(new String[]{text, s == null ? "" : s.toString()});
        }
        intent.setAction(Intent.ACTION_MAIN);
        intent.removeExtra(Intent.EXTRA_TEXT);
        intent.removeExtra(Intent.EXTRA_SUBJECT);
        return true;
    }

    /* a widget asked to open the shopping list («shop»), to add to it («add»), «Сегодня» («today»), or the icon's menu asked for a clean note («note»): the page picks it up when it is ready */
    private boolean keepOpen(Intent intent) {
        String what = intent != null ? intent.getStringExtra(ShopWidget.EXTRA_OPEN) : null;
        if (what == null) return false;
        intent.removeExtra(ShopWidget.EXTRA_OPEN);
        getSharedPreferences(ShopWidget.PREFS, MODE_PRIVATE).edit().putString("open", what).apply();
        return true;
    }
}
