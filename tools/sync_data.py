#!/usr/bin/env python3
"""Build the public site data from the private master list.

Usage: python3 sync_data.py <repo_dir> --master <eat-data>/shops.json [--check]
  --check  only report differences, write nothing.

The master (every place, every field) lives in the private repo 332nai/eat-data.
The public site only carries the newest FREE_N places (the free tier); Pro users
download the rest from the Supabase function "pro", which serves full.json from
the private repo. This script writes:
  private repo: full.json (master plus region tags)
  public repo:  the D copies in the pages (free places only), eat/data.json (free),
                eat/meta.json (counts)
Every page wraps its copy as EAT_D('<kind>', [...]) so eat/pro.js can swap in the
full list on devices that have unlocked Pro.

Also makes sure every row in the master has a unique numeric `id`
(photos are keyed by it). Rows without one get max+1, oldest first.
"""
import json, sys, os, re

HOME_FIELDS = ['id', 'n', 'a', 't', 'r', 'p', 'd', 'i', 'dt', 'ne', 'xy']
GAME_FIELDS = ['n', 't', 'a', 'p', 'r', 'd']
ADMIN_FIELDS = ['id', 'n', 'ne', 'a', 't', 'r', 'dt']
GAME_RATINGS = {'5', '4', '3'}
FREE_N = 100
APP_FIELDS = None  # the map page keeps every field
TARGETS = [  # (path, variable name, fields, filter, short address)
    ('eat/app/index.html', 'D', APP_FIELDS, None, False),
    ('eat/index.html', 'D', HOME_FIELDS, None, False),
    ('eat/cut/index.html', 'D', GAME_FIELDS, GAME_RATINGS, True),
    ('eat/admin/index.html', 'D', ADMIN_FIELDS, None, False),
]
dec = json.JSONDecoder()


def locate(text, var):
    """Return (start, end, value) of the JSON array assigned to `const var=`."""
    import re as _re
    m = _re.search(r"const %s=EAT_D\('\w+',\[" % var, text)
    if m:
        start = m.end() - 1
        val, end = dec.raw_decode(text, start)
        return start, end, val
    for pre in ('const %s=[' % var, 'const %s = [' % var, 'let %s=[' % var, 'var %s=[' % var):
        k = text.find(pre)
        if k >= 0:
            start = k + len(pre) - 1
            val, end = dec.raw_decode(text, start)
            return start, end, val
    raise SystemExit('cannot find %s' % var)


def dump(rows):
    return json.dumps(rows, ensure_ascii=False)


def ensure_ids(D):
    """Give rows without an id the next free number, oldest first. Returns count added."""
    ids = [d['id'] for d in D if 'id' in d]
    if len(ids) != len(set(ids)):
        dup = sorted({i for i in ids if ids.count(i) > 1})
        raise SystemExit('duplicate ids: %s' % dup)
    nxt = max(ids, default=0) + 1
    missing = [d for d in D if 'id' not in d]
    missing.sort(key=lambda d: d.get('dt') or '')  # oldest first, stable
    for d in missing:
        d['id'] = nxt
        nxt += 1
    for k, d in enumerate(D):  # keep id as the first key
        if list(d.keys())[0] != 'id':
            D[k] = {'id': d['id'], **{x: y for x, y in d.items() if x != 'id'}}
    return len(missing)


def free_set(D):
    """The free tier: the newest FREE_N places by review date (ties: higher id first)."""
    return sorted(D, key=lambda d: (d.get('dt') or '', d['id']), reverse=True)[:FREE_N]


KIND = {'eat/app/index.html': 'app', 'eat/index.html': 'home', 'eat/cut/index.html': 'cut', 'eat/admin/index.html': 'admin'}


