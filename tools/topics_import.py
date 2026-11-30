#!/usr/bin/env python3
"""Turn posts from the Xiaohongshu repo (332nai/sydney-xhs/posts) into site topics.

Usage: python3 topics_import.py <sydney-xhs>/posts > writes tools/topics.json
Run again after adding a topic below; tools/build_pages.py makes the pages.
"""
import json, os, re, sys

# slug, source file, kind (吃 喝 玩 街区), title, one line, intro for posts without one
TOPICS = [
    ('nye-fireworks', 'sydney-nye-free-vantage-points.md', '玩', '跨年烟花免费看点', '几点开门、几点满、能装多少人', None),
    ('view-restaurants', 'sydney-view-restaurants.md', '吃', '海景餐厅人均从 $68 到 $240', '同一片海，价格差一倍', None),
    ('beach-brunch', 'sydney-beach-brunch.md', '吃', '海景早午餐人均 $23 起', '坐着就能看海的 6 家', None),
    ('hardest-bookings', 'sydney-hardest-bookings.md', '吃', '真正订不到的 7 家餐厅', '扫了 30 多家订位系统的结果', None),
    ('omakase-prices', 'sydney-omakase-prices.md', '吃', 'Omakase 价格，从 $220 到 $380', '12 家按人均从低到高', None),
    ('steakhouse-prices', 'sydney-steakhouse-prices.md', '吃', '牛排馆人均从 $55 到 $240', '最值的不是最贵的', None),
    ('hats-under-50', 'hats-under-50.json', '吃', '人均 $50 以内的帽子餐厅', '10 家拿了厨师帽、又不贵的店', '《Good Food Guide》拿了厨师帽的餐厅，不一定贵。这 10 家人均都在 $50 以内。'),
    ('late-night', 'late-night-sydney.json', '吃', '深夜食堂', '过了 10 点还能吃的 15 家', '悉尼晚上关门早，但这些店开到深夜，有的到凌晨三四点。'),
    ('michelin-chefs', 'michelin-chefs-sydney.json', '吃', '米其林厨房出来的厨师开的店', '在悉尼吃到米其林功底', '这几位主厨都在米其林星级餐厅的厨房待过，现在在悉尼开了自己的店。'),
    ('gfg-awards', 'gfg-awards-2026.json', '吃', '年度美食大奖获奖餐厅', '《Good Food Guide》2026 年度榜', '《Good Food Guide》2026 年度大奖，各个奖项的获奖餐厅都在这里。'),
    ('mango-desserts', 'sydney-mango-desserts.md', '吃', '芒果季吃什么', '班戟、糯米饭、杨枝甘露', None),
    ('coffee-quadrant', 'sydney-coffee-quadrant.md', '喝', '你常去的咖啡店，说明你是谁', '悉尼咖啡店人格坐标', None),
    ('marrickville-coffee', 'area-marrickville-coffee.json', '喝', 'Marrickville 咖啡地图', '悉尼烘焙商最集中的一片', 'Marrickville 是悉尼咖啡烘焙商最集中的地方，很多店的豆子都是在这里烘的。'),
    ('marrickville-beer', 'area-marrickville-beer.json', '喝', 'Marrickville 精酿地图', '悉尼精酿，来这一片就够了', 'Marrickville 和旁边的 St Peters 是悉尼精酿酒厂最密的地方，一个下午能走好几家。'),
    ('chinese-cocktails', 'sydney-cocktails-chinese.md', '喝', '茉莉、荔枝、桂花味的鸡尾酒', '用熟悉的味道做的特调', None),
    ('jacaranda', 'jacaranda-2026.json', '玩', '蓝花楹打卡地图', '10 月底到 11 月，紫色的悉尼', '每年 10 月底到 11 月，悉尼的蓝花楹开成一片紫色。这几条街和公园最值得去。'),
    ('fruit-calendar', 'sydney-fruit-calendar.md', '玩', '悉尼水果日历', '24 种水果几月最当季', None),
    ('chinatown-history', 'sydney-chinatown-history.md', '玩', '唐人街搬过三次家', '悉尼唐人街的来历', None),
    ('area-concord', 'area-concord.json', '街区', 'Concord 吃什么', 'Concord、North Strathfield 一带', 'Concord 和 North Strathfield 一带的好店，从老牌意大利菜到韩式夜宵。'),
    ('area-fivedock', 'area-fivedock.json', '街区', 'Five Dock 吃什么', '悉尼的小意大利之一', 'Five Dock 的 Great North Road 是悉尼意大利社区的老街，意大利菜、咖啡和甜品都很集中。'),
    ('area-ashfield', 'area-ashfield.json', '街区', 'Ashfield 吃什么', '上海点心和意大利老店', 'Ashfield 有悉尼最集中的上海菜，往北走到 Haberfield 又是意大利社区。'),
    ('area-leichhardt', 'area-leichhardt.json', '街区', 'Leichhardt 吃什么', 'Norton Street 的意大利味', 'Leichhardt 是悉尼最老的意大利社区，Norton Street 一带意大利菜、咖啡、熟食店最多。'),
    ('area-marrickville', 'area-marrickville-food.json', '街区', 'Marrickville 吃什么', '越南、希腊和新派小馆', 'Marrickville 是悉尼最多元的街区之一，越南菜、希腊菜和新开的小馆都在这里。'),
    ('area-mosman', 'area-mosman.json', '街区', 'Mosman 吃什么', '北岸海边的街区', 'Mosman 在北岸海边，从海滩小馆到老牌意大利菜都有。'),
    ('area-lanecove', 'area-lanecove.json', '街区', 'Lane Cove 吃什么', '北岸安静的小镇中心', 'Lane Cove 是北岸一个安静的小镇中心，咖啡店和家庭餐厅很多。'),
]

