/* 悉尼吃喝 内行 Insider: remembers on this device whether the signed in account is subscribed (the /eat/pro/ page
   sets it), and draws the upgrade card. All content is open to everyone for now. */
window.EatPro=(function(){
let st=null;try{st=JSON.parse(localStorage.getItem('eat-pro')||'null')}catch(e){}
const isPro=!!(st&&st.pro&&st.until&&Date.parse(st.until)>Date.now());
const css=document.createElement('style');css.textContent=`
.pro-t{display:flex!important;align-items:center;gap:12px;margin:18px 0;padding:14px 16px;border-radius:18px!important;background:#141414;color:#fff!important;text-decoration:none!important;box-shadow:0 14px 30px -20px rgba(0,0,0,.6);font-family:var(--sans,system-ui,sans-serif)}
.pro-t .pro-k{flex:none;font:800 11px/1 var(--sans,sans-serif);letter-spacing:.12em;padding:6px 8px;border-radius:8px!important;background:linear-gradient(135deg,#f6d27a,#e0a63a);color:#3a2a06}
.pro-t .pro-x{flex:1;min-width:0}.pro-t b{display:block;font:700 15px/1.45 var(--zh,'Noto Serif SC',serif)}.pro-t i{font-style:normal;color:#f6d27a}
.pro-t small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:12px;color:rgba(255,255,255,.6);margin-top:3px}
.pro-t .pro-g{flex:none;font-size:13px;color:#f6d27a;font-weight:600}
`;document.head.appendChild(css);
return {
  isPro,
  save(v){try{localStorage.setItem('eat-pro',JSON.stringify({pro:!!v.pro,until:v.until||null,at:Date.now()}))}catch(e){}},
  clear(){try{localStorage.removeItem('eat-pro')}catch(e){}},
  /* upgrade card; empty on a subscribed device */
  teaser(){return isPro?'':`<a class="pro-t" href="/eat/pro/"><span class="pro-k">INSIDER</span><span class="pro-x"><b>升级内行 Insider</b><small><i>1000+</i> 家店 · AI 饭搭子 · 活动日历</small></span><span class="pro-g">升级 →</span></a>`},
};
})();
