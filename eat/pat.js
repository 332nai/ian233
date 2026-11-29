/* Cuisine patterns: one tile per kind of food, varied per place (angle, scale, offset).
   EatPat.svg(seed, typeText, fg)  -> '<svg ...>' to drop behind a card top
   EatPat.kind(typeText)           -> pattern key */
(function () {
  var T = {
    noodle: [24, 14, '<path d="M0 7q6-6 12 0t12 0" fill="none" stroke-width="1.5"/>'],
    sushi: [26, 26, '<circle cx="13" cy="13" r="7" fill="none" stroke-width="1.4"/><circle cx="13" cy="13" r="3" stroke="none"/>'],
    pot: [44, 44, '<circle cx="9" cy="11" r="6" fill="none" stroke-width="1.3"/><circle cx="30" cy="8" r="3" fill="none" stroke-width="1.2"/><circle cx="25" cy="30" r="9" fill="none" stroke-width="1.3"/><circle cx="6" cy="34" r="2.5" fill="none" stroke-width="1.1"/><circle cx="40" cy="22" r="2" stroke="none"/>'],
    coffee: [70, 70, '<g fill="none" stroke-width="1.2"><circle cx="35" cy="35" r="6"/><circle cx="35" cy="35" r="14"/><circle cx="35" cy="35" r="22"/><circle cx="35" cy="35" r="30"/></g>'],
    dumpling: [32, 22, '<path d="M3 15q13-14 26 0z" fill="none" stroke-width="1.4"/><path d="M10 11l1 3M16 8v4M22 11l-1 3" fill="none" stroke-width="1.2"/>'],
    grill: [14, 14, '<path d="M0 14L14 0" fill="none" stroke-width="2.2"/>'],
    spicy: [22, 16, '<path d="M0 12l5.5-8 5.5 8 5.5-8 5.5 8" fill="none" stroke-width="1.5" stroke-linejoin="round"/>'],
    check: [20, 20, '<rect width="10" height="10" stroke="none"/><rect x="10" y="10" width="10" height="10" stroke="none"/>'],
    sweet: [36, 36, '<g stroke-width="2" stroke-linecap="round" fill="none"><path d="M5 6l5 3"/><path d="M24 4l-2 6"/><path d="M14 20l6 1"/><path d="M30 24l3 5"/><path d="M6 28l-1 5"/></g><circle cx="20" cy="31" r="1.6" stroke="none"/><circle cx="31" cy="13" r="1.6" stroke="none"/>'],
    fried: [12, 12, '<path d="M0 12L12 0M0 0l12 12" fill="none" stroke-width="1"/>'],
    leaf: [30, 30, '<path d="M4 26C4 12 14 4 26 4 26 18 16 26 4 26z" fill="none" stroke-width="1.3"/><path d="M4 26L26 4" fill="none" stroke-width="1"/>'],
    dots: [12, 12, '<circle cx="6" cy="6" r="2" stroke="none"/>'],
    scale: [24, 12, '<g fill="none" stroke-width="1.2"><path d="M0 12a12 12 0 0 1 24 0"/><path d="M5 12a7 7 0 0 1 14 0"/><path d="M-12 0a12 12 0 0 1 24 0M12 0a12 12 0 0 1 24 0"/></g>'],
    star: [34, 34, '<path d="M10 3l2 5 5 .5-4 3.5 1.2 5L10 14.5 5.8 17 7 12 3 8.5 8 8z" stroke="none"/><circle cx="26" cy="26" r="1.8" stroke="none"/>'],
    tri: [24, 21, '<path d="M0 21L12 0l12 21z" fill="none" stroke-width="1.3"/>'],
    bread: [34, 22, '<rect x="4" y="5" width="26" height="12" rx="6" fill="none" stroke-width="1.3"/><path d="M12 8l-2 6M18 8l-2 6M24 8l-2 6" fill="none" stroke-width="1.1"/>'],
    fish: [34, 20, '<path d="M4 10q10-9 20 0-10 9-20 0zM24 10l7-5v10z" fill="none" stroke-width="1.3" stroke-linejoin="round"/>'],
    plus: [18, 18, '<path d="M9 4v10M4 9h10" fill="none" stroke-width="1.5"/>'],
    rice: [16, 16, '<ellipse cx="8" cy="8" rx="2" ry="3.6" stroke="none" transform="rotate(30 8 8)"/>'],
    wave2: [40, 20, '<path d="M0 10c10-14 10 14 20 0s10 14 20 0" fill="none" stroke-width="1.2"/><path d="M0 18c10-14 10 14 20 0s10 14 20 0" fill="none" stroke-width="1.2"/>']
  };
  var RULES = [
    [/海鲜|生蚝|鱼|蟹|虾|Seafood/i, ['fish', 'wave2']],
    [/寿司|Omakase|刺身|海鲜丼/i, ['sushi', 'scale']],
    [/拉面|面|粉|米线|乌冬|Noodle/i, ['noodle', 'wave2']],
    [/火锅|麻辣烫|冒菜|汤|砂锅|干锅/, ['pot']],
    [/早茶|点心|饺|锅贴|包子|小笼|馄饨|酒楼/, ['dumpling']],
    [/烤|烧|BBQ|牛排|扒|Grill|Steak/i, ['grill']],
    [/川|湘|重庆|麻辣|辣|贵州|自贡/, ['spicy']],
    [/炸|Katsu|Fried/i, ['fried']],
    [/咖啡|Cafe|Coffee|Brunch|早午餐/i, ['coffee']],
    [/烘焙|面包|可颂|Bakery|菠萝包|蛋挞/i, ['bread']],
    [/甜|蛋糕|冰淇淋|糖水|Gelato|雪糕|酸奶|Dessert/i, ['sweet']],
    [/酒吧|酒馆|Bar\b|精酿|Pub|鸡尾|Wine/i, ["star"]],
    [/日|居酒屋|烧鸟|丼/i, ['scale', 'sushi']],
    [/韩/, ['dots', 'plus']],
    [/泰|越南|马来|印尼|东南亚|云南|菲律宾/, ['leaf']],
    [/意|Pizza|法|西餐|现代澳|希腊|西班牙|Tapas/i, ['check']],
    [/墨西哥|土耳其|波斯|黎巴嫩|中东|印度/, ['tri']],
    [/饭|粤|茶餐厅|潮|港|中餐|东北|山东|新疆|西北/, ['rice', 'plus']]
  ];
  function hash(s) { s = String(s); var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function kinds(t) { t = t || ''; for (var i = 0; i < RULES.length; i++) if (RULES[i][0].test(t)) return RULES[i][1]; return ['dots', 'tri', 'plus']; }
  function kind(t, seed) { var k = kinds(t); return k[hash(seed) % k.length]; }
  var n = 0;
  function svg(seed, t, fg, op) {
    var h = hash(seed), k = kind(t, seed), p = T[k], id = 'ep' + (++n);
    var ang = [0, 0, 12, -12, 24, -24, 45][h % 7], sc = (0.85 + (h >> 3) % 50 / 100).toFixed(2);
    var ox = (h >> 9) % p[0], oy = (h >> 14) % p[1];
    return '<svg class="epat" aria-hidden="true" preserveAspectRatio="xMidYMid slice" viewBox="0 0 200 200" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none">' +
      '<defs><pattern id="' + id + '" width="' + p[0] + '" height="' + p[1] + '" patternUnits="userSpaceOnUse" patternTransform="translate(' + ox + ' ' + oy + ') rotate(' + ang + ') scale(' + sc + ')">' +
      '<g stroke="' + fg + '" fill="' + fg + '">' + p[2] + '</g></pattern></defs>' +
      '<rect width="200" height="200" fill="url(#' + id + ')" opacity="' + (op || 0.32) + '"/></svg>';
  }
  var PAL = [['#fbd9c9', '#8a3a1c'], ['#d8e8f6', '#1d4a73'], ['#e5defa', '#43308a'], ['#f7e6a3', '#6a5410'], ['#d6eedc', '#1f5b33'], ['#f8d5de', '#86213e'], ['#e9e4dc', '#3d362c']];
  var GRP = [[/日|寿司|拉面|Omakase|居酒屋|烧鸟/i, 1], [/韩/, 2], [/火锅|烤|炸串|川|湘|重庆|冒菜|自贡|贵州|麻辣/, 0], [/咖啡|Cafe|Brunch|烘焙|可颂|蛋糕|甜|冰淇淋|糖水/i, 3], [/越南|泰|马来|印尼|菲律宾|云南/, 4], [/意|法|希腊|西餐|Pizza|牛排|澳|墨西哥|土耳其|波斯|汉堡/i, 5]];
  function pal(t) { for (var i = 0; i < GRP.length; i++) if (GRP[i][0].test(t || '')) return PAL[GRP[i][1]]; return PAL[6]; }
  function paint(el, seed, t, op) {
    if (!el || el.querySelector(':scope > .epat')) return;
    var cs = getComputedStyle(el); if (cs.position === 'static') el.style.position = 'relative';
    el.style.overflow = 'hidden'; el.insertAdjacentHTML('afterbegin', svg(seed, t, cs.color, op));
    for (var c = el.firstElementChild.nextElementSibling; c; c = c.nextElementSibling) if (getComputedStyle(c).position === 'static') c.style.position = 'relative';
  }
  /* watch the page and paint every element matching sel; resolve(el) -> [seed, typeText] or null */
  function auto(sel, resolve, op) {
    var run = function () { document.querySelectorAll(sel).forEach(function (el) { if (el.querySelector(':scope > .epat')) return; var r = resolve(el); if (r) paint(el, r[0], r[1], r[2] || op); }); };
    var q = 0, mo = new MutationObserver(function () { if (!q) { q = 1; requestAnimationFrame(function () { q = 0; run(); }); } });
    var go = function () { run(); mo.observe(document.body, { childList: true, subtree: true }); };
    if (document.body) go(); else addEventListener('DOMContentLoaded', go);
  }
  window.EatPat = { svg: svg, kind: kind, paint: paint, pal: pal, auto: auto, kinds: Object.keys(T) };
})();
