#!/bin/sh
# «На сегодня» on the emulator: installs the debug build and photographs the widget as the home screen draws it
# (WidgetShot), with the sample list for today: light; after two circles touched; small (the lines that do not fit);
# dark.   sh scripts/widget-shot.sh <apk> <folder>
set -e
APK="$1"; OUT="$2"
mkdir -p "$OUT"
adb install -r "$APK"
D0=$(date -u +%F); D1=$(date -u -d tomorrow +%F); D2=$(date -u -d '2 days' +%F)
B64=$(sed -e "s/__D0__/$D0/g" -e "s/__D1__/$D1/g" -e "s/__D2__/$D2/g" scripts/widget-sample.json | base64 -w0)
A=app.vindica.diary/.WidgetShot
shot() { sleep 4; adb exec-out screencap -p > "$OUT/$1.png"; }
adb shell cmd uimode night no || true
adb shell "am start -S -W -n $A --es b64 $B64 --ei w 330 --ei h 600"; shot today-light
adb shell "am start -S -W -n $A --es marks 'hb:water|$D0;tk:tA|$D0' --ei w 330 --ei h 600"; shot today-marked
adb shell "am start -S -W -n $A --ei w 330 --ei h 300"; shot today-small
adb shell cmd uimode night yes || true
sleep 2
adb shell "am start -S -W -n $A --ei w 330 --ei h 600"; shot today-dark
adb shell cmd uimode night no || true
# the live wallpaper with each background, by day and by night (UTC 09:00 and 20:00: midday and night in Brașov)
S=app.vindica.diary/.SkyShot
TD=$(date -u -d "$D0 09:00" +%s)000; TN=$(date -u -d "$D0 20:00" +%s)000
for BG in stoa marble; do
  adb shell "am start -S -W -n $S --es bg $BG --el t $TD"; shot sky-$BG-day
  adb shell "am start -S -W -n $S --es bg $BG --el t $TN"; shot sky-$BG-night
done
echo "$D0" > "$OUT/date.txt"
