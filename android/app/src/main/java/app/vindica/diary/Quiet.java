package app.vindica.diary;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.media.AudioAttributes;
import android.net.Uri;
import android.os.Build;

/* «Таймер решимости»: тишина. While the shadow moves the phone is in «Не беспокоить» (the person allows it once, in the
   phone's settings); after the bell everything is as it was. If it was on already it is the person's own and is not
   touched. The bell comes on its own channel, as an alarm, so it is heard through the quiet. The end is kept here as
   well: the quiet goes at the bell even with the app closed, and after a restart of the phone it is armed again, or
   ended if its time has passed (QuietEnd) */
final class Quiet {
    static final String PREFS = "vindica.quiet", CH = "tma";

    private Quiet() {}

    static NotificationManager nm(Context c) {
        return (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
    }

    static SharedPreferences sp(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    static boolean granted(Context c) {
        NotificationManager m = nm(c);
        return m != null && m.isNotificationPolicyAccessGranted();
    }

    static boolean mine(Context c) {
        return sp(c).getBoolean("mine", false);
    }

    static int filter(Context c) {
        NotificationManager m = nm(c);
        return m == null ? NotificationManager.INTERRUPTION_FILTER_UNKNOWN : m.getCurrentInterruptionFilter();
    }

    /* 1: the quiet is on until the time given; 2: it was on already, the person's own; 0: not allowed */
    static int start(Context c, long until, String name) {
        channel(c, name);
        if (!granted(c)) return 0;
        NotificationManager m = nm(c);
        if (!mine(c)) {
            int f = m.getCurrentInterruptionFilter();
            if (f != NotificationManager.INTERRUPTION_FILTER_ALL && f != NotificationManager.INTERRUPTION_FILTER_UNKNOWN) return 2;
            try {
                m.setInterruptionFilter(NotificationManager.INTERRUPTION_FILTER_PRIORITY);
            } catch (SecurityException e) {
                return 0;
            }
        }
        sp(c).edit().putBoolean("mine", true).putLong("until", until).commit();
        arm(c, until);
        return 1;
    }

    static void stop(Context c) {
        disarm(c);
        if (!mine(c)) return;
        boolean nv = sp(c).getBoolean("novib", false);
        sp(c).edit().clear().putBoolean("novib", nv).commit();
        if (!granted(c)) return;
        NotificationManager m = nm(c);
        /* from Android 15 the app's quiet is a mode of its own, and ending it leaves the person's alone; before, only
           the quiet set here is lifted, not one chosen since */
        try {
            if (Build.VERSION.SDK_INT >= 35 || m.getCurrentInterruptionFilter() == NotificationManager.INTERRUPTION_FILTER_PRIORITY)
                m.setInterruptionFilter(NotificationManager.INTERRUPTION_FILTER_ALL);
        } catch (SecurityException e) {
            /* the permission was taken back meanwhile: the phone's own settings end it */
        }
    }

    private static PendingIntent end(Context c) {
        Intent i = new Intent(c, QuietEnd.class).setAction(QuietEnd.END);
        return PendingIntent.getBroadcast(c, 770078, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    static void arm(Context c, long at) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        PendingIntent pi = end(c);
        try {
            if (Build.VERSION.SDK_INT >= 31 && !am.canScheduleExactAlarms()) am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi);
            else am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi);
        } catch (SecurityException e) {
            am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi);
        }
    }

    static void disarm(Context c) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am != null) am.cancel(end(c));
    }

    /* the bell as an alarm: heard through «Не беспокоить»; the name in the person's language, from the page */
    static void channel(Context c, String name) {
        if (Build.VERSION.SDK_INT < 26) return;
        NotificationManager m = nm(c);
        if (m == null) return;
        String label = name == null || name.trim().isEmpty() ? "Таймер решимости" : name.trim();
        /* a channel keeps its vibration for ever: without it there is another one */
        boolean nv = sp(c).getBoolean("novib", false);
        String id = nv ? CH + "v" : CH;
        NotificationChannel ch = m.getNotificationChannel(id);
        if (ch != null) {
            if (!label.contentEquals(ch.getName())) {
                ch.setName(label);
                m.createNotificationChannel(ch);
            }
            return;
        }
        ch = new NotificationChannel(id, label, NotificationManager.IMPORTANCE_HIGH);
        ch.setSound(Uri.parse("android.resource://" + c.getPackageName() + "/" + R.raw.bell),
            new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());
        ch.enableVibration(!nv);
        ch.setBypassDnd(true);
        ch.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
        m.createNotificationChannel(ch);
    }
}
