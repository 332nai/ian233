#!/usr/bin/env python3
"""One static page per place: eat/s/<id>/index.html, a page per topic: eat/t/<slug>/, plus eat/sitemap.xml.

Static so that a shared link shows the name and review in WeChat / Xiaohongshu
previews and search engines can index every place. Photos, Google opening hours
and visitor reviews still load in the browser.

Usage: python3 build_pages.py <repo_dir>   (sync_data.py runs it too)
"""
import json, os, re, sys, shutil, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from urllib.parse import quote

SITE = 'https://ian233.com'
PAL = [('#fbd9c9', '#8a3a1c'), ('#d8e8f6', '#1d4a73'), ('#e5defa', '#43308a'), ('#f7e6a3', '#6a5410'), ('#d6eedc', '#1f5b33'), ('#f8d5de', '#86213e'), ('#e9e4dc', '#3d362c')]
GRP = [(r'日|寿司|拉面|Omakase|居酒屋|烧鸟', 1), (r'韩', 2), (r'火锅|烤|炸串|川|湘|重庆|冒菜|自贡|贵州|麻辣', 0),
       (r'咖啡|Cafe|Brunch|烘焙|可颂|蛋糕|甜|冰淇淋|糖水', 3), (r'越南|泰|马来|印尼|菲律宾|云南', 4), (r'意|法|希腊|西餐|Pizza|牛排|澳|墨西哥|土耳其|波斯|汉堡', 5)]
RATE = {'5': '五星', '4': '四星', '3': '三星', '2': '两星', 'X': '不推荐'}


def pal(t):
    for pat, i in GRP:
        if re.search(pat, t, re.I):
            return PAL[i]
    return PAL[6]


def e(s):
    return html.escape(str(s or ''), quote=True)


def plain(a):
    return re.split(r'[（(]', a or '')[0].strip()


def dish(d):
    return re.split(r'[、，,]', d.get('d') or d.get('t') or '')[0].split('（')[0][:12]


def stars(r):
    if r == 'X':
        return '不推荐'
    n = int(r)
    return '★' * n + '<span class="o">' + '★' * (5 - n) + '</span>'


CSS = """
:root{--ink:#141414;--sub:#7a7772;--line:#e7e1d8;--red:#d6342a;--zh:"Newsreader","Noto Serif SC","Songti SC",serif;--sans:"Noto Sans SC",system-ui,-apple-system,sans-serif}
*{box-sizing:border-box}html,body{overflow-x:clip}
body{margin:0;background:#f7f4ef;color:var(--ink);font:15px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}button{font:inherit;cursor:pointer;border:0;background:none;color:inherit}
header{position:sticky;top:0;z-index:20;background:rgba(247,244,239,.9);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
.hd{max-width:680px;margin:0 auto;padding:12px 18px;display:flex;align-items:center;gap:12px}
.logo{font:900 18px var(--zh)}.logo i{display:inline-block;width:12px;height:12px;background:var(--red);margin-right:8px}.logo b{color:var(--red)}
.hd .mp{margin-left:auto;font-size:13px;color:var(--sub)}
main{max-width:680px;margin:0 auto;padding:6px 18px 0}
.cov{border-radius:22px;padding:16px 18px;height:150px;display:flex;flex-direction:column;justify-content:space-between}
.cov span{font-size:12.5px;opacity:.85}.cov b{font:700 16px/1.3 var(--zh);align-self:flex-start;background:rgba(255,255,255,.88);padding:3px 10px;border-radius:9px}.cov b:before{content:'招牌 ';font-weight:400;opacity:.7}
.xph{margin:0 -18px 6px;padding:0 18px}
h1{margin:18px 0 6px;font:900 28px/1.3 var(--zh)}
.en{margin:-2px 0 8px;color:var(--sub);font-size:14px}
.rate{display:inline-flex;align-items:center;padding:4px 12px;border-radius:999px;background:#fff3ef;color:var(--red);font:400 18px/1.2 var(--zh);letter-spacing:2px}
.rate .o{opacity:.25}.r4{color:#e0703a}.r3{color:#141414}.r2{color:#4f7fb0}.rX{color:#a8a8a8;font-size:14px;letter-spacing:0}
.m{margin-top:12px;color:var(--sub);font-size:14px;padding-bottom:14px;border-bottom:1px solid var(--line)}
.body{font:400 16.5px/1.95 var(--zh);margin-top:16px}
.must{font:400 16px/1.9 var(--zh);margin-top:14px}
.sart{position:relative;height:240px;background:#F7F3EC!important;border-radius:0!important;margin:0 -18px;padding:16px 18px!important;overflow:hidden;display:block!important}
.sart .sv{position:absolute;right:-10px;top:-8px;width:270px;height:270px}.sart .sv svg{width:100%;height:100%}
.sart .sk{position:relative;font:700 13px var(--sans);background:#FFE800;padding:3px 9px;opacity:1!important;color:#141414}
.sart b{position:absolute!important;left:18px;bottom:16px;background:#141414!important;color:#F7F3EC;border-radius:0!important;padding:5px 12px!important;font:700 15px/1.3 var(--zh)!important;box-shadow:5px 5px 0 #FF48B0}
.sart b:before{content:'招牌 '!important;opacity:.7}
.body{font:400 17.5px/2 "Noto Serif SC",serif!important}
.must2{margin:22px 0 0;padding:14px 16px;background:#FFE800}.must2 h4{margin:0 0 4px;font:900 16px "Noto Serif SC",serif}.must2 p{margin:0;font:400 15.5px/1.8 "Noto Serif SC",serif}
.intp{margin-top:34px;padding-top:12px;border-top:2px solid #141414}.intp h2{font:900 19px var(--zh);margin:0 0 10px}
.intp a{display:flex;gap:12px;padding:10px 0;border-bottom:1px solid var(--line)}.intp img{flex:none;width:56px;height:72px;object-fit:cover}
.intp b{display:block;font:800 15.5px/1.4 "Noto Serif SC",serif}.intp em{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-style:normal;font-size:12.5px;color:var(--sub);line-height:1.6}
.smap{margin:30px -18px 0}#smap{height:230px}
.spin{width:24px;height:24px;border-radius:50%;background:#0078BF;color:#fff;font:700 12px/24px var(--sans);text-align:center;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.25)}.spin.me{background:#FF48B0;width:30px;height:30px;line-height:30px;font-size:14px}
.by{margin-top:14px;font-size:13px;color:var(--sub)}
.near{margin-top:34px}
.near h2{font:900 19px var(--zh);margin:0 0 10px}
.near a{display:flex;align-items:center;gap:12px;padding:11px 0;border-top:1px solid var(--line)}
.near a i{flex:none;width:44px;height:44px;border-radius:12px;display:grid;place-items:center;font:900 13px var(--zh);font-style:normal}
.near a b{display:block;font:700 15px/1.35 var(--zh)}.near a span{font-size:12.5px;color:var(--sub)}
.near a em{margin-left:auto;font-style:normal;color:var(--red);font-size:12px;letter-spacing:1px;white-space:nowrap}
.more{display:flex;gap:10px;margin:22px 0 10px}
.more a{flex:1;text-align:center;padding:11px 0;border-radius:14px;background:#fff;font-size:14px;box-shadow:0 6px 18px -14px rgba(60,40,20,.5)}
footer{text-align:center;color:var(--sub);font-size:12.5px;padding:18px 0 8px}
.acts{max-width:680px;margin:20px -18px 0!important;padding-left:18px!important;padding-right:18px!important}
.toast{position:fixed;left:50%;bottom:96px;transform:translateX(-50%);background:#141414;color:#fff;padding:9px 16px;border-radius:999px;font-size:13.5px;opacity:0;transition:opacity .2s;pointer-events:none;z-index:50}.toast.on{opacity:1}
"""

