// Проверка пробной сборки для Google Play на эмуляторе: первый запуск, город из списка, настоящая погода, удаление данных
import { execSync } from 'node:child_process';
import fs from 'node:fs';
const run = c => execSync(c, { encoding: 'utf8', maxBuffer: 5e7, timeout: 60000 }), wait = s => new Promise(r => setTimeout(r, s * 1000));
const ID = 'com.vindicatetibi.app', A = ID + '/app.vindica.diary.MainActivity', OUT = 'shots', log = [];
fs.mkdirSync(OUT, { recursive: true });
const say = (k, v) => { log.push(k + ': ' + (typeof v === 'string' ? v : JSON.stringify(v))); console.log(log.at(-1)); fs.writeFileSync(OUT + '/log.txt', log.join('\n')); };
const shot = n => { run(`adb shell screencap -p /data/local/tmp/s.png`); run(`adb pull /data/local/tmp/s.png ${OUT}/${n}.png`); };
let id = 0;
async function ev0(js) {
  run(`adb forward tcp:9333 localabstract:webview_devtools_remote_${run('adb shell pidof ' + ID).trim()}`);
  const t = (await (await fetch('http://localhost:9333/json')).json()).find(x => x.type === 'page');
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  const v = await new Promise(r => { const n = ++id; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id === n) r(d.result.exceptionDetails ? 'ERR ' + d.result.exceptionDetails.exception?.description : d.result.result.value); }; ws.send(JSON.stringify({ id: n, method: 'Runtime.evaluate', params: { expression: js, awaitPromise: true, returnByValue: true, userGesture: true } })); });
  ws.close(); return v;
}
const ev = js => Promise.race([ev0(js), new Promise((_, j) => setTimeout(() => j(new Error('no answer: ' + js.slice(0, 80))), 45000))]);
const T = s => ev(`(()=>{const e=document.querySelector('${s}');return e&&!e.hidden?e.innerText.replace(/\\n+/g,' | ').slice(0,500):null})()`);
const LIGHT = `(()=>{const s=document.createElement('style');s.textContent='*,*::before,*::after{backdrop-filter:none!important;-webkit-backdrop-filter:none!important;animation:none!important;filter:none!important;text-shadow:none!important}';document.head.appendChild(s);return 1})()`;
async function scenario() {
  run(`adb shell am start -W -n ${A}`); await wait(12); await ev(LIGHT);
  say('window', run('adb shell dumpsys window | grep mCurrentFocus').trim()); /* no permission question at the first start */
  say('onboard', await T('#sheet')); shot('1-start');
  await ev(`document.querySelector('#plc-in').value='Brasov';document.querySelector('#plc-f').requestSubmit();1`); await wait(3);
  say('towns', await T('#plc-res')); await ev(`document.querySelector('[data-plc="0"]').click();1`); await wait(1);
  await ev(`document.querySelector('#ob-go').click();1`); await wait(9);
  say('weather', await T('#g-hour')); shot('2-today');
  say('met', await ev(`localStorage.getItem('vindica.met')?.slice(0,160)||'none'`)); say('page error', await ev(`String(window.__err||'')`));
  await ev(`document.querySelector('.tab[data-tab=entries]').click();1`); await wait(1); await ev(`document.querySelector('#btn-settings').click();1`); await wait(2); shot('3-settings');
  await ev(`document.querySelector('[data-play=privacy]').click();1`); await wait(2); say('privacy', (await T('#sheet') || '').slice(0, 120)); shot('4-privacy');
  /* таймер решимости: сдвинутые часы оставляют ему 25 секунд, приложение уходит с экрана, звонит телефон */
  try { run(`adb shell pm grant ${ID} android.permission.POST_NOTIFICATIONS`); } catch (e) {}
  await ev(`document.querySelector('[data-close]')?.click();document.querySelector('.tab[data-tab=practices]').click();1`); await wait(1);
  await ev(`document.querySelector('#guides [data-guide=timer]').click();1`); await wait(1); await ev(`document.querySelector('[data-tmm="5"]').click();1`);
  await ev(`(()=>{const n=Date.now;Date.now=()=>n()-275000;document.querySelector('#tm-go').click();Date.now=n;return 1})()`); await wait(4);
  say('timer', await T('#tm-x')); say('focus', run('adb shell dumpsys window | grep mCurrentFocus').trim()); shot('6-timer'); run('adb shell input keyevent KEYCODE_HOME'); await wait(45);
  const nt = run('adb shell dumpsys notification --noredact'); say('timer rang', { shown: /770077/.test(nt.split('mArchive')[0]), sound: (nt.match(/mId='tm'[^\n]*?mSound=(\S+?),/) || [])[1] || (nt.match(/android\.resource:\/\/[^ ,]*bell/) || [])[0] || 'none' });
  run('adb shell cmd statusbar expand-notifications'); await wait(3); shot('7-bell'); run('adb shell cmd statusbar collapse');
  run(`adb shell am start -W -n ${A}`); await wait(4); say('question', (await T('#tm-x') || '').slice(0, 160)); shot('8-question');
  run(`adb shell am force-stop ${ID}`); run(`adb shell am start -W -n ${A}`); await wait(9); await ev(LIGHT);
  say('second start', await T('#g-hour')); say('sheet', await ev(`document.querySelector('#sheet').hidden`));
  await ev(`document.querySelector('.tab[data-tab=entries]').click();1`); await wait(1); await ev(`document.querySelector('#btn-settings').click();1`); await wait(2);
  await ev(`document.querySelector('[data-play=wipe]').click();1`); await wait(1);
  await ev(`setTimeout(()=>document.querySelector('[data-play=wipe2]').click(),300);1`); await wait(5);
  let p = ''; try { p = run('adb shell pidof ' + ID).trim(); } catch (e) {} say('closed by wipe', !p);
  run(`adb shell am start -W -n ${A}`); await wait(10); say('after wipe', (await T('#sheet') || '').slice(0, 80)); say('kept', await ev(`Object.keys(localStorage).join()`)); shot('5-wiped');
}
try {
  await wait(75); run('adb install -r ' + process.argv[2]);
  for (let n = 1; ; n++) { try { say('try', n); await scenario(); break; } catch (e) { say('broke', String(e).slice(0, 300)); try { fs.writeFileSync(OUT + '/crash' + n + '.txt', run('adb logcat -d -b crash -t 300') + run('adb logcat -d -b main -t 400')); } catch (_) {} if (n >= 3) throw e; try { run('adb shell pm clear ' + ID); } catch (_) {} } }
} catch (e) { say('FAILED', String(e && e.stack || e)); try { shot('x'); fs.writeFileSync(OUT + '/logcat.txt', run('adb logcat -d -b crash -b main -t 1500')); } catch (_) {} }
process.exit(0);