def main():
    repo = sys.argv[1]
    check = '--check' in sys.argv
    if '--master' not in sys.argv:
        raise SystemExit('usage: sync_data.py <repo> --master <eat-data>/shops.json [--check]')
    mp = sys.argv[sys.argv.index('--master') + 1]
    D = json.load(open(mp, encoding='utf8'))
    added = ensure_ids(D)
    print('master: %d rows, %d new ids' % (len(D), added))
    bad = 0
    if added:
        bad += 1
        if not check:
            open(mp, 'w', encoding='utf8').write(json.dumps(D, ensure_ascii=False, indent=0))
    ALL = D
    order_free = free_set(D)
    free_ids = {d['id'] for d in order_free}
    D = [d for d in ALL if d['id'] in free_ids]  # keep master order
    for path, var, fields, flt, short in TARGETS:
        fp = os.path.join(repo, path)
        if not os.path.exists(fp):
            print('%-22s missing, skipped' % path)
            continue
        text = open(fp, encoding='utf8').read()
        s, e, old = locate(text, var)
        # keep the field order the copy already uses, new fields go at the end
        if fields is None:
            new = [dict(d) for d in D]
        else:
            order = list(old[0].keys()) if old else fields
            order = [f for f in order if f in fields] + [f for f in fields if f not in order]
            new = [{f: d[f] for f in order if f in d} for d in D if flt is None or d['r'] in flt]
        if short:  # game pages show a short area: text before first bracket or comma
            for x in new:
                x['a'] = re.split(r'[（(,，]', x['a'])[0].strip()
        same = new == old
        print('%-22s %-3s %4d -> %4d  %s' % (path, var, len(old), len(new), 'ok' if same else 'CHANGED'))
        if not same:
            bad += 1
            on = {x['n'] for x in old}; nn = {x['n'] for x in new}
            if on - nn: print('   removed:', sorted(on - nn)[:20])
            if nn - on: print('   added:  ', sorted(nn - on)[:20])
        wrapped = 'EAT_D(' in text[max(0, s - 30):s]
        if not wrapped:
            bad += 1
            print('   wrapping as EAT_D(%r, ...)' % KIND[path])
        if (not same or not wrapped) and not check:
            if wrapped:
                text = text[:s] + dump(new) + text[e:]
            else:  # 'const D=[...]' -> 'const D=EAT_D('kind',[...])'
                k = text.rfind('const %s=' % var, 0, s)
                text = text[:k] + "const %s=EAT_D('%s'," % (var, KIND[path]) + dump(new) + ')' + text[e:]
            open(fp, 'w', encoding='utf8').write(text)
    # public data file for the AI advisor (Supabase function reads it)
    DATA_FIELDS = ['id', 'n', 'ne', 'a', 'rg', 't', 'r', 'p', 'pe', 'd', 'i', 'dt', 'c', 'xy']
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import regions  # broad region per place, used by the AI advisor
    tagged_all = regions.tag([dict(d) for d in ALL])
    full = os.path.join(os.path.dirname(os.path.abspath(mp)), 'full.json')
    fj = json.dumps(tagged_all, ensure_ascii=False, separators=(',', ':'))
    oldf = open(full, encoding='utf8').read() if os.path.exists(full) else ''
    print('%-22s %-3s %4d rows   %s' % ('eat-data/full.json', '', len(ALL), 'ok' if oldf == fj else 'CHANGED'))
    if oldf != fj:
        bad += 1
        if not check:
            open(full, 'w', encoding='utf8').write(fj)
    tagged = [d for d in tagged_all if d['id'] in free_ids]
    dj = json.dumps([{f: d[f] for f in DATA_FIELDS if f in d and d[f] is not None} for d in tagged], ensure_ascii=False, separators=(',', ':'))
    dp = os.path.join(repo, 'eat/data.json')
    old = open(dp, encoding='utf8').read() if os.path.exists(dp) else ''
    print('%-22s %-3s %4d rows   %s' % ('eat/data.json', '', len(D), 'ok' if old == dj else 'CHANGED'))
    if old != dj:
        bad += 1
        if not check:
            open(dp, 'w', encoding='utf8').write(dj)
    meta = json.dumps({'total': len(ALL), 'free': len(D)}, separators=(',', ':'))
    mpth = os.path.join(repo, 'eat/meta.json')
    oldm = open(mpth, encoding='utf8').read() if os.path.exists(mpth) else ''
    print('%-22s %-3s %s   %s' % ('eat/meta.json', '', meta, 'ok' if oldm == meta else 'CHANGED'))
    if oldm != meta:
        bad += 1
        if not check:
            open(mpth, 'w', encoding='utf8').write(meta)
    if check and bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