PIN = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>'
SHARE = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7M16 6l-4-4-4 4M12 2v14"/></svg>'
CHAT = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>'


TOPIN = {}


def page(d, near, intopics=()):
    bg, fg = pal(d['t'])
    url = '%s/eat/s/%d/' % (SITE, d['id'])
    area = plain(d['a'])
    desc = re.sub(r'\s+', ' ', d.get('i') or '')[:110]
    title = '%s %s 悉尼小报' % (d['n'], area)
    gq = 'https://www.google.com/maps/search/?api=1&query=' + quote(re.sub(r'（.*?）', '', d['n']) + ' ' + re.sub(r'（.*?）', '', d['a']) + ' Sydney')
    ld = {'@context': 'https://schema.org', '@type': 'Restaurant', 'name': d['n'], 'address': {'@type': 'PostalAddress', 'addressLocality': area, 'addressRegion': 'NSW', 'addressCountry': 'AU'},
          'servesCuisine': d['t'], 'url': url}
    if d.get('r') in ('2', '3', '4', '5'):
        ld['review'] = {'@type': 'Review', 'author': {'@type': 'Organization', 'name': '悉尼小报'}, 'reviewRating': {'@type': 'Rating', 'ratingValue': d['r'], 'bestRating': '5'}, 'reviewBody': d.get('i') or ''}
    nb = ''.join('<a href="/eat/s/%d/"><i style="background:%s;color:%s">%s</i><div><b>%s</b><span>%s %s</span></div><em>%s</em></a>' % (
        x['id'], pal(x['t'])[0], pal(x['t'])[1], e(dish(x)[:2]), e(x['n']), e(x['t']), e(plain(x['a'])), '★' * int(x['r']) if x['r'] in '2345' else '') for x in near)
    price = (' 人均约 $%s' % d['p']) if d.get('p') else ''
    import covers_gen
    art = covers_gen.spot(d['n'], d['t'] + ' ' + (d.get('d') or ''), 's%d' % d['id'], d['t'])
    pts = []
    if d.get('xy'):
        ll = lambda x: [round(-33.69 - x['xy'][1] * .36 / 1140.7, 5), round(x['xy'][0] * .38 / 1000 + 150.93, 5)]
        pts = [[0, ll(d)[0], ll(d)[1], d['n'], d['id']]] + [[k + 1, ll(x)[0], ll(x)[1], x['n'], x['id']] for k, x in enumerate(near) if x.get('xy')]
    tps = ''.join('<a href="/eat/t/%s/"><img src="/eat/cv/%s.svg" alt="" loading="lazy"><span><b>%s</b><em>%s</em></span></a>' % (sl, sl, e(ti), e(dk)) for sl, ti, dk in intopics[:4])
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="悉尼小报">
<meta property="og:title" content="{e(d['n'])} {e(area)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/eat/og/s{d['id']}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,700;6..72,800&family=Noto+Serif+SC:wght@400;700;900&family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header><div class="hd"><a class="logo" href="/eat/"><i></i>悉尼<b>小报</b></a><a class="mp" href="/eat/app/?s={d['id']}#map">在地图上看 →</a></div></header><script src="/eat/nav.js"></script>
<main id="pg" data-id="{d['id']}">
 <div class="cov sart"><span class="sk">{e(d['t'])}</span><span class="sv">{art}</span><b>{e(dish(d))}</b></div>
 <h1>{e(d['n'])}</h1>{('<div class="en">' + e(d['ne']) + '</div>') if d.get('ne') and d['ne'] != d['n'] else ''}
 {('<div class="rate r' + e(d['r']) + '">' + stars(d['r']) + '</div>') if d.get('r') else '<div class="rate rN" style="display:none"></div>'}
 <div class="m">{e(d['t'])} {e(d['a'])}{price}</div>
 <div class="body">{e(d.get('i'))}</div>
 {('<aside class="must2"><h4>点这几样</h4><p>' + e(d['d']) + '</p></aside>') if d.get('d') else ''}
 {('<section class="intp"><h2>出现在这些专题里</h2>' + tps + '</section>') if tps else ''}
 {('<figure class="smap"><div id="smap"></div></figure>') if len(pts) > 1 else ''}
 {('<section class="near"><h2>附近还有</h2>' + nb + '</section>') if nb else ''}
 <div class="more"><a href="/eat/">首页</a><a href="/eat/app/#list">逛店</a><a href="/eat/ai/">问 AI 搭子</a></div>
 <footer>悉尼小报 ian233.com</footer>
 <div class="acts"><a class="gmap" href="{gq}" target="_blank" rel="noopener">{PIN}Google 地图</a><button class="again shr" type="button">{SHARE}分享</button><a class="grev" href="{gq}">{CHAT}评论</a></div>
</main>
<div class="toast" id="toast">链接已复制</div>
<script src="/eat/stats.js" defer></script>
<script src="/eat/pat.js"></script>

