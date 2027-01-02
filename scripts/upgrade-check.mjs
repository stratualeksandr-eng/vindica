// Записи прежней версии после установки новой поверх: прошлый выпуск на эмуляторе получает записи каждого вида, новый ставится сверху
import { execSync } from 'node:child_process';
import fs from 'node:fs';
const run = c => execSync(c, { encoding: 'utf8', maxBuffer: 5e7, timeout: 90000 }), wait = s => new Promise(r => setTimeout(r, s * 1000));
const ID = 'app.vindica.diary', A = ID + '/app.vindica.diary.MainActivity', OUT = 'shots', log = [];
fs.mkdirSync(OUT, { recursive: true });
const say = (k, v) => { log.push(k + ': ' + (typeof v === 'string' ? v : JSON.stringify(v))); console.log(log.at(-1)); fs.writeFileSync(OUT + '/log.txt', log.join('\n')); };
const shot = n => { run('adb shell screencap -p /data/local/tmp/s.png'); run(`adb pull /data/local/tmp/s.png ${OUT}/${n}.png`); };
let id = 0;
async function ev(js) {
  for (let i = 0; i < 4; i++) { try { run('adb shell pidof ' + ID); break; } catch (e) { run(`adb shell am start -W -n ${A}`); await wait(14); } }
  run(`adb forward tcp:9333 localabstract:webview_devtools_remote_${run('adb shell pidof ' + ID).trim()}`);
  const t = (await (await fetch('http://localhost:9333/json')).json()).find(x => x.type === 'page');
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  const v = await new Promise(r => { const n = ++id; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id === n) r(d.result.exceptionDetails ? 'ERR ' + d.result.exceptionDetails.exception?.description : d.result.result.value); }; ws.send(JSON.stringify({ id: n, method: 'Runtime.evaluate', params: { expression: js, awaitPromise: true, returnByValue: true, userGesture: true } })); });
  ws.close(); return v;
}
const key = n => { const d = new Date(Date.now() + n * 864e5); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
const DAY = key(-2), D3 = key(3), task = (i, t, o) => Object.assign({ id: i, t, m: 0, w: 0, x: 0, i: '', cf: '', c: 1, at: -1, s: [], ty: 'do' }, o), docs = {
  ['day-' + DAY]: { kind: 'day', date: DAY, m: { v: '', f: ['Сделать зарядку', '', ''], p: '', g: ['', '', ''], i: '', mood: 4, at: 1767070000000 }, moods: [], notes: [{ id: 'nold1', t: 1767080000000, x: 'Старая заметка' }], ch: false, hb: {}, hq: {}, upd: 1 },
  'idea-in': { kind: 'idea', id: 'in', x: 'Новая идея', s: 'n', c: 1, st: 1, u: 1 },
  'idea-iw': { kind: 'idea', id: 'iw', x: 'Угловой шкаф', s: 'w', c: 2, st: 2, u: 2 },
  'idea-ip': { kind: 'idea', id: 'ip', x: 'Отложенная идея', s: 'p', c: 3, st: 3, u: 3 },
  'idea-id': { kind: 'idea', id: 'id', x: 'Сделанная идея', s: 'd', c: 4, st: 4, u: 4 },
  'plan-someday': { kind: 'plan', key: 'someday', t: [task('told', 'Старое дело'), task('t1', 'Замерить стену', { i: 'iw', x: 5 }), task('t2', 'Заказать зеркало', { i: 'iw' })] },
  ['plan-' + D3]: { kind: 'plan', key: D3, t: [task('m1', 'Главное дело', { m: 1, at: 540 }), task('m2', 'Обычное дело')] },
  sk: { kind: 'sk', l: 3, b: { 1: [95, 2100, 1767080000000] }, d: [DAY], r: [] },
  'sk-ro': { kind: 'sk', l: 0, b: { 1: [92, 4100, 1767080000000], 2: [83, 5200, 1767080000000] }, d: [DAY], r: [], n: 24, o: {}, e: [[2, 'Sunt acasă', 1, DAY]] },
  settings: { kind: 'settings', name: 'Проверка', ob: 1, look: 'day', mods: { plan: 1, shop: 1, kb: 1 } },
};
/* the page's own copy («Перенос данных») is the way in and the way out, as a person would do it */
const load = d => ev(`(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));const x=document.querySelector('[data-close]');if(x)x.click();await w(500);document.getElementById('btn-settings').click();await w(600);document.getElementById('bk-in').value=${JSON.stringify(JSON.stringify({ app: 'vindica', v: 1, docs: d }))};document.getElementById('bk-load').click();await w(300);document.getElementById('bk-yes').click();return 1})()`);
const dump = () => ev(`(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));let t='';const o=navigator.clipboard.writeText;navigator.clipboard.writeText=async v=>{t=v};document.getElementById('btn-settings').click();await w(700);document.getElementById('bk-copy').click();for(let i=0;i<20&&!t;i++)await w(300);navigator.clipboard.writeText=o;document.querySelector('[data-close]').click();return t})()`);
const X0 = () => ev(`(()=>{const x=document.querySelector('[data-close]');if(x)x.click();return 1})()`);
const clip = (w, h) => `--ei w ${w} --ei h ${h}`;
const size = () => { const s = run('adb shell wm size').match(/(\d+)x(\d+)\s*$/); const d = +run('adb shell wm density').match(/(\d+)\s*$/)[1] / 160; return { W: +s[1], H: +s[2], d }; };
/* where the widget lies: in the middle of the content, taps in dp from its corner */
let box = null;
const find = () => { run('adb shell uiautomator dump /data/local/tmp/u.xml'); const x = run('adb shell cat /data/local/tmp/u.xml'); const m = x.match(/resource-id="app.vindica.diary:id\/cal_img"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"/); if (!m) { fs.writeFileSync(OUT + '/u.xml', x); throw new Error('no widget on screen'); } box = m.slice(1).map(Number); return x; };
const node = (x, id) => { const m = x.match(new RegExp('resource-id="app.vindica.diary:id/' + id + '"[^>]*content-desc="([^"]*)"[^>]*bounds="\\[(\\d+),(\\d+)\\]\\[(\\d+),(\\d+)\\]"')); return m && { t: m[1], x: (+m[2] + +m[4]) / 2, y: (+m[3] + +m[5]) / 2 }; };
const tap = n => run(`adb shell input tap ${Math.round(n.x)} ${Math.round(n.y)}`);
const cal = async (ex, name) => { run(`adb shell am start -S -W -n ${ID}/.CalShot ${ex}`); await wait(4); shot(name); };
const crash = () => { const x = run('adb logcat -d -b crash -t 4000'); return [(x.match(/backtrace|F crashpad: -----BEGIN|signal \d+|Fatal signal/g) || []).length, new Set((x.match(/\d\d:\d\d:\d\d\.\d+ +\d+ +\d+ F crashpad/g) || []).map(z => z.slice(12).trim().split(/ +/)[0])).size]; };
try {
  await wait(50); run('adb shell settings put global hide_error_dialogs 1'); run('adb shell wm density 420');
  for (const [nm, f] of [['old', process.argv[2]], ['new', process.argv[3]]]) {
    run('adb install -r ' + f); for (const p of ['POST_NOTIFICATIONS', 'ACCESS_COARSE_LOCATION']) run(`adb shell pm grant ${ID} android.permission.${p} || true`);
    run(`adb shell am start -W -n ${A}`); await wait(16); await ev(`localStorage.setItem('vindica.lang','ru');localStorage.setItem('vindica.fabhint','1');setTimeout(()=>location.reload(),100);1`); await wait(8);
    if (nm === 'old') { await load(docs); await wait(4); }
    for (const q of ['dark', 'day', 'sun']) {
      await load({ settings: Object.assign({}, docs.settings, { look: q, bg: 'marble', sv: 1 }) }); await wait(3);
      for (let k = 0; k < 6; k++) {
        const big = k > 3; run('adb shell settings put system font_scale ' + (big ? '1.3' : '1.0')); run('adb shell am force-stop ' + ID); await wait(1); if (k === 2) { run(`adb shell am start -S -W -n ${ID}/.CalShot --ei w 340 --ei h 340`); await wait(3); }
        run(`adb shell am start -W -n ${A}`); await wait(7);
        let st = ''; try { st = await ev(`document.querySelectorAll('.tab').length+' '+innerWidth`); } catch (e) { st = 'НЕТ ' + String(e).slice(0, 80); }
        say(nm + ' ' + q + ' ' + k, [st, crash()]);
        if (/НЕТ/.test(st)) fs.writeFileSync(OUT + `/lc-${nm}-${q}-${k}.txt`, run('adb logcat -d -t 1500'));
      }
    }
    fs.writeFileSync(OUT + `/crash-${nm}.txt`, run('adb logcat -d -b crash -t 3000')); run('adb logcat -b crash -c');
  }
} catch (e) { say('FAILED', String(e && e.stack || e)); fs.writeFileSync(OUT + '/logcat.txt', run('adb logcat -d -t 1500')); }
process.exit(0);
