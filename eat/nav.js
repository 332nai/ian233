/* 悉尼小报 shared header and drawer.
   Usage, right after the page's own <header>:
   <script src="/eat/nav.js" data-page="ai" data-label="AI 搭子"></script>
   Right side actions kept from the old header: .mp, .new, [data-keep] */
(function () {
  var S = document.currentScript, pg = S.dataset.page || '', lab = S.dataset.label || '';
  var css = [
    '.xh{max-width:none!important;margin:0!important;padding:0!important;display:block!important;position:sticky;top:0;z-index:60;background:rgba(247,244,239,.88);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px)}',
    '.xh .xhd{max-width:1180px;margin:0 auto;height:60px;padding:0 20px;display:flex;align-items:center;gap:10px;box-sizing:border-box}',
    '.xh .mb{width:40px;height:40px;margin-left:-8px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px;border:0;background:none;cursor:pointer;flex:none;padding:0}',
    '.xh .mb i{display:block;width:20px;height:2px;background:#141414}',
    '.xh .xlogo{display:flex;align-items:center;gap:9px;font:900 19px "Noto Serif SC","Songti SC",serif;color:#141414;text-decoration:none;flex:none}',
    '.xh .xlogo i{width:18px;height:18px;background:#d6342a;display:block}.xh .xlogo b{color:#d6342a;font-weight:900;margin-left:-9px}',
    '.xh .xgm{font:500 13px "Noto Sans SC","PingFang SC",system-ui,sans-serif;color:#8a857d;margin-left:2px;white-space:nowrap}',
    '.xh .xr{margin-left:auto;display:flex;align-items:center;gap:8px}',
    '.xh .xr .mp{font:500 13px "Noto Sans SC","PingFang SC",system-ui,sans-serif;color:#8a857d;text-decoration:none;white-space:nowrap}',
    '.xh .xr .new{display:none;border:0;background:none;font:500 13px "Noto Sans SC",system-ui,sans-serif;color:#8a857d;cursor:pointer;padding:6px 0}.chatting .xh .xr .new{display:block}',
    '#xdr{position:fixed;inset:0;z-index:300;pointer-events:none}',
    '#xdr .bg{position:absolute;inset:0;background:rgba(20,20,20,.32);opacity:0;transition:opacity .45s}',
    '#xdr .p{position:absolute;left:0;top:0;bottom:0;width:min(460px,100%);background:#fff;transform:translateX(-102%);transition:transform .6s cubic-bezier(.2,.85,.15,1);display:flex;flex-direction:column;overflow-y:auto;border-radius:0 24px 24px 0}',
    '#xdr.on{pointer-events:auto}#xdr.on .bg{opacity:1}#xdr.on .p{transform:none}',
    '#xdr .h{display:flex;align-items:center;justify-content:space-between;height:60px;padding:0 24px;border-bottom:1px solid #ebe6de;flex:none}',
    '#xdr .h .xlogo{display:flex;align-items:center;gap:9px;font:900 19px "Noto Serif SC",serif;color:#141414;text-decoration:none}#xdr .h .xlogo i{width:18px;height:18px;background:#d6342a;display:block}#xdr .h .xlogo b{color:#d6342a;margin-left:-9px}',
    '#xdr .x{border:0;background:none;font:500 14px "Noto Sans SC",system-ui,sans-serif;color:#8a857d;cursor:pointer;padding:8px 0}',
    '#xdr nav{flex:1;padding:14px 24px 24px;display:flex;flex-direction:column}',
    '#xdr nav a{display:grid;grid-template-columns:1fr auto;align-items:baseline;padding:14px 0 12px;border-bottom:1px solid #ebe6de;color:#141414;text-decoration:none;border-radius:12px;opacity:0;transform:translateY(14px);transition:opacity .5s,transform .6s cubic-bezier(.2,.85,.15,1)}',
    '#xdr.on nav a{opacity:1;transform:none}',
    '#xdr nav b{font:900 clamp(26px,7vw,34px)/1.05 "Newsreader","Noto Serif SC","Songti SC",serif;letter-spacing:-.01em}',
    '#xdr nav a.on b{color:#d6342a}#xdr nav a.pro{margin-top:14px}#xdr nav a.pro b{color:#a56a0c}',
    '.mine{display:flex;align-items:center;gap:12px;margin:6px 24px 22px;padding:16px 18px;border-radius:18px!important;background:#f4efe6;color:#141414;text-decoration:none}.mine i{flex:none;width:40px;height:40px;border-radius:50%;background:#141414;color:#fff;display:grid;place-items:center;font:900 16px "Noto Serif SC",serif;font-style:normal}.mine span{flex:1;display:flex;flex-direction:column}.mine b{font:900 19px "Noto Serif SC",serif}.mine small{font:400 12.5px "Noto Sans SC",system-ui,sans-serif;color:#8a857d;margin-top:2px}.mine em{font-style:normal;color:#d6342a;font-size:18px}.mine.on{box-shadow:inset 0 0 0 2px #d6342a}',
    '#xdr .f{padding:18px 24px 26px;font:400 13px "Noto Sans SC",system-ui,sans-serif;color:#8a857d;border-top:1px solid #ebe6de;text-align:right}'
  ].join('\n');
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var M = [['home', '/eat/', '首页'], ['map', '/eat/app/#map', '地图'], ['list', '/eat/app/#list', '逛店'], ['topics', '/eat/t/', '专题'],
           ['ai', '/eat/ai/', 'AI 搭子'], ['spin', '/eat/app/#spin', '帮我选'], ['pro', '/eat/pro/', '内行 Insider']];
  var logo = '<a class="xlogo" href="/eat/"><i></i>悉尼<b>小报</b></a>';

  var h = document.createElement('header'); h.className = 'xh';
  h.innerHTML = '<div class="xhd"><button class="mb" aria-label="菜单"><i></i><i></i></button>' + logo +
    (lab ? '<span class="xgm">' + lab + '</span>' : '') + '<div class="xr"></div></div>';
  var old = S.previousElementSibling;
  while (old && old.tagName !== 'HEADER') old = old.previousElementSibling;
  if (!old) old = document.querySelector('header');
  if (old) {
    old.querySelectorAll('.mp,.new,[data-keep]').forEach(function (n) { h.querySelector('.xr').appendChild(n); });
    old.replaceWith(h);
  } else document.body.insertBefore(h, document.body.firstChild);

  var d = document.createElement('div'); d.id = 'xdr';
  d.innerHTML = '<div class="bg"></div><aside class="p" aria-label="menu"><div class="h">' + logo + '<button class="x">关闭</button></div><nav>' +
    M.map(function (m, i) {
      return '<a href="' + m[1] + '" class="' + (m[0] === pg ? 'on ' : '') + (m[0] === 'pro' ? 'pro' : '') + '" style="transition-delay:' + (0.08 + i * 0.04).toFixed(2) + 's"><b>' + m[2] + '</b></a>';
    }).join('') + '</nav>' + '<a class="mine' + (pg === 'me' ? ' on' : '') + '" href="/eat/me/"><span><b>我的清单</b><small>收藏　评分　评论</small></span><em>→</em></a>' + '</aside>';
  document.body.appendChild(d);
  function set(o) { d.classList.toggle('on', o); document.documentElement.style.overflow = o ? 'hidden' : ''; }
  h.querySelector('.mb').onclick = function () { set(true); };
  d.querySelector('.bg').onclick = d.querySelector('.x').onclick = function () { set(false); };
  addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
})();
