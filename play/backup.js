/* ---------- копия данных с вложениями: только версия для Google Play ----------
   «Сохранить файлом» кладёт в копию и сами вложенные файлы (сначала вложения, потом книги, пока всё вместе не больше
   60 МБ); «Скопировать данные» — только текст. При восстановлении файлы ложатся под своими именами. */
const BKF={in:null,left:0},BKF_MAX=60*1048576;
const bkB64=b=>new Promise((res,rej)=>{const r=new FileReader();r.onload=()=>res(String(r.result).split(',')[1]||'');r.onerror=()=>rej(r.error);r.readAsDataURL(b)});
async function bkFull(){
  const o=await bkDump(),A=await attNs();BKF.left=0;if(!A||!A.blobOf||!A.list)return o;
  const ids=((await A.list()).assets||[]).map(a=>a.id),bk=id=>Object.keys(o.docs).some(k=>k.startsWith('book-')&&JSON.stringify(o.docs[k]).includes('"'+id+'"')),f={};let n=0;
  const B=ids.filter(bk),L=[...ids.filter(i=>!B.includes(i)),...B];
  for(const id of L){let b=null;try{b=await A.blobOf(id)}catch(e){}if(!b)continue;if(n+b.size>BKF_MAX){BKF.left++;continue}n+=b.size;f[id]={t:b.type||'',b:await bkB64(b)}}
  if(Object.keys(f).length)o.files=f;return o;
}
function bkTake(t){
  BKF.in=null;let o=null;try{o=JSON.parse(t)}catch(e){return t}
  if(!o||typeof o!=='object'||!o.files||typeof o.files!=='object')return t;
  BKF.in=o.files;delete o.files;return JSON.stringify(o);
}
{const _b=bkRestore;bkRestore=async function(docs,prog){
  const n=await _b(docs,prog),F=BKF.in;if(!F)return n;
  const A=await attNs();if(A&&A.put)for(const id of Object.keys(F)){if(!/^[\w-]{1,80}$/.test(id))continue;const x=F[id];try{const s=atob(String(x.b||'')),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);await A.put(id,new Blob([u],{type:String(x.t||'application/octet-stream')}))}catch(e){}}
  BKF.in=null;return n;
}}
