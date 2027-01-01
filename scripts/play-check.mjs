// Проверка пробной сборки для Google Play на эмуляторе: первый запуск, город из списка, настоящая погода, удаление данных
import { execSync } from 'node:child_process';
import fs from 'node:fs';
const run = c => execSync(c, { encoding: 'utf8', maxBuffer: 5e7, timeout: 60000 }), wait = s => new Promise(r => setTimeout(r, s * 1000));
const OPEN = (fs.readFileSync('android/app/src/main/java/app/vindica/diary/ShopWidget.java', 'utf8').match(/EXTRA_OPEN = "([^"]+)"/) || [])[1];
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
  /* тишина: «Не беспокоить» разрешено заранее (как это сделал бы человек в настройках); таймер её включает, звон снимает и слышен сквозь неё */
  const zen = () => { let g = '', f = ''; try { g = run('adb shell settings get global zen_mode').trim(); } catch (e) {} try { f = (run('adb shell dumpsys notification').match(/mZenMode=(\S+)/) || [])[1] || ''; } catch (e) {} return g + '/' + f; };
  try { run(`adb shell cmd notification allow_dnd ${ID}`); } catch (e) { say('allow_dnd', String(e).slice(0, 160)); }
  try { run(`adb shell appops set ${ID} SCHEDULE_EXACT_ALARM allow`); } catch (e) {}
  say('zen before', zen());
  await ev(`document.querySelector('[data-close]')?.click();document.querySelector('.tab[data-tab=practices]').click();1`); await wait(1);
  await ev(`document.querySelector('#guides [data-guide=timer]').click();1`); await wait(1); await ev(`document.querySelector('[data-tmm="5"]').click();1`);
  await ev(`(()=>{const n=Date.now;Date.now=()=>n()-275000;document.querySelector('#tm-go').click();Date.now=n;return 1})()`); await wait(4);
  say('timer', await T('#tm-x')); say('focus', run('adb shell dumpsys window | grep mCurrentFocus').trim());
  say('quiet on', { zen: zen(), tm: await ev(`localStorage.getItem('vindica.tm')`), line: await ev(`(document.querySelector('.tm-qs')||{}).innerText||''`) });
  shot('6-timer'); run('adb shell input keyevent KEYCODE_HOME'); await wait(45);
  const nt = run('adb shell dumpsys notification --noredact'), live = nt.split('mArchive')[0], rec = (live.match(/id=770077[\s\S]*?(?=NotificationRecord\(|$)/) || [''])[0];
  say('timer rang', { shown: /770077/.test(live), channel: (rec.match(/channel=(\w+)/) || [])[1] || '?', intercepted: /intercept=true/.test(rec), tma: /mId='tma'[^\n]*USAGE_ALARM/.test(nt), sound: (nt.match(/mId='tma'[^\n]*?mSound=(\S+?),/) || nt.match(/mId='tm'[^\n]*?mSound=(\S+?),/) || [])[1] || 'none' });
  say('zen after bell', zen());
  run('adb shell cmd statusbar expand-notifications'); await wait(3); shot('7-bell'); run('adb shell cmd statusbar collapse');
  run(`adb shell am start -W -n ${A}`); await wait(4); say('question', (await T('#tm-x') || '').slice(0, 160)); shot('8-question');
  /* раньше срока: тишина уходит вместе с таймером; своё «Не беспокоить» человека таймер не трогает */
  await ev(`(()=>{const a=document.getElementById('tm-a');if(a){a.value='проверка';a.dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('tm-f').requestSubmit()}return 1})()`); await wait(2);
  await ev(`openTimer(5);1`); await wait(2); await ev(`document.querySelector('#tm-go').click();1`); await wait(4);
  say('quiet 2', zen()); await ev(`document.querySelector('#tm-end').click();1`); await wait(3); say('zen after early end', zen());
  try { run('adb shell cmd notification set_dnd priority'); } catch (e) {} await wait(2); say('own zen', zen());
  await ev(`document.querySelector('#tm-go').click();1`); await wait(4); say('own quiet', { zen: zen(), toast: await ev(`document.getElementById('toast').textContent`) });
  await ev(`document.querySelector('#tm-end').click();1`); await wait(3); say('own after end', zen());
  try { run('adb shell cmd notification set_dnd off'); } catch (e) {} await wait(1); say('zen off', zen());
  await ev(`document.querySelector('[data-close]')?.click();1`); await wait(1);
  run(`adb shell am force-stop ${ID}`); run(`adb shell am start -W -n ${A}`); await wait(9); await ev(LIGHT);
  say('second start', await T('#g-hour'));
  /* «Античный пейзаж» на своём месте; «Заметка» из меню иконки открывает чистую заметку, из неё растёт карта, мысль уходит в дела */
  say('land', await ev(`(()=>{const e=document.querySelector('#sky-ant');return e?{stage:e.dataset.stage,win:document.querySelector('#land-win').style.height,kept:localStorage.getItem('vindica.land')}:null})()`)); shot('9-land');
  say('shortcut', (run('adb shell dumpsys shortcut').match(/id=note[^\n]{0,120}/) || ['none'])[0]);
  run(`adb shell am start -W -a android.intent.action.MAIN -n ${A} --es ${OPEN} note`); await wait(4); say('note', await ev(`!!document.querySelector('#frm #x0')`)); shot('10-note');
  await ev(`(()=>{document.querySelector('#x0').value='Проверка карты';document.querySelector('#note-mm').click();return 1})()`); await wait(2);
  for (const w of ['Первая ветка', 'Вторая ветка', 'Третья ветка']) { await ev(`(()=>{const a=document.querySelector('[data-mma=add]');if(a)a.click();document.querySelector('#mm-in').value='${w}';document.querySelector('#mm-f').requestSubmit();return 1})()`); await wait(0.5); }
  await ev(`document.querySelector('[data-mma=ok]').click();1`); await wait(1);
  const bx = await ev(`(()=>{const r=[...document.querySelectorAll('#mm-g [data-mmn]')].find(x=>x.textContent.includes('Первая')).getBoundingClientRect(),d=devicePixelRatio;return[(r.left+r.width/2)*d,(r.top+r.height/2+24)*d]})()`);
  run(`adb shell input tap ${Math.round(bx[0])} ${Math.round(bx[1])}`); await wait(1); say('tapped', await T('.mm-ti'));
  await ev(`document.querySelector('[data-mma=deed]')?.click();1`); await wait(1); say('map', await ev(`document.querySelector('#mm-g').textContent`)); say('panel', await T('#mm-pn')); shot('11-map');
  await ev(`document.querySelector('[data-mma=note]').click();1`); await wait(1); run('adb shell input keyevent KEYCODE_BACK'); await wait(1); say('back from note', await ev(`document.querySelector('#sheet').hidden||!document.querySelector('#sheet').classList.contains('on')`));
  say('sheet', await ev(`document.querySelector('#sheet').hidden`));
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
