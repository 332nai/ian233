/* Photo strip and lightbox for a place (shared by the shop pages). Read only, public. */
(function(){const st=document.createElement('style');st.textContent='\n/* ===== photos in the detail sheet ===== */\n.xph{position:relative;margin:2px -20px 14px;padding:0 20px}\n.xph-s{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding:0 20px;margin:0 -20px;scroll-padding:0 20px}\n.xph-s::-webkit-scrollbar{display:none}\n.xph-s button{flex:none;height:190px;padding:0;border:0;background:#eceae6;scroll-snap-align:start;cursor:zoom-in;overflow:hidden}\n.xph-s img{height:100%;width:100%;object-fit:cover;display:block;opacity:0;transition:opacity .3s}\n.xph-s img.ok{opacity:1}\n.xph-n{position:absolute;right:28px;bottom:8px;background:rgba(20,20,20,.72);color:#fff;font:500 11px var(--sans,sans-serif);padding:2px 8px;pointer-events:none}\n#xlb{position:fixed;inset:0;z-index:9999;background:#0d0d0d;display:none;flex-direction:column}\n#xlb.on{display:flex}\n#xlb .s{flex:1;display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none}\n#xlb .s::-webkit-scrollbar{display:none}\n#xlb figure{flex:none;width:100%;height:100%;margin:0;scroll-snap-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:56px 0 20px}\n#xlb figure img{max-width:100%;max-height:100%;object-fit:contain;display:block}\n#xlb figcaption{color:#ddd;font:400 14px/1.6 var(--sans,sans-serif);padding:10px 20px 0;text-align:center;min-height:1.6em}\n#xlb .t{position:absolute;top:0;left:0;right:0;display:flex;justify-content:space-between;align-items:center;padding:12px 14px calc(12px);color:#fff;font:500 13px var(--sans,sans-serif);z-index:2;background:linear-gradient(#0d0d0d,transparent)}\n#xlb .t button{width:40px;height:40px;border:0;background:rgba(255,255,255,.12);color:#fff;font-size:22px;line-height:1;cursor:pointer}\n#xlb .nv{position:absolute;top:50%;transform:translateY(-50%);width:44px;height:64px;border:0;background:rgba(255,255,255,.1);color:#fff;font-size:22px;cursor:pointer;z-index:2}\n#xlb .nv.p{left:10px}#xlb .nv.n{right:10px}\n@media(hover:none){#xlb .nv{display:none}}\n';document.head.appendChild(st)})();

/* ===== photos: read only, public. If Supabase is down or paused the sheet just has no photos ===== */
window.EatPhotos=(function(){
const U='https://hmipkgllqnyvabcntipb.supabase.co',K='sb_publishable_9tEEaEglzcirAP7ZRu3DCQ_Weczqod8';
const PUB=p=>`${U}/storage/v1/object/public/photos/${p}`;
let M=null,pr=null;
const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function load(){if(pr)return pr;
  pr=fetch(U+'/rest/v1/photos?select=rid,path,thumb,w,h,caption,sort&order=rid.asc,sort.asc,created_at.asc',{headers:{apikey:K}})
   .then(r=>r.ok?r.json():[]).catch(()=>[]).then(a=>{M={};(Array.isArray(a)?a:[]).forEach(p=>(M[p.rid]=M[p.rid]||[]).push(p));return M});
  return pr}
function strip(rid){const a=(M&&M[rid])||[];if(!a.length)return null;
  const el=document.createElement('div');el.className='xph';
  el.innerHTML=`<div class="xph-s">${a.map((p,k)=>{const r=p.w&&p.h?p.w/p.h:1.33;return `<button type="button" data-k="${k}" style="width:${Math.round(Math.min(300,Math.max(140,190*r)))}px" aria-label="photo ${k+1}"><img src="${PUB(p.thumb)}" alt="${E(p.caption||'')}" loading="lazy" onload="this.classList.add('ok')"></button>`}).join('')}</div>${a.length>1?`<span class="xph-n">${a.length}</span>`:''}`;
  el.addEventListener('click',e=>{const b=e.target.closest('button[data-k]');if(b)lb(a,+b.dataset.k)});
  return el}
/* put a strip into the sheet once the list is in; ok() says the same shop is still open */
function into(rid,ok,put){const go=()=>{if(!ok())return;const s=strip(rid);if(s)put(s)};if(M)go();else load().then(go)}
let L=null;
function lb(a,k){
  if(!L){L=document.createElement('div');L.id='xlb';document.body.appendChild(L);
    addEventListener('keydown',e=>{if(!L.classList.contains('on'))return;if(e.key==='Escape')close();if(e.key==='ArrowRight')step(1);if(e.key==='ArrowLeft')step(-1)})}
  L.innerHTML=`<div class="t"><span class="c"></span><button type="button" class="x" aria-label="close">×</button></div>
   <div class="s">${a.map(p=>`<figure><img src="${PUB(p.path)}" alt="${E(p.caption||'')}"><figcaption>${E(p.caption||'')}</figcaption></figure>`).join('')}</div>
   ${a.length>1?'<button type="button" class="nv p" aria-label="prev">‹</button><button type="button" class="nv n" aria-label="next">›</button>':''}`;
  const s=L.querySelector('.s'),c=L.querySelector('.c');
  const cur=()=>Math.round(s.scrollLeft/s.clientWidth);
  const upd=()=>{c.textContent=a.length>1?`${cur()+1} / ${a.length}`:''};
  s.addEventListener('scroll',upd,{passive:true});
  L.querySelector('.x').onclick=close;
  L.querySelectorAll('.nv').forEach(b=>b.onclick=()=>step(b.classList.contains('n')?1:-1));
  L.classList.add('on');document.documentElement.style.overflow='hidden';
  s.scrollLeft=k*s.clientWidth;upd();
  function step(d){s.scrollTo({left:Math.max(0,Math.min(a.length-1,cur()+d))*s.clientWidth,behavior:'smooth'})}
  L._step=step;
}
function step(d){L&&L._step&&L._step(d)}
function close(){if(!L)return;L.classList.remove('on');L.innerHTML='';document.documentElement.style.overflow=''}
(window.requestIdleCallback||setTimeout)(()=>load(),{timeout:2500});
return {load,strip,into,close};
})();
