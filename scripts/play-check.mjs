// Проверка пробной сборки для Google Play на эмуляторе: обновление поверх прошлой, чистый первый запуск, три языка,
// маленький, обычный и раскрытый экран днём и ночью, карта, дело, календарь, виджеты, таймер, голос, удаление данных
//   node scripts/play-check.mjs новая.apk прошлая.apk
import { execSync } from 'node:child_process';
import fs from 'node:fs';
const run = c => execSync(c, { encoding: 'utf8', maxBuffer: 5e7, timeout: 90000 }), wait = s => new Promise(r => setTimeout(r, s * 1000));
const soft = c => { try { return run(c).trim(); } catch (e) { return ''; } };
const OPEN = (fs.readFileSync('android/app/src/main/java/app/vindica/diary/ShopWidget.java', 'utf8').match(/EXTRA_OPEN = "([^"]+)"/) || [])[1];
const ID = 'com.vindicatetibi.app', A = ID + '/app.vindica.diary.MainActivity', OUT = 'shots', log = [], API = +soft('adb shell getprop ro.build.version.sdk');
fs.mkdirSync(OUT, { recursive: true });
const say = (k, v) => { log.push(k + ': ' + (typeof v === 'string' ? v : JSON.stringify(v))); console.log(log.at(-1)); fs.writeFileSync(OUT + '/log.txt', log.join('\n')); };
const shot = n => { try { run('adb shell screencap -p /data/local/tmp/s.png'); run(`adb pull /data/local/tmp/s.png ${OUT}/${n}.png`); } catch (e) { say('no shot', n); } };
let id = 0;
async function ev0(js) {
  for (let i = 0; i < 3 && !soft('adb shell pidof ' + ID); i++) { run(`adb shell am start -W -n ${A}`); await wait(12); }
  run(`adb forward tcp:9333 localabstract:webview_devtools_remote_${run('adb shell pidof ' + ID).trim()}`);
  const t = (await (await fetch('http://localhost:9333/json')).json()).find(x => x.type === 'page');
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  const v = await new Promise(r => { const n = ++id; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id === n) r(d.result.exceptionDetails ? 'ERR ' + d.result.exceptionDetails.exception?.description : d.result.result.value); }; ws.send(JSON.stringify({ id: n, method: 'Runtime.evaluate', params: { expression: js, awaitPromise: true, returnByValue: true, userGesture: true } })); });
  ws.close(); return v;
}
const ev = js => Promise.race([ev0(js), new Promise((_, j) => setTimeout(() => j(new Error('no answer: ' + js.slice(0, 80))), 60000))]);
const T = s => ev(`(()=>{const e=document.querySelector('${s}');return e&&!e.hidden?e.innerText.replace(/\\n+/g,' | ').slice(0,500):null})()`);
const LIGHT = () => ev(`(()=>{if(document.getElementById('lt'))return 1;const s=document.createElement('style');s.id='lt';s.textContent='*,*::before,*::after{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}';document.head.appendChild(s);return 1})()`);
const focus = () => (soft('adb shell dumpsys window | grep mCurrentFocus').match(/u0 ([^}\s]+)/) || [])[1] || '';
const tab = async t => { await ev(`document.querySelector('[data-close]')?.click();document.querySelector('.tab[data-tab=${t}]').click();scrollTo(0,0);1`); await wait(1.2); };
const start = async s => { run(`adb shell am start -W -n ${A}`); await wait(s || 12); await LIGHT(); };
const key = n => { const d = new Date(Date.now() + n * 864e5); return d.toISOString().slice(0, 10); };
const task = (i, t, o) => Object.assign({ id: i, t, m: 0, w: 0, x: 0, i: '', cf: '', c: 1, at: -1, s: [], ty: 'do' }, o);
const docs = { settings: { kind: 'settings', name: '', ob: 1, look: 'sun', mods: { plan: 1, shop: 1, tm: 1, sk: 1 } },
  sk: { kind: 'sk', l: 3, b: { 1: [95, 2100, 1767080000000] }, d: [key(-3)], r: [] },
  'mm-nold0': { kind: 'mm', k: key(-2), t: [{ id: 'm1', p: 'r', x: 'Kitchen', h: 0, c: 0, d: '', ok: 0 }] },
  'plan-someday': { kind: 'plan', key: 'someday', t: [task('told', 'Old task')] } };