<script src="/eat/photos.js"></script>
{('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"><script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script><script>(function(){var P=' + json.dumps(pts, ensure_ascii=False) + ';var m=L.map("smap",{scrollWheelZoom:false,zoomControl:false,dragging:!L.Browser.mobile});L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",{maxZoom:17,attribution:"Esri"}).addTo(m);var g=[];P.forEach(function(p){var mk=L.marker([p[1],p[2]],{icon:L.divIcon({className:"",html:"<div class=\'spin"+(p[0]?"":" me")+"\'>"+(p[0]||"★")+"</div>",iconSize:[26,26]})}).addTo(m).bindTooltip(p[3]);if(p[0])mk.on("click",function(){location.href="/eat/s/"+p[4]+"/"});g.push([p[1],p[2]])});m.fitBounds(g,{padding:[28,28],maxZoom:16})})()</script>') if len(pts) > 1 else ''}
<script src="/eat/fav.js"></script>
<script src="/eat/place.js"></script>
<script src="/eat/reviews.js"></script>
<script>
(function(){{const id={d['id']},pg=document.getElementById('pg'),name={json.dumps(d['n'], ensure_ascii=False)};
try{{EatPhotos.into(id,()=>!pg.querySelector('.xph'),s=>pg.querySelector('.cov').replaceWith(s))}}catch(e){{}}
try{{EatPlace.into(id,()=>!pg.querySelector('.gp'),b=>pg.querySelector('.m').after(b));EatPlace.links(id,pg,{json.dumps(re.sub(r'（.*?）', '', d['n']) + ' ' + re.sub(r'（.*?）', '', d['a']), ensure_ascii=False)})}}catch(e){{}}
try{{EatReviews.attach(id,pg,name)}}catch(e){{}}
try{{const r=pg.querySelector('.rate');const w=document.createElement('div');w.style.cssText='display:flex;align-items:center;gap:10px;flex-wrap:wrap';r.before(w);w.append(r,EatFav.btn(id,'pill'))}}catch(e){{}}
const t=document.getElementById('toast');
pg.querySelector('.shr').onclick=async()=>{{const u=location.href.split('#')[0];try{{EatStats.ev('share',id)}}catch(e){{}}
  if(navigator.share){{try{{await navigator.share({{title:document.title,url:u}});return}}catch(e){{if(e&&e.name==='AbortError')return}}}}
  try{{await navigator.clipboard.writeText(u)}}catch(e){{}}t.classList.add('on');setTimeout(()=>t.classList.remove('on'),1600)}};
}})();
</script>
</body>
</html>
"""


class _K(dict):
    def __missing__(self, k):
        return ('#fbd9c9', '#8a3a1c')


KIND = _K({'出门吃': ('#fbd9c9', '#8a3a1c'), '喝一杯': ('#f7e6a3', '#6a5410'), '出门玩': ('#d8e8f6', '#1d4a73'),
           '逛街区': ('#d6eedc', '#1f5b33'), '在家吃': ('#efe4d0', '#5e4a24'), '悉尼生活': ('#e4e0f3', '#3b2f73')})
KIND_ORDER = ['出门吃', '喝一杯', '出门玩', '逛街区', '在家吃', '悉尼生活']
KIND_LINE = {'出门吃': '餐厅、甜品和价格表', '喝一杯': '咖啡、精酿和鸡尾酒', '出门玩': '活动、节日、花季和展览',
             '逛街区': '一个区一个区地吃过去', '在家吃': '超市、水果和买回家的', '悉尼生活': '历史、华人区和城市知识'}
TAG_ORDER = ['榜单', '新店', '应季', '过节', '出城', '带爸妈', '去约会', '带孩子', '一个人', '请客户', '过生日', '大聚餐']
CH_KINDS = {'eat': ['出门吃', '在家吃'], 'drink': ['喝一杯'], 'play': ['出门玩', '悉尼生活'], 'area': ['逛街区']}


def in_kind(t, k):
    return t['kind'] == k
FEATURED = ['december-2026', 'haberfield-history', 'concord-history', 'marrickville-history', 'weekend-day-trips', 'classic-day-trips', 'five-stars', 'christmas-ham', 'nye-fireworks', 'mango-desserts', 'view-restaurants', 'late-night', 'hardest-bookings', 'marrickville-beer', 'beach-brunch', 'area-concord']

TCSS = CSS + """
.th{border-radius:22px;padding:22px 20px 20px}.th .k{font-size:12.5px;font-weight:700;letter-spacing:.08em}
.th h1{margin:10px 0 6px}.th p{margin:0;opacity:.8;font-size:14.5px}
.intro{font:400 16.5px/1.95 var(--zh);margin:20px 0 6px}
.tp{font:400 16px/1.9 var(--zh);margin:10px 0}
.src{margin:22px 0 0;font-size:13px;color:var(--sub)}.src a{text-decoration:underline}
h2.sec{font:900 19px var(--zh);margin:28px 0 4px}
.it{padding:14px 0;border-bottom:1px solid var(--line)}
.it b{display:block;font:700 17px/1.4 var(--zh)}.it b a{text-decoration:underline;text-decoration-color:#d6342a;text-underline-offset:4px}.it b a.gl{text-decoration-color:#c9c2b6;text-decoration-style:dotted}
.it .tg{display:inline-block;margin-top:4px;font-size:12.5px;color:#a3301f;background:#fdeee9;border-radius:999px;padding:1px 9px}
.it p{margin:6px 0 0;font:400 15.5px/1.85 var(--zh)}
.it .sb{margin-top:4px;font-size:13px;color:var(--sub)}
.tl a.tc{display:block;padding:14px 16px;border-radius:16px;margin-top:10px;box-shadow:0 8px 22px -18px rgba(60,40,20,.5)}
.tl a.tc b{display:block;font:700 17px/1.4 var(--zh)}.tl a.tc span{font-size:13px;opacity:.75}
.tl h2{font:900 20px var(--zh);margin:26px 0 2px}
"""


def head(title, desc, url, right='<a class="mp" href="/eat/t/">全部专题 →</a>', img='home'):
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="悉尼小报">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/eat/og/{img}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,700;6..72,800&family=Noto+Serif+SC:wght@400;700;900&family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
<style>{TCSS}</style>
<script src="/eat/stats.js" defer></script>
<script src="/eat/pat.js"></script>
<style>.th,.tc,.chh{{position:relative;overflow:hidden}}.th>*,.tc>*,.chh>*{{position:relative}}.tc .epat,.th .epat,.chh .epat{{-webkit-mask-image:linear-gradient(90deg,transparent 30%,#000 80%);mask-image:linear-gradient(90deg,transparent 30%,#000 80%)}}</style>
<script>EatPat.auto(".th,.tc,.chh",el=>[el.getAttribute("href")||location.pathname,el.textContent,.3])</script>
</head>
<body>
<header><div class="hd"><a class="logo" href="/eat/"><i></i>悉尼<b>小报</b></a>{right}</div></header><script src="/eat/nav.js" data-page="topics" data-label="专题"></script>
"""


def src_line(src):
    if not src:
        return ''
    if src.get('text'):
        return '<p class="src">%s</p>' % e(src['text'])
    name = e(src['name']) + ' 原文'
    if src.get('url'):
        name = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (e(src['url']), name)
    sp = ('原文是 %s 和 %s 的合作内容。' % (e(src['name']), e(src['sp']))) if src.get('sp') else ''
    return '<p class="src">来源：%s</p>' % name


COORD = {}
FCSS = """
:root{--pk:#FF48B0;--bl:#0078BF;--ye:#FFE800;--paper:#F7F3EC}
.fcov{position:relative;margin:0 -18px;height:min(78vh,640px);min-height:460px;overflow:hidden;background:var(--paper)}
.fcov svg{position:absolute;inset:0;width:100%;height:100%}
.fcov .vt{position:absolute;top:22px;right:14px;margin:0;writing-mode:vertical-rl;font:900 clamp(40px,11.5vw,64px)/1.08 "Noto Serif SC",serif;letter-spacing:.06em;color:#141414;background:var(--paper);padding:16px 10px 18px;box-shadow:6px 6px 0 var(--pk)}
.fcov .vt.dk{box-shadow:6px 6px 0 var(--ye)}
.fdeck{margin:26px 0 0;font:500 19px/1.75 "Noto Serif SC",serif;color:#141414}
.fby{margin:16px 0 0;padding-top:12px;border-top:2px solid #141414;font-size:13px;line-height:1.7;color:var(--sub);display:flex;justify-content:space-between;gap:12px}
.fby b{color:#141414;font-weight:700}
.flede{font:400 17.5px/2 "Noto Serif SC",serif;margin:26px 0 0}
.fp{font:400 17px/2 "Noto Serif SC",serif;margin:16px 0 0}
.fh{margin:46px 0 4px;font:900 25px/1.35 "Noto Serif SC",serif;color:#141414}
.fh:after{content:"";display:block;width:44px;height:6px;margin-top:10px;background:var(--pk)}
.fsub{margin:2px 0 0;color:var(--sub);font-size:14px}
.ve{position:relative;margin:30px 0 0;padding:0 0 0 18px;border-left:3px solid var(--bl)}
.ve h3{margin:0;font:800 22px/1.3 "Newsreader","Noto Serif SC",serif}
.ve h3 a{text-decoration:underline;text-decoration-color:var(--pk);text-decoration-thickness:3px;text-underline-offset:5px}
.ve .vn{position:absolute;left:-15px;top:-2px;width:27px;height:27px;border-radius:50%;background:var(--pk);color:#fff;font:700 13px/27px var(--sans);text-align:center}
.ve .tg{display:block;margin:4px 0 0;color:#a3301f;font-size:14px}
.ve p{margin:10px 0 0;font:400 16.5px/1.95 "Noto Serif SC",serif}
.ve dl{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;margin:12px 0 0;padding:12px 14px;background:#fff;font-size:13.5px;line-height:1.6}
.ve dt{color:var(--sub)}.ve dd{margin:0}
.ve .sp{margin:12px 0 0;border:1.5px solid var(--ink,#141414);background:#fff}
.ve .sp summary{list-style:none;cursor:pointer;padding:10px 14px;font:700 14px var(--sans);display:flex;justify-content:space-between;align-items:center}
.ve .sp summary::-webkit-details-marker{display:none}.ve .sp summary:after{content:'+';font-size:18px;line-height:1}.ve .sp[open] summary:after{content:'−'}
.ve .sp ul{list-style:none;margin:0;padding:0 14px 6px}.ve .sp li{padding:9px 0;border-top:1px solid #e2dcd1;line-height:1.5}
.ve .sp li a{font:700 15px var(--sans);color:inherit;text-decoration:underline;text-decoration-color:#FF48B0;text-decoration-thickness:2px;text-underline-offset:3px}
.ve .sp li span{display:block;color:var(--sub);font-size:13px}
.pq{margin:44px -4px 8px;padding:0;font:900 26px/1.5 "Noto Serif SC",serif;color:var(--bl)}
.pq:before{content:"“";display:block;font:900 64px/0.6 "Newsreader",serif;color:var(--pk);margin-bottom:10px}
.fmapw{margin:40px -18px 0;background:#fff}
#fmap{height:420px}
.fmapw figcaption{padding:10px 18px 14px;font-size:13px;color:var(--sub)}
.fpin{width:26px;height:26px;border-radius:50%;background:var(--pk);color:#fff;font:700 12px/26px var(--sans);text-align:center;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.25)}
.fbox{margin:34px 0 0;padding:18px 18px 16px;background:var(--ye)}
.fbox h4{margin:0 0 8px;font:900 18px "Noto Serif SC",serif}
.fbox li{margin:4px 0;font:400 15.5px/1.8 "Noto Serif SC",serif}
.fbox ul{margin:0;padding-left:18px}
.fend{margin:46px 0 0;padding-top:14px;border-top:2px solid #141414}
.vhd{display:flex;gap:12px;align-items:flex-start;justify-content:space-between}
.vart{flex:none;width:62px;height:62px;margin-top:-4px}.vart svg{width:100%;height:100%;display:block}
.fmapw{position:sticky;top:52px;z-index:10;margin:30px -18px 0;background:#fff;box-shadow:0 10px 20px -16px rgba(0,0,0,.4)}
#fmap{height:27vh;min-height:190px;transition:height .3s}
.fmapw.min #fmap{height:0;min-height:0}
.fmapw figcaption{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:8px 18px;font-size:12.5px;color:var(--sub)}
.fmapw figcaption button{flex:none;border:1.5px solid #141414;padding:3px 10px;font:700 12.5px var(--sans);color:#141414}
.fpin.on{background:var(--ye);color:#141414;transform:scale(1.35);border-color:#141414}
.fat{position:relative;display:inline-block;background:#141414;color:#fff;font:700 12px/1.3 var(--sans);padding:4px 7px;white-space:nowrap;border:2px solid var(--ye);box-shadow:0 2px 6px rgba(0,0,0,.3);transform:translate(-50%,-100%)}.fat:after{content:'';position:absolute;left:50%;bottom:-8px;margin-left:-5px;border:5px solid transparent;border-top-color:var(--ye)}
.fph{margin:26px -20px 6px;padding:0}.fph img{display:block;width:100%;height:auto;background:#e8e4dc}.fph figcaption{padding:8px 20px 0;font:400 13.5px/1.6 "Noto Serif SC",serif;color:#555}.fph figcaption span{display:block;font-size:11.5px;color:#999}.fp[data-geo]{position:relative}.fp[data-geo].on{box-shadow:-4px 0 0 var(--ye);padding-left:10px;margin-left:-14px}
.ve.on{border-left-color:var(--pk)}
.fchips{display:flex;gap:8px;margin:28px -18px 0;padding:0 18px;overflow-x:auto;scrollbar-width:none}.fchips::-webkit-scrollbar{display:none}
.fchips button{flex:none;padding:7px 13px;border:1.5px solid #141414;background:#fff;font:700 13.5px var(--sans)}
.fchips button.on{background:#141414;color:#fff}
.fs.hide{display:none}
@media (prefers-reduced-motion:reduce){#fmap{transition:none}}
.tp-l .fcov .vt{right:auto;left:14px;box-shadow:-6px 6px 0 var(--bl)}
.tp-b .fcov .vt{top:auto;bottom:0;left:0;right:0;writing-mode:horizontal-tb;font-size:clamp(36px,10vw,58px);padding:16px 18px 18px;box-shadow:none;border-top:6px solid var(--pk)}
.L-rank .ve{padding-right:0}.prc{position:absolute;right:0;top:-34px;background:var(--ye);padding:2px 10px;font:900 16px "Newsreader",serif;transform:rotate(3deg)}
.L-rank .ve{margin-top:44px}
.L-essay .flede:first-letter,.L-timeline .flede:first-letter{float:left;font:900 62px/1 "Noto Serif SC",serif;margin:6px 10px 0 0;color:var(--pk)}
.L-essay .fp,.L-timeline .fp{font-size:17.5px;line-height:2.1}
.L-timeline .fs .fp{position:relative;padding:0 0 0 26px;margin:0;padding-bottom:22px;border-left:3px solid var(--bl)}
.L-timeline .fs .fp:before{content:"";position:absolute;left:-9px;top:8px;width:15px;height:15px;border-radius:50%;background:var(--pk)}
.L-list .ve{border:0;padding:16px;background:#fff;margin-top:18px}.L-list .ve .vn{left:-10px;top:-10px}
.L-list .vart{width:92px;height:92px}
.ftoc{margin:30px 0 0;padding:14px 16px;background:#fff;border-top:4px solid #141414}
.ftoc h4{margin:0 0 8px;font:900 17px "Noto Serif SC",serif}.ftoc ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;grid-auto-flow:column;column-gap:14px}
.ftoc li{min-width:0;font-size:13.5px;line-height:1.5;padding:4px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ftoc b{display:inline-block;min-width:24px;color:var(--pk)}
"""


def feature_page(t, names, others):
    import covers_gen
    f = t['feature']
    url = '%s/eat/t/%s/' % (SITE, t['slug'])
    svg = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'covers', f['cover'] + '.svg'), encoding='utf8').read()
    def hit_of(nm):
        nm = nm.partition('｜')[0]
        return names.get(re.sub(r'\s+', '', re.split(r'[（(]', nm)[0]).lower())
    cand = [COORD[h] for b in t['body'] for it in b.get('items', []) for h in [hit_of(it['name'])] if h and COORD.get(h)]
    local = t['slug'].startswith(('area-', 'marrickville-', 'concord-', 'haberfield-history'))
    mid = [sorted(c[0] for c in cand)[len(cand) // 2], sorted(c[1] for c in cand)[len(cand) // 2]] if cand else None
    def near(c):
        w = .045 if t['slug'].startswith(('concord-', 'haberfield-history')) else .03
        return not local or (abs(c[0] - mid[0]) < w and abs(c[1] - mid[1]) < w + .005)
    pins, secs, cur, n, uid, toc = [], [], None, 0, 0, []
    def push(html):
        nonlocal cur
        if cur is None:
            cur = {'h': '', 'html': []}
            secs.append(cur)
        cur['html'].append(html)
    for blk in t['body']:
        if 'p' in blk:
            geo = ''
            if blk.get('at') or blk.get('line'):
                geo = ' data-geo="%s"' % e(json.dumps({'at': blk.get('at') or [], 'line': blk.get('line') or []}, ensure_ascii=False, separators=(',', ':')))
            push('<p class="fp"%s>%s</p>' % (geo, e(blk['p'])))
            continue
        if blk.get('img'):
            push('<figure class="fph"><img src="%s" alt="%s" loading="lazy" width="%d" height="%d"><figcaption>%s<span>%s</span></figcaption></figure>' % (e(blk['img']), e(blk['cap']), blk['w'], blk['h'], e(blk['cap']), e(blk['credit'])))
            continue
        if blk.get('quote'):
            push('<blockquote class="pq">%s</blockquote>' % e(blk['quote']))
            continue
        if blk.get('box'):
            push('<aside class="fbox"><h4>%s</h4><ul>%s</ul></aside>' % (e(blk['box']), ''.join('<li>%s</li>' % e(x) for x in blk['list'])))
            continue
        if blk.get('h'):
            cur = {'h': blk['h'], 'html': [], 'items': 0}
            secs.append(cur)
            cur['html'].append('<h2 class="fh">%s</h2>' % e(blk['h']) + ('<p class="fsub">%s</p>' % e(blk['sub']) if blk.get('sub') else ''))
        for it in blk.get('items', []):
            name, _, tag = it['name'].partition('｜')
            hit = hit_of(it['name'])
            title = ('<a href="/eat/s/%d/">%s</a>' % (hit, e(name))) if hit else e(name)
            if not it.get('pin') and hit and COORD.get(hit) and near(COORD[hit]):
                it = dict(it, pin=COORD[hit])
            num, dn = '', ''
            tip = bool(re.search(r'提醒|怎么|结论|小提示|几个数字|送谁|先想清楚|先搞清楚|一句话|抢位|订位提醒', (cur or {}).get('h', '') if cur else ''))
            if not tip:
                n += 1
                num = '<span class="vn">%d</span>' % n
                dn = ' data-n="%d"' % n
                if it.get('pin'):
                    pins.append([n, it['pin'][0], it['pin'][1], name])
            info = it.get('info') or []
            if it.get('price'):
                info = info + [['人均' if it['price'].startswith('人均') else ('价格' if '$' in it['price'] else '时间'), it['price'].replace('人均约 ', '约 ').replace('人均', '')]]
            dl = ('<dl>%s</dl>' % ''.join('<dt>%s</dt><dd>%s</dd>' % (e(a), e(b)) for a, b in info)) if info else ''
            if it.get('spots'):
                dl += '<details class="sp"><summary>知名餐厅 %d 家</summary><ul>%s</ul></details>' % (len(it['spots']), ''.join(
                    '<li><a href="https://www.google.com/maps/search/?api=1&query=%s" target="_blank" rel="noopener">%s</a><span>%s</span></li>' % (quote(a + ' ' + c + ' NSW'), e(a), e(b)) for a, b, c in it['spots']))
            sub = it.get('sub') or ''
            uid += 1
            art = covers_gen.spot(name, (tag or '') + ' ' + sub + ' ' + it.get('text', '')[:40], '%s%d' % (t['slug'][:3], uid), t['title'])
            prc = ''
            if f.get('layout') == 'rank':
                mm = re.search(r'\$\s?(\d{2,4})', ' '.join([it.get('sub') or '', it['name'], it.get('price') or ''] + [b for a, b in (it.get('info') or [])]))
                if mm:
                    prc = '<span class="prc">$%s</span>' % mm.group(1)
            if not tip:
                toc.append((n, name))
            push('<div class="ve"%s>%s%s<div class="vhd"><div><h3>%s</h3>%s</div><span class="vart">%s</span></div>%s%s</div>' % (
                dn, num, prc, title, ('<span class="tg">%s%s</span>' % (e(tag), ('，' + e(sub)) if tag and sub else e(sub) if not tag else '')) if (tag or sub) else '',
                art, ('<p>%s</p>' % e(it['text'])) if it.get('text') else '', dl))
            if cur is not None and 'items' in cur:
                cur['items'] += 1
    mp = ''
    if pins:
        mp = ('<figure class="fmapw" id="fmw"><div id="fmap"></div><figcaption><span></span><button type="button" id="fmt">收起地图</button></figcaption></figure>'
              '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">'
              '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>'
              '<script>window.FPINS=%s</script>') % json.dumps(pins, ensure_ascii=False)
    filt = [s_ for s_ in secs if s_.get('items')]
    chips = ''
    if len(filt) >= 2:
        chips = '<nav class="fchips" aria-label="只看"><button class="on" data-s="">全部</button>%s</nav>' % ''.join('<button data-s="%s">%s</button>' % (e(x['h']), e(x['h'])) for x in filt)
    body = ''.join('<section class="fs" data-s="%s">%s</section>' % (e(x['h']), ''.join(x['html'])) for x in secs)
    tocs = ''
    if f.get('layout') == 'area' and len(toc) > 6:
        tocs = '<nav class="ftoc"><h4>这一篇写到的 %d 家</h4><ol style="grid-template-rows:repeat(%d,auto)">%s</ol></nav>' % (len(toc), (len(toc) + 1) // 2, ''.join('<li><a href="#" data-go="%s">%s%s</a></li>' % (e(nm), ('<b>%d</b>' % k) if k else '', e(nm)) for k, nm in toc))
    wid = ''
    if f.get('widget'):
        import widgets
        wid = widgets.render(f['widget'], t)
    more = ''.join('<a class="tc" href="/eat/t/%s/" style="background:%s;color:%s"><b>%s</b><span>%s</span></a>' % (o['slug'], KIND[o['kind']][0], KIND[o['kind']][1], e(o['title']), e(o['sub'])) for o in others)
    h = head(t['title'] + ' 悉尼小报', t['sub'] + '。' + t['intro'][:80], url, img='t-' + t['slug'])
    h = h.replace('</head>', '<style>' + FCSS + '</style>\n</head>', 1)
    vt = f.get('vtitle', t['title'])
    lay = f.get('layout', 'guide')
    tpos = {'rank': 'l', 'list': 'l', 'area': 'b'}.get(lay, 'r')
    h = h.replace('<body>', '<body class="tp-%s">' % tpos, 1)
    return h + f"""<main class="L-{lay}">
<article>
 <section class="fcov">{svg}<h1 class="vt{' dk' if f.get('dark') else ''}">{'<br>'.join(e(x) for x in vt.split('/'))}</h1></section>
 <p class="fdeck">{e(f.get('deck', t['sub']))}</p>
 <div class="fby"><span>文 <b>{e(f.get('by', '老杨'))}</b></span><span>{e(f['date'])}更新，读完约 {f.get('read', 8)} 分钟</span></div>
 <p class="flede">{e(t['intro'])}</p>
 {wid}
 {tocs}
 {chips}
 {mp}
 {body}
 <div class="fend">{src_line(t.get('src'))}</div>
</article>
 <section class="tl"><h2>更多专题</h2>{more}</section>
 <div class="more"><a href="/eat/">首页</a><a href="/eat/app/#map">地图</a><a href="/eat/ai/">问 AI 搭子</a></div>
 <footer>悉尼小报 ian233.com</footer>
</main>
<script src="/eat/feat.js?v=4"></script>
</body>
</html>
"""

def topic_page(t, names, others):
    if t.get('feature'):
        return feature_page(t, names, others)
    bg, fg = KIND[t['kind']]
    url = '%s/eat/t/%s/' % (SITE, t['slug'])

    AREA = {'area-concord': 'Concord', 'area-fivedock': 'Five Dock', 'area-ashfield': 'Ashfield', 'area-leichhardt': 'Leichhardt',
            'area-marrickville': 'Marrickville', 'area-mosman': 'Mosman', 'area-lanecove': 'Lane Cove',
            'marrickville-coffee': 'Marrickville', 'marrickville-beer': 'Marrickville'}

    def shop(n):
        n = n.split('：', 1)[-1] if '：' in n[:12] else n
        n = re.split(r'[，,]|\s*\$|人均', n)[0]
        return n.strip()

    def nm(n, it=None):
        if not n:
            return ''
        left, _, tag = n.partition('｜')
        name = shop(left)
        key = re.sub(r'\s+', '', re.split(r'[（(]', name)[0]).lower()
        hit = names.get(key) or next((v for k, v in names.items() if min(len(k), len(key)) >= 6 and (k.startswith(key) or key.startswith(k))), None)
        txt = e(left)
        if hit:
            txt = '<a href="/eat/s/%d/">%s</a>' % (hit, txt)
        elif t['kind'] not in ('过节去哪', '悉尼生活', '应季吃') and re.search(r'[A-Za-z]', name) and len(name) <= 40:
            sub = (it or {}).get('sub') or ''
            m = re.search(r',\s*([A-Za-z][A-Za-z ]+)$', sub) or re.search(r'[\u2003\s]([A-Z][A-Za-z ]+)$', sub)
            where = m.group(1) if m else AREA.get(t['slug'], '')
            q = quote('%s %s Sydney' % (name, where))
            txt = '<a class="gl" href="https://www.google.com/maps/search/?api=1&query=%s" target="_blank" rel="noopener">%s</a>' % (q, txt)
        return '<b>%s</b>%s' % (txt, ('<span class="tg">%s</span>' % e(tag)) if tag else '')

    body = []
    for blk in t['body']:
        if 'p' in blk:
            body.append('<p class="tp">%s</p>' % e(blk['p']))
            continue
        if blk.get('h'):
            body.append('<h2 class="sec">%s</h2>' % e(blk['h']))
        for it in blk.get('items', []):
            sub = it.get('sub') or ''
            if sub and not it.get('name', '').count('｜'):
                tagline = '<span class="tg">%s</span>' % e(sub)
            else:
                tagline = ''
            body.append('<div class="it">%s%s%s%s%s</div>' % (
                nm(it.get('name'), it), tagline, ('<p>%s</p>' % e(it['text'])) if it.get('text') else '',
                ('<div class="sb">%s</div>' % e(sub)) if sub and not tagline else '',
                ('<div class="sb">%s</div>' % e(it['price'])) if it.get('price') else ''))
    more = ''.join('<a class="tc" href="/eat/t/%s/" style="background:%s;color:%s"><b>%s</b><span>%s</span></a>' % (o['slug'], KIND[o['kind']][0], KIND[o['kind']][1], e(o['title']), e(o['sub'])) for o in others)
    return head(t['title'] + ' 悉尼小报', t['sub'] + '。' + t['intro'][:80], url, img='t-' + t['slug']) + f"""<main>
 <div class="th" style="background:{bg};color:{fg}"><span class="k">{e(t['kind'])}</span><h1>{e(t['title'])}</h1><p>{e(t['sub'])}</p></div>
 {('<p class="intro">' + e(t['intro']) + '</p>') if t['intro'] else ''}
 {''.join(body)}
 {src_line(t.get('src'))}
 <section class="tl"><h2>更多专题</h2>{more}</section>
 <div class="more"><a href="/eat/">首页</a><a href="/eat/app/#map">地图</a><a href="/eat/ai/">问 AI 搭子</a></div>
 <footer>悉尼小报 ian233.com</footer>
</main>
</body>
</html>
"""


KSLUG = {'出门吃': 'eat', '喝一杯': 'drink', '出门玩': 'play', '逛街区': 'area', '在家吃': 'home', '悉尼生活': 'life'}


def topics_index(T, kind=None):
    def meta(t):
        f = t.get('feature') or {}
        return f.get('deck', t['sub']), f.get('read', 5), f.get('vtitle', t['title'])
    def card(t, cls='kc', lab=None):
        deck, rd, vt = meta(t)
        lab = lab or t['kind']
        return ('<a class="%s" data-tags="%s" href="/eat/t/%s/"><span class="kv"><img src="/eat/cv/%s.svg" alt="" loading="lazy"></span>'
                '<span class="kk">%s，读完约 %d 分钟</span><b>%s</b><span class="kd">%s</span></a>') % (cls, e(' '.join(t.get('tags') or [])), t['slug'], t['slug'], e(lab), rd, e(t['title']), e(deck))
    by = {t['slug']: t for t in T}
    hero = by.get(FEATURED[0])
    must = [by[s] for s in FEATURED[1:3] if s in by]
    used = {hero['slug']} | {t['slug'] for t in must}
    chips = ''.join('<a%s href="/eat/t/k/%s/">%s<i>%d</i></a>' % (' class="on" aria-current="page"' if k == kind else '', KSLUG.get(k, 'eat'), k, sum(1 for t in T if in_kind(t, k))) for i, k in enumerate(KIND_ORDER) if any(in_kind(t, k) for t in T))
    secs = ''
    for i, k in enumerate(KIND_ORDER):
        ts = [t for t in T if in_kind(t, k)]
        if ts:
            secs += '<section class="ks" id="k-%d"><div class="ksh"><h2><a href="/eat/t/k/%s/">%s</a></h2><p>%s</p><a class="kall" href="/eat/t/k/%s/">全部 %d 篇</a></div><div class="krow">%s</div></section>' % (i, KSLUG.get(k, 'eat'), k, KIND_LINE[k], KSLUG.get(k, 'eat'), len(ts), ''.join(card(t) for t in ts))
    pool = [t for t in T if in_kind(t, kind)] if kind else T
    if kind:
        secs = '<section class="ks kpg"><div class="tgg">%s</div></section>' % ''.join(card(t) for t in pool)
    tags = [g for g in TAG_ORDER if any(g in (t.get('tags') or []) for t in pool)]
    tagrow = '<nav class="tgr">' + ''.join('<button data-t="%s">%s</button>' % (g, g) for g in tags) + '</nav>'
    deck, rd, vt = meta(hero)
    css = """
.mh{padding:18px 0 4px}.mh h1{margin:0;font:900 56px/1 "Noto Serif SC",serif;letter-spacing:.02em}
.mh p{margin:10px 0 0;font:400 15px/1.7 "Noto Serif SC",serif;color:var(--sub)}
.chip{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:16px 0 0}
.chip a{display:flex;justify-content:center;align-items:center;padding:9px 4px;background:#fff;border:1.5px solid #141414;font:700 14px var(--sans);white-space:nowrap}
@media(min-width:700px){.chip{grid-template-columns:repeat(6,1fr)}}
.tgr{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 0}
.tgr button{all:unset;cursor:pointer;padding:5px 11px;border-radius:0;background:#ece6db;font:600 13px var(--sans);color:#3a3631}
.tgr button.on{background:#141414;color:#fff}.tgr button:focus-visible{outline:2px solid #0078BF}
.chip a.on{background:#141414;color:#fff}.chip a.on i{color:#FFE800}
.mh .up{font:600 14px var(--sans);color:#8a8580}.mh .up:after{content:' /'}
.ksh{position:relative}.ksh h2 a{color:inherit}.ksh .kall{position:absolute;right:0;top:4px;font:600 13.5px var(--sans);color:#a3301f}
.kpg{border-top:0;margin-top:20px;padding-top:0}.kpg .tgg{margin-top:0;grid-template-columns:1fr;gap:0}.kpg .kc{display:grid;grid-template-columns:96px 1fr;grid-template-rows:auto auto 1fr;column-gap:14px;padding:14px 0;border-bottom:1px solid #e2dcd1}.kpg .kv{grid-row:1/4;aspect-ratio:3/4}.kpg .kk{margin-top:0;grid-column:2}.kpg .kc b{grid-column:2;margin-top:2px;font-size:17px}.kpg .kd{grid-column:2;-webkit-line-clamp:2;font-size:13.5px;align-self:start;max-height:3.4em}
.tgres{margin-top:26px;padding-top:14px;border-top:2px solid #141414}.tgg{display:grid;grid-template-columns:1fr 1fr;gap:18px 14px;margin-top:14px}
body.tgon .hz,body.tgon .hd2,body.tgon .mu,body.tgon .ks{display:none!important}.chip a i{font-style:normal;color:#FF48B0;margin-left:6px}
.hz{display:block;position:relative;margin:18px -18px 0;height:min(74vh,600px);min-height:440px;overflow:hidden;background:#F7F3EC}
.hz img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hz .vt{position:absolute;top:18px;right:14px;margin:0;writing-mode:vertical-rl;font:900 clamp(38px,11vw,60px)/1.08 "Noto Serif SC",serif;letter-spacing:.06em;color:#141414;background:#F7F3EC;padding:14px 10px 16px;box-shadow:6px 6px 0 #FF48B0}
.hz .nw{position:absolute;left:14px;top:18px;background:#FFE800;padding:4px 10px;font:700 13px var(--sans)}
.hd2{margin:16px 0 0}.hd2 b{display:block;font:900 26px/1.35 "Noto Serif SC",serif}.hd2 p{margin:8px 0 0;font:400 16px/1.8 "Noto Serif SC",serif}
.hd2 span{display:block;margin-top:8px;font-size:13px;color:var(--sub)}
.mu{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:34px 0 0;padding-top:14px;border-top:2px solid #141414}
.mu h2,.ksh h2{grid-column:1/-1;margin:0;font:900 22px "Noto Serif SC",serif}
.kc,.mc{display:block}.kv{display:block;aspect-ratio:3/4;overflow:hidden;background:#F7F3EC}.kv img{width:100%;height:100%;object-fit:cover;display:block}
.kc b,.mc b{display:block;margin-top:6px;font:800 17px/1.4 "Noto Serif SC",serif}
.kk{display:block;margin-top:10px;font-size:12px;color:#a3301f}
.kd{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;margin-top:4px;font:400 13.5px/1.7 "Noto Serif SC",serif;color:#4a4744}
.ks{margin-top:40px;padding-top:14px;border-top:2px solid #141414}.ksh p{margin:4px 0 0;color:var(--sub);font-size:14px}
.krow{display:flex;gap:14px;margin:14px -18px 0;padding:0 18px 6px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding:0 18px;scrollbar-width:none}.krow::-webkit-scrollbar{display:none}
.krow .kc{flex:none;width:min(44vw,210px);scroll-snap-align:start}
@media(min-width:700px){.krow{flex-wrap:wrap;overflow:visible}.krow .kc{width:calc(33.3% - 10px)}}
"""
    if kind:
        body = secs
    else:
        body = ('<a class="hz" href="/eat/t/%s/"><img src="/eat/cv/%s.svg" alt=""><span class="nw">本期主打</span><h2 class="vt">%s</h2></a>'
                '<a class="hd2" href="/eat/t/%s/" style="display:block"><b>%s</b><p>%s</p><span>%s，读完约 %d 分钟</span></a>'
                '<section class="mu"><h2>本周必读</h2>%s</section>%s') % (hero['slug'], hero['slug'], '<br>'.join(e(x) for x in vt.split('/')), hero['slug'], e(hero['title']), e(deck), e(hero['kind']), rd, ''.join(card(t, 'mc') for t in must), secs)
    if kind:
        h = head('%s 专题 悉尼小报' % kind, '悉尼小报专题，%s：%s。' % (kind, KIND_LINE[kind]), SITE + '/eat/t/k/%s/' % KSLUG[kind], '')
    else:
        h = head('专题 悉尼小报', '悉尼吃喝玩乐专题：海景餐厅、深夜食堂、精酿地图、跨年烟花、各区吃什么。', SITE + '/eat/t/', '')
    h = h.replace('</head>', '<style>' + css + '</style>\n</head>', 1)
    return h + f"""<main>
 <div class="mh">{('<a class="up" href="/eat/t/">专题</a><h1>' + e(kind) + '</h1><p>' + e(KIND_LINE[kind]) + '，' + str(len(pool)) + ' 篇</p>') if kind else '<h1>专题</h1>'}</div>
 <nav class="chip">{chips}</nav>
 {tagrow}
 <section class="tgres{' kpg' if kind else ''}" hidden><div class="ksh"><h2></h2></div><div class="tgg"></div></section>
 {body}
 <div class="more"><a href="/eat/">首页</a><a href="/eat/app/#map">地图</a><a href="/eat/ai/">问 AI 搭子</a></div>
 <footer>悉尼小报 ian233.com</footer>
</main>
<script>(function(){{var R=document.querySelector('.tgres'),G=R.querySelector('.tgg'),H=R.querySelector('h2'),B=document.querySelectorAll('.tgr button');
var all=[].slice.call(document.querySelectorAll('.ks .kc'));
function go(t){{B.forEach(function(b){{b.classList.toggle('on',b.dataset.t===t)}});document.body.classList.toggle('tgon',!!t);R.hidden=!t;G.innerHTML='';
if(!t){{history.replaceState(null,'',location.pathname);return}}H.textContent=t;
all.filter(function(a){{return (' '+a.dataset.tags+' ').indexOf(' '+t+' ')>=0}}).forEach(function(a){{G.appendChild(a.cloneNode(true))}});
history.replaceState(null,'','?tag='+encodeURIComponent(t))}}
B.forEach(function(b){{b.onclick=function(){{go(b.classList.contains('on')?'':b.dataset.t)}}}});
document.querySelectorAll('.chip a').forEach(function(a){{a.addEventListener('click',function(){{go('')}})}});
var q=new URLSearchParams(location.search).get('tag');if(q)go(q)}})();</script>
</body>
</html>
"""


def build_topics(repo, D):
    for d in D:
        if d.get('xy'):
            COORD[d['id']] = [round(-33.69 - d['xy'][1] * .36 / 1140.7, 5), round(d['xy'][0] * .38 / 1000 + 150.93, 5)]
    src = os.path.join(repo, 'tools/topics.json')
    if not os.path.exists(src):
        return []
    T = json.loads(re.sub(r'\s*[·・]\s*', '\u2003', open(src, encoding='utf8').read()))
    names = {}
    for d in D:
        for n in (d['n'], d.get('ne') or ''):
            k = re.sub(r'\s+', '', re.split(r'[（(]', n)[0]).lower()
            if len(k) >= 3:
                names.setdefault(k, d['id'])
    root = os.path.join(repo, 'eat/t')
    os.makedirs(root, exist_ok=True)
    keep = set()
    for i, t in enumerate(T):
        others = [o for o in T if o['slug'] != t['slug'] and (o['kind'] == t['kind'] or set(o.get('tags') or []) & set(t.get('tags') or []) or o['slug'] in FEATURED[:3])][:4]
        p = os.path.join(root, t['slug'])
        os.makedirs(p, exist_ok=True)
        open(os.path.join(p, 'index.html'), 'w', encoding='utf8').write(topic_page(t, names, others))
        keep.add(t['slug'])
    cv = os.path.join(repo, 'eat/cv')
    os.makedirs(cv, exist_ok=True)
    for t in T:
        if t.get('feature'):
            shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'covers', t['feature']['cover'] + '.svg'), os.path.join(cv, t['slug'] + '.svg'))
    open(os.path.join(root, 'index.html'), 'w', encoding='utf8').write(topics_index(T))
    for k, sl in KSLUG.items():
        if any(in_kind(t, k) for t in T):
            kp = os.path.join(root, 'k', sl)
            os.makedirs(kp, exist_ok=True)
            open(os.path.join(kp, 'index.html'), 'w', encoding='utf8').write(topics_index(T, k))
    keep.add('k')
    for x in os.listdir(root):
        if os.path.isdir(os.path.join(root, x)) and x not in keep:
            shutil.rmtree(os.path.join(root, x))
    order = [s for s in FEATURED if any(t['slug'] == s for t in T)] + [t['slug'] for t in T if t['slug'] not in FEATURED]
    by = {t['slug']: t for t in T}
    idx = [{'slug': s, 'kind': by[s]['kind'], 'tags': by[s].get('tags', []), 'title': by[s]['title'], 'sub': by[s]['sub'], 'deck': (by[s].get('feature') or {}).get('deck', ''), 'cv': bool(by[s].get('feature'))} for s in order]
    open(os.path.join(repo, 'eat/topics.json'), 'w', encoding='utf8').write(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
    print('eat/t/<slug>/              %4d topic pages' % len(T))
    return [t['slug'] for t in T]


CH = [
    ('eat', '吃', '餐厅、小馆、甜品，按菜系找，或者看专题', ['zh', 'jp', 'kr', 'asia', 'west', 'bake'], '#fbd9c9', '#8a3a1c'),
    ('drink', '喝', '咖啡、精酿、鸡尾酒', ['cafe', 'bar'], '#f7e6a3', '#6a5410'),
    ('play', '玩', '烟花、花季、水果季、老街故事', [], '#d8e8f6', '#1d4a73'),
    ('area', '街区', '一个区一个区地吃过去', [], '#d6eedc', '#1f5b33'),
]
CNAME = {'zh': '中餐', 'jp': '日料', 'kr': '韩餐', 'asia': '东南亚', 'west': '西餐', 'bake': '甜品烘焙', 'cafe': '咖啡', 'bar': '喝一杯'}

CCSS = TCSS + """
.chh{border-radius:22px;padding:24px 20px 22px}.chh h1{font:900 44px/1 var(--zh);margin:0 0 10px}.chh p{margin:0;opacity:.8;font-size:14.5px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.chips a{background:#fff;border-radius:999px;padding:8px 14px;font-size:14px;box-shadow:0 6px 16px -12px rgba(60,40,20,.5)}.chips a span{color:var(--sub);font-size:12px;margin-left:4px}
.pk h2,.tl h2{font:900 20px var(--zh);margin:28px 0 4px}
.pk a{display:flex;align-items:center;gap:12px;padding:11px 0;border-bottom:1px solid var(--line)}
.pk a i{flex:none;width:44px;height:44px;border-radius:12px;display:grid;place-items:center;font:900 13px var(--zh);font-style:normal}
.pk a b{display:block;font:700 15.5px/1.35 var(--zh)}.pk a span{font-size:12.5px;color:var(--sub)}
.pk a em{margin-left:auto;font-style:normal;color:var(--red);font-size:12px;letter-spacing:1px;white-space:nowrap}
"""


def channel_page(ch, D, T):
    slug, name, line, cats, bg, fg = ch
    kinds = CH_KINDS[slug]
    chips = ''.join('<a href="/eat/app/?c=%s#list">%s<span>%d</span></a>' % (c, CNAME[c], sum(1 for d in D if d.get('c') == c)) for c in cats)
    picks = sorted([d for d in D if d.get('c') in cats and d.get('r') == '5'], key=lambda d: d.get('dt') or '', reverse=True)[:8]
    pk = ''.join('<a href="/eat/s/%d/"><i style="background:%s;color:%s">%s</i><div><b>%s</b><span>%s %s</span></div><em>★★★★★</em></a>' % (
        d['id'], pal(d['t'])[0], pal(d['t'])[1], e(dish(d)[:2]), e(d['n']), e(d['t']), e(plain(d['a']))) for d in picks)
    ts = [t for t in T if t['kind'] in kinds]
    tl = ''.join('<a class="tc" href="/eat/t/%s/" style="background:%s;color:%s"><b>%s</b><span>%s</span></a>' % (t['slug'], bg, fg, e(t['title']), e(t['sub'])) for t in ts)
    url = '%s/eat/c/%s/' % (SITE, slug)
    h = head('%s 悉尼小报' % name, '悉尼小报 %s：%s' % (name, line), url, '')
    h = h.replace('<style>' + TCSS + '</style>', '<style>' + CCSS + '</style>').replace('data-label="专题"', 'data-label="%s"' % name)
    return h + f"""<main>
 <div class="chh" style="background:{bg};color:{fg}"><h1>{name}</h1><p>{e(line)}</p></div>
 {('<div class="chips">' + chips + '</div>') if chips else ''}
 {('<section class="tl"><h2>专题</h2>' + tl + '</section>') if tl else ''}
 {('<section class="pk"><h2>最近的五星</h2>' + pk + '</section>') if pk else ''}
 <div class="more"><a href="/eat/">首页</a><a href="/eat/app/#map">地图</a><a href="/eat/ai/">问 AI 搭子</a></div>
 <footer>悉尼小报 ian233.com</footer>
</main>
</body>
</html>
"""


def build_channels(repo, D):
    src = os.path.join(repo, 'tools/topics.json')
    T = json.loads(re.sub(r'\s*[·・]\s*', '\u2003', open(src, encoding='utf8').read())) if os.path.exists(src) else []
    out = []
    for ch in CH:
        p = os.path.join(repo, 'eat/c', ch[0])
        os.makedirs(p, exist_ok=True)
        open(os.path.join(p, 'index.html'), 'w', encoding='utf8').write(channel_page(ch, D, T))
        out.append(ch[0])
    print('eat/c/<channel>/           %4d channel pages' % len(out))
    return out


def build(repo):
    D = json.load(open(os.path.join(repo, 'eat/data.json'), encoding='utf8'))
    root = os.path.join(repo, 'eat/s')
    os.makedirs(root, exist_ok=True)
    keep = set()
    TOPIN.clear()
    tp = os.path.join(repo, 'tools/topics.json')
    if os.path.exists(tp):
        nm = {}
        for d in D:
            for n_ in (d['n'], d.get('ne') or ''):
                k = re.sub(r'\s+', '', re.split(r'[（(]', n_)[0]).lower()
                if len(k) >= 3:
                    nm.setdefault(k, d['id'])
        for t in json.load(open(tp, encoding='utf8')):
            for b in t['body']:
                for it in b.get('items', []):
                    k = re.sub(r'\s+', '', re.split(r'[（(]', it['name'].partition('｜')[0])[0]).lower()
                    h = nm.get(k)
                    if h and all(x[0] != t['slug'] for x in TOPIN.get(h, [])):
                        TOPIN.setdefault(h, []).append((t['slug'], t['title'], (t.get('feature') or {}).get('deck', t['sub'])))
    for d in D:
        same = [x for x in D if x['id'] != d['id'] and x.get('rg') == d.get('rg') and x.get('r') in ('4', '5')]
        if d.get('xy'):
            same.sort(key=lambda x: ((x['xy'][0] - d['xy'][0]) ** 2 + (x['xy'][1] - d['xy'][1]) ** 2) if x.get('xy') else 1e9)
        near = same[:5]
        p = os.path.join(root, str(d['id']))
        os.makedirs(p, exist_ok=True)
        text = page(d, near, TOPIN.get(d['id'], ()))
        f = os.path.join(p, 'index.html')
        if not os.path.exists(f) or open(f, encoding='utf8').read() != text:
            open(f, 'w', encoding='utf8').write(text)
        keep.add(str(d['id']))
    import covers_gen
    sp = os.path.join(repo, 'eat/sp')
    os.makedirs(sp, exist_ok=True)
    for d in D:
        a = covers_gen.spot(d['n'], d['t'] + ' ' + (d.get('d') or ''), 's%d' % d['id'], d['t']).replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        f = os.path.join(sp, '%d.svg' % d['id'])
        if not os.path.exists(f) or open(f, encoding='utf8').read() != a:
            open(f, 'w', encoding='utf8').write(a)
    for x in os.listdir(sp):
        if x[:-4] not in keep and x[:-4] not in {str(d['id']) for d in D}:
            os.remove(os.path.join(sp, x))
    gone = [x for x in os.listdir(root) if x not in keep]
    for x in gone:  # places taken off the site
        shutil.rmtree(os.path.join(root, x))
    slugs = build_topics(repo, D)
    chans = build_channels(repo, D)
    urls = ['%s/eat/' % SITE, '%s/eat/app/' % SITE, '%s/eat/ai/' % SITE, '%s/eat/t/' % SITE] + ['%s/eat/t/%s/' % (SITE, x) for x in slugs] + ['%s/eat/c/%s/' % (SITE, x) for x in chans] + ['%s/eat/s/%d/' % (SITE, d['id']) for d in D]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('<url><loc>%s</loc></url>\n' % u for u in urls) + '</urlset>\n'
    open(os.path.join(repo, 'eat/sitemap.xml'), 'w', encoding='utf8').write(sm)
    print('eat/s/<id>/              %4d pages, %d removed, sitemap written' % (len(keep), len(gone)))


if __name__ == '__main__':
    build(sys.argv[1])
