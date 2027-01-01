// Версия для Google Play: берёт готовую веб-часть (после prepare-www.js) и меняет в ней то, что годится только для личной:
// без GitHub-синхронизации, ключа Claude, обновления мимо магазина, притчи и гербов; на «Сегодня» — античный пейзаж,
// который растёт от практики (play/land.js, play/land.css);
// погода MET Norway, города из своего
// списка, полное удаление данных, политика конфиденциальности. Каждая замена обязана найти своё место, иначе сборка падает.
//   node scripts/play.js www
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..'), OUT = path.join(ROOT, process.argv[2] || 'www'), F = path.join(OUT, 'index.html');
let s = fs.readFileSync(F, 'utf8');
const r = (a, b, n = 1) => { const c = s.split(a).length - 1; if (c !== n && n !== '*' || !c) throw new Error('play.js: ' + c + ' × ' + a.slice(0, 90)); s = s.split(a).join(b); };

/* ---------- оболочка ---------- */
r("  window.__VINDICA_APP = true;", "  window.__VINDICA_APP = true;\n  window.__VINDICA_PLAY = true;");
r("  window.__VINDICA_SYNC = SYNC;", "");
r("  window.__VINDICA_AI = AI;", "");
r("sample: AI.has() ? AI.sample : null }", "sample: null }");
r("if ((CN || DESK) && /^\\d+\\.\\d+\\.\\d+$/.test(APPV)) {\n    window.__VINDICA_APPV = APPV;", "if (/^\\d+\\.\\d+\\.\\d+$/.test(APPV)) window.__VINDICA_APPV = APPV;\n  if (false) {");
r("https://api.github.com/repos/stratualeksandr-eng/vindica/releases/latest", "");
r("    /* живые обои сами узнают город, пока приложение закрыто: разрешение «всегда» */\n    always: () => NP.VindicaWidget.allowAlways().catch(() => null),\n", "    /* город, выбранный из списка */\n    put: (p) => NP.VindicaWidget.setPlace(p).catch(() => null),\n    wipe: () => NP.VindicaWidget.wipe(),\n");
{ // погода: MET Norway (CC BY 4.0), не чаще, чем разрешает её же срок годности, и не чаще получаса
  const i = s.indexOf('  async function weather() {'), j = s.indexOf('  const mcp = {', i);
  if (i < 0 || j < 0) throw new Error('play.js: weather');
  s = s.slice(0, i) + `  WMO[68] = 'Мокрый снег'; WMO[69] = 'Сильный мокрый снег'; WMO_RO[68] = 'Lapoviță'; WMO_RO[69] = 'Lapoviță puternică'; WMO_EN[68] = 'Sleet'; WMO_EN[69] = 'Heavy sleet';
  const metCode = y => {
    y = String(y || '');
    if (/thunder/.test(y)) return 95; if (/^clearsky/.test(y)) return 0; if (/^fair/.test(y)) return 1; if (/^partlycloudy/.test(y)) return 2; if (/^cloudy/.test(y)) return 3; if (/^fog/.test(y)) return 45;
    const h = /^heavy/.test(y) ? 2 : /^light/.test(y) ? 0 : 1, sh = /showers/.test(y);
    return /sleet/.test(y) ? (h === 2 ? 69 : 68) : /snow/.test(y) ? (sh ? (h === 2 ? 86 : 85) : [71, 73, 75][h]) : /rain/.test(y) ? (sh ? [80, 81, 82] : [61, 63, 65])[h] : 3;
  };
  const metAsk = async url => {
    if (CN && NP.CapacitorHttp) { const r = await NP.CapacitorHttp.get({ url, headers: { 'User-Agent': 'Vindica/1.0 github.com/stratualeksandr-eng/vindica' }, connectTimeout: 10000, readTimeout: 10000 }); if (!r || r.status >= 400) return null; const H = r.headers || {}; return { j: typeof r.data === 'string' ? JSON.parse(r.data) : r.data, x: H.Expires || H.expires }; }
    const r = await fetch(url); return r.ok ? { j: await r.json(), x: r.headers.get('expires') } : null;
  };
  async function weather() {
    const P = window.__PLACE; if (!P || !isFinite(P.lat) || !isFinite(P.lon)) throw { code: 'unavailable', message: 'no place' };
    const at = (+P.lat).toFixed(2) + '&lon=' + (+P.lon).toFixed(2), K = 'vindica.met', now = Date.now();
    let m = null; try { m = JSON.parse(localStorage.getItem(K) || 'null'); } catch (e) {}
    if (!m || m.at !== at || now > m.till) {
      const a = await metAsk('https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=' + at);
      const T = a && a.j && a.j.properties && a.j.properties.timeseries;
      if (!Array.isArray(T) || !T.length) throw { code: 'unavailable', message: 'weather' };
      m = { at, till: Math.max(now + 30 * 60e3, Date.parse(a.x || '') || 0), t: T.slice(0, 12).map(q => { const d = q.data || {}, i = (d.instant && d.instant.details) || {}, y = ((d.next_1_hours || d.next_6_hours || {}).summary || {}).symbol_code; return [Date.parse(q.time), +i.air_temperature, +i.cloud_area_fraction, metCode(y)]; }) };
      try { localStorage.setItem(K, JSON.stringify(m)); } catch (e) {}
    }
    const q = m.t.filter(x => x[0] <= now + 60e3).pop() || m.t[0];
    if (!q || now - q[0] > 3 * 3600e3) throw { code: 'unavailable', message: 'weather' };
    const k = q[3] === 68 ? ['mix', 1] : q[3] === 69 ? ['mix', 3] : PRECIP(q[3]);
    return { payload: { currentConditions: { phrase: (LANG() === 'ro' ? WMO_RO : LANG() === 'en' ? WMO_EN : WMO)[q[3]] || '', temperatureValue: q[1], iconCode: 0, extended: { cloudCover: q[2], precip: k[0], precipLevel: k[1] } } } };
  }
` + s.slice(j);
}
/* the page itself may only talk to its own files; the weather and titles go through the phone */
r('<meta name="apple-mobile-web-app-title"', '<meta http-equiv="Content-Security-Policy" content="connect-src \'self\' blob: data: capacitor: https://localhost">\n<meta name="apple-mobile-web-app-title"');

