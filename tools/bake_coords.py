"""Write Google's real coordinates (from the place function) into the master list, so the map
does not move pins after it has loaded. Same rule as the page: only when within ~3 km of the sketch spot.
Run: python3 tools/bake_coords.py .   (then tools/sync_data.py .)"""
import json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sync_data import locate, dump

repo = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(repo, 'eat/app/index.html')
req = urllib.request.Request('https://hmipkgllqnyvabcntipb.supabase.co/functions/v1/place', data=b'{"op":"coords"}',
                            headers={'content-type': 'application/json'})
rows = json.load(urllib.request.urlopen(req, timeout=60))
s = open(p, encoding='utf8').read()
start, end, D = locate(s, 'D')
by = {d['id']: d for d in D}
moved = 0
for pid, lat, lon in rows:
    d = by.get(pid)
    if not d or not d.get('xy'):
        continue
    x, y = (lon - 150.93) * 1000 / .38, (-33.69 - lat) * 1140.7 / .36
    if ((x - d['xy'][0]) ** 2 + (y - d['xy'][1]) ** 2) ** .5 < 85 and (abs(x - d['xy'][0]) > .05 or abs(y - d['xy'][1]) > .05):
        d['xy'] = [round(x, 1), round(y, 1)]
        moved += 1
open(p, 'w', encoding='utf8').write(s[:start] + dump(D) + s[end:])
print('coords: %d from Google, %d pins moved to their real spot' % (len(rows), moved))
