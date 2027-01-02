/* ---------- «Античный пейзаж»: только версия для Google Play; scripts/play.js вставляет этот файл в страницу ----------
   На «Сегодня» под солнечными часами: дальние горы, море, акведук, холм с дорическим храмом, кипарисы, тропа.
   Единицы рисунка — точки экрана шириной 412: x 0–412 (в стороны всё продолжается), линия моря y = 106, девиз с y = 170.
   Цвета идут по высоте солнца, пейзаж растёт от дней с практикой (этап хранится на устройстве: vindica.land). */
const ANTK='vindica.land',ANTS=[7,30,100],ANT={hz:'land',s:-1,n:0,k:1,x0:0,y0:0,hor:0,on:false,sc:0,fr:0,say:0,key:''};
try{const o=JSON.parse(localStorage.getItem(ANTK)||'null');if(o){if(o.hz==='city')ANT.hz='city';if(o.s>=0&&o.s<=3)ANT.s=o.s|0}}catch(e){}
function antKeep(){try{localStorage.setItem(ANTK,JSON.stringify({hz:ANT.hz,s:ANT.s}))}catch(e){}}
const antOn=()=>ANT.hz==='land'&&BG!=='marble';
/* every day with any practice counts, in a row or not: an entry, a habit, a training, an exercise of the mind */
function antDays(){
  const o=new Set(kbDays());for(const k in S.days)if(hasAny(S.days[k])||hasHb(S.days[k]))o.add(k);
  for(const q of[S.sk,...Object.values(S.skx||{}),S.pz,S.gm])for(const k of(q&&q.d)||[])if(isDate(k))o.add(k);
  const h=S.en2&&S.en2.h;if(h&&typeof h==='object')for(const k of Array.isArray(h)?h.map(x=>x&&(x.d||x[0])):Object.keys(h))if(isDate(k))o.add(k);
  for(const v of(S.vid&&S.vid.t)||[])if(v&&v.dn>0)o.add(keyOf(new Date(v.dn)));
  return o.size;
}
const ANTT=()=>['',gl('Семь дней практики: на холме появились тропа и алтарь','Șapte zile de practică: pe deal au apărut poteca și altarul','Seven days of practice: a path and an altar stand on the hill'),gl('Тридцать дней практики: поднялись акведук и первые колонны','Treizeci de zile de practică: s-au ridicat apeductul și primele coloane','Thirty days of practice: the aqueduct and the first columns have risen'),gl('Сто дней практики: храм построен, ночью в нём горит огонь','O sută de zile de practică: templul este gata, iar noaptea arde focul în el','A hundred days of practice: the temple is built, and a fire burns in it at night')];
function antGrow(){
  if(!(ST.mode==='local'||ST.mode==='memory'||(ST.mode==='db'&&ST.loaded)))return;
  ANT.n=antDays();const s=ANTS.filter(x=>ANT.n>=x).length;
  if(s>ANT.s){const first=ANT.s<0;ANT.s=s;antKeep();if(!first&&antOn())ANT.say=s;ANT.key='';landRender()}
  if(ANT.say&&S.tab==='today'&&!SH&&!document.hidden&&!document.body.classList.contains('kb-on')&&!document.querySelector('#toast.on,dialog[open]')){const t=ANTT()[ANT.say];ANT.say=0;toast(t);clearTimeout(toast.t);toast.t=setTimeout(()=>$('#toast').classList.remove('on'),6500)}
}
setInterval(()=>{if(ANT.say)antGrow()},3000);
/* ----- colours: the height of the sun chooses between the day, the twilight and the night, without a jump ----- */
const ANTC={
  dawn:{sky:['#1A2442','#343A62','#74546E','#C07A62','#EFB57C','#F3C894'],m1:'#A87A80',m2:'#8A6480',s1:'#F0B682',s2:'#C78A72',gl:'#FFE7BC',low:'#5B4560',h1:'#54405C',h2:'#33283C',f1:'#2A2435',f2:'#14121B',rk:'#3C2F45',cl:'#5A3A42',cd:'#1B1722',p1:'#A8786E',p2:'#6A4A52',al:'#A9797A',ad:'#6B4C66',t1:'#F6CBA2',t2:'#A87870',in:'#54405C',ed:'#F0B98A'},
  day:{sky:['#A9CBE4','#CFE2EF','#F0EFE6','#F3EEE0'],m1:'#B9C6D3',m2:'#A3B6C8',s1:'#7FB2C8',s2:'#A4CAD4',gl:'#FFFFFF',low:'#B4BE98',h1:'#C2BE94',h2:'#AEB586',f1:'#C6CBA2',f2:'#DAD9BC',rk:'#A9A67E',cl:'#6E9472',cd:'#4A6B52',p1:'#F0E8D0',p2:'#E6DDC2',al:'#E6DCC6',ad:'#CBBFA6',t1:'#FFFCF4',t2:'#D3C6AE',in:'#A39680',ed:'#F4EFD8'},
  dusk:{sky:['#241F42','#5A3557','#A84C4A','#E07F42','#F7BE62'],m1:'#A85C5C',m2:'#7E4456',s1:'#F5AC58',s2:'#B86048',gl:'#FFE2A0',low:'#4A2A44',h1:'#4E2C3C',h2:'#2E1C2C',f1:'#2C1B2A',f2:'#140D17',rk:'#33202E',cl:'#5A2C34',cd:'#221420',p1:'#A0604E',p2:'#643A3E',al:'#8C4A50',ad:'#54304A',t1:'#F8C184',t2:'#A4604E',in:'#4A2634',ed:'#F0A064'},
  night:{sky:['#050812','#0B1428','#16233F','#2A3A58'],m1:'#1F2D49',m2:'#18253F',s1:'#2C3C5E',s2:'#1B2945',gl:'#9DB0D2',low:'#142038',h1:'#1B2943',h2:'#0F182C',f1:'#0D1526',f2:'#060A14',rk:'#131E34',cl:'#16223A',cd:'#080D18',p1:'#36456A',p2:'#1C2844',al:'#33435F',ad:'#1C2942',t1:'#A9B6CC',t2:'#56647E',in:'#1A2338',ed:'#56688C'}};