for (let i = 1; i <= 31; i++) docs['day-' + key(-i)] = { kind: 'day', date: key(-i), moods: [], notes: [{ id: 'nold' + (i - 2), t: 1767080000000, x: 'Note ' + i }], upd: 1 };
const load = d => ev(`(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));document.querySelector('[data-close]')?.click();await w(500);document.querySelector('.tab[data-tab=entries]').click();document.getElementById('btn-settings').click();await w(700);document.getElementById('bk-in').value=${JSON.stringify(JSON.stringify({ app: 'vindica', v: 1, docs: d }))};document.getElementById('bk-load').click();await w(300);document.getElementById('bk-yes').click();return 1})()`);
const dump = async () => JSON.parse(await ev(`(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));let t='';const o=navigator.clipboard.writeText;navigator.clipboard.writeText=async v=>{t=v};document.querySelector('.tab[data-tab=entries]').click();document.getElementById('btn-settings').click();await w(700);document.getElementById('bk-copy').click();for(let i=0;i<20&&!t;i++)await w(300);navigator.clipboard.writeText=o;document.querySelector('[data-close]').click();return t})()`)).docs;
/* чужие строки и текст за краем кнопки */
const LOOK = l => `(()=>{const o=new Set(),W=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=W.nextNode()){const p=n.parentElement;if(!p||p.closest('script,style,[lang=ru]'))continue;if(!p.offsetParent)continue;const t=n.data.trim();if('${l}'!=='ru'&&/[а-яё]/i.test(t))o.add(t.slice(0,60))}
for(const b of document.querySelectorAll('button,.btn'))if(b.offsetParent&&!b.closest('.mmx,.mmd')&&b.clientWidth&&b.scrollWidth>b.clientWidth+3)o.add('>> '+b.className+' '+b.innerText.slice(0,30));return[...o]})()`;
const FIT = `(()=>{const nav=document.querySelector('nav.tabs').getBoundingClientRect().top,r=s=>{const e=document.querySelector(s);if(!e||!e.offsetParent)return null;const q=e.getBoundingClientRect();return[Math.round(q.top),Math.round(q.bottom)]};return{w:innerWidth,h:innerHeight,nav:Math.round(nav),dial:r('#v-today .dial'),win:r('#land-win'),now:r('#t-now'),y:scrollY,ok:(r('#t-now')||[0,9999])[1]<=nav+1,stage:document.querySelector('#sky-ant')?.dataset.stage}})()`;
const clock = async h => { const d = new Date(); soft('adb root'); await wait(3); soft('adb shell settings put global auto_time 0'); const s = String(d.getUTCMonth() + 1).padStart(2, '0') + String(d.getUTCDate()).padStart(2, '0') + String(h).padStart(2, '0') + '10' + d.getUTCFullYear(); soft('adb shell date -u ' + s); return soft('adb shell date'); };
const part = async (n, f) => { for (let i = 0; i < 2; i++) { try { await f(); return; } catch (e) { say('broke ' + n, String(e).slice(0, 300)); if (i) shot('x-' + n); else { soft('adb shell am force-stop ' + ID); await wait(3); } } } };

