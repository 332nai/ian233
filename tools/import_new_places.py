"""Add the topic places (tools/new_places_*.py) to the master list in eat/app/index.html.
No rating (r is ''). Skips anything already in the list. Run: python3 tools/import_new_places.py . then tools/sync_data.py ."""
import hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new_places_1 import P1
from new_places_2 import P2
from new_places_3 import P3
from new_places_4 import P4, SUB
from sync_data import locate, dump

repo = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(repo, 'eat/app/index.html')
s = open(p, encoding='utf8').read()
start, end, D = locate(s, 'D')


def key(n):
    return re.sub(r'[\s\'’.&]+', '', re.split(r'[（(]', n)[0]).lower()


have = {}
for d in D:
    for n in (d['n'], d.get('ne') or ''):
        k = key(n)
        if len(k) >= 3:
            have[k] = d['id']
    for part in re.split(r'\s+', d['n']):  # "鑫平烧腊 Xin Ping BBQ" style
        pass


def known(n):
    ks = {key(n)} | {key(x) for x in re.split(r'(?<=[一-鿿])\s+(?=[A-Za-z])', n)}
    for k in ks:
        if k in have:
            return True
        if len(k) >= 6 and any(min(len(h), len(k)) >= 6 and (h.startswith(k) or k.startswith(h)) for h in have):
            return True
    return False


nxt = max(d['id'] for d in D) + 1
added, skipped, seen = [], [], set()
for n, sub, t, c, price, dish, intro in P1 + P2 + P3 + P4:
    if known(n) or key(n) in seen:
        skipped.append(n)
        continue
    seen.add(key(n))
    lat, lon = SUB[sub]
    h = int(hashlib.md5(n.encode()).hexdigest(), 16)
    lat += ((h % 1000) / 1000 - .5) * .006
    lon += (((h >> 12) % 1000) / 1000 - .5) * .008
    x, y = (lon - 150.93) * 1000 / .38, (-33.69 - lat) * 1140.7 / .36
    ne = re.search(r'[A-Za-z][A-Za-z0-9\'’&.\- ]+', n)
    row = {'id': nxt, 'n': n, 'a': sub, 't': t, 'r': '', 'p': price, 'pe': 1, 'd': dish, 'i': intro, 'dt': '2026-11-29',
           'ne': ne.group(0).strip() if ne else n, 'xy': [round(x, 1), round(y, 1)], 'c': c, 'src': 'topic'}
    D.append(row)
    added.append(n)
    nxt += 1

s = s[:start] + dump(D) + s[end:]
open(p, 'w', encoding='utf8').write(s)
print('added %d, already there %d: %s' % (len(added), len(skipped), ', '.join(skipped)))