EMOJI = re.compile('[\U0001F000-\U0001FFFF☀-➿️]')


def clean(s):
    s = EMOJI.sub('', s or '').strip()
    return re.sub(r'^\d+[.、]\s*', '', s)


def from_md(path):
    lines = [EMOJI.sub('', l).rstrip() for l in open(path, encoding='utf8').read().split('\n')]
    lines = [l for l in lines if not re.match(r'^(标题|备选)：', l) and not l.strip().startswith('#')]
    blocks, cur = [], []
    for l in lines:
        if l.strip():
            cur.append(l.strip())
        elif cur:
            blocks.append(cur); cur = []
    if cur:
        blocks.append(cur)
    intro = ' '.join(blocks[0]) if blocks else ''
    out = []
    cur = None  # the item that following short paragraphs belong to

    def section(h):
        out.append({'h': h, 'items': []})

    def add(item):
        if not (out and 'items' in out[-1]):
            section('')
        out[-1]['items'].append(item)
        return item

    for b in blocks[1:]:
        short = len(b[0]) <= 40 and not b[0].endswith('。')
        if b[0].endswith(('：', ':')) and len(b) > 1:
            section(b[0].rstrip('：:'))
            for x in b[1:]:
                add(split_item(x))
            cur = None
        elif len(b) == 1 and b[0].endswith(('：', ':')):
            section(b[0].rstrip('：:')); cur = None
        elif len(b) == 3 and '｜' in b[0] and len(b[2]) <= 60:
            add({'name': clean(b[0]), 'text': b[1], 'sub': clean(b[2])}); cur = None
        elif len(b) == 2 and short:
            cur = add({'name': clean(b[0]), 'text': b[1]})
        elif len(b) > 2 and len(b[0]) <= 14 and not b[0].endswith('。'):
            section(clean(b[0]))
            for x in b[1:]:
                out.append({'p': x})
            cur = None
        elif len(b) == 1 and short and ('｜' in b[0] or re.search(r'[A-Za-z]', b[0])) and not cur:
            cur = add({'name': clean(b[0]), 'text': ''})
        elif len(b) == 1 and cur is not None:
            if not cur['text']:
                cur['text'] = b[0]
            elif short:
                cur['sub'] = b[0]; cur = None  # an address line closes the item
            else:
                cur['text'] += b[0]
        elif len(b) == 1 and short and len(b[0]) <= 26:
            section(b[0]); cur = None
        else:
            cur = None
            for x in b:
                m = re.match(r'^([^，。]{2,30})：(.+)$', x)
                if m and re.search(r'[A-Za-z]', m.group(1)):  # "Yoshii's Omakase：未来4周..." reads as an item
                    add({'name': clean(m.group(1)), 'text': m.group(2)})
                else:
                    out.append({'p': x})
    return intro, out


def split_item(x):
    x = clean(x)
    m = re.match(r'^([^，：,]{2,30})[，：,](.+)$', x)
    if m and re.search(r'[A-Za-z]', m.group(1)):  # bold only a real place name
        return {'name': m.group(1), 'text': m.group(2)}
    return {'name': '', 'text': x}


def from_json(path):
    d = json.load(open(path, encoding='utf8'))
    items, more = [], []
    for p in d.get('pages', []):
        lay = p.get('layout')
        if lay in ('spot', 'spot_clean', 'spot_rich'):
            sub = [x for x in (p.get('award'), p.get('where'), p.get('tag'), p.get('award2')) if x]
            text = p.get('text') or ''.join(p.get('lines') or [])
            items.append({'name': p.get('name', ''), 'sub': ' '.join(sub).replace('｜', ' '), 'text': text, 'price': p.get('price') or ''})
        elif lay in ('list_clean', 'spot_list'):
            more += [{'name': e.get('name', ''), 'text': e.get('text', ''), 'sub': e.get('addr', '')} for e in p.get('entries', [])]
    out = [{'h': '', 'items': items}]
    if more:
        out.append({'h': '还有这几家', 'items': more})
    return out


def main():
    src = sys.argv[1]
    res = []
    for slug, f, kind, title, sub, intro in TOPICS:
        p = os.path.join(src, f)
        if f.endswith('.md'):
            i, body = from_md(p)
            intro = intro or i
        else:
            body = from_json(p)
        res.append({'slug': slug, 'kind': kind, 'title': title, 'sub': sub, 'intro': intro or '', 'body': body})
    extra = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'topics_extra.json')
    if os.path.exists(extra):  # topics written here, not from the Xiaohongshu repo
        ex = {t['slug']: t for t in json.load(open(extra, encoding='utf8'))}  # long versions win over the imported ones
        res = [ex.pop(r['slug'], r) for r in res] + list(ex.values())
    dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'topics.json')
    json.dump(res, open(dst, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('%d topics -> %s' % (len(res), dst))


if __name__ == '__main__':
    main()