await wait(60); soft('adb shell settings put global hide_error_dialogs 1'); say('api', API);
await part('update', async () => {
  soft('adb uninstall ' + ID); run('adb install -r ' + process.argv[3]); soft(`adb shell pm grant ${ID} android.permission.POST_NOTIFICATIONS`); soft(`adb shell appops set ${ID} SCHEDULE_EXACT_ALARM allow`); await start(14); await ev(`localStorage.setItem('vindica.lang','en');localStorage.setItem('vindica.fabhint','1');setTimeout(()=>location.reload(),100);1`); await wait(8);
  await ev(`document.querySelector('#ob-go')?.click();1`); await wait(2); soft('adb shell input keyevent KEYCODE_BACK'); await start(3); await load(docs); await wait(9); await tab('today'); await wait(2);
  const a = await dump(); say('old land', await ev(`localStorage.getItem('vindica.land')`)); await tab('today'); shot('01-old');
  say('p2 old scroll today', await ev(`(async()=>{const T=[];let l=performance.now(),i=0;await new Promise(r=>{const t=n=>{T.push(n-l);l=n;scrollBy(0,i<60?9:-9);if(++i<120)requestAnimationFrame(t);else r()};requestAnimationFrame(t)});T.sort((a,b)=>a-b);return [T[60],T[108]].map(Math.round)})()`));
  soft('adb shell am force-stop ' + ID); run('adb install -r ' + process.argv[2]); await start(16); const b = await dump();
  await tab('today'); await wait(3); say('p2 new scroll today', await ev(`(async()=>{const T=[];let l=performance.now(),i=0;await new Promise(r=>{const t=n=>{T.push(n-l);l=n;scrollBy(0,i<60?9:-9);if(++i<120)requestAnimationFrame(t);else r()};requestAnimationFrame(t)});T.sort((a,b)=>a-b);return [T[60],T[108]].map(Math.round)})()`));
  say('update', { old: Object.keys(a).length, now: Object.keys(b).length, changed: Object.keys(a).filter(k => JSON.stringify(a[k]) !== JSON.stringify(b[k])) });
  await tab('today'); await wait(1); say('land kept', await ev(`localStorage.getItem('vindica.land')`)); say('fit', await ev(FIT)); shot('02-updated');
});
await part('package 2', async () => {
  const J = x => ev(`(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));${x}})().then(v=>JSON.stringify(v))`), C = () => ev(`document.querySelector('[data-close]')?.click();1`);
  say('p2 lang', await J(`lgSel();return [modOn('lg'),localStorage.getItem('dnevnik.bg'),lgLs(),lgLs().map(l=>[lgHad(l),lgBiz(l),lgS0n(l),skL(SKP[l])]),document.getElementById('lg-card').innerText]`));
  for (const t of ['today', 'plan', 'practices', 'entries']) { await tab(t); await wait(2); say('p2 scroll ' + t, await J(`const T=[],Y=[];let l=performance.now(),i=0;const p=[document.querySelector('#v-today .pin'),document.querySelector('#pl-col>.vhead'),document.querySelector('#v-practices>.col>.vhead'),document.querySelector('#v-entries>.col>.vhead')].find(e=>e.offsetParent);await new Promise(r=>{const t=n=>{T.push(n-l);l=n;Y.push(Math.round(p.getBoundingClientRect().top));scrollBy(0,i<60?9:-9);if(++i<120)requestAnimationFrame(t);else r()};requestAnimationFrame(t)});T.sort((a,b)=>a-b);return {med:+T[60].toFixed(1),p90:+T[108].toFixed(1),top:[...new Set(Y)]}`)); await ev(`scrollTo(0,260);1`); await wait(1); shot('p2-' + t); }
  await ev(`openLg('hub','ro');1`); await wait(2); shot('p2-lang'); await ev(`lgSes();1`); await wait(1); shot('p2-lesson'); await C(); await wait(1);
  for (const k of ['scale', 'btn', 'pull']) {
    await tab('entries'); await ev(`document.querySelector('#btn-settings').click();1`); await wait(2); await ev(`document.querySelector('[data-tw=${k}]').scrollIntoView({block:'center'});document.querySelector('[data-tw=${k}]').click();1`); await wait(1); if (k === 'scale') shot('p2-settings'); await C(); await wait(1);
    await ev(`openTimer(${k === 'pull' ? 15 : 90});1`); await wait(2);
    if (k === 'pull') { const g = await J(`const h=document.querySelector('#tm-h .tm-hb').getBoundingClientRect(),q=document.querySelector('#tm-pl').getBoundingClientRect(),d=devicePixelRatio,o=outerHeight*0,a=(-90+180*50/60)*Math.PI/180,r=q.width*91/320,t=await new Promise(z=>z(0));return [h.x+h.width/2,h.y+h.height/2,q.x+q.width/2+r*Math.sin(a),q.y+q.height/2-r*Math.cos(a)].map(v=>Math.round(v*d))`), [x0, y0, x1, y1] = JSON.parse(g), top = 0; const bar = +(run('adb shell dumpsys window').match(/statusBars[^\n]*frame=\[0,0\]\[\d+,(\d+)\]/) || [0, 0])[1];
      const st = await ev(`document.querySelector('#sheet').scrollTop`); run(`adb shell input swipe ${x0} ${y0 + (await ev('screen.height-innerHeight>60') ? bar : 0)} ${x1} ${y1 + (await ev('screen.height-innerHeight>60') ? bar : 0)} 900`); await wait(1); say('p2 dragged', [g, bar, await ev(`document.querySelector('#tm-n').innerText+' scroll '+document.querySelector('#tm-x .sh-body').scrollTop`)]); }
    shot('p2-timer-' + k); await C(); await wait(1); }
  say('p2 native', await J(`const V=window.__VINDICA_WIDGET;return [await V.reader(),await V.vibrate(40)===undefined]`));
});
await part('sizes', async () => {
  for (const [n, s, d] of [['small', '720x1280', 320], ['fold', '2208x1840', 420], ['usual', '1080x2400', 420]]) for (const [t, h] of [['day', 10], ['night', 20]]) {
    soft('adb shell am force-stop ' + ID); run('adb shell wm size ' + s); run('adb shell wm density ' + d); const c = await clock(h); await start(10); await tab('today'); await wait(2); say('fit ' + n + ' ' + t, [c, await ev(FIT)]); shot('1-' + n + '-' + t);
  }
  run('adb shell wm size reset'); run('adb shell wm density reset'); await clock(new Date().getUTCHours()); soft('adb shell settings put global auto_time 1'); await wait(3);
});
await part('clean', async () => {
  soft('adb shell pm clear ' + ID); await start(16); say('first', await T('#wel')); say('focus first', focus()); shot('20-first');
  await ev(`document.getElementById('ob-go').click();1`); await wait(2); shot('20-who'); await ev(`document.querySelector('[data-obg=""]')?.click();1`); await wait(2); shot('21-main'); run('adb shell input text "Call%smy%sfather"'); await wait(1); run('adb shell input keyevent KEYCODE_ENTER'); await wait(2);
  say('today', [await ev(FIT), await T('#t-now')]); shot('22-today'); say('focus after entry', focus()); await wait(6); say('notifications asked', focus()); shot('23-asked'); soft('adb shell input keyevent KEYCODE_BACK'); soft(`adb shell pm grant ${ID} android.permission.POST_NOTIFICATIONS`); await wait(2);
  say('modules', await ev(`[...document.querySelectorAll('#v-today .tsc .col>*')].filter(e=>e.offsetParent).map(e=>e.id||e.className)`)); await tab('entries'); say('entries', await T('#elist')); shot('24-entries');
  await ev(`document.querySelector('#btn-settings').click();1`); await wait(2); await ev(`document.querySelector('#plc-in').value='Brasov';document.querySelector('#plc-f').requestSubmit();1`); await wait(3); say('towns', await T('#plc-res')); await ev(`document.querySelector('[data-plc="0"]').click();1`); await wait(9);
  say('met', await ev(`localStorage.getItem('vindica.met')?.slice(0,120)||'none'`)); await ev(`document.querySelector('[data-play=privacy]').click();1`); await wait(2); say('privacy', (await T('#sheet') || '').slice(0, 120)); shot('25-privacy'); await tab('today'); say('hour', await T('#g-hour'));
});
await part('languages', async () => {
  for (const l of ['ro', 'ru', 'en']) {
    await ev(`localStorage.setItem('vindica.lang','${l}');setTimeout(()=>location.reload(),100);1`); await wait(8); await LIGHT(); const o = {};
    for (const t of ['today', 'plan', 'practices', 'entries']) { await tab(t); const x = await ev(LOOK(l)); if (x.length) o[t] = x; }
    await ev(`document.querySelector('#btn-settings').click();1`); await wait(1.5); const x = await ev(LOOK(l)); if (x.length) o.settings = x; say('language ' + l, o); await tab('practices'); shot('3-' + l);
  }
});
await part('work', async () => {
  say('shortcut', (soft('adb shell dumpsys shortcut').match(/id=note[^\n]{0,120}/) || ['none'])[0]);
  run(`adb shell am start -W -a android.intent.action.MAIN -n ${A} --es ${OPEN} note`); await wait(4); say('note', await ev(`!!document.querySelector('#frm #x0')`)); shot('40-note');
  await ev(`(()=>{document.querySelector('#x0').value='Kitchen';document.querySelector('#note-mm').click();return 1})()`); await wait(2);
  for (const w of ['First', 'Second', 'Third']) { await ev(`(()=>{const a=document.querySelector('[data-mma=add]');if(a)a.click();document.querySelector('#mm-in').value='${w}';document.querySelector('#mm-f').requestSubmit();return 1})()`); await wait(0.5); }
  await ev(`document.querySelector('[data-mma=ok]')?.click();1`); await wait(1); const bx = await ev(`(()=>{const r=[...document.querySelectorAll('#mm-g [data-mmn]')].find(x=>x.textContent.includes('First')).getBoundingClientRect(),d=devicePixelRatio;return[(r.left+r.width/2)*d,(r.top+r.height/2+24)*d]})()`);
  const ins = +(soft('adb shell dumpsys window | grep -m1 -o "statusBars.*frame=\\[0,0\\]\\[[0-9]*,[0-9]*"').match(/,(\d+)$/) || [0, 0])[1]; say('inset', [ins, await ev('innerHeight*devicePixelRatio')]);
  run(`adb shell input tap ${Math.round(bx[0])} ${Math.round(bx[1])}`); await wait(1.2); say('tapped', await T('.mm-ti')); await ev(`document.querySelector('[data-mma=deed]')?.click();1`); await wait(1); say('map', await ev(`document.querySelector('#mm-g').textContent`)); shot('41-map');
  await ev(`history.back();1`); await wait(1); await ev(`closeSheet();1`); await wait(1);
  /* the workout: the sundial, the end of a rest behind a locked screen, a session cut short */
  try {
    const K = x => ev(`(()=>{const c=window.__kb;${x};return 1})()`), S = () => ev(`(()=>{const s=window.__kb.state,t=s.timer;return JSON.stringify([s.screen,s.session&&[s.session.type,s.session.idx,s.session.log.length],t&&[t.kind,t.total,t.left],!!s.resume])})()`);
    await ev(`S.settings.mods.kb=1;openKb('home');1`); await wait(2); shot('60-kb-home');
    await K(`c.setState({settings:Object.assign({},c.state.settings,{warmup:false})});c.startWorkout('min')`); await wait(1);
    await K(`const s=Object.assign({},c.state.session,{type:'min',main:null,round:1,idx:1,log:[{id:'pull',name:'a',unit:'reps',plan:6,done:6,round:1,idx:0}]});const d=45000;c.setState({session:s,screen:'rest',timer:{kind:'rest',total:d,endsAt:Date.now()+d,left:null,nextRound:1,nextIdx:2}})`); await wait(2); shot('61-kb-rest');
    const due = await ev(`window.__kb.state.timer.endsAt`); run('adb shell input keyevent 26'); let at = 0;
    for (let i = 0; i < 70; i++) { if (soft('adb shell dumpsys notification --noredact').split('mArchive')[0].split('NotificationRecord(').slice(1).some(z => z.includes('kbr'))) { at = Date.now(); break; } await wait(2); }
    say('kb rang after the end, s', at ? ((at - due) / 1000).toFixed(1) : 'no');
    run('adb shell input keyevent 224'); run('adb shell wm dismiss-keyguard'); await wait(3); say('kb after', await S()); say('kb note left', soft('adb shell dumpsys notification --noredact').split('mArchive')[0].split('NotificationRecord(').slice(1).some(z => z.includes('kbr')));
    await K(`c.setState({screen:'workout',timer:null,session:Object.assign({},c.state.session,{idx:4})})`); await wait(1); await K('c.startWork()'); await wait(8); shot('62-kb-plank'); run('adb shell am force-stop ' + ID); await wait(3); run(`adb shell am start -W -n ${A}`); await wait(12);
    await ev(`openKb('home');1`); await wait(2); shot('63-kb-resume'); say('kb killed', await S()); await K('c.resumeGo()'); await wait(1); say('kb resumed', await S()); shot('64-kb-resumed');
    await K(`c.finish(c.state.session,true)`); await wait(1); await K(`c.setState({screen:'home',lastResult:null})`); await wait(1); shot('65-kb-begun'); await ev(`window.__kbClose();1`); await wait(1);
  } catch (e) { say('FAILED kb', String(e)); }
  await ev(`openDeed('${key(0)}');1`); await wait(1.5); await ev(`(()=>{document.querySelector('#pl-an').value='tomorrow at 9 sign the contract';document.querySelector('#pl-an').dispatchEvent(new Event('input',{bubbles:true}));return 1})()`); await wait(0.6); shot('42-deed'); await ev(`document.querySelector('[data-ddgo]').click();1`); await wait(2); await tab('plan'); say('plan', (await T('#pl-col') || '').slice(0, 300)); shot('43-plan');
  await ev(`openCalDay('${key(1)}');1`); await wait(1.5); say('calendar', (await T('#sheet') || '').slice(0, 240)); shot('44-calendar'); await ev(`closeSheet();1`); await wait(1);
  /* видимый календарь на рабочем столе */
  soft(`adb shell appwidget grantbind --package ${ID} --user 0`); run(`adb shell am start -S -W -n ${ID}/app.vindica.diary.CalShot --ei w 340 --ei h 340`); await wait(5); shot('45-widget'); soft('adb shell uiautomator dump /data/local/tmp/u.xml'); say('widget', (soft('adb shell cat /data/local/tmp/u.xml').match(/content-desc="([^"]{3,80})"/g) || []).slice(0, 6));
  soft('adb shell am force-stop ' + ID); await start(12);
});
await part('speech', async () => {
  soft(`adb shell pm grant ${ID} android.permission.RECORD_AUDIO`); await tab('practices'); await ev(`modSet('sk',true);skSet('ro');1`); await wait(1); await ev(`skOpen('rule',1);1`); await wait(1.5); shot('50-speech');
  await ev(`skStart('st',1);1`); await wait(1); say('modes', await ev(`[...document.querySelectorAll('[data-skm]')].map(b=>b.innerText+(b.getAttribute('aria-pressed')==='true'?'*':''))`)); await ev(`document.querySelector('[data-skm=say]')?.click();1`); await wait(1); await ev(`document.querySelector('[data-sk=say]')?.click();1`); await wait(2.5); say('listening', [await T('#sk-sheet'), focus()]); shot('51-listen');
  say('recogniser', soft('adb shell settings get secure voice_recognition_service')); await wait(8); say('after listening', [(await T('#sk-sheet') || '').slice(0, 160), await ev(`document.getElementById('toast').textContent`)]); await ev(`closeSheet();1`); await wait(1);
});
await part('timer', async () => {
  const zen = () => soft('adb shell settings get global zen_mode') + '/' + ((soft('adb shell dumpsys notification').match(/mZenMode=(\S+)/) || [])[1] || '');
  soft(`adb shell cmd notification allow_dnd ${ID}`); soft(`adb shell appops set ${ID} SCHEDULE_EXACT_ALARM allow`); say('zen before', zen());
  await ev(`openTimer(5);1`); await wait(1.5); await ev(`(()=>{const n=Date.now;Date.now=()=>n()-275000;document.querySelector('#tm-go').click();Date.now=n;return 1})()`); await wait(4); say('timer', [await T('#tm-x'), zen()]); shot('60-timer');
  run('adb shell input keyevent KEYCODE_HOME'); await wait(45); const nt = soft('adb shell dumpsys notification --noredact'), live = nt.split('mArchive')[0]; say('timer rang', { shown: /770077/.test(live), zen: zen() });
  await start(4); say('question', (await T('#tm-x') || '').slice(0, 120)); await ev(`closeSheet();1`); await wait(1);
});
await part('stone', async () => {
  await ev(`localStorage.setItem('vindica.lang','ru');setTimeout(()=>location.reload(),100);1`); await wait(9);
  for (const q of ['day', 'dark']) {
    await load({ settings: Object.assign({}, docs.settings, { look: q, sv: 1 }) }); await wait(8); await ev(`document.querySelector('[data-close]')?.click();1`); await wait(1); say('stone ' + q, await ev(`[document.documentElement.hasAttribute('data-mb'),document.documentElement.hasAttribute('data-nt'),document.querySelector('meta[name=theme-color]').content]`));
    await tab('plan'); await ev(`plZoom('m');1`); await wait(2); shot('8-' + q + '-month'); await tab('entries'); await ev(`document.getElementById('vt-cal').click();1`); await wait(1.5); shot('8-' + q + '-records'); await ev(`document.getElementById('vt-list').click();1`);
    await tab('practices'); await ev(`renderPractices();document.getElementById('pr-stoic').scrollIntoView();1`); await wait(2); shot('8-' + q + '-list');
    for (const g of ['control', 'premed', 'timer', 'pause']) { await ev(`openGuide('${g}');1`); await wait(2); shot('8-' + q + '-' + g); await ev(`closeSheet();1`); await wait(1); }
  }
  soft('adb shell settings put system font_scale 1.3'); soft('adb shell am force-stop ' + ID); await start(12); await tab('plan'); await ev(`plZoom('m');1`); await wait(2); shot('9-big-month'); await ev(`openGuide('premed');1`); await wait(2); shot('9-big-guide'); await ev(`closeSheet();1`); soft('adb shell settings put system font_scale 1.0');
  soft('adb shell am force-stop ' + ID); soft('adb shell input keyevent KEYCODE_HOME'); await wait(2); soft(`adb shell "(screenrecord --time-limit 9 --size 484x1188 /data/local/tmp/r.mp4 &) ; sleep 1; am start -n ${A}; sleep 10"`); soft(`adb pull /data/local/tmp/r.mp4 ${OUT}/start.mp4`);
  run(`adb shell am start -S -W -n ${ID}/app.vindica.diary.CalShot --ei w 340 --ei h 340`); await wait(5); shot('8-widget'); await start(8);
});
await part('wipe', async () => {
  await tab('entries'); await ev(`document.querySelector('#btn-settings').click();1`); await wait(2); await ev(`document.querySelector('[data-play=wipe]').click();1`); await wait(1); await ev(`setTimeout(()=>document.querySelector('[data-play=wipe2]').click(),300);1`); await wait(6); say('closed by wipe', !soft('adb shell pidof ' + ID));
  soft('adb root'); await wait(3); say('left on disk', soft(`adb shell find /data/data/${ID} -type f | head -20`));
  await start(14); say('after wipe', [(await T('#wel') || '').slice(0, 60), await ev(`(async()=>[Object.keys(localStorage),(await indexedDB.databases()).map(d=>d.name)])()`)]); shot('70-wiped');
  run(`adb shell am start -S -W -n ${ID}/app.vindica.diary.CalShot --ei w 340 --ei h 340`); await wait(5); shot('71-widget-empty');
});
say('crashes', soft('adb logcat -d -b crash -t 200').slice(0, 1500) || 'none');
process.exit(0);