for(const k in ANTC){const a=ANTC[k].sky,n=a.length-1;ANTC[k].sky=[0,1,2,3,4,5].map(i=>{const t=i/5*n,j=Math.min(n-1,Math.floor(t));return hexMix(a[j],a[j+1],t-j)})}
const antMix=(a,b,t)=>{const o={};for(const k in a)o[k]=k==='sky'?a[k].map((c,i)=>hexMix(c,b[k][i],t)):hexMix(a[k],b[k],t);return o};
function antPal(h,morn,dark){
  const cl=x=>Math.max(0,Math.min(1,x)),ez=x=>x*x*(3-2*x),d=ez(cl((h-5)/7)),n=ez(cl((-3-h)/8)),tw=(1-d)*(1-n);
  /* near noon of a polar winter or at midnight the two twilights meet: only the night or the day is between them */
  let c=morn?ANTC.dawn:ANTC.dusk,day=ANTC.day;
  if(dark)day=antMix(ANTC.day,antMix(ANTC.day,{...ANTC.night,sky:ANTC.night.sky},1),.66);   /* the dark theme by day: a muted blue under light words */
  c=antMix(antMix(c,day,d),ANTC.night,n);
  if(!dark)c=antMix(c,Object.assign(antMix(ANTC.day,ANTC.day,0),{sky:['#F2EAE4','#F4E8DF','#F6E6D6','#F8E4CC','#F9E5C8','#F9EAD4']}),.84*(1-d));   /* the light theme at the edges of the day: pale, for dark words */
  const cv=cl(WX.cover||0),q=.62*Math.pow(cv,1.3);
  if(q>0)for(const k in c){const g=x=>{const v=parseInt(x.slice(1),16),y=Math.round(.3*(v>>16&255)+.59*(v>>8&255)+.11*(v&255)),z=(1<<24|y<<16|y<<8|Math.min(255,y+5)).toString(16).slice(1);return hexMix(x,'#'+z,q)};c[k]=k==='sky'?c[k].map(g):g(c[k])}
  return{c,tw,n,d};
}
/* ----- the drawing ----- */
const antP=a=>a.map(p=>(+p[0]).toFixed(1)+' '+(+p[1]).toFixed(1)).join('L');
function antRidge(pts,w,a,b,bot){const o=[];for(let i=a;i<=b;i++)for(const p of pts)o.push([p[0]+i*w,p[1]+(i?((i*37%5)-2)*1.2:0)]);return'M'+o[0][0]+' '+bot+'L'+antP(o)+'L'+o[o.length-1][0]+' '+bot+'Z'}
function antCy(x,b,h){const w=h*.24,t=b-h,y=b-h*.06,f=s=>`M${x} ${t}C${x+s*w*.75} ${t+h*.3} ${x+s*w*1.05} ${t+h*.62} ${x+s*w*.55} ${y}Q${x+s*w*.2} ${y+1} ${x} ${y}Z`;return`<path fill="var(--a-cd)" d="M${x-.9} ${y-2}h1.800v${h*.09+2}h-1.800z"/><path fill="var(--a-cl)" d="${f(-1)}"/><path fill="var(--a-cd)" d="${f(1)}"/>`}
/* a winding path: the middle line with its width, wider as it comes nearer */
function antRoad(P){const L=[],R=[];for(let i=0;i<P.length-1;i++){const a=P[Math.max(0,i-1)],b=P[i],c=P[i+1],d=P[Math.min(P.length-1,i+2)];for(let j=0;j<8;j++){const t=j/8,f=k=>.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t*t*t);L.push([f(0)-f(2)/2,f(1)]);R.push([f(0)+f(2)/2,f(1)])}}const z=P[P.length-1];L.push([z[0]-z[2]/2,z[1]]);R.push([z[0]+z[2]/2,z[1]]);return'M'+antP(L.concat(R.reverse()))+'Z'}
function antAq(){
  let d='M-1500 78H178V133H-1500Z';
  for(let x=173-16;x>-1490;x-=23)d+=`M${x} 140V107a8 8 0 0 1 16 0V140Z`;
  for(let x=173-6.5;x>-1490;x-=10.8)d+=`M${(x).toFixed(1)} 93V87.200a3.250 3.250 0 0 1 6.500 0V93Z`;
  let s='';for(let x=173-16;x>-1490;x-=23)s+=`M${x+16} 107h2.400v26h-2.400z`;
  return`<path fill="var(--a-ad)" fill-rule="evenodd" d="${d}"/><path fill="var(--a-al)" fill-opacity=".75" d="${s}M-1500 76.500H179v2.800H-1500zM-1500 94.200H178v1.700H-1500z"/>`;
}
function antCol(x,y0,y1,top){const w=6.600;return`<path fill="var(--a-t1)" d="M${x-w/2} ${y0}h${w*.62}V${y1}h-${w*.62}z"/><path fill="var(--a-t2)" d="M${x-w/2+w*.62} ${y0}h${w*.38}V${y1}h-${w*.38}z"/><path fill="var(--a-t1)" d="M${x-w/2-1} ${y1-1.600}h${w+2}v1.600h-${w+2}z${top?`M${x-w/2-1.300} ${y0-.2}h${w+2.600}v2h-${w+2.600}z`:''}"/>`}
const ANTB='<path fill="var(--a-t1)" d="M263 85h100v2.300H263zM260 87.800h106v2.200H260zM257 90.500h112v2.300H257z"/><path fill="var(--a-t2)" d="M263 87.300h100v.6H263zM260 90h106v.6H260z"/>';
function antTemple(){
  const X=[270,287.200,304.400,321.600,338.800,356];
  return`<path fill="var(--a-in)" d="M266 50h94v35h-94z"/><g class="ant-fire"><circle cx="313" cy="74" r="40" fill="url(#ant-fg)"/><path fill="#FFC25E" d="M313 65c4 5 5.500 8 5.500 11.500a5.500 5.500 0 0 1-11 0C307.500 73 311 71 313 65z"/><path fill="#FFF0C2" d="M313 72c1.800 2.400 2.500 3.800 2.500 5.400a2.500 2.500 0 0 1-5 0c0-1.700 1.600-2.700 2.500-5.400z"/><path fill="var(--a-t2)" d="M306 82h14l-2 3h-10z"/></g>`+X.map(x=>antCol(x,51,85,1)).join('')+ANTB+
    `<path fill="var(--a-t1)" d="M262 46.500h102v4.500H262z"/><path fill="var(--a-t2)" d="M262 43h102v3.600H262z"/><path fill="var(--a-t1)" d="${Array.from({length:17},(_,i)=>`M${263.5+i*6.050} 43h2.600v3.600h-2.600z`).join('')}M259 40.500h108v2.600H259z"/><path fill="var(--a-t2)" d="M268 40.500L313 24.500l45 16z"/><path fill="var(--a-t1)" d="M258 40.800L313 20.500l55 20.300h-8.500L313 24.300l-46.500 16.500z"/><circle cx="313" cy="34" r="3.300" fill="var(--a-t1)"/><path fill="var(--a-t1)" d="M313 14.500l2.600 6.500h-5.200z"/>`;
}
function antRuin(){return antCol(270,51,85,1)+antCol(289,51,85,1)+antCol(308,63,85,0)+antCol(343,72,85,0)+ANTB+'<path fill="var(--a-t1)" d="M264 47.500h13v3.500h-13zM283 47.500h12v3.500h-12z"/>'}
function antAltar(){return'<path fill="var(--a-t1)" d="M302 79h21v3h-21zM304.500 82h10v7h-10zM302 89h21v2.500h-21z"/><path fill="var(--a-t2)" d="M314.500 82h6v7h-6z"/>'}
function antSvg(s){
  const g=(py,a)=>`<g data-py="${py}">${a}</g>`,Lr=(id,a,b)=>`<linearGradient id="${id}" x1="0" y1="${a[0]}" x2="0" y2="${b[0]}" gradientUnits="userSpaceOnUse"><stop offset="0" style="stop-color:var(--a-${a[1]})"/><stop offset="1" style="stop-color:var(--a-${b[1]})"/></linearGradient>`;
  const mt=[[0,81],[22,75],[44,79],[84,58],[101,65],[126,47],[150,61],[172,69],[200,63],[222,80],[246,66],[272,75],[302,60],[340,74],[374,62],[405,72]],hl=[[0,90],[40,85],[90,81],[130,84],[170,98],[215,104],[262,100],[310,94],[362,97],[400,93]];
  return`<defs>${Lr('ant-se',[106,'s1'],[140,'s2'])}${Lr('ant-hi',[92,'h1'],[190,'h2'])}${Lr('ant-fo',[158,'f1'],[238,'f2'])}${Lr('ant-pa',[92,'p1'],[180,'p2'])}${Lr('ant-pf',[178,'p1'],[300,'f2'])}<radialGradient id="ant-fg"><stop offset="0" stop-color="#FFC25E" stop-opacity=".75"/><stop offset=".45" stop-color="#FF9E42" stop-opacity=".28"/><stop offset="1" stop-color="#FF9E42" stop-opacity="0"/></radialGradient></defs>`+
  g(.015,`<path fill="var(--a-m1)" d="${antRidge(mt,412,-5,6,150)}"/><path fill="var(--a-m2)" d="${antRidge(hl,412,-5,6,150)}"/>`)+
  g(.03,`<rect x="-2400" y="106" width="5200" height="60" fill="url(#ant-se)"/><path id="ant-gl" stroke="var(--a-gl)" stroke-width="1.200" stroke-linecap="round" d="M-9 109h15M-13 112h22M-6 115h20M-15 118h17M-8 121h21M-12 124h14M-5 127h17M-10 130h12"/>`)+
  (s>=2?g(.045,antAq()):'')+
  g(.05,`<path fill="var(--a-low)" d="M-2400 126C-1800 112 -1300 140 -800 122S-250 112 -120 122S40 117 90 126S170 136 215 134S330 150 480 138S800 118 1100 128S1900 140 2800 122V400H-2400Z"/>`)+
  g(.065,`${s>=3?antCy(232,99,31)+antCy(242,95,44):s>=2?antCy(232,99,30)+antCy(242,95,42):s===1?antCy(240,95,16):''}${s>=2?antCy(381,92,45)+antCy(399,97,37)+antCy(412,103,24):s===1?antCy(376,93,14):''}<path fill="url(#ant-hi)" d="M60 196C120 176 168 156 198 124C214 104 226 92 246 91.500L380 91C402 92 428 104 462 120C520 146 620 152 740 158C1000 168 1600 160 2800 170V420H60Z"/><path fill="none" stroke="var(--a-ed)" stroke-width="1.300" d="M198 124C214 104 226 92 246 91.500L380 91C402 92 428 104 462 120"/><path fill="var(--a-rk)" d="M236 100l15 3-3 11-8 8-5-4zM287 100l15-3 4 8-5 9-13-2zM338 101h17l-3 14-11-3z"/>${s>=1?`<path fill="url(#ant-pa)" d="${antRoad([[309,92,6],[289,101,9],[283,110,13],[300,121,15],[294,134,18],[258,146,19],[228,157,20],[222,170,23],[240,188,28]])}"/>`:''}${s>=3?antTemple():s===2?antRuin():s===1?antAltar():''}`)+
  g(.09,`<path fill="url(#ant-fo)" d="M-2400 176C-1700 150 -1100 186 -560 164C-320 156 -120 170 0 163C60 156 120 162 180 178C250 194 330 186 412 168C520 146 700 172 900 176C1400 186 2000 158 2800 172V2400H-2400Z"/>${s>=1?`<path fill="url(#ant-pf)" d="${antRoad([[243,186,34],[226,196,38],[196,212,44],[166,236,52],[146,266,62],[130,310,76]])}"/>`:''}${s>=2?antCy(31,171,88)+antCy(57,171,68)+antCy(75,169,44)+antCy(-70,170,60)+antCy(-92,171,84):''}${s>=3?antCy(383,179,49)+antCy(397,178,72)+antCy(520,166,58)+antCy(541,168,80):''}`);
}
/* ----- its place: the line of the motto falls on the dark foreground, the temple stays clear of the dial ----- */
function antFit(){
  const el=$('#sky-ant');if(!el)return;const sky=el.parentNode,W=sky.clientWidth,H=sky.clientHeight;if(!W||!H)return;
  const nav=$('nav.tabs'),r=nav&&nav.getBoundingClientRect(),base=r&&r.height>0&&r.top>H*.5?r.top:H,lw=$('#land-win');
  let k,y;
  /* the first screen: the shore stands over the words, as high as they leave it */
  const wl=OB.open&&$('#wel h1');
  if(wl){const wy=Math.max(120,wl.getBoundingClientRect().top+24);document.documentElement.style.setProperty('--wy',Math.round(wy)+'px');ANT.over=0;k=Math.max(.5,Math.min(W/412,1.7,(wy-80)/158));y=wy;ANT.mh=90;ANT.k=k;ANT.x0=W/2-206*k;ANT.y0=y-168*k;ANT.hor=ANT.y0+106*k;ANT.W=W;ANT.H=H;ANT.k0=0;antBg();antSun();antMove();return}
  if(!lw||getComputedStyle(lw).display==='none'){k=Math.max(.9,Math.min(1.5,H*.3/170));y=base-54*k;if(lw)lw.style.height='0px'}
  else if(S.tab!=='today'||!lw.offsetParent){if(ANT.k0)return;k=Math.min(W/412,1.6);y=base-90}
  else{
    const sc=(document.scrollingElement||document.documentElement).scrollTop,t=(tdDial(innerHeight<620?84:112),lw.getBoundingClientRect().top+sc),mh=tdDial(innerHeight<620?84:112)||110;
    k=Math.max(.5,Math.min(W/412,1.7,(base-t-mh)/158));y=Math.max(base-mh,t+158*k);ANT.mh=mh;lw.style.height=Math.floor(Math.max(0,y-t))+'px';ANT.k0=1;
  }
  ANT.over=Math.max(0,y+(ANT.mh||90)-base);ANT.k=k;ANT.x0=W/2-206*k;ANT.y0=y-168*k;ANT.hor=ANT.y0+106*k;ANT.W=W;ANT.H=H;
  antBg();antSun();antMove();
}
function antBg(){const sky=$('.sky');if(!sky||!ANT.c)return;const p=Math.round(ANT.hor+4);sky.style.background=`linear-gradient(180deg,${ANT.c.sky.map((c,i)=>c+' '+Math.round(p*i/5)+'px').join(',')})`}
/* the sun and the moon go as they went, but set behind the mountains and the sea; low, they keep to the open water */
function antSky(pre,alt){
  const R=document.documentElement,H=ANT.H||innerHeight,x=parseFloat(R.style.getPropertyValue('--'+pre+'x'))||50,l=Math.max(0,Math.min(1,(16-alt)/14));
  const nx=x*(1-l)+(20+x*.42)*l,q=Math.max(.6,Math.min(1,ANT.k)),y=ANT.hor-(alt<1.5?15+alt*19.5:44+(alt-1.5)*2.4)*q;
  R.style.setProperty('--'+pre+'x',nx.toFixed(2));R.style.setProperty('--'+pre+'y',Math.max(8,Math.min(99,y/H*100)).toFixed(2));return nx;
}
function antSun(){
  if(!antOn()||!ANT.hor)return;const now=new Date(),p=sunPos(now),a=sunAlt(p),m=moonAltAz(now,p.lat,p.lon),cl=(x,a,b)=>Math.max(a,Math.min(b,x));
  const R=document.documentElement,r=Math.PI/180,la=p.lat*r,h=p.H*r,e=-Math.cos(p.de)*Math.sin(h),n=Math.sin(p.de)*Math.cos(la)-Math.cos(p.de)*Math.cos(h)*Math.sin(la),az=((Math.atan2(e,n)/r)+360)%360;
  R.style.setProperty('--sx',cl((az-45)/270*100,3,97));R.style.setProperty('--mx',cl((m.az-45)/270*100,3,97));
  const sx=antSky('s',a),mx=antSky('m',m.alt),g=$('#ant-gl');
  /* low, the sun is a clear disc that one can look at; it fades only when it is down */
  R.style.setProperty('--so',(cl(a+1.9,0,1)*(1-.85*(WX.cover||0))).toFixed(2));
  const su=$('#sky-sun'),lo=cl((11-a)/7,0,1);if(su&&!$('.ant-disc',su))su.insertAdjacentHTML('beforeend','<circle class="ant-disc" cx="85" cy="85" r="15" fill="#FFF1D0"/>');if(su)$('.ant-disc',su).style.opacity=lo.toFixed(2);
  if(g){const moon=a<-4&&m.alt>0,x=((moon||a<-4?(moon?mx:46):sx)/100*(ANT.W||412)-ANT.x0)/ANT.k;g.setAttribute('transform','translate('+cl(x,-ANT.x0/ANT.k+20,205).toFixed(1)+' 0)');g.style.opacity=(a>=-4?cl((a+4)/4,.15,1)*(1-.7*(WX.cover||0)):moon?.8:.4).toFixed(2)}
}
function antMove(){
  const still=matchMedia('(prefers-reduced-motion: reduce)').matches,s=still?0:Math.max(0,Math.min(700,(document.scrollingElement||document.documentElement).scrollTop));
  /* on a low screen a part of the picture is under the tabs: it comes up with the page until it is all seen */
  const el=$('#sky-ant');if(!el)return;el.firstElementChild.setAttribute('transform',`translate(${ANT.x0.toFixed(1)} ${(ANT.y0-Math.max(0,Math.min(ANT.over||0,scrollY))).toFixed(1)}) scale(${ANT.k.toFixed(4)})`);
  /* under the cards the picture steps back into the colour of the theme */
  const v=$('#ant-v'),sc=(document.scrollingElement||document.documentElement).scrollTop;if(v)v.style.opacity=Math.max(0,Math.min(.55,(sc-90-(ANT.over||0))/420)).toFixed(2);
  for(const g of document.querySelectorAll('#sky-ant [data-py]'))g.style.transform=s?`translateY(${(-s*g.dataset.py).toFixed(1)}px)`:'';
}
addEventListener('scroll',()=>{if(!ANT.fr&&antOn())ANT.fr=requestAnimationFrame(()=>{ANT.fr=0;antMove()})},{passive:true});
/* ----- into the page's own functions ----- */
landCity=()=>BG==='marble'?null:plCity();
{const _r=landRender,_f=landFit,_p=landPaint,_s=skyUpdate,_t=showTab,_d=renderToday,_all=renderAll;
landRender=function(){
  const sky=$('.sky'),on=antOn();if(!sky)return;document.documentElement.classList.toggle('ant',on);
  let el=$('#sky-ant');const old=$('#sky-land');
  if(!on){if(el){el.remove();const v=$('#ant-v');if(v)v.remove()}ANT.key='';sky.style.background='';document.documentElement.classList.remove('ant-tw');if(old)old.style.display='';return _r.apply(this,arguments)}
  if(old)old.style.display='none';const key='s'+Math.max(0,ANT.s);
  if(!el){const w=$('.sky-wx',sky);(w||sky).insertAdjacentHTML(w?'beforebegin':'beforeend','<svg class="sky-ant" id="sky-ant" aria-hidden="true"><g></g></svg><div class="ant-v" id="ant-v"></div>');el=$('#sky-ant');ANT.key=''}
  if(ANT.key!==key){ANT.key=key;el.firstElementChild.innerHTML=antSvg(Math.max(0,ANT.s));el.dataset.stage=Math.max(0,ANT.s)}
  LND.id='ant';antFit();
};
landFit=function(){return antOn()?antFit():_f.apply(this,arguments)};
landPaint=function(c,dark,h){
  if(!antOn())return _p.apply(this,arguments);
  const q=antPal(h,sunPos(new Date()).H<0,dark),R=document.documentElement;ANT.c=q.c;
  for(const k in q.c)if(k!=='sky')R.style.setProperty('--a-'+k,q.c[k]);
  R.classList.toggle('ant-tw',dark&&q.tw>.25);
  if(!$('#sky-ant'))landRender();else antFit();
  const f=$('#sky-ant .ant-fire');if(f)f.style.opacity=Math.max(0,Math.min(1,(-h-1)/5)).toFixed(2);
};
skyUpdate=function(){
  const o=_s.apply(this,arguments);if(!antOn())return o;
  if(SKYC&&ANT.c)SKYC.g='linear-gradient(180deg,'+ANT.c.sky.join(',')+')';antBg();antSun();
  const m=document.querySelector('meta[name=theme-color]');if(m&&ANT.c&&!$('.sky').classList.contains('calm'))m.content=ANT.c.sky[0];return o;
};
showTab=function(){const o=_t.apply(this,arguments);antCalm();if(S.tab==='today')setTimeout(()=>{landFit();antGrow()},0);return o};
renderToday=function(){const o=_d.apply(this,arguments);if(antOn())requestAnimationFrame(antFit);return o};
renderAll=function(){const o=_all.apply(this,arguments);antGrow();return o}}
/* the other pages lie on calm stone: white marble by day, basalt by night */
function antCalm(){
  const sky=$('.sky');if(!sky)return;const kb=$('#kb-host'),on=S.tab!=='today'||!!kb&&!kb.hidden,dk=schemeDark();
  const was=sky.className;sky.classList.toggle('calm',on);sky.classList.toggle('cn',on&&dk);if(was!==sky.className){PIN.sky=true;pinSoon()}
  const m=document.querySelector('meta[name=theme-color]');if(m)m.content=on?(dk?'#0D1528':'#EEE9E1'):antOn()&&ANT.c?ANT.c.sky[0]:m.content;
}
/* «По солнцу»: the dark theme comes with the coloured sky, a little before the sunset, and goes a little after the sunrise */
nightAt=now=>sunAlt(sunPos(now))<5;
function antSet(){
  const n=antDays(),s=Math.max(0,ANT.s),nx=ANTS[s];
  return`<h3 class="q">${gl('Горизонт','Orizont','Horizon')}</h3><div class="seg" role="radiogroup" aria-label="${gl('Горизонт','Orizont','Horizon')}">${[['land',gl('Пейзаж','Peisaj','Landscape')],['city',gl('Город','Orașul','Town')]].map(([k,l])=>`<button type="button" data-hz="${k}" role="radio" aria-pressed="${ANT.hz===k}">${l}</button>`).join('')}</div><p class="lead">${gl('«Пейзаж»: античный берег под солнечными часами, он растёт от твоей практики. «Город»: силуэт твоего города, а где его нет, простые холмы.','«Peisaj»: un țărm antic sub ceasul solar, care crește odată cu practica ta. «Orașul»: silueta orașului tău, iar unde nu există, dealuri simple.','Landscape: an antique shore under the sundial that grows with your practice. Town: the skyline of your town, or plain hills where there is none.')}</p><p class="lead" id="ant-n">${gl('Дней с практикой: ','Zile cu practică: ','Days with practice: ')+n}. ${nx?gl('До следующей перемены: ','Până la următoarea schimbare: ','Until the next change: ')+Math.max(0,nx-n)+'.':gl('Храм построен.','Templul este gata.','The temple is built.')}</p>`;
}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-hz]');if(!b)return;ANT.hz=b.dataset.hz==='city'?'city':'land';antKeep();b.parentNode.querySelectorAll('[data-hz]').forEach(x=>x.setAttribute('aria-pressed',x===b));LND.id=null;ANT.k0=0;landRender();skyUpdate();antCalm()});
const antGo=()=>{
  try{const mo=new MutationObserver(antCalm);mo.observe($('#kb-host'),{attributes:true,attributeFilter:['hidden']});mo.observe(document.documentElement,{attributes:true,attributeFilter:['data-look','data-theme']})}catch(e){}
  applyLook(S.settings.look||LOOK);antGrow();landRender();skyUpdate();antCalm();
};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',antGo);else setTimeout(antGo,0);
