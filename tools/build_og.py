"""Share images (1200x630) for every shop, topic, channel and the home page: eat/og/*.jpg.
Needs playwright + chrome. Only images whose content changed are redrawn (tools/og_cache.json).
Run from the repo root: python3 tools/build_og.py ."""
import asyncio, hashlib, json, os, re, subprocess, sys, time

from playwright.async_api import async_playwright

REPO = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(REPO, 'eat/og')
CACHE = os.path.join(REPO, 'tools/og_cache.json')
PORT = 8791
KIND = {'吃': ('#fbd9c9', '#8a3a1c', '面 饭'), '喝': ('#f7e6a3', '#6a5410', '咖啡'), '玩': ('#d8e8f6', '#1d4a73', '星'), '街区': ('#d6eedc', '#1f5b33', '韩')}
from build_pages import KIND as TK


def plain(a):
    return re.sub(r'[（(].*$', '', a or '').strip()


def dish(d):
    return re.sub(r'[（(].*$', '', re.split(r'[、，,]', d.get('d') or d.get('t') or '')[0])[:10]


def jobs():
    D = json.load(open(os.path.join(REPO, 'eat/data.json'), encoding='utf8'))
    for d in D:
        yield 's%d' % d['id'], 'shop', {'n': d['n'], 't': d['t'], 'a': plain(d['a']), 'p': d.get('p'), 'r': d.get('r'), 'd': d.get('d') or '', 'dish': dish(d)}
    src = os.path.join(REPO, 'tools/topics.json')
    T = json.load(open(src, encoding='utf8')) if os.path.exists(src) else []
    for t in T:
        bg, fg = TK.get(t['kind'], KIND['吃'][:2])
        yield 't-' + t['slug'], 'topic', {'bg': bg, 'fg': fg, 'seed': '/eat/t/%s/' % t['slug'], 'pat': t['title'], 'kind': t['kind'], 'title': t['title'], 'sub': t['sub']}
    for slug, name, line in [('eat', '吃', '餐厅、小馆、甜品，按菜系找'), ('drink', '喝', '咖啡、精酿、鸡尾酒'), ('play', '玩', '烟花、花季、水果季、老街故事'), ('area', '街区', '一个区一个区地吃过去')]:
        bg, fg, pat = KIND.get({'eat': '吃', 'drink': '喝', 'play': '玩', 'area': '街区'}[slug])
        yield 'c-' + slug, 'topic', {'bg': bg, 'fg': fg, 'seed': slug, 'pat': pat, 'kind': '栏目', 'title': name, 'sub': line}
    yield 'home', 'topic', {'bg': '#fbd9c9', 'fg': '#8a3a1c', 'seed': 'home', 'pat': '面', 'kind': '悉尼吃喝玩乐', 'title': '今天去哪儿', 'sub': '%d 家店　专题　地图　AI 搭子' % len(D)}


async def main():
    os.makedirs(OUT, exist_ok=True)
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    todo = []
    for key, fn, arg in jobs():
        h = hashlib.md5((fn + json.dumps(arg, ensure_ascii=False, sort_keys=True) + 'v1').encode()).hexdigest()[:12]
        if cache.get(key) != h or not os.path.exists(os.path.join(OUT, key + '.jpg')):
            todo.append((key, fn, arg, h))
    print('share images: %d to draw' % len(todo))
    if not todo:
        return
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
            pg = await b.new_page(viewport={'width': 1200, 'height': 630})
            await pg.goto('http://localhost:%d/tools/og.html' % PORT)
            await pg.wait_for_timeout(1500)
            await pg.evaluate('document.fonts.ready')
            for i, (key, fn, arg, h) in enumerate(todo):
                await pg.evaluate('([f,a])=>window[f](a)', [fn, arg])
                await pg.evaluate('document.fonts.ready')
                await pg.wait_for_timeout(40)
                await pg.screenshot(path=os.path.join(OUT, key + '.jpg'), type='jpeg', quality=78)
                cache[key] = h
                if i % 100 == 99:
                    json.dump(cache, open(CACHE, 'w'))
                    print('  %d done' % (i + 1))
            await b.close()
    finally:
        srv.terminate()
        json.dump(cache, open(CACHE, 'w'))


asyncio.run(main())
