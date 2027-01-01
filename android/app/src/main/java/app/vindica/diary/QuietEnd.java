package app.vindica.diary;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/* the end of the quiet of «Таймер решимости»: at the time of the bell; after a restart of the phone or an update of
   the app it is armed again, or ended if its time has passed */
public class QuietEnd extends BroadcastReceiver {
    static final String END = "app.vindica.diary.QUIET_END";

    @Override
    public void onReceive(Context c, Intent i) {
        String a = i == null ? null : i.getAction();
        if (!END.equals(a)) {
            if (!Quiet.mine(c)) return;
            long until = Quiet.sp(c).getLong("until", 0);
            if (until > System.currentTimeMillis()) {
                Quiet.arm(c, until);
                return;
            }
        }
        Quiet.stop(c);
    }
}
