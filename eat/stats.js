/* 悉尼小报 访问统计: no cookies, no IP. A random id per browser, the page, and a few actions. */
window.EatStats=(function(){
const U='https://hmipkgllqnyvabcntipb.supabase.co/rest/v1/rpc/hit',K='sb_publishable_9tEEaEglzcirAP7ZRu3DCQ_Weczqod8';
if(/^(localhost|127\.)/.test(location.hostname)||navigator.webdriver)return {ev(){}};
let dev=null;try{dev=localStorage.getItem('eat-dev');if(!dev){dev=(crypto.randomUUID?crypto.randomUUID():String(Math.random()).slice(2)+Date.now());localStorage.setItem('eat-dev',dev)}}catch(e){}
let ref='';try{const r=document.referrer&&new URL(document.referrer);if(r&&r.host!==location.host)ref=r.host.replace(/^www\./,'')}catch(e){}
const path=()=>location.pathname+(location.pathname.startsWith('/eat/app')?(location.hash.split(/[?=]/)[0]||'#map'):'');
function ev(name,x){try{fetch(U,{method:'POST',keepalive:true,headers:{'content-type':'application/json',apikey:K,authorization:'Bearer '+K},body:JSON.stringify({p_ev:name,p_path:path(),p_x:x==null?null:String(x),p_ref:ref,p_dev:dev})}).catch(()=>{})}catch(e){}}
ev('view');
/* the map page switches views without reloading */
let last=path();addEventListener('hashchange',()=>{const p=path();if(p!==last){last=p;ev('view')}});
return {ev};
})();
