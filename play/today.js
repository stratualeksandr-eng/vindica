/* ---------- первый экран «Сегодня»: только версия для Google Play; scripts/play.js вставляет этот файл после land.js ----------
   Без прокрутки видны часы, пейзаж, главное дело и одна кнопка по времени суток. Дело и кнопка стоят на нижней части
   пейзажа; на низком экране уменьшаются часы, а не слова. Девиз — ниже. */
const TDN={ask:0,k:''};
const tdEve=()=>new Date().getHours()>=15;
function tdNow(){
  const host=$('#t-now');if(!host)return;const tk=todayKey(),d=S.days[tk]||{},eve=tdEve(),L=mainOf(tk),x=L.find(y=>!y.x)||L[L.length-1];
  const nm=t=>t==='m'?gl('Утро','Dimineață','Morning'):gl('Вечер','Seară','Evening'),ok=t=>t==='m'?hasM(d):hasE(d),a=eve?'e':'m',b=eve?'m':'e';
  const main=!modOn('plan')?'':TDN.ask?`<form class="td-f" id="td-f"><input class="td-i" id="td-i" maxlength="240" autocomplete="off" enterkeyhint="done" aria-label="${gl('Главное сегодня','Cel mai important azi','What matters most today')}" placeholder="${gl('Главное сегодня','Cel mai important azi','What matters most today')}"><button type="submit" class="icon-btn" aria-label="${trS('Записать')}">${ic('check')}</button></form>`
    :x?`<div class="mn td-m${x.x?' done':''}"><button type="button" data-mnx="${x.id}" aria-pressed="${!!x.x}" aria-label="${trS(x.x?'Снять отметку':'Сделано')}: ${esc(x.t)}">${x.x?ic('check'):''}</button><button type="button" class="td-t" data-td="plan"><small>${gl('Главное','Important','Main')}:</small> ${esc(x.t)}</button></div>`
    :`<button type="button" class="td-add" data-td="ask">${ic('plus')}<span>${gl('Что сегодня главное?','Ce e cel mai important azi?','What matters most today?')}</span></button>`;
  const big=ok(a)?`<button type="button" class="td-ok" data-new="${a}">${ic('check')}<span>${a==='m'?gl('Утро записано','Dimineața e scrisă','Morning written'):gl('Вечер записан','Seara e scrisă','Evening written')}</span></button>`
    :`<button type="button" class="btn red" data-new="${a}">${nm(a)}, ${gl('5 минут','5 minute','5 minutes')}</button>`;
  const h=main+`<div class="td-go">${big}<button type="button" class="td-l${ok(b)?' ok':''}" data-new="${b}">${ok(b)?ic('check'):''}<span>${nm(b)}</span></button></div>`;
  if(TDN.k!==h){if(TDN.ask&&TDN.k&&$('#td-f'))return;TDN.k=h;host.innerHTML=h;tdFit()}
}
/* the clock gives way: what is left of the screen above the tabs goes to the landscape first, and then to the dial */
function tdDial(min){
  const d=$('#v-today .dial'),n=$('#t-now'),nav=$('nav.tabs');if(!d||!n||!nav)return 0;
  if(innerWidth>=1000||S.tab!=='today'||!n.offsetParent){if(innerWidth>=1000)d.style.maxWidth='';return n.offsetHeight}
  const sc=(document.scrollingElement||document.documentElement).scrollTop,t=d.getBoundingClientRect().top+sc,base=nav.getBoundingClientRect().top,nh=n.offsetHeight;
  const w=Math.max(104,Math.min(356,(base-t-nh-min-6)*400/344+16));d.style.maxWidth=Math.round(w)+'px';return nh;
}
function tdFit(){if(S.tab==='today')landFit()}
/* without the landscape (the skyline of a town, the marble) the same place is kept open under the clock */
{const _f=landFit;landFit=function(){
  if(antOn())return _f.apply(this,arguments);
  const nh=tdDial(BG==='marble'?0:96),o=_f.apply(this,arguments),lw=$('#land-win'),nav=$('nav.tabs');
  if(lw&&nav&&innerWidth<1000&&S.tab==='today'&&lw.offsetParent){const sc=(document.scrollingElement||document.documentElement).scrollTop,t=lw.getBoundingClientRect().top+sc;lw.style.height=Math.round(Math.max(0,nav.getBoundingClientRect().top-nh-t-4))+'px'}
  return o}}
{const _r=renderToday;renderToday=function(){const o=_r.apply(this,arguments);try{tdNow()}catch(e){}return o}}
{const _p=renderPlan;renderPlan=function(){const o=_p.apply(this,arguments);try{tdNow()}catch(e){}return o}}
setInterval(()=>{if(!document.hidden&&S.tab==='today')tdNow()},30000);
try{new ResizeObserver(tdFit).observe($('#t-now'));new ResizeObserver(tdFit).observe($('#v-today .greet'))}catch(e){}
document.addEventListener('click',e=>{
  const b=e.target.closest&&e.target.closest('[data-td]');if(!b)return;
  if(b.dataset.td==='plan'){PL.sel=todayKey();showTab('plan');renderPlan();return}
  TDN.ask=1;TDN.k='';tdNow();const i=$('#td-i');if(!i)return;i.focus({preventScroll:true});i.onblur=()=>setTimeout(()=>{if(document.activeElement===i||!TDN.ask)return;if(i.value.trim())return;TDN.ask=0;TDN.k='';tdNow()},150);
});
document.addEventListener('submit',e=>{if(!e.target||e.target.id!=='td-f')return;e.preventDefault();const v=$('#td-i').value.trim();TDN.ask=0;TDN.k='';if(v){plAdd(todayKey(),v,true);renderToday();renderPlan()}else tdNow()});
/* the bars of the phone take the colour of the page */
{const m=document.querySelector('meta[name=theme-color]'),P=window.__VINDICA_PLACE;let w='';const f=()=>{const c=m&&m.content;if(!P||!P.bars||!/^#[0-9a-f]{6}$/i.test(c||'')||c===w)return;w=c;P.bars(c)};if(m){f();new MutationObserver(f).observe(m,{attributes:true})}}
