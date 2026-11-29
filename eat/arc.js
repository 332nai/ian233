/* Fan of place cards on an arc: drag or swipe, loops forever.
   EatArc.mount(el, list, onOpen)  list items need n, a, t, r, p, d; onOpen gets the item's index in list */
(function () {
  var css = [
    '.arc{position:relative;height:380px;margin:4px auto 0;max-width:1400px;overflow:hidden;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none;isolation:isolate}',
    '.arc.drag{cursor:grabbing}.arc.drag .cd{transition:opacity .3s!important}',
    '.arc .cd{position:absolute;left:50%;top:60px;width:180px;height:250px;margin-left:-90px;border-radius:20px;background:#fff;box-shadow:0 18px 40px -18px rgba(60,40,20,.35);transform-origin:50% 1500px;transition:transform .9s cubic-bezier(.2,.8,.2,1),opacity .6s,box-shadow .3s;overflow:hidden;display:flex;flex-direction:column;-webkit-user-drag:none;cursor:pointer}',
    '.arc .cd .top{position:relative;overflow:hidden;height:124px;padding:16px;display:flex;flex-direction:column;justify-content:space-between}',
    '.arc .cd .top:after{z-index:1;content:"";position:absolute;inset:-50%;background:linear-gradient(115deg,transparent 42%,rgba(255,255,255,.45) 50%,transparent 58%);transform:translateX(-60%);animation:arcsh 6s ease-in-out infinite}',
    '@keyframes arcsh{0%,70%{transform:translateX(-60%)}100%{transform:translateX(60%)}}',
    '.arc .cd .ty{position:relative;align-self:flex-start;font:500 12px "Noto Sans SC",system-ui,sans-serif;opacity:.85}',
    '.arc .cd .dish{position:relative;align-self:flex-start;font:900 17px/1.25 "Newsreader","Noto Serif SC",serif;background:rgba(255,255,255,.88);padding:3px 9px;border-radius:9px;max-width:100%;box-sizing:border-box}',
    '.arc .cd .bt{padding:12px 16px 14px;display:flex;flex-direction:column;flex:1}',
    '.arc .cd .nm{font:700 17px/1.3 "Newsreader","Noto Serif SC",serif;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}',
    '.arc .cd .mt{margin-top:auto;display:flex;justify-content:space-between;align-items:center;font-size:12.5px;color:#8a857d;gap:6px}',
    '.arc .cd .mt .ad{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.arc .cd .st{color:#d6342a;letter-spacing:1px;font-size:12px;white-space:nowrap}',
    '@media(min-width:601px){.arc{height:430px}.arc .cd{width:220px;height:296px;margin-left:-110px;top:70px}.arc .cd .top{height:150px}.arc .cd .dish{font-size:22px}}',
    '@media(prefers-reduced-motion:reduce){.arc .cd .top:after{animation:none}}'
  ].join('\n');
  var PAL = [['#fbd9c9', '#8a3a1c'], ['#d8e8f6', '#1d4a73'], ['#e5defa', '#43308a'], ['#f7e6a3', '#6a5410'], ['#d6eedc', '#1f5b33'], ['#f8d5de', '#86213e'], ['#e9e4dc', '#3d362c']];
  var GRP = [[/日|寿司|拉面|Omakase|居酒屋|烧鸟/i, 1], [/韩/, 2], [/火锅|烤|炸串|川|湘|重庆|冒菜|自贡|贵州|麻辣/, 0], [/咖啡|Cafe|Brunch|烘焙|可颂|蛋糕|甜|冰淇淋|糖水/i, 3], [/越南|泰|马来|印尼|菲律宾|云南/, 4], [/意|法|希腊|西餐|Pizza|牛排|澳|墨西哥|土耳其|波斯|汉堡/i, 5]];
  function pal(t) { for (var i = 0; i < GRP.length; i++) if (GRP[i][0].test(t || '')) return PAL[GRP[i][1]]; return PAL[6]; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function stars(r) { r = +r || 0; return '★'.repeat(r) + '<span style="opacity:.25">' + '★'.repeat(5 - r) + '</span>'; }
  function dish(x) { return (x.d || x.t || '').split(/[、，,]/)[0].replace(/[（(].*$/, '').slice(0, 12); }
  function card(x) {
    var c = pal(x.t);
    return '<div class="top" style="background:' + c[0] + ';color:' + c[1] + '">' + (window.EatPat ? EatPat.svg(x.n, x.t + ' ' + (x.d || ''), c[1]) : '') + '<span class="ty">' + esc(x.t) + '</span><span class="dish">' + esc(dish(x)) + '</span></div>' +
      '<div class="bt"><div class="nm">' + esc(x.n) + '</div><div class="mt"><span class="ad">' + esc(String(x.a || '').replace(/[（(,].*$/, '').trim()) + (x.p ? ' $' + x.p : '') + '</span><span class="st">' + stars(x.r) + '</span></div></div>';
  }
  var injected = false;

  function mount(A, list, onOpen) {
    if (!injected) { var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st); injected = true; }
    A.classList.add('arc');
    var pos = 0, timer, drag = null, moved = false, vx = 0, lx = 0, lt = 0;
    function build(l) { list = l; pos = 0; A.innerHTML = l.map(function (x, i) { return '<div class="cd" data-k="' + i + '" style="opacity:0">' + card(x) + '</div>'; }).join(''); A.style.display = l.length ? '' : 'none'; requestAnimationFrame(function () { requestAnimationFrame(lay); }); }
    build(list);
    function geo() { var w = innerWidth; return { step: w < 600 ? 7.5 : 6.2, vis: w < 600 ? 3.4 : 5.4 }; }
    function lay() {
      var els = A.querySelectorAll('.cd'), n = els.length, g = geo();
      for (var i = 0; i < n; i++) {
        var k = ((i - pos) % n + n) % n; if (k > n / 2) k -= n; var out = Math.abs(k) > g.vis, el = els[i];
        el.style.transform = 'rotate(' + (k * g.step) + 'deg)'; el.style.opacity = out ? 0 : 1;
        el.style.zIndex = 100 - Math.round(Math.abs(k) * 4); el.style.pointerEvents = out ? 'none' : '';
      }
    }
    function play() { clearInterval(timer); timer = setInterval(function () { if (!drag && !document.hidden && A.offsetParent) { pos += 1; lay(); } }, 4200); }
    function ppc() { return 1500 * geo().step * Math.PI / 180; }
    requestAnimationFrame(function () { requestAnimationFrame(lay); });
    play(); addEventListener('resize', lay);
    A.addEventListener('pointerdown', function (e) { if (e.button) return; drag = { x: e.clientX, y: e.clientY, p: pos, id: e.pointerId }; moved = false; vx = 0; lx = e.clientX; lt = performance.now(); });
    A.addEventListener('pointermove', function (e) {
      if (!drag) return; var dx = e.clientX - drag.x;
      if (!moved && Math.abs(dx) > 6 && Math.abs(dx) > Math.abs(e.clientY - drag.y)) { moved = true; A.classList.add('drag'); try { A.setPointerCapture(drag.id); } catch (_) {} }
      if (!moved) return; var t = performance.now(); vx = (e.clientX - lx) / Math.max(1, t - lt); lx = e.clientX; lt = t; pos = drag.p - dx / ppc(); lay();
    });
    function end() { if (!drag) return; A.classList.remove('drag'); if (moved) { pos = Math.round(pos - vx * 260 / ppc()); lay(); } drag = null; play(); }
    A.addEventListener('pointerup', end); A.addEventListener('pointercancel', end);
    A.addEventListener('click', function (e) { if (moved) { e.preventDefault(); moved = false; return; } var c = e.target.closest('.cd'); if (c && onOpen) onOpen(+c.dataset.k, list[+c.dataset.k]); });
    A.addEventListener('mouseenter', function () { clearInterval(timer); }); A.addEventListener('mouseleave', play);
    return { set: build };
  }
  window.EatArc = { mount: mount };
})();
