/* 悉尼吃喝 Pro. The public pages only carry the newest 100 places (the free tier). A device that has
   unlocked Pro keeps the full list in localStorage and every page swaps it in through EAT_D(kind, free).
   Load this in <head>, before any page script that defines D. */
(function(){
const SB='https://hmipkgllqnyvabcntipb.supabase.co',K='sb_publishable_9tEEaEglzcirAP7ZRu3DCQ_Weczqod8';
const FN=SB+'/functions/v1/pro',H={'content-type':'application/json',apikey:K,authorization:'Bearer '+K};
const LS={get:k=>{try{return localStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{localStorage.setItem(k,v);return true}catch(e){return false}},del:k=>{try{localStorage.removeItem(k)}catch(e){}}};
let dev=LS.get('eat-dev');if(!dev){dev=(window.crypto&&crypto.randomUUID?crypto.randomUUID():String(Math.random()).slice(2)+Date.now());LS.set('eat-dev',dev)}
let st=null;try{st=JSON.parse(LS.get('eat-pro')||'null')}catch(e){}
const full=st&&st.code&&Array.isArray(st.rows)&&st.rows.length?st.rows:null;
const pick=(r,f)=>{const o={};for(const k of f)if(r[k]!==undefined)o[k]=r[k];return o};
const HOME=['id','n','a','t','r','p','d','i','dt','ne','xy'],GAME=['n','t','a','p','r','d'],ADMIN=['id','n','ne','a','t','r','dt'];
/* each page's copy of the data has its own shape; these mirror tools/sync_data.py */
window.EAT_D=function(kind,free){
  if(!full)return free;
  if(kind==='app')return full.map(r=>{const o=Object.assign({},r);delete o.rg;return o});
  if(kind==='home')return full.map(r=>pick(r,HOME));
  if(kind==='admin')return full.map(r=>pick(r,ADMIN));
  if(kind==='cut')return full.filter(r=>r.r==='5'||r.r==='4'||r.r==='3').map(r=>{const o=pick(r,GAME);o.a=String(o.a).split(/[（(,，]/)[0].trim();return o});
  return free};
const call=b=>fetch(FN,{method:'POST',headers:H,body:JSON.stringify(Object.assign({dev},b))}).then(r=>r.json().catch(()=>({error:'net'}))).catch(()=>({error:'net'}));
function save(code,j){if(!j||!Array.isArray(j.rows))return false;return LS.set('eat-pro',JSON.stringify({code,rows:j.rows,v:j.v,at:Date.now()}))}
window.EatPro={
  isPro:!!full, code:full?st.code:null, count:full?full.length:0, dev,
  /* check a code, download the full list; resolves {ok:true} or {error} */
  unlock(code){code=String(code||'').trim().toUpperCase().replace(/\s+/g,'');if(!code)return Promise.resolve({error:'empty'});
    return call({op:'data',code}).then(j=>j.rows?(save(code,j)?{ok:true,count:j.rows.length}:{error:'storage'}):{error:j.error||'net'})},
  /* after paying: turn the Stripe checkout session into a code */
  claim(session){return call({op:'claim',session_id:session})},
  logout(){LS.del('eat-pro')},
  meta(){if(!this._m)this._m=fetch('/eat/meta.json',{cache:'no-cache'}).then(r=>r.json()).catch(()=>({total:0,free:0}));return this._m},
  /* the "还有 N 家在 Pro 里" card; empty for Pro devices */
  teaser(){return full?'':`<a class="pro-t" href="/eat/pro/"><span class="pro-k">PRO</span><span class="pro-x"><b>还有 <i data-pro-more>400 多</i> 家在 Pro 里</b><small>最新 100 家免费看 · A$1.99 解锁全部</small></span><span class="pro-g">解锁 →</span></a>`},
};
/* styles for the teaser card, and fill in the real count once meta.json arrives */
const css=document.createElement('style');css.textContent=`
.pro-t{display:flex!important;align-items:center;gap:12px;margin:18px 0;padding:14px 16px;border-radius:18px!important;background:#141414;color:#fff!important;text-decoration:none!important;box-shadow:0 14px 30px -20px rgba(0,0,0,.6);font-family:var(--sans,system-ui,sans-serif)}
.pro-t .pro-k{flex:none;font:800 11px/1 var(--sans,sans-serif);letter-spacing:.12em;padding:6px 8px;border-radius:8px!important;background:linear-gradient(135deg,#f6d27a,#e0a63a);color:#3a2a06}
.pro-t .pro-x{flex:1;min-width:0}.pro-t b{display:block;font:700 15px/1.4 var(--zh,'Noto Serif SC',serif)}.pro-t i{font-style:normal;color:#f6d27a}
.pro-t small{display:block;font-size:12px;color:rgba(255,255,255,.6);margin-top:2px}
.pro-t .pro-g{flex:none;font-size:13px;color:#f6d27a;font-weight:600}
`;document.head.appendChild(css);
addEventListener('DOMContentLoaded',()=>{if(full)return;window.EatPro.meta().then(m=>{if(!m.total)return;const n=m.total-m.free;const set=()=>document.querySelectorAll('[data-pro-more]').forEach(e=>{if(e.textContent!=String(n))e.textContent=n});set();new MutationObserver(set).observe(document.body,{childList:true,subtree:true})})});
/* keep the local copy fresh: at most every 6 hours, in the background */
if(full&&Date.now()-(st.at||0)>6*3600e3)addEventListener('load',()=>setTimeout(()=>{
  call({op:'data',code:st.code,v:st.v}).then(j=>{
    if(j.rows)save(st.code,j);
    else if(j.same)LS.set('eat-pro',JSON.stringify(Object.assign({},st,{at:Date.now()})));
    else if(j.error==='invalid'||j.error==='revoked'){LS.del('eat-pro');location.reload()}
  })},1500));
})();
