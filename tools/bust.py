"""Add ?v=<content hash> to every /eat/*.js include so browsers pick up new versions right away."""
import glob, hashlib, os, re, sys
repo = sys.argv[1] if len(sys.argv) > 1 else '.'
H = {}
def ver(name):
    if name not in H:
        p = os.path.join(repo, 'eat', name)
        H[name] = hashlib.md5(open(p, 'rb').read()).hexdigest()[:8] if os.path.exists(p) else None
    return H[name]
RX = re.compile(r'(src=["\'])/eat/([a-z0-9\-]+\.js)(?:\?v=[0-9a-f]+)?(["\'])')
n = 0
for f in glob.glob(os.path.join(repo, 'eat/**/*.html'), recursive=True):
    s = open(f, encoding='utf8').read()
    t = RX.sub(lambda m: m.group(1) + '/eat/' + m.group(2) + ('?v=' + ver(m.group(2)) if ver(m.group(2)) else '') + m.group(3), s)
    if t != s:
        open(f, 'w', encoding='utf8').write(t); n += 1
print('cache bust: %d pages updated' % n)
