import { execSync } from 'node:child_process';
import fs from 'node:fs';
const run = c => execSync(c, { encoding: 'utf8', maxBuffer: 5e7, timeout: 60000 });
const sh = c => { for (let i = 0; ; i++) try { return run(c); } catch (e) { if (i > 3 || /pidof/.test(c)) throw e; console.log('retry', c, String(e.stderr || '')); try { run('sleep 8; timeout 40 adb wait-for-device'); } catch (_) {} } };
const wait = s => new Promise(r => setTimeout(r, s * 1000));
const OUT = 'shots', log = [];
const say = (k, v) => { log.push(k + ': ' + (typeof v === 'string' ? v : JSON.stringify(v))); console.log(log.at(-1)); fs.writeFileSync(OUT + '/log.txt', log.join('\n')); };
const shot = n => sh(`adb shell screencap -p /data/local/tmp/s.png && adb pull /data/local/tmp/s.png ${OUT}/${n}.png`);
const A = 'app.vindica.diary/.MainActivity';
const share = (t, s) => sh(`adb shell "am start -W -a android.intent.action.SEND -t text/plain -n ${A} --es android.intent.extra.TEXT '${t}' --es android.intent.extra.SUBJECT '${s}'"`);
fs.mkdirSync(OUT, { recursive: true });
let id = 0;
const ev = js => Promise.race([ev0(js), new Promise((_, j) => setTimeout(() => j(new Error('no answer: ' + js.slice(0, 80))), 45000))]);
async function ev0(js) {
  const pid = sh('adb shell pidof app.vindica.diary').trim();
  sh(`adb forward tcp:9333 localabstract:webview_devtools_remote_${pid}`);
  const L = await (await fetch('http://localhost:9333/json')).json(), t = L.find(x => x.type === 'page' && /localhost/.test(x.url)) || L[0];
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  const v = await new Promise(r => { const n = ++id; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id === n) r(d.result.exceptionDetails ? 'ERR ' + d.result.exceptionDetails.exception?.description : d.result.result.value); }; ws.send(JSON.stringify({ id: n, method: 'Runtime.evaluate', params: { expression: js, awaitPromise: true, returnByValue: true, userGesture: true } })); });
  ws.close(); return v;
}
const T = s => ev(`(()=>{const e=document.querySelector('${s}');return e&&!e.hidden?e.innerText.replace(/\\n+/g,' | ').slice(0,300):null})()`);
async function scenario() {
  sh(`adb shell am start -W -n ${A}`); await wait(12);
  await ev(`localStorage.setItem('vindica.lang','ru');localStorage.setItem('vindica.ptg',Date.now());localStorage.setItem('vindica.ptw',Date.now());1`);
  sh('adb shell am force-stop app.vindica.diary');
  share('https://youtu.be/jNQXAC9IVRw?si=abc', ''); await wait(14);
  say('cold', await T('#vd-card')); shot('1-cold');
  await ev(`document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));1`); await wait(1);
  share('https://www.youtube.com/watch?v=aqz-KE-bpKQ', 'Watch'); await wait(5);
  say('warm', await T('#toast')); say('card', await T('#vd-card'));
  await ev(`document.querySelector('#vd-card').scrollIntoView({block:'center'});1`); await wait(2); shot('2-card');
  await ev(`document.querySelector('#vd-card .btn.red').click();1`); await wait(12); shot('3-player');
  say('player', await T('#sheet')); say('rect', await ev(`(()=>{const r=document.querySelector('.vd-fr iframe').getBoundingClientRect();return [r.x,r.y,r.width,r.height,devicePixelRatio]})()`));
  say('full', await ev(`document.querySelector('.vd-fr iframe').requestFullscreen().then(()=>'ok',e=>String(e))`)); await wait(4); shot('4-full');
  sh('adb shell input keyevent 4'); await wait(3); shot('5-back');
  say('after back', await ev(`[!!document.fullscreenElement,document.querySelector('#sheet').hidden]`));
  sh('adb shell input keyevent 4'); await wait(2); say('after back 2', await ev(`[!!document.fullscreenElement,document.querySelector('#sheet').hidden]`));
}
try {
  await wait(75);
  sh('adb install -r ' + process.argv[2]);
  sh('adb shell pm grant app.vindica.diary android.permission.POST_NOTIFICATIONS || true');
  try { run('adb shell pm grant app.vindica.diary android.permission.ACCESS_COARSE_LOCATION'); run('adb logcat -G 8M'); } catch (_) {}
  say('resolves', sh(`adb shell cmd package query-activities --brief -a android.intent.action.SEND -t text/plain`).split('\n').filter(x => /vindica/.test(x)).join());
  for (let n = 1; ; n++) { try { say('try', n); await scenario(); break; } catch (e) { say('broke', String(e).slice(0, 300)); if (n >= 3) throw e; try { run('adb shell pm clear app.vindica.diary'); run('adb shell pm grant app.vindica.diary android.permission.ACCESS_COARSE_LOCATION'); run('adb shell pm grant app.vindica.diary android.permission.POST_NOTIFICATIONS'); } catch (_) {} } }
} catch (e) { say('FAILED', String(e && e.stack || e)); try { fs.writeFileSync(OUT + '/logcat.txt', sh('adb logcat -d -b crash') + '\n=====EXIT\n' + sh('adb shell dumpsys activity exit-info app.vindica.diary') + '\n=====\n' + sh('adb logcat -d | grep -iE "vindica|chromium|capacitor|libc |DEBUG|lowmemory" | tail -400')); } catch (_) {} try { shot('x'); } catch (_) {} }
process.exit(0);