r("'https://api.github.com'", "''");
/* ---------- страница: чего здесь нет ---------- */
r("const EN_SRC='https://raw.githubusercontent.com/stratualeksandr-eng/vindica/main/en/';", "const EN_SRC='en/';");
r("var PT_SRC='https://raw.githubusercontent.com/stratualeksandr-eng/vindica/pritcha/';", "var PT_SRC='';");
r("  if(!APP||PT.busy)return;", "  return;");
r("function ptOn(){return APP&&modOn('pt')}", "function ptOn(){return false}");
r("&&!(x[0]==='pt'&&!APP))}", "&&x[0]!=='pt')}");
r("if(k==='pt'||k==='pz'||k==='gm'||k==='sk'||k==='vid'||k==='bw'||k==='rn'||k==='tm'||k==='rc')return true;", "");
r("function gbGo(){", "function gbGo(){return;");
r("Погода — Open-Meteo, лицензия CC BY 4.0.", "Погода — MET Norway, города — GeoNames, лицензия CC BY 4.0.", '*');
r("Weather — Open-Meteo, licence CC BY 4.0.", "Weather — MET Norway, towns — GeoNames, licence CC BY 4.0.");
s = s.replace(/("Погода — MET Norway, города — GeoNames, лицензия CC BY 4\.0\.":")(?!Weather)[^"]*"/, '$1Vremea — MET Norway, orașele — GeoNames, licența CC BY 4.0."');
r("try{first=localStorage.getItem(PLK+'.asked')!=='1';localStorage.setItem(PLK+'.asked','1')}catch(e){}", "");
r("if(!p||p.display!=='granted')await NLN.requestPermissions()", "");
r("'dnevnik-stoika-'", "'vindica-'");
r(":'Александр'}\"", ":'Имя'}\"");
/* чужие имена */
for (const [a, b] of [
  ["Английский по Петрову: схемы фраз до автоматизма, 16 ступеней", "Схемы английских фраз до автоматизма, 16 ступеней"],
  ["Английская речь по Дмитрию Петрову: несколько схем фраз", "Английская речь: несколько схем фраз"],
  ["Английский по Петрову", "Схемы английских фраз"], ["английский по Петрову", "схемы английских фраз"], ["таблица Петрова", "таблица времён"],
  ["Вопрос дня по схеме книги «Дневник стоика»", "Вопрос дня"],
  ["По схеме книги «Дневник стоика»: тема на каждую неделю и два вопроса в день, утром и вечером. Вопросы свои, не из книги.", "Тема на каждую неделю и два вопроса в день, утром и вечером."],
]) r(a, b, '*');
const NEW = { // русский: [ro, en]
  "Схемы английских фраз до автоматизма, 16 ступеней": ["Tipare de fraze în engleză până devin automate, 16 trepte", "English phrase patterns until automatic, 16 stages"],
  "Английская речь: несколько схем фраз, которые говорят без раздумий. На ступени 12 фраз на скорость; ошибки не страшны, важен темп.": ["Engleza vorbită: câteva tipare de fraze spuse fără să te gândești. Pe fiecare treaptă sunt 12 fraze contra cronometru; greșelile nu contează, contează ritmul.", "Spoken English: a few phrase patterns said without thinking. Each stage has 12 phrases against the clock; mistakes don’t matter, pace does."],
  "Схемы английских фраз": ["Tipare de fraze în engleză", "English phrase patterns"], "схемы английских фраз": ["tipare de fraze în engleză", "English phrase patterns"], "таблица времён": ["tabelul timpurilor", "table of tenses"],
  "Вопрос дня": ["Întrebarea zilei", "Question of the day"],
  "Тема на каждую неделю и два вопроса в день, утром и вечером. Три дисциплины стоиков: восприятие, действие, воля.": ["O temă pentru fiecare săptămână și două întrebări pe zi, dimineața și seara. Cele trei discipline ale stoicilor: percepția, acțiunea, voința.", "A theme for every week and two questions a day, morning and evening. The three Stoic disciplines: perception, action, will."],
  "Солнечные часы, небо и погода — там, где ты.": ["Ceasul solar, cerul și vremea — acolo unde ești.", "The sundial, the sky and the weather — where you are."],
  "На этом устройстве, внутри приложения. Их видишь только ты. Копию можно сохранить ниже.": ["Pe acest dispozitiv, în aplicație. Le vezi doar tu. O copie se poate salva mai jos.", "On this device, inside the app. Only you can see them. You can save a copy below."],
  "Все данные одной копией: дневник, привычки, копилка идей и тренировки. Скопируй здесь и вставь на другом телефоне.": ["Toate datele într-o singură copie: jurnal, obiceiuri, idei și antrenamente. Copiază aici și lipește pe alt telefon.", "All data in one copy: journal, habits, Idea Bank and workouts. Copy it here and paste it on another phone."],
  "Нужна для Memento mori.": ["Necesară pentru Memento mori.", "Needed for Memento mori."],
  "Восстанови данные из копии": ["Restaurează datele din copie", "Restore the data from a copy"],
  "Сравни с примером сам.": ["Compară singur cu exemplul.", "Compare with the example yourself."],
  "Удалить все данные": ["Șterge toate datele", "Delete all data"], "Дневник, планы, привычки, книги, тренировки и настройки. Приложение закроется и откроется пустым.": ["Jurnalul, planurile, obiceiurile, cărțile, antrenamentele și setările. Aplicația se va închide și se va deschide goală.", "Journal, plans, habits, books, workouts and settings. The app will close and open empty."],
  "Удалить всё без возврата? Сначала можно сохранить копию выше.": ["Ștergi totul definitiv? Mai întâi poți salva o copie mai sus.", "Delete everything for good? You can save a copy above first."],
  "Политика конфиденциальности": ["Politica de confidențialitate", "Privacy policy"], "Как приложение обходится с данными": ["Cum folosește aplicația datele", "How the app handles data"],
  "Или выбери город": ["Sau alege orașul", "Or choose a town"], "Город": ["Orașul", "Town"], "Ничего не нашлось. Напиши иначе или выбери город покрупнее.": ["Nu am găsit nimic. Scrie altfel sau alege un oraș mai mare.", "Nothing found. Spell it differently or choose a larger town."],
  "Точные напоминания": ["Mementouri exacte", "Exact reminders"], "Android может задерживать напоминания. Разреши приложению точное время, и они придут минута в минуту.": ["Android poate întârzia mementourile. Permite aplicației ora exactă și vor veni la minut.", "Android may delay reminders. Allow the app exact timing and they will arrive to the minute."], "Разрешить точное время": ["Permite ora exactă", "Allow exact timing"], "Точное время уже разрешено.": ["Ora exactă este deja permisă.", "Exact timing is already allowed."],
  "Напоминания могут опаздывать": ["Mementourile pot întârzia", "Reminders may arrive late"], "Разрешить": ["Permite", "Allow"],
  "Сделать первую запись": ["Fă prima însemnare", "Make the first entry"],
  "10–15 минут в день, колоды вперемешку.": ["10–15 minute pe zi, pachetele amestecate.", "10–15 minutes a day, decks mixed together."],
  "Скажи слово вслух, повтори фразу за диктором, напиши своё предложение.": ["Spune cuvântul cu voce tare, repetă fraza după vorbitor, scrie propria propoziție.", "Say the word aloud, repeat the phrase after the speaker, write your own sentence."],
  "утренняя тренировка": ["antrenamentul de dimineață", "morning workout"], "люди рядом": ["oamenii de lângă mine", "people close to me"], "тишина дома": ["liniștea de acasă", "quiet at home"], "разговор с близким": ["discuția cu cineva drag", "a talk with someone close"], "прогулка в горах": ["plimbarea la munte", "a walk in the mountains"], "закрытый объект": ["un proiect încheiat", "a finished project"], "хороший сон": ["somnul bun", "good sleep"], "новая книга": ["o carte nouă", "a new book"], "помощь коллеги": ["ajutorul unui coleg", "a colleague’s help"], "простой ужин": ["cina simplă", "a simple dinner"],
  "по выбранному городу": ["după orașul ales", "by the chosen town"],
};
r("На этом устройстве, внутри приложения. Их видишь только ты. Чтобы записи были на всех устройствах, включи синхронизацию ниже.'", "На этом устройстве, внутри приложения. Их видишь только ты. Копию можно сохранить ниже.'");
r("Скопируй здесь и вставь в другой версии «Верни себя себе»: в Claude или в приложении на телефоне.</p>", "Скопируй здесь и вставь на другом телефоне.</p>");
r("toast('Подключи синхронизацию или восстанови данные из копии')", "toast('Восстанови данные из копии')");
r("Проверяет Claude, когда он подключён: в Claude или с ключом в настройках. Пока сравни с примером сам.</p>", "Сравни с примером сам.</p>");
r("Нужна для Memento mori и гороскопа на «Сегодня».</p>${natHtml()}", "${modOn('moon')?'Нужна для Memento mori и гороскопа на «Сегодня».':'Нужна для Memento mori.'}</p>${modOn('moon')?natHtml():''}");
r('Нужна для Memento mori и гороскопа на «Сегодня».</p>', 'Нужна для Memento mori.</p>');
r("+(P?'по местоположению':'по часовому поясу')+", "+(P?P.src==='man'?'по выбранному городу':'по местоположению':'по часовому поясу')+");

/* недопереведённое */
r("напиши своё предложение — его проверит Claude, если он подключён.'", "напиши своё предложение.'");
r("' Книгу можно открыть и прямо", "' <span>Книгу можно открыть и прямо");
r("«Открыть с помощью» → «Верни себя себе».':''}</p>", "«Открыть с помощью» → «Верни себя себе».</span>':''}</p>");
r("'помощь коллеги','простой ужин'];", "'помощь коллеги','простой ужин'].map(trS);");

/* ---------- чего добавилось: город из списка, точные напоминания, политика, полное удаление ---------- */
const PLF = `<form class="nat-f" id="plc-f" autocomplete="off"><input class="birth" id="plc-in" maxlength="60" placeholder="Город" aria-label="Или выбери город" enterkeyhint="search"><button type="submit" class="btn ghost sm">\${ic('search')}Найти</button></form><div class="nat-res" id="plc-res" hidden></div>`;
r("${ic('pin')}Определить место</button></div>", "${ic('pin')}Определить место</button></div>" + PLF, 2);
r('<h3 class="q">Где хранятся записи</h3>', `\${modOn('plan')&&NLN?'<h3 class="q">Точные напоминания</h3><p class="lead">Android может задерживать напоминания. Разреши приложению точное время, и они придут минута в минуту.</p><div class="btns"><button type="button" class="btn ghost" data-play="exact">'+ic('cal')+'Разрешить точное время</button></div>':''}<h3 class="q">Где хранятся записи</h3>`);
r(`\${ic('trash')}Удалить все записи</button></div>`, `\${ic('trash')}Удалить все записи</button></div><h3 class="q">Удалить все данные</h3><p class="lead">Дневник, планы, привычки, книги, тренировки и настройки. Приложение закроется и откроется пустым.</p><div id="wipe"><button type="button" class="btn ghost danger" data-play="wipe">\${ic('trash')}Удалить все данные</button></div><h3 class="q">Политика конфиденциальности</h3><div class="btns"><button type="button" class="btn ghost" data-play="privacy">\${ic('book')}Как приложение обходится с данными</button></div>`);
{ // поиск места: свой список городов вместо чужой службы
  const i = s.indexOf('async function natFind(q){'), j = s.indexOf('/* a search keeps the first place found at once', i);
  if (i < 0 || j < 0) throw new Error('play.js: natFind');
  s = s.slice(0, i) + `let GEO=null;
const geoN=x=>String(x).toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/[-’'ʼ.]/g,' ').replace(/\\s+/g,' ').trim();
async function natFind(q){
  try{if(!GEO){const r=await fetch('geo.json');GEO=await r.json();GEO.k=GEO.c.map(x=>[x[0]].concat(x[5]?x[5].split('|'):[]).map(geoN))}}catch(e){return null}
  const n=geoN(q);if(!n)return[];
  const A=[],B=[];let dn=null;try{dn=new Intl.DisplayNames([LANG],{type:'region'})}catch(e){}
  for(let i=0;i<GEO.c.length&&A.length<6;i++){const K=GEO.k[i];let h=K.indexOf(n);if(h>=0)A.push([i,h]);else if(B.length<6&&(h=K.findIndex(x=>x.startsWith(n)))>=0)B.push([i,h])}
  return A.concat(B).slice(0,6).map(([i,h])=>{const x=GEO.c[i];let w=x[1];try{if(dn)w=dn.of(x[1])||w}catch(e){}return{n:h?x[5].split('|')[h-1]:x[0],w,la:x[2],lo:x[3],tz:GEO.tz[x[4]]}});
}
document.addEventListener('submit',async e=>{
  if(!e.target||e.target.id!=='plc-f')return;e.preventDefault();
  const i=$('#plc-in'),o=$('#plc-res'),q=i.value.trim();if(q.length<2)return i.focus();
  const L=await natFind(q);if(!o.isConnected)return;o._L=L||[];o.hidden=false;
  o.innerHTML=L&&L.length?L.map((x,k)=>'<button type="button" class="nat-r" data-plc="'+k+'"><span translate="no">'+esc(x.n)+'</span><small translate="no">'+esc(x.w)+'</small></button>').join(''):'<p class="note-s">Ничего не нашлось. Напиши иначе или выбери город покрупнее.</p>';
});
function playAct(t,l,fn){const el=$('#toast');el.innerHTML='<span>'+t+'</span><button type="button" class="toast-act">'+l+'</button>';el.classList.add('on','act');$('.toast-act',el).onclick=()=>{clearTimeout(toast.t);el.classList.remove('on','act');fn()};clearTimeout(toast.t);toast.t=setTimeout(()=>el.classList.remove('on','act'),9000)}
async function playExact(){if(!NLN||!NLN.checkExactNotificationSetting)return;try{const a=await NLN.checkExactNotificationSetting();if(a&&a.exact_alarm==='granted'){toast('Точное время уже разрешено.');return}await NLN.changeExactNotificationSetting();rmNatSync()}catch(e){}}
/* reminders exist only with the plan: the phone is asked about them when the plan is on, not at the first start */
async function playNotif(){
  if(!NLN||!modOn('plan')||(OB&&OB.open))return;
  try{let p=await NLN.checkPermissions();if(p&&/^prompt/.test(p.display))p=await NLN.requestPermissions();if(!p||p.display!=='granted')return;rmNatSync();
    const a=NLN.checkExactNotificationSetting?await NLN.checkExactNotificationSetting():null;let k='';try{k=localStorage.getItem('vindica.exact')||''}catch(e){}
    if(a&&a.exact_alarm!=='granted'&&!k){try{localStorage.setItem('vindica.exact','1')}catch(e){}playAct('Напоминания могут опаздывать','Разрешить',playExact)}}catch(e){}
}
setTimeout(playNotif,5000);
document.addEventListener('click',async e=>{
  const c=e.target.closest&&e.target.closest('[data-plc],[data-play],[data-mod="plan"],#ob-go');if(!c)return;
  if(c.id==='ob-go'||c.dataset.mod)return void setTimeout(playNotif,1200);
  if(c.dataset.plc!=null){
    const o=$('#plc-res'),x=o&&o._L&&o._L[+c.dataset.plc];if(!x)return;
    plSet({lat:x.la,lon:x.lo,name:x.n,src:'man'},true);const N=window.__VINDICA_PLACE;if(N&&N.put)N.put({lat:x.la,lon:x.lo,name:x.n,lang:LANG});
    o.hidden=true;o.innerHTML='';$('#plc-in').value='';return;
  }
  const k=c.dataset.play;
  if(k==='exact')return playExact();
  if(k==='privacy'){let h='';try{h=await(await fetch('privacy/'+LANG+'.html')).text()}catch(e){}openSheet(head('Политика конфиденциальности','')+'<div class="sh-body pv" translate="no">'+h+'</div>',true);return}
  if(k==='wipe'){$('#wipe').innerHTML='<div class="confirm"><p>Удалить всё без возврата? Сначала можно сохранить копию выше.</p><div class="btns"><button type="button" class="btn ghost danger" data-play="wipe2">Удалить всё</button><button type="button" class="btn ghost" data-close>Отмена</button></div></div>';return}
  if(k==='wipe2'){
    c.disabled=true;const N=window.__VINDICA_PLACE;
    if(N&&N.wipe)try{await N.wipe();return}catch(e){}
    try{localStorage.clear();const D=indexedDB.databases?await indexedDB.databases():[{name:'vindica'}];for(const d of D)indexedDB.deleteDatabase(d.name)}catch(e){}
    location.reload();
  }
});
` + s.slice(j);
}
/* ---------- «Античный пейзаж» вместо стои и холмов; на живых обоях и в виджетах всё как было ---------- */
const rdp = f => fs.readFileSync(path.join(ROOT, 'play', f), 'utf8');
r("\n/* events */\nfunction logMood", "\n" + rdp('land.js') + "\n/* events */\nfunction logMood");
r("concat([['stoa','Стоя'],['marble','Мрамор']])", "concat([['stoa','Небо'],['marble','Мрамор']])");
r("<span>«Стоя»: колоннада, где учили стоики, и Акрополь под небом, которое идёт по солнцу. «Мрамор»: днём белый, ночью чёрный.</span>", "<span>«Небо»: идёт по солнцу и погоде, внизу горизонт. «Мрамор»: днём белый, ночью чёрный.</span>");
r("' <span>Фон тот же на живых обоях и в виджете «Сегодня».</span>':''}</p>", "' <span>На живых обоях и в виджете «Сегодня» под небом остаётся Стоя.</span>':''}</p>${antSet()}");
NEW["«Небо»: идёт по солнцу и погоде, внизу горизонт. «Мрамор»: днём белый, ночью чёрный."] = ["«Cerul»: urmează soarele și vremea, jos este orizontul. «Marmura»: albă ziua, neagră noaptea.", "Sky: follows the sun and the weather, with the horizon below. Marble: white by day, black by night."];
NEW["На живых обоях и в виджете «Сегодня» под небом остаётся Стоя."] = ["Pe fundalul animat și în widgetul «Astăzi», sub cer rămâne Stoa.", "On the live wallpaper and the Today widget the Stoa stays under the sky."];
r(".gb-src{", rdp('land.css') + ".gb-src{");
r(".gb-src{", ".pv-l{margin:8px 0 0;padding-left:20px}.pv-l li{margin:0 0 10px;line-height:1.5}.pv .p{max-width:none}\n.gb-src{");
for (const [l, i] of [['ro', 0], ['en', 1]]) {
  const re = new RegExp('(id="i18n-' + l + '">)(.*?)(</script>)', 's'), m = re.exec(s), d = JSON.parse(m[2]);
  for (const k in NEW) d[k] = NEW[k][i];
  for (const k in d) if (/Петров|Petrov|GitHub|Claude|Дневник стоика|Daily Stoic/i.test(k + d[k])) delete d[k];
  s = s.slice(0, m.index) + m[1] + JSON.stringify(d).replace(/</g, '\\u003c') + m[3] + s.slice(m.index + m[0].length);
}
fs.writeFileSync(F, s);
const cp = (a, b) => { fs.mkdirSync(path.dirname(path.join(OUT, b)), { recursive: true }); fs.copyFileSync(path.join(ROOT, a), path.join(OUT, b)); };
cp('play/geo.json', 'geo.json');
for (const l of ['ru', 'ro', 'en']) cp('play/privacy/' + l + '.html', 'privacy/' + l + '.html');
for (const f of fs.readdirSync(path.join(ROOT, 'en'))) cp('en/' + f, 'en/' + f);
for (const f of ['manifest.webmanifest']) fs.rmSync(path.join(OUT, f), { force: true });

/* ---------- Android: по-английски там, где язык телефона не русский и не румынский ---------- */
const RES = path.join(ROOT, 'android/app/src/main/res'), PR = path.join(ROOT, 'android/app/src/play/res');
fs.rmSync(PR, { recursive: true, force: true });
// своя иконка и экран запуска — чёрный мрамор с золотыми прожилками, чтобы не путать с личной красной (рисует play/icon.py)
fs.cpSync(path.join(ROOT, 'play/res'), PR, { recursive: true });
const put = (d, f, t) => { fs.mkdirSync(path.join(PR, d), { recursive: true }); fs.writeFileSync(path.join(PR, d, f), t); };
const rd = p => fs.readFileSync(path.join(RES, p), 'utf8');
put('values', 'strings.xml', rd('values-en/strings.xml').replace('</resources>', '    <string name="package_name">com.vindicatetibi.app</string>\n    <string name="custom_url_scheme">com.vindicatetibi.app</string>\n</resources>'));
put('values', 'strings_widget.xml', rd('values-en/strings_widget.xml'));
put('values', 'store.xml', '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <bool name="store">true</bool>\n</resources>\n');
put('values-ru', 'strings.xml', rd('values/strings.xml').replace(/ *<string name="(package_name|custom_url_scheme)">.*\n/g, ''));
put('values-ru', 'strings_widget.xml', rd('values/strings_widget.xml'));
put('values-ro', 'strings.xml', rd('values-en/strings.xml').split('Reclaim Yourself').join('Revendică-te ție însuți'));
console.log('готово: версия для Google Play в', OUT);
