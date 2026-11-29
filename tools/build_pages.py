#!/usr/bin/env python3
"""One static page per place: eat/s/<id>/index.html, plus eat/sitemap.xml.

Static so that a shared link shows the name and review in WeChat / Xiaohongshu
previews and search engines can index every place. Photos, Google opening hours
and visitor reviews still load in the browser.

Usage: python3 build_pages.py <repo_dir>   (sync_data.py runs it too)
"""
import json, os, re, sys, shutil, html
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
:root{--ink:#141414;--sub:#7a7772;--line:#e7e1d8;--red:#d6342a;--zh:"Noto Serif SC",serif;--sans:"Noto Sans SC",system-ui,-apple-system,sans-serif}
*{box-sizing:border-box}html,body{overflow-x:clip}
body{margin:0;background:#f7f4ef;color:var(--ink);font:15px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}button{font:inherit;cursor:pointer;border:0;background:none;color:inherit}
header{position:sticky;top:0;z-index:20;background:rgba(247,244,239,.9);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
.hd{max-width:680px;margin:0 auto;padding:12px 18px;display:flex;align-items:center;gap:12px}
.logo{font:900 18px var(--zh)}.logo i{display:inline-block;width:12px;height:12px;background:var(--red);margin-right:8px}.logo b{color:var(--red)}
.hd .mp{margin-left:auto;font-size:13px;color:var(--sub)}
main{max-width:680px;margin:0 auto;padding:6px 18px 0}
.cov{border-radius:22px;padding:18px;height:150px;display:flex;flex-direction:column;justify-content:space-between}
.cov span{font-size:12.5px;opacity:.85}.cov b{font:900 26px/1.2 var(--zh)}
.xph{margin:0 -18px 6px;padding:0 18px}
h1{margin:18px 0 6px;font:900 28px/1.3 var(--zh)}
.en{margin:-2px 0 8px;color:var(--sub);font-size:14px}
.rate{display:inline-flex;align-items:center;padding:4px 12px;border-radius:999px;background:#fff3ef;color:var(--red);font:400 18px/1.2 var(--zh);letter-spacing:2px}
.rate .o{opacity:.25}.r4{color:#e0703a}.r3{color:#141414}.r2{color:#4f7fb0}.rX{color:#a8a8a8;font-size:14px;letter-spacing:0}
.m{margin-top:12px;color:var(--sub);font-size:14px;padding-bottom:14px;border-bottom:1px solid var(--line)}
.body{font:400 16.5px/1.95 var(--zh);margin-top:16px}
.must{font:400 16px/1.9 var(--zh);margin-top:14px}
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


def page(d, near):
    bg, fg = pal(d['t'])
    url = '%s/eat/s/%d/' % (SITE, d['id'])
    area = plain(d['a'])
    desc = re.sub(r'\s+', ' ', d.get('i') or '')[:110]
    title = '%s · %s · 悉尼小报' % (d['n'], area)
    gq = 'https://www.google.com/maps/search/?api=1&query=' + quote(re.sub(r'（.*?）', '', d['n']) + ' ' + re.sub(r'（.*?）', '', d['a']) + ' Sydney')
    ld = {'@context': 'https://schema.org', '@type': 'Restaurant', 'name': d['n'], 'address': {'@type': 'PostalAddress', 'addressLocality': area, 'addressRegion': 'NSW', 'addressCountry': 'AU'},
          'servesCuisine': d['t'], 'url': url}
    if d.get('r') in ('2', '3', '4', '5'):
        ld['review'] = {'@type': 'Review', 'author': {'@type': 'Person', 'name': '老杨'}, 'reviewRating': {'@type': 'Rating', 'ratingValue': d['r'], 'bestRating': '5'}, 'reviewBody': d.get('i') or ''}
    nb = ''.join('<a href="/eat/s/%d/"><i style="background:%s;color:%s">%s</i><div><b>%s</b><span>%s · %s</span></div><em>%s</em></a>' % (
        x['id'], pal(x['t'])[0], pal(x['t'])[1], e(dish(x)[:2]), e(x['n']), e(x['t']), e(plain(x['a'])), '★' * int(x['r']) if x['r'] in '2345' else '') for x in near)
    price = (' · 人均约 $%s' % d['p']) if d.get('p') else ''
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="悉尼小报">
<meta property="og:title" content="{e(d['n'])} · {e(area)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;700;900&family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header><div class="hd"><a class="logo" href="/eat/"><i></i>悉尼<b>小报</b></a><a class="mp" href="/eat/app/?s={d['id']}#map">在地图上看 →</a></div></header>
<main id="pg" data-id="{d['id']}">
 <div class="cov" style="background:{bg};color:{fg}"><span>{e(d['t'])}</span><b>{e(dish(d))}</b></div>
 <h1>{e(d['n'])}</h1>{('<div class="en">' + e(d['ne']) + '</div>') if d.get('ne') and d['ne'] != d['n'] else ''}
 <div class="rate r{e(d['r'])}">{stars(d['r'])}</div>
 <div class="m">{e(d['t'])} · {e(d['a'])}{price}</div>
 <div class="body">{e(d.get('i'))}</div>
 {('<div class="must">推荐：' + e(d['d']) + '</div>') if d.get('d') else ''}
 <div class="by">老杨 {e((d.get('dt') or '').replace('-', '.'))} 吃过</div>
 {('<section class="near"><h2>附近还有</h2>' + nb + '</section>') if nb else ''}
 <div class="more"><a href="/eat/">首页</a><a href="/eat/app/#list">全部店</a><a href="/eat/ai/">问饭搭子</a></div>
 <footer>悉尼小报 · ian233.com</footer>
 <div class="acts"><a class="gmap" href="{gq}" target="_blank" rel="noopener">{PIN}Google 地图</a><button class="again shr" type="button">{SHARE}分享</button><a class="grev" href="{gq}">{CHAT}评论</a></div>
</main>
<div class="toast" id="toast">链接已复制</div>
<script src="/eat/stats.js" defer></script>
<script src="/eat/photos.js"></script>
<script src="/eat/place.js"></script>
<script src="/eat/reviews.js"></script>
<script>
(function(){{const id={d['id']},pg=document.getElementById('pg'),name={json.dumps(d['n'], ensure_ascii=False)};
try{{EatPhotos.into(id,()=>!pg.querySelector('.xph'),s=>pg.querySelector('.cov').replaceWith(s))}}catch(e){{}}
try{{EatPlace.into(id,()=>!pg.querySelector('.gp'),b=>pg.querySelector('.m').after(b));EatPlace.links(id,pg,{json.dumps(re.sub(r'（.*?）', '', d['n']) + ' ' + re.sub(r'（.*?）', '', d['a']), ensure_ascii=False)})}}catch(e){{}}
try{{EatReviews.attach(id,pg,name)}}catch(e){{}}
const t=document.getElementById('toast');
pg.querySelector('.shr').onclick=async()=>{{const u=location.href.split('#')[0];try{{EatStats.ev('share',id)}}catch(e){{}}
  if(navigator.share){{try{{await navigator.share({{title:document.title,url:u}});return}}catch(e){{if(e&&e.name==='AbortError')return}}}}
  try{{await navigator.clipboard.writeText(u)}}catch(e){{}}t.classList.add('on');setTimeout(()=>t.classList.remove('on'),1600)}};
}})();
</script>
</body>
</html>
"""


def build(repo):
    D = json.load(open(os.path.join(repo, 'eat/data.json'), encoding='utf8'))
    root = os.path.join(repo, 'eat/s')
    os.makedirs(root, exist_ok=True)
    keep = set()
    for d in D:
        same = [x for x in D if x['id'] != d['id'] and x.get('rg') == d.get('rg') and x.get('r') in ('4', '5')]
        if d.get('xy'):
            same.sort(key=lambda x: ((x['xy'][0] - d['xy'][0]) ** 2 + (x['xy'][1] - d['xy'][1]) ** 2) if x.get('xy') else 1e9)
        near = same[:5]
        p = os.path.join(root, str(d['id']))
        os.makedirs(p, exist_ok=True)
        text = page(d, near)
        f = os.path.join(p, 'index.html')
        if not os.path.exists(f) or open(f, encoding='utf8').read() != text:
            open(f, 'w', encoding='utf8').write(text)
        keep.add(str(d['id']))
    gone = [x for x in os.listdir(root) if x not in keep]
    for x in gone:  # places taken off the site
        shutil.rmtree(os.path.join(root, x))
    urls = ['%s/eat/' % SITE, '%s/eat/app/' % SITE, '%s/eat/ai/' % SITE] + ['%s/eat/s/%d/' % (SITE, d['id']) for d in D]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('<url><loc>%s</loc></url>\n' % u for u in urls) + '</urlset>\n'
    open(os.path.join(repo, 'eat/sitemap.xml'), 'w', encoding='utf8').write(sm)
    print('eat/s/<id>/              %4d pages, %d removed, sitemap written' % (len(keep), len(gone)))


if __name__ == '__main__':
    build(sys.argv[1])
