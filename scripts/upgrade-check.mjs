// Записи прежней версии после установки новой поверх: прошлый выпуск на эмуляторе получает записи каждого вида, новый ставится сверху
import { execSync } from 'node:child_process';
import fs from 'node:fs';
const run = c => execSync(c, { encoding: 'utf8', maxBuffer: 5e7, timeout: 90000 }), wait = s => new Promise(r => setTimeout(r, s * 1000));
const ID = 'app.vindica.diary', A = ID + '/app.vindica.diary.MainActivity', OUT = 'shots', log = [];
fs.mkdirSync(OUT, { recursive: true });
let seen = 0; const mark = () => { try { const n = run('adb logcat -d -b crash -t 5000').split('\n').length; if (n !== seen) { log.push('   !! crash buffer ' + seen + ' -> ' + n); seen = n; } } catch (e) {} };
const say = (k, v) => { mark(); log.push(k + ': ' + (typeof v === 'string' ? v : JSON.stringify(v))); console.log(log.at(-1)); fs.writeFileSync(OUT + '/log.txt', log.join('\n')); };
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
  en: { kind: 'en', t: [{ id: 'let-me-check', k: 1, at: 1767080000000, n: 2 }], b: [], u: [{ id: 'u-ledger', w: 'ledger', t: 'гроссбух', ro: '', ex: 'He opened the ledger.', bk: 'Book', at: 1767080000000 }] },
  en2: { kind: 'en2', c: { deadline: [3, 20800, 1767080000000, 4, 1], 'could-you': [5, 21000, 1767080000000, 6, 0] }, h: { [DAY]: [4, 3, 2, 1, 90000] }, rd: {}, w: [], o: { i: 1 } },
  settings: { kind: 'settings', name: 'Проверка', ob: 1, look: 'day', bg: 'flag', mo: 'sk,bo,en', mods: { plan: 1, shop: 1, kb: 1, en: 1, sk: 0 } },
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
try {
  await wait(50); run('adb shell settings put global hide_error_dialogs 1'); run('adb shell wm density 420'); run('adb install -r ' + process.argv[2]); for (const p of ['POST_NOTIFICATIONS', 'ACCESS_COARSE_LOCATION']) run(`adb shell pm grant ${ID} android.permission.${p} || true`); run(`adb shell am start -W -n ${A}`); await wait(14);
  say('old', await ev('window.__VINDICA_APPV')); await ev(`localStorage.setItem('vindica.lang','ru');localStorage.setItem('vindica.fabhint','1');setTimeout(()=>location.reload(),100);1`); await wait(8); say('load', await load(docs)); await wait(9);
  /* the trainer of the old version: a history, weights and a programme changed by hand */
  say('old kb', await ev(`(()=>{const c=window.__kb,P=JSON.parse(JSON.stringify(c.state.program));P.warm=P.warm.slice(1);P.warm[0].reps=25;P.min.push({id:'custom-1',name:'Моё удержание',reps:40,unit:'sec'});const H=[{id:1767000000000,date:'2026-12-29',type:'regular',durationSec:1800,sets:42,total:42,roundsDone:3,weight:12,partial:false,devs:[],ex:[]}],W=[{date:'2026-12-29',kg:81.5}];c.setState({program:P,history:H,weights:W});c.save('program',P);c.save('history',H);c.save('weights',W);return JSON.stringify(Object.keys(localStorage).filter(k=>/^kb-/.test(k)).map(k=>[k,localStorage.getItem(k).length]))})()`)); await wait(2);
  const kbo = await ev(`JSON.stringify([window.__kb.state.program,window.__kb.state.history,window.__kb.state.weights])`);
  const a = JSON.parse(await dump()).docs; say('old keeps', Object.keys(a).sort());
  say('old file', await ev(`(async()=>{return (await indexedDB.databases()).map(d=>d.name)})()`));
  await ev(`document.querySelector('.tab[data-tab=plan]').click();1`); await wait(1); shot('1-old-plan');
  run('adb shell am force-stop ' + ID); run('adb install -r ' + process.argv[3]); run(`adb shell am start -W -n ${A}`); await wait(16);
  say('new', await ev('window.__VINDICA_APPV')); shot('2-new');
  const b = JSON.parse(await dump()).docs, diff = Object.keys(a).filter(k => JSON.stringify(a[k]) !== JSON.stringify(b[k]));
  say('new keeps', Object.keys(b).sort()); say('changed', diff); for (const k of diff) say('was/now ' + k, [a[k], b[k] || null]); for (const k of Object.keys(b).filter(k => /^mm-|^map/.test(k))) say('map ' + k, b[k]);
  await ev(`document.querySelector('.tab[data-tab=plan]').click();1`); await wait(1); shot('3-plan'); await wait(3);

  {
    const o = JSON.parse(kbo), n = JSON.parse(await ev(`JSON.stringify([window.__kb.state.program,window.__kb.state.history,window.__kb.state.weights])`));
    const ids = x => x.map(e => e.id + ':' + e.reps).join(' ');
    say('kb kept', { warm: ids(o[0].warm) === ids(n[0].warm), min: ids(o[0].min) === ids(n[0].min), regular: ids(o[0].regular) === ids(n[0].regular), history: JSON.stringify(o[1]) === JSON.stringify(n[1]), weights: JSON.stringify(o[2]) === JSON.stringify(n[2]), warm0: (n[0].warm0 || []).length, gn: await ev(`window.__kb?String(localStorage.getItem('vindica.gn')):''`) });
    const K = x => ev(`(()=>{const c=window.__kb;${x};return 1})()`), S = () => ev(`(()=>{const s=window.__kb.state,t=s.timer;return JSON.stringify([s.screen,s.session&&[s.session.type,s.session.idx,s.session.log.length],t&&[t.kind,t.total,t.left,t.endsAt-Date.now()],!!s.resume])})()`);
    await ev(`localStorage.setItem('vindica.ptg',Date.now());1`);
    await ev(`document.querySelector('.tab[data-tab=practices]').click();1`); await wait(1); await ev(`document.querySelector('[data-kb=home]').click();1`); await wait(2); shot('kb-home');
    await K(`c.setState({settings:Object.assign({},c.state.settings,{warmup:false})});c.startWorkout('min')`); await wait(1); await K(`const s=Object.assign({},c.state.session,{type:'min',main:null,round:1,idx:1,log:[{id:'pull',name:'a',unit:'reps',plan:6,done:6,round:1,idx:0}]});const d=30000;c.setState({session:s,screen:'rest',timer:{kind:'rest',total:d,endsAt:Date.now()+d,left:null,nextRound:1,nextIdx:2}})`); await wait(2); shot('kb-rest');
    const fps = await ev(`(async()=>{const T=[];let l=performance.now();await new Promise(r=>{let i=0;const t=n=>{T.push(n-l);l=n;if(++i<90)requestAnimationFrame(t);else r()};requestAnimationFrame(t)});T.sort((a,b)=>a-b);return JSON.stringify([T[45].toFixed(1),T[85].toFixed(1)])})()`); say('kb frames', fps);
    /* the end of a rest behind a locked screen */
    await ev(`(()=>{const c=window.__kb,o=c.cue.bind(c);window.__cue=[];c.cue=k=>{window.__cue.push([k,Date.now(),document.visibilityState]);return o(k)};c.addTime(20);return 1})()`);
    const due = await ev(`window.__kb.state.timer.endsAt`); run('adb shell input keyevent 26'); await wait(3);
    say('kb locked', run('adb shell dumpsys power').match(/mWakefulness=\w+/)[0]); say('kb alarm', (run('adb shell dumpsys alarm').match(new RegExp('.*' + ID + '.*', 'g')) || []).slice(0, 4).join(' / ').slice(0, 400));
    let at = 0; for (let i = 0; i < 60; i++) { const q = run('adb shell dumpsys notification --noredact'); if (/channel=kbr|mId='kbr'|Channel\{mId='kbr'/.test(q.split('mArchive')[0].split('NotificationRecord(').slice(1).filter(z => z.includes('kbr')).join(''))) { at = Date.now(); break; } await wait(2); }
    say('kb rang after the end, s', at ? ((at - due) / 1000).toFixed(1) : 'no'); shot('kb-lock');
    run('adb shell input keyevent 224'); run('adb shell wm dismiss-keyguard'); await wait(3); say('kb after', await S()); say('kb cues', await ev(`JSON.stringify(window.__cue.slice(-3).map(x=>[x[0],x[1]-${due},x[2]]))`)); shot('kb-after');
    say('kb note gone', !/NotificationRecord\([^]*?kbr/.test(run('adb shell dumpsys notification --noredact').split('mArchive')[0]));
    /* a plank cut short by the system */
    await K(`c.setState({screen:'workout',timer:null,session:Object.assign({},c.state.session,{idx:4})})`); await wait(1); await K('c.startWork()'); await wait(9); const bf = await S(); run('adb shell am force-stop ' + ID); await wait(4); run(`adb shell am start -W -n ${A}`); await wait(14);
    await ev(`document.querySelector('.tab[data-tab=practices]').click();1`); await wait(1); await ev(`document.querySelector('[data-kb=home]').click();1`); await wait(2); shot('kb-resume'); say('kb before/after kill', [bf, await S()]);
    await ev(`[...document.querySelectorAll('#kb-app button')].find(b=>/Продолжить тренировку/.test(b.textContent)).click();1`); await wait(2); shot('kb-resumed'); say('kb resumed', await S());
    await K('c.exitSave?c.exitSave():0'); await K(`c.finish(c.state.session,true)`); await wait(1); shot('kb-saved'); await K(`c.setState({screen:'home',lastResult:null})`); await wait(1); shot('kb-begun'); await ev(`window.__kbClose();1`); await wait(1);
    await ev(`document.getElementById('btn-settings').click();1`); await wait(1); await ev(`document.querySelector('[data-gn=f]').scrollIntoView({block:'center'});document.querySelector('[data-gn=f]').click();1`); await wait(1); shot('gn'); await X0(); await ev(`document.querySelector('[data-gn]')||1`);
    run('adb shell am force-stop ' + ID); run(`adb shell am start -W -n ${A}`); await wait(14); say('gn after restart', await ev(`localStorage.getItem('vindica.gn')`)); await ev(`document.getElementById('btn-settings').click();1`); await wait(1); await ev(`document.querySelector('[data-gn=m]').click();1`); await wait(1); await X0();
  }


  {
    const J = x => ev(`(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));${x}})().then(v=>JSON.stringify(v))`), C = () => ev(`(()=>{const x=document.querySelector('[data-close]');if(x)x.click();return 1})()`);
    say('p2 lang', await J(`lgSel();return [modOn('lg'),S.settings.bg,BG,moList(),lgLs(),['ro','en'].map(l=>[lgHad(l),lgBiz(l),lgS0n(l),skL(SKP[l])]),lgPlan('en').rev.map(x=>x.w),lgCount('en',['uw','mine','w']),document.getElementById('lg-card').innerText]`));
    for (const t of ['today', 'plan', 'practices', 'entries']) { await ev(`document.querySelector('.tab[data-tab=${t}]').click();1`); await wait(2); say('p2 scroll ' + t, await J(`const T=[],Y=[];let l=performance.now(),i=0;const p=[document.querySelector('#v-today .pin'),document.querySelector('#pl-col>.vhead'),document.querySelector('#v-practices>.col>.vhead'),document.querySelector('#v-entries>.col>.vhead')].find(e=>e.offsetParent);await new Promise(r=>{const t=n=>{T.push(n-l);l=n;Y.push(Math.round(p.getBoundingClientRect().top));scrollBy(0,i<60?9:-9);if(++i<120)requestAnimationFrame(t);else r()};requestAnimationFrame(t)});T.sort((a,b)=>a-b);return {med:+T[60].toFixed(1),p90:+T[108].toFixed(1),top:[...new Set(Y)]}`)); await ev(`scrollTo(0,260);1`); await wait(1); shot('p2-' + t); }
    await ev(`openLg('hub','ro');1`); await wait(2); shot('p2-lang'); await ev(`LG.n=1;openLg('step');1`); await wait(1); shot('p2-sounds');
    await ev(`lgSes();1`); await wait(1); shot('p2-lesson'); say('p2 words', await J(`LG.ses=null;const P=lgPlan('en').nw;LG.lg='en';lgCards(lgPlan('en').nw);const n=LG.q.L.length;for(let i=0;i<n;i++){lgShow();lgGrade(true)}await w(500);return [n,JSON.stringify(lgBody().en.c),LG.v]`));
    await ev(`LG.ed={id:'w001',v:'voc'};LG.v='edit';lgDraw();document.querySelector('#lg-sheet [name=w]').focus();1`); await wait(1); try { run('adb shell input tap 540 900'); } catch (e) {} await wait(2); shot('p2-keys');
    await J(`const f=document.querySelector('#lg-sheet .lg-f');f.elements.w.value='human';f.requestSubmit();await w(300);return 1`); await C(); await wait(1);
    for (const k of ['pull', 'scale', 'btn']) { await ev(`S.settings.tmw='${k}';persist('settings');openTimer(${k === 'pull' ? 40 : 90});1`); await wait(2); shot('p2-timer-' + k); await C(); await wait(1); }
    say('p2 reader', await J(`return await window.__VINDICA_WIDGET.reader()`));
    await ev(`document.getElementById('btn-settings').click();1`); await wait(1); await ev(`document.querySelector('[data-vb=strong]').scrollIntoView({block:'center'});document.querySelector('[data-vb=strong]').click();1`); await wait(1); shot('p2-vibration');
    say('p2 vibrator', (() => { try { return run('adb shell dumpsys vibrator_manager').split('\n').filter(l => l.includes(ID)).slice(-3).map(x => x.trim().slice(0, 260)); } catch (e) { return String(e).slice(0, 200); } })());
    await ev(`document.querySelector('[data-vb=off]').click();1`); await wait(1); await C(); await wait(1);
    /* the timer with the app closed: 90 minutes are armed, one minute rings; the vibration is off, so it has a channel of its own */
    await ev(`openTimer(90);1`); await wait(1); await ev(`document.getElementById('tm-go').click();1`); await wait(4); say('p2 alarm 90', [Date.now(), (run('adb shell dumpsys alarm').match(new RegExp('(origWhen|when)=[^\\n]*', 'g')) || []).length, await J(`return [tmGet(),(await Capacitor.Plugins.LocalNotifications.getPending()).notifications.filter(n=>n.id===770077).map(n=>n.schedule)]`)]); shot('p2-run90');
    await ev(`document.getElementById('tm-end').click();1`); await wait(1); await C(); await wait(1); await ev(`openTimer(1);1`); await wait(1); await ev(`document.getElementById('tm-go').click();1`); await wait(4);
    const end = JSON.parse(await J(`const o=tmGet();return o.t0+o.ms`)); run('adb shell input keyevent KEYCODE_HOME'); await wait(3); run('adb shell am kill ' + ID); let at = 0, rec = '';
    for (let i = 0; i < 50; i++) { const q = run('adb shell dumpsys notification --noredact').split('mArchive')[0].split('NotificationRecord(').slice(1).filter(z => z.includes(ID) && z.includes('770077')); if (q.length) { at = Date.now(); rec = (q[0].match(/mId='[^']*'[^\n]{0,160}/) || [''])[0]; break; } await wait(2); }
    say('p2 rang after the end, s', [at ? ((at - end) / 1000).toFixed(1) : 'no', rec]);
    run(`adb shell am start -W -n ${A}`); await wait(12); shot('p2-asked'); say('p2 last times', await J(`tmPut(null);return tmThree()`)); await C(); await wait(1);
    say('p2 after restart', await J(`return [lgFind('en','w001').w,lgFind('en','w001').ipa,Object.keys(lgBody().en.c).length,vbMode()]`));
    await ev(`S.settings.vb='sys';S.settings.tmw='pull';persist('settings');vbKeep();1`); await ev(`S.lg.e={};LG.cc={};persist('lg');1`);
  }
  /* the chiselled marble, by day and by night */
  const T = (n, x) => ev(`document.querySelector('.tab[data-tab=${n}]').click();1`);
  const X = () => ev(`(()=>{const x=document.querySelector('[data-close]');if(x)x.click();return 1})()`);
  const look = async v => { await load({ settings: Object.assign({}, docs.settings, { look: v, bg: 'marble', sv: 1 }) }); await wait(3); await X(); await wait(1); };
  const turn = () => ev(`(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms)),T=[];let l=performance.now(),go=1;const t=n=>{T.push(n-l);l=n;if(go)requestAnimationFrame(t)};requestAnimationFrame(t);for(let i=0;i<8;i++){document.querySelector('#pl-col .vhead [data-pln="'+(i<4?1:-1)+'"]').click();await w(300)}go=0;T.sort((a,b)=>a-b);return JSON.stringify({n:T.length,med:T[T.length>>1],p90:T[Math.floor(T.length*.9)],max:T.at(-1)})})()`);
  const scr = () => ev(`(async()=>{const T=[];let l=performance.now(),i=0;await new Promise(r=>{const t=n=>{T.push(n-l);l=n;scrollBy(0,i<40?12:-12);if(++i<80)requestAnimationFrame(t);else r()};requestAnimationFrame(t)});T.sort((a,b)=>a-b);return JSON.stringify({med:T[40],p90:T[72],max:T.at(-1)})})()`);
  const tour = async q => {
    await T('plan'); await wait(1); shot(q + '-week'); await ev(`document.querySelector('#v-plan [data-plv=m]').click();1`); await wait(2); shot(q + '-month');
    for (let k = 0; k < 1; k++) { say(q + ' turn carved', await turn()); await ev(`document.documentElement.insertAdjacentHTML('beforeend','<style id="nf">.pl-week *,.gd-r b{filter:none!important;text-shadow:none!important}.pl-week *::after{content:none!important}</style>');1`); say(q + ' turn plain', await turn()); await ev(`document.getElementById('nf').remove();1`); }
    await T('entries'); await wait(1); await ev(`document.getElementById('vt-cal').click();1`); await wait(1); shot(q + '-records'); await ev(`document.getElementById('vt-ins').click();1`); await wait(1); shot(q + '-sums'); await ev(`document.getElementById('vt-list').click();1`);
    await T('practices'); await wait(1); await ev(`document.getElementById('pr-stoic').scrollIntoView();1`); await wait(1); shot(q + '-list'); for (let k = 0; k < 1; k++) { say(q + ' scroll carved', await scr()); await ev(`document.documentElement.insertAdjacentHTML('beforeend','<style id="nf">.pl-week *,.gd-r b{filter:none!important;text-shadow:none!important}.pl-week *::after{content:none!important}</style>');1`); say(q + ' scroll plain', await scr()); await ev(`document.getElementById('nf').remove();1`); } await ev(`document.getElementById('pr-stoic').scrollIntoView();1`);
    for (const g of ['control', 'premed', 'timer', 'pause']) { await ev(`(document.querySelector('.gd-r[data-guide=${g}]')||document.querySelector('[data-guide=${g}]')).click();1`); await wait(2); shot(q + '-' + g); await X(); await wait(1); }
  };
  await ev(`(()=>{document.querySelectorAll('.tab')[0].click();return 1})()`);
  await look('day'); await tour('day'); await look('dark'); say('marble', await ev(`JSON.stringify([document.documentElement.hasAttribute('data-mb'),document.documentElement.hasAttribute('data-nt'),CSS.supports('color','light-dark(#000,#fff)'),navigator.userAgent.split('Chrome/')[1].slice(0,4),getComputedStyle(document.body).backgroundColor])`)); await tour('night');
  /* what TalkBack reads */
  const tree = f => { try { run('adb shell uiautomator dump /data/local/tmp/u.xml'); const x = run('adb shell cat /data/local/tmp/u.xml'); return [...x.matchAll(/(?:text|content-desc)="([^"]+)"/g)].map(m => m[1]).filter(t => f.test(t)).slice(0, 14); } catch (e) { return String(e).slice(0, 200); } };
  await T('practices'); await wait(2); await ev(`document.getElementById('pr-stoic').scrollIntoView();1`); await wait(4); say('reads list', tree(/Таймер|власти|Memento|тревож/)); await T('plan'); await wait(1); await ev(`document.querySelector('#v-plan [data-plv=m]').click();1`); await wait(2); say('reads month', tree(/январ|феврал|Январ|Феврал/));
  /* a large system font */
  run('adb shell settings put system font_scale 1.3'); run('adb shell am force-stop ' + ID); run(`adb shell am start -W -n ${A}`); await wait(12); await ev(`document.querySelector('[data-close]')?.click();1`);
  await T('plan'); await wait(1); await ev(`document.querySelector('#v-plan [data-plv=m]').click();1`); await wait(2); shot('big-month'); await T('entries'); await ev(`document.getElementById('vt-cal').click();1`); await wait(1); shot('big-records'); await ev(`document.getElementById('vt-list').click();1`); await T('practices'); await wait(2); await ev(`document.getElementById('pr-stoic').scrollIntoView();1`); await wait(1); shot('big-list'); await ev(`document.querySelector('[data-guide=premed]').click();1`); await wait(2); shot('big-guide'); await X();
  await ev(`localStorage.setItem('vindica.ptg',Date.now());1`); await ev(`document.querySelector('.tab[data-tab=practices]').click();1`); await wait(1); shot('big-prac'); await ev(`document.querySelector('[data-kb=home]').click();1`); await wait(2); shot('big-kb'); await ev(`(()=>{const c=window.__kb;c.startWorkout('bw');setTimeout(()=>{c.setState({session:Object.assign({},c.state.session,{idx:5})})},300);return 1})()`); await wait(2); shot('big-work'); await ev(`(()=>{const c=window.__kb;c.setState({session:null,timer:null,screen:'home'});window.__kbClose();return 1})()`); await wait(1);
  run('adb shell settings put system font_scale 1.0');
  /* a cold start at night: no black and no light flash */
  for (const nm of ['yes', 'no']) { run('adb shell cmd uimode night ' + nm); await wait(3); run('adb shell am force-stop ' + ID); run('adb shell input keyevent KEYCODE_HOME'); await wait(2); run(`adb shell "(screenrecord --time-limit 9 --size 484x1188 /data/local/tmp/r${nm}.mp4 &) ; sleep 1; am start -n ${A}; sleep 10"`); try { run(`adb pull /data/local/tmp/r${nm}.mp4 ${OUT}/start-${nm}.mp4`); } catch (e) { say('no film', nm); } }
  run('adb shell cmd uimode night no');
  /* the calendar widget, night and day */
  try { run(`adb shell appwidget grantbind --package ${ID} --user 0`); run(`adb shell am start -W -n ${A}`); await wait(8); await cal('--ei w 340 --ei h 340', 'widget-night'); run(`adb shell am start -W -n ${A}`); await wait(5); await look('day'); await wait(2); await cal('--ei w 340 --ei h 340', 'widget-day'); } catch (e) { say('widget', String(e).slice(0, 300)); fs.writeFileSync(OUT + '/widget-logcat.txt', run('adb logcat -d -t 6000')); }
  run(`adb shell am start -W -n ${A}`); await wait(4);
  run('adb shell input keyevent KEYCODE_HOME'); await wait(2);
  await ev(`document.querySelector('.tab[data-tab=practices]')?.click();1`).catch(() => 0);
  /* the speech: what was passed and the records stay */
  run(`adb shell am start -W -n ${A}`); await wait(3); say('old user', await ev(`JSON.stringify([!!document.getElementById('wel'),document.getElementById('nw-card').hidden,document.getElementById('circles').hidden,document.querySelectorAll('.guide').length])`)); say('speech kept', [b.sk, await ev(`(document.querySelector('#lg-card')||{}).innerText||''`)]);
  /* a newcomer: everything cleared, the first start */
  run('adb shell pm clear ' + ID); for (const p of ['POST_NOTIFICATIONS', 'ACCESS_COARSE_LOCATION']) run(`adb shell pm grant ${ID} android.permission.${p} || true`);
  run(`adb shell am start -W -n ${A}`); await wait(18); say('first start', await ev(`(document.getElementById('wel')||{}).innerText||'none'`)); shot('4-first');
  await ev(`document.querySelector('[data-oblang=ru]')?.click();1`); await wait(6); await ev(`document.getElementById('ob-go').click();1`); await wait(3); shot('5-main');
  run('adb shell input text Call'); await wait(1); run('adb shell input keyevent KEYCODE_ENTER'); await wait(5); shot('6-today');
  say('today', await ev(`JSON.stringify([document.getElementById('main-card').innerText,document.getElementById('nw-card').innerText.slice(0,80),document.documentElement.scrollHeight/innerHeight,!!document.getElementById('wel')])`));
  await ev(`document.querySelector('[data-nw=later]').click();1`); await ev(`document.querySelector('.tab[data-tab=practices]').click();1`); await wait(2); shot('7-practices');
  say('practices', await ev(`document.documentElement.scrollHeight/innerHeight`));
  run('adb shell am force-stop ' + ID); run(`adb shell am start -W -n ${A}`); await wait(14); say('after restart', await ev(`JSON.stringify([!!document.getElementById('wel'),document.getElementById('main-card').innerText,document.getElementById('nw-card').hidden])`));
  await ev(`document.querySelector('.tab[data-tab=entries]').click();1`); await wait(1); say('maps card', await ev(`[document.getElementById('id-card').hidden,document.getElementById('id-card').offsetHeight]`)); shot('6-entries');
  say('name on screens', await ev(`/петров|petrov/i.test(document.documentElement.innerHTML)`));
  say('crashes', run('adb logcat -d -b crash -t 100').slice(0, 1500) || 'none');
} catch (e) { say('FAILED', String(e && e.stack || e)); try { shot('x'); fs.writeFileSync(OUT + '/logcat.txt', run('adb logcat -d -b crash -b main -t 800')); } catch (_) {} }
process.exit(0);
