"""Riso style cover illustrations for the topic features: python3 tools/covers_gen.py writes tools/covers/<slug>.svg"""
import math, os, random
PK, BL, YE, INK, PA = '#FF48B0', '#0078BF', '#FFE800', '#141414', '#F7F3EC'
DEFS = ('<defs><filter id="gr" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" stitchTiles="stitch"/>'
        '<feColorMatrix values="0 0 0 0 0.1  0 0 0 0 0.08  0 0 0 0 0.1  0 0 0 0.55 -0.12"/></filter>'
        '<pattern id="ht" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="3.5" cy="3.5" r="1.6" fill="#0078BF"/></pattern>'
        '<pattern id="htp" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-20)"><circle cx="3" cy="3" r="1.3" fill="#FF48B0"/></pattern>'
        '<pattern id="hty" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.5" fill="#FFE800"/></pattern></defs>')

def g(x, y, s, body, rot=0):
    return '<g transform="translate(%g %g) rotate(%g) scale(%g)">%s</g>' % (x, y, rot, s, body)

# every motif is drawn around (0,0), roughly 200 units tall
def cup(c=BL, c2=PK):
    return ('<path d="M-70 -40 H70 L55 90 Q50 110 30 110 H-30 Q-50 110 -55 90Z" fill="%s"/>'
            '<path d="M68 -10 Q115 -10 110 30 Q105 65 58 60" fill="none" stroke="%s" stroke-width="14"/>'
            '<ellipse cx="0" cy="-40" rx="70" ry="16" fill="%s"/><path d="M-10 -40 q20 -6 30 4 q-14 10 -30 -4z" fill="%s"/>'
            '<path d="M-20 -70 q-15 -25 5 -50 M15 -75 q-15 -25 5 -50" fill="none" stroke="%s" stroke-width="6" stroke-linecap="round"/>') % (c, c, c2, PA, c2)
def beer(c=YE, c2=BL):
    return ('<path d="M-55 -80 H55 L45 110 H-45Z" fill="%s"/><path d="M-62 -80 q10 -40 40 -25 q20 -35 50 -5 q30 -10 30 30Z" fill="%s" style="mix-blend-mode:normal"/>'
            '<path d="M-62 -80 q10 -40 40 -25 q20 -35 50 -5 q30 -10 30 30Z" fill="none" stroke="%s" stroke-width="4"/>'
            '<g fill="%s">%s</g>') % (c, PA, c2, c2, ''.join('<circle cx="%d" cy="%d" r="5"/>' % (x, y) for x, y in [(-20, 20), (10, 60), (25, -10), (-30, 80)]))
def wine(c=PK, c2=BL):
    return ('<path d="M-45 -110 H45 Q55 -20 0 10 Q-55 -20 -45 -110Z" fill="none" stroke="%s" stroke-width="6"/>'
            '<path d="M-49 -60 H49 Q45 -10 0 10 Q-45 -10 -49 -60Z" fill="%s"/>'
            '<rect x="-4" y="10" width="8" height="90" fill="%s"/><ellipse cx="0" cy="102" rx="45" ry="10" fill="%s"/>') % (c2, c, c2, c2)
def cocktail(c=PK, c2=YE):
    return ('<path d="M-90 -80 H90 L0 20Z" fill="%s"/><rect x="-4" y="20" width="8" height="85" fill="%s"/><ellipse cx="0" cy="105" rx="50" ry="10" fill="%s"/>'
            '<circle cx="55" cy="-85" r="28" fill="%s"/><path d="M55 -113 V-57 M27 -85 H83" stroke="%s" stroke-width="3"/>'
            '<line x1="-60" y1="-130" x2="20" y2="-10" stroke="%s" stroke-width="5"/><circle cx="-10" cy="-50" r="10" fill="%s"/>') % (c, BL, BL, c2, PK, INK, BL)
def bowl(c=BL, c2=PK):
    return ('<path d="M-110 -10 H110 Q105 90 0 100 Q-105 90 -110 -10Z" fill="%s"/>'
            '<path d="M-90 -10 q20 -40 45 -10 q20 -45 50 -5 q25 -40 55 0" fill="none" stroke="%s" stroke-width="8"/>'
            '<circle cx="-40" cy="-25" r="22" fill="%s"/><circle cx="-40" cy="-25" r="9" fill="%s"/>'
            '<line x1="20" y1="-140" x2="90" y2="-10" stroke="%s" stroke-width="7"/><line x1="45" y1="-150" x2="100" y2="-15" stroke="%s" stroke-width="7"/>'
            '<path d="M-60 40 h120" stroke="%s" stroke-width="5" stroke-dasharray="10 10"/>') % (c, YE, PA, YE, INK, INK, PA)
def sushi(c=PK, c2=BL):
    return ('<rect x="-100" y="-10" width="200" height="70" rx="35" fill="%s" style="mix-blend-mode:normal"/><rect x="-100" y="-10" width="200" height="70" rx="35" fill="url(#hty)"/>'
            '<path d="M-110 -10 Q-60 -70 0 -60 Q60 -70 110 -10 Q60 10 0 5 Q-60 10 -110 -10Z" fill="%s"/>'
            '<g stroke="%s" stroke-width="6" opacity=".8"><path d="M-70 -40 q20 15 10 35"/><path d="M-25 -55 q20 15 10 40"/><path d="M20 -55 q20 15 10 40"/><path d="M65 -42 q20 15 10 35"/></g>'
            '<rect x="-14" y="-62" width="28" height="122" fill="%s"/>') % (PA, c, PA, INK)
def steak(c=PK, c2=BL):
    return ('<path d="M-120 -30 Q-110 -90 -20 -85 Q60 -95 110 -40 Q130 20 90 60 Q20 100 -60 80 Q-130 60 -120 -30Z" fill="%s"/>'
            '<path d="M-10 -85 L10 80 M-10 -10 L90 -40" stroke="%s" stroke-width="16" stroke-linecap="round" style="mix-blend-mode:normal"/>'
            '<g stroke="%s" stroke-width="6">%s</g>') % (c, PA, c2, ''.join('<line x1="%d" y1="-60" x2="%d" y2="60"/>' % (x, x + 40) for x in (-90, -60, 30, 60)))
def mango(c=YE, c2=PK):
    return ('<path d="M-60 -90 Q60 -130 100 -10 Q120 90 20 110 Q-90 120 -100 20 Q-110 -60 -60 -90Z" fill="%s"/>'
            '<path d="M-60 -90 Q60 -130 100 -10 Q30 30 -30 -10 Q-70 -40 -60 -90Z" fill="%s" opacity=".8"/>'
            '<path d="M-40 -95 q-10 -40 20 -55" fill="none" stroke="%s" stroke-width="8"/><path d="M-30 -140 q50 -20 70 10 q-40 15 -70 -10z" fill="%s"/>') % (c, c2, INK, BL)
def flower_tree(c=BL, c2=PK):
    blobs = ''.join('<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (x, y, r, c2) for x, y, r in [(-70, -60, 55), (0, -95, 60), (70, -55, 55), (-35, -20, 45), (40, -15, 45)])
    dots = ''.join('<circle cx="%d" cy="%d" r="5" fill="%s"/>' % (random.randint(-110, 110), random.randint(-140, 10), c) for _ in range(30))
    return '<path d="M-8 110 L-4 -10 L-40 -50 M-4 -10 L30 -60" stroke="%s" stroke-width="16" fill="none" stroke-linecap="round"/>%s%s' % (INK, blobs, dots)
def cherries(c=PK):
    return ('<path d="M0 -110 Q-10 -40 -45 30 M0 -110 Q20 -40 45 40" fill="none" stroke="%s" stroke-width="7"/><path d="M0 -110 q30 -30 60 -10 q-35 10 -60 10z" fill="%s"/>'
            '<circle cx="-48" cy="55" r="40" fill="%s"/><circle cx="48" cy="65" r="40" fill="%s"/><circle cx="-60" cy="42" r="10" fill="%s" style="mix-blend-mode:normal"/>') % (INK, BL, c, c, PA)
def houses(c=BL, c2=PK):
    out = ''
    for i, (w, h, col) in enumerate([(70, 160, c), (70, 190, c2), (70, 170, YE), (70, 200, c)]):
        x = -140 + i * 70
        out += '<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/><path d="M%d %d l35 -35 l35 35z" fill="%s"/>' % (x, 100 - h, w, h, col, x, 100 - h, col)
        for j in range(2):
            out += '<rect x="%d" y="%d" width="20" height="30" fill="%s" style="mix-blend-mode:normal"/>' % (x + 25, 100 - h + 30 + j * 60, PA)
        out += '<path d="M%d %d h70" stroke="%s" stroke-width="5" stroke-dasharray="6 6"/>' % (x, 100 - h + 75, INK)
    return out
def waves(c=BL):
    return ''.join('<path d="M-300 %d q37 -25 75 0 t75 0 t75 0 t75 0 t75 0 t75 0 t75 0 t75 0" fill="none" stroke="%s" stroke-width="7"/>' % (y, c) for y in (0, 30, 60))
def umbrella(c=PK, c2=PA):
    segs = ''.join('<path d="M0 -100 L%d 0 Q%d -20 %d 0Z" fill="%s"/>' % (x, x + 25, x + 50, c if i % 2 == 0 else c2) for i, x in enumerate(range(-125, 125, 50)))
    return '<path d="M-125 0 Q-125 -100 0 -100 Q125 -100 125 0Z" fill="%s"/>%s<line x1="0" y1="-100" x2="10" y2="120" stroke="%s" stroke-width="6"/>' % (c2, segs, INK)
def moon(c=YE):
    return '<circle cx="0" cy="0" r="90" fill="%s"/><circle cx="40" cy="-25" r="80" fill="%s" style="mix-blend-mode:normal"/>' % (c, BL)
def star(c=YE, r=40):
    pts = ' '.join('%.1f,%.1f' % ((r if k % 2 == 0 else r * .45) * math.cos(math.pi * k / 5 - math.pi / 2), (r if k % 2 == 0 else r * .45) * math.sin(math.pi * k / 5 - math.pi / 2)) for k in range(10))
    return '<polygon points="%s" fill="%s"/>' % (pts, c)
def toque(c=PA, c2=BL):
    return ('<path d="M-70 60 V0 Q-120 -20 -90 -70 Q-70 -110 -30 -90 Q-10 -140 35 -110 Q80 -130 95 -80 Q125 -40 70 0 V60Z" fill="%s" stroke="%s" stroke-width="6"/>'
            '<rect x="-72" y="40" width="144" height="35" fill="%s"/>') % (c, c2, c2)
def lantern(c=PK, c2=YE):
    return ('<line x1="0" y1="-150" x2="0" y2="-100" stroke="%s" stroke-width="5"/><ellipse cx="0" cy="0" rx="85" ry="100" fill="%s"/>'
            '<path d="M-40 -95 Q-70 0 -40 95 M40 -95 Q70 0 40 95 M0 -100 V100" fill="none" stroke="%s" stroke-width="5"/>'
            '<rect x="-35" y="-112" width="70" height="20" fill="%s"/><rect x="-35" y="92" width="70" height="20" fill="%s"/><path d="M-15 112 v50 M0 112 v60 M15 112 v50" stroke="%s" stroke-width="4"/>') % (INK, c, c2, c2, c2, c2)
def book(c=BL, c2=PK):
    return ('<path d="M0 -60 Q-60 -90 -130 -70 V80 Q-60 60 0 90Z" fill="%s"/><path d="M0 -60 Q60 -90 130 -70 V80 Q60 60 0 90Z" fill="%s"/>'
            '<g stroke="%s" stroke-width="4">%s</g>') % (c, c2, PA, ''.join('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (s * 25, y, s * 105, y - 10) for s in (-1, 1) for y in (-30, 0, 30)))
def bag(c=PK, c2=BL):
    return '<path d="M-80 -40 H80 L95 110 H-95Z" fill="%s"/><path d="M-40 -40 Q-40 -110 0 -110 Q40 -110 40 -40" fill="none" stroke="%s" stroke-width="10"/><rect x="-30" y="10" width="60" height="40" fill="%s"/>' % (c, c2, c2)
def lattice(c=BL):
    out = '<rect x="-120" y="-90" width="240" height="180" fill="%s"/>' % c
    out += ''.join('<line x1="%d" y1="-90" x2="%d" y2="90" stroke="%s" stroke-width="6"/>' % (x, x + 60, PA) for x in range(-150, 150, 40))
    out += ''.join('<line x1="%d" y1="-90" x2="%d" y2="90" stroke="%s" stroke-width="6"/>' % (x + 60, x, PA) for x in range(-150, 150, 40))
    return '<clipPath id="lc"><rect x="-120" y="-90" width="240" height="180"/></clipPath><g clip-path="url(#lc)">%s</g>' % out
def croissant(c=YE, c2=PK):
    return ('<path d="M-120 30 Q-110 -60 0 -70 Q110 -60 120 30 Q90 0 60 20 Q30 -10 0 15 Q-30 -10 -60 20 Q-90 0 -120 30Z" fill="%s"/>'
            '<g stroke="%s" stroke-width="5" fill="none"><path d="M-60 20 Q-55 -30 -30 -55"/><path d="M0 15 Q0 -40 10 -68"/><path d="M60 20 Q55 -30 35 -58"/></g>') % (c, c2)
def pizza(c=YE, c2=PK):
    return ('<path d="M0 120 L-90 -80 Q0 -120 90 -80Z" fill="%s"/><path d="M-90 -80 Q0 -120 90 -80 L80 -60 Q0 -95 -80 -60Z" fill="%s"/>'
            '<g fill="%s"><circle cx="-20" cy="-30" r="16"/><circle cx="25" cy="0" r="14"/><circle cx="-5" cy="50" r="12"/></g>') % (c, BL, c2)
def bridge(c=PA):
    return ('<path d="M-300 60 Q0 -120 300 60" fill="none" stroke="%s" stroke-width="16"/><path d="M-300 100 Q0 -40 300 100" fill="none" stroke="%s" stroke-width="6"/>'
            '<rect x="-310" y="96" width="620" height="12" fill="%s"/>') % (c, c, c)
def sails(c=PA, c2=PK):
    return ('<g fill="%s" stroke="%s" stroke-width="4" style="mix-blend-mode:normal"><path d="M-100 80 Q-70 -20 0 -30 Q-30 20 -10 80Z"/><path d="M-20 80 Q20 -10 90 -20 Q60 30 80 80Z"/><path d="M60 80 Q95 15 150 10 Q130 50 150 80Z"/></g>') % (c, c2)
def plate(c=PA, c2=BL):
    return ('<circle r="120" fill="%s" stroke="%s" stroke-width="6" style="mix-blend-mode:normal"/><circle r="85" fill="none" stroke="%s" stroke-width="3"/>'
            '<path d="M-160 -80 V80 M-175 -80 V-30 Q-160 -15 -145 -30 V-80" fill="none" stroke="%s" stroke-width="7"/><path d="M160 -80 Q185 0 160 20 V80" fill="none" stroke="%s" stroke-width="7"/>') % (c, c2, c2, INK, INK)
def egg(c=YE):
    return '<path d="M-110 0 Q-120 -80 -40 -90 Q20 -120 80 -70 Q130 -20 100 50 Q60 110 -20 90 Q-110 80 -110 0Z" fill="%s" style="mix-blend-mode:normal"/><circle cx="0" cy="0" r="45" fill="%s"/>' % (PA, c)
def ticket(c=PK):
    return '<path d="M-120 -60 H120 V-20 Q100 0 120 20 V60 H-120 V20 Q-100 0 -120 -20Z" fill="%s"/><path d="M-60 -60 V60" stroke="%s" stroke-width="4" stroke-dasharray="8 8"/>' % (c, PA)
def sun(c=YE):
    return '<circle r="150" fill="%s"/><circle r="150" fill="url(#htp)" opacity=".35"/>' % c

def svg(parts, bg=PA, base=None):
    base = base or ''
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 760" preserveAspectRatio="xMidYMid slice">%s<rect width="600" height="760" fill="%s"/>'
            '<g style="mix-blend-mode:multiply">%s%s</g><rect width="600" height="760" filter="url(#gr)" opacity=".55"/></svg>') % (DEFS, bg, base, ''.join(parts))

GROUND = '<ellipse cx="300" cy="690" rx="360" ry="120" fill="url(#ht)" opacity=".7"/>'
SEA = '<rect y="520" width="600" height="240" fill="%s"/>' % BL
NIGHT = '<rect width="600" height="760" fill="%s" opacity=".92"/>' % BL

C = {
 'view-restaurants': (SEA, [g(400, 230, 1, sun()), g(300, 470, 1.1, bridge()), g(330, 560, 1, sails()), g(150, 640, .7, wine(YE))]),
 'beach-brunch': (SEA, [g(420, 220, .9, sun()), g(220, 420, 1.2, umbrella()), g(420, 600, .8, egg()), g(150, 640, .6, cup(PK, YE))]),
 'hardest-bookings': (GROUND, [g(300, 330, 1.3, plate()), g(450, 170, .8, star(YE, 60)), g(170, 600, .9, ticket())]),
 'omakase-prices': (GROUND, [g(380, 220, .8, sun(PK)), g(300, 440, 1.5, sushi()), g(170, 640, .7, sushi(YE))]),
 'steakhouse-prices': (GROUND, [g(420, 200, .7, sun()), g(290, 430, 1.4, steak())]),
 'hats-under-50': (GROUND, [g(300, 300, 1.4, toque()), g(160, 600, .8, bowl()), g(440, 610, .8, pizza())]),
 'late-night': (NIGHT, [g(420, 220, 1, moon()), g(230, 520, 1.2, beer(YE, PK)), g(120, 180, .5, star()), g(500, 470, .4, star(PK))]),
 'michelin-chefs': (GROUND, [g(300, 320, 1.5, toque(PA, PK)), g(150, 150, .7, star(YE, 50)), g(460, 140, .5, star(BL, 50)), g(300, 620, .9, plate(PA, PK))]),
 'gfg-awards': (GROUND, [g(300, 360, 1.4, toque()), g(130, 180, .8, star(PK, 50)), g(470, 180, .8, star(YE, 50)), g(300, 120, .6, star(BL, 50))]),
 'mango-desserts': ('', [g(400, 220, .9, sun(PK)), g(280, 450, 1.6, mango())]),
 'coffee-quadrant': (GROUND, [g(180, 280, .9, cup(BL, PK)), g(420, 320, .9, cup(PK, YE)), g(180, 560, .9, cup(YE, BL)), g(420, 600, .9, cup(BL, YE))]),
 'marrickville-coffee': (GROUND, [g(300, 220, .9, sun()), g(260, 470, 1.6, cup()), g(470, 620, .6, croissant())]),
 'marrickville-beer': (GROUND, [g(200, 420, 1.4, beer()), g(430, 450, 1.2, beer(PK, BL)), g(300, 160, .5, star(BL, 60))]),
 'chinese-cocktails': ('', [g(420, 200, .8, sun(YE)), g(270, 430, 1.6, cocktail()), g(470, 620, .5, flower_tree(BL, PK))]),
 'jacaranda': (GROUND, [g(300, 380, 1.9, flower_tree(BL, '#8B5CF6')), g(470, 150, .6, sun(YE))]),
 'fruit-calendar': ('', [g(170, 250, 1, mango()), g(430, 300, 1, cherries()), g(300, 560, 1, sun(YE)), g(300, 560, .5, cherries(BL))]),
 'chinatown-history': (GROUND, [g(180, 330, 1.2, lantern()), g(430, 280, .9, lantern(BL, PK)), g(300, 600, .9, houses())]),
 'area-concord': (SEA, [g(420, 190, .8, sun()), g(270, 430, 1.1, houses()), g(470, 620, .6, pizza())]),
 'area-fivedock': (GROUND, [g(400, 200, .8, sun(PK)), g(280, 440, 1.5, pizza()), g(470, 610, .6, cup(BL, YE))]),
 'area-ashfield': (GROUND, [g(180, 280, 1.1, lantern()), g(400, 480, 1.3, bowl())]),
 'area-leichhardt': (GROUND, [g(300, 330, 1.2, houses(PK, YE)), g(170, 610, .7, cup()), g(430, 610, .7, pizza())]),
 'area-marrickville': (GROUND, [g(160, 260, .9, bowl()), g(430, 300, .9, beer()), g(300, 560, 1, houses(BL, PK))]),
 'area-mosman': (SEA, [g(430, 190, .9, sun()), g(250, 430, 1.3, umbrella(PK, YE)), g(450, 620, .6, wine(PK, INK))]),
 'area-lanecove': (GROUND, [g(220, 340, 1.4, flower_tree(BL, '#2fa36b')), g(450, 560, .8, cup(PK, YE))]),
 'revamped-pubs': (GROUND, [g(300, 280, 1.2, houses(BL, PK)), g(200, 600, .8, beer()), g(420, 600, .8, beer(PK, BL))]),
 'summer-lasagne': (GROUND, [g(420, 200, .8, sun()), g(290, 460, 1.5, plate(PA, PK)), g(290, 460, .8, '<rect x="-80" y="-60" width="160" height="120" fill="%s"/><g stroke="%s" stroke-width="10">%s</g>' % (PK, YE, ''.join('<line x1="-80" y1="%d" x2="80" y2="%d"/>' % (y, y) for y in (-30, 0, 30))))]),
 'new-stores-spring': (GROUND, [g(220, 380, 1.3, bag()), g(420, 470, 1.1, bag(YE, PK)), g(430, 170, .6, sun(BL))]),
 'art-books-2026': (GROUND, [g(300, 400, 1.6, book()), g(430, 170, .7, sun())]),
 'powerhouse-parramatta': (GROUND, [g(300, 380, 1.5, lattice()), g(150, 160, .6, sun(PK))]),
}

def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'covers')
    for slug, (base, parts) in C.items():
        random.seed(slug)
        open(os.path.join(out, slug + '.svg'), 'w').write(svg(parts, base=base))
    print('%d covers' % len(C))

if __name__ == '__main__':
    main()


# ---------- spot illustrations for each venue ----------
def fish(c=BL, c2=PK):
    return ('<path d="M-110 0 Q-40 -70 60 -20 L110 -60 L100 0 L110 60 L60 20 Q-40 70 -110 0Z" fill="%s"/>'
            '<circle cx="-60" cy="-10" r="9" fill="%s" style="mix-blend-mode:normal"/><path d="M-20 -30 q15 30 0 60 M10 -30 q15 30 0 60" fill="none" stroke="%s" stroke-width="5"/>') % (c, PA, c2)
def burst(c=PK):
    return ''.join('<line x1="%.0f" y1="%.0f" x2="%.0f" y2="%.0f" stroke="%s" stroke-width="9" stroke-linecap="round"/>' % (30 * math.cos(a), 30 * math.sin(a), 110 * math.cos(a), 110 * math.sin(a), c) for a in [k * math.pi / 8 for k in range(16)]) + '<circle r="18" fill="%s"/>' % c
def dumpling(c=PA, c2=BL):
    return ('<path d="M-110 30 Q-100 -70 0 -75 Q100 -70 110 30 Q0 60 -110 30Z" fill="%s" stroke="%s" stroke-width="6" style="mix-blend-mode:normal"/>'
            '<path d="M-60 -50 q10 25 0 50 M-20 -70 q10 30 0 60 M20 -70 q10 30 0 60 M60 -50 q10 25 0 50" fill="none" stroke="%s" stroke-width="5"/>') % (c, c2, c2)
def cake(c=PK, c2=YE):
    return ('<rect x="-100" y="-20" width="200" height="110" fill="%s"/><path d="M-100 -20 Q-75 20 -50 -20 Q-25 20 0 -20 Q25 20 50 -20 Q75 20 100 -20 V-50 H-100Z" fill="%s"/>'
            '<circle cx="0" cy="-80" r="24" fill="%s"/>') % (c2, c, PK)
def ham(c=PK, c2=YE):
    return ('<path d="M-90 60 C-120 -10 -40 -100 40 -90 C110 -80 120 0 70 40 C20 80 -50 110 -90 60Z" fill="%s"/>'
            '<g stroke="%s" stroke-width="6">%s</g><path d="M-80 55 L-130 110" stroke="%s" stroke-width="26" stroke-linecap="round"/>') % (
            c, BL, ''.join('<line x1="%d" y1="-90" x2="%d" y2="90"/><line x1="%d" y1="-90" x2="%d" y2="90"/>' % (x, x + 80, x + 80, x) for x in (-100, -50, 0)), c2)
def pin(c=PK):
    return '<path d="M0 110 Q-90 0 -80 -40 Q-70 -110 0 -110 Q70 -110 80 -40 Q90 0 0 110Z" fill="%s"/><circle cx="0" cy="-40" r="32" fill="%s" style="mix-blend-mode:normal"/>' % (c, PA)

SPOT = [  # keyword regex, motif
 (r'寿司|omakase|日料|居酒屋|刺身|鱼生', lambda a, b: sushi(a, b)), (r'牛排|烤肉|steak|炭火|烧肉', lambda a, b: steak(a, b)),
 (r'火腿|肉铺|butcher|meat|smokehouse', lambda a, b: ham(a, YE)), (r'生蚝|海鲜|鱼|seafood|oyster|fish', lambda a, b: fish(a, b)),
 (r'咖啡|coffee|cafe|烘焙商|烘豆', lambda a, b: cup(a, b)), (r'精酿|啤酒|brew|pub|酒馆|hotel', lambda a, b: beer(YE if a != YE else PK, b)),
 (r'鸡尾酒|cocktail|酒吧|bar|特调|金酒|gin', lambda a, b: cocktail(a, b)), (r'葡萄酒|wine|侍酒', lambda a, b: wine(a, b)),
 (r'披萨|pizza|意大利|意面|千层面|pasta|osteria|trattoria', lambda a, b: pizza(YE, a)), (r'饺|点心|上海|小笼|dumpling|早茶', lambda a, b: dumpling(PA, a)),
 (r'面|粉|拉面|越南|泰|马来|叻沙|pho|ramen|noodle|汤', lambda a, b: bowl(a, b)), (r'芒果|mango', lambda a, b: mango(YE, a)),
 (r'冰淇淋|gelato|甜品|蛋糕|甜点|雪冰|cake', lambda a, b: cake(a, YE)), (r'面包|可颂|烘焙|bakery|croissant|酥', lambda a, b: croissant(YE, a)),
 (r'烟花|看点|lawn|park|reserve|point|cove|quay', lambda a, b: burst(a)), (r'蓝花楹|花园|植物园|jacaranda|garden', lambda a, b: flower_tree(BL, '#8B5CF6')),
 (r'书|book', lambda a, b: book(a, b)), (r'店|store|服装|包|二手|潮牌', lambda a, b: bag(a, b)),
 (r'市集|夜市|market', lambda a, b: lantern(a, YE)), (r'展|美术馆|museum|gallery|艺术', lambda a, b: lattice(BL)),
 (r'音乐|演出|颂歌|芭蕾|concert|歌剧', lambda a, b: star(a, 90)), (r'帆船|游艇|yacht', lambda a, b: sails(PA, a)),
]
PAIRS = [(PK, BL), (BL, PK), (YE, BL), (PK, YE), (BL, YE)]

def spot(name, text, uid, hint=''):
    import re as _re, hashlib
    h = int(hashlib.md5(name.encode()).hexdigest(), 16)
    a, b = PAIRS[h % len(PAIRS)]
    body = None
    for rx, fn in SPOT:
        if _re.search(rx, name + ' ' + text, _re.I):
            body = fn(a, b)
            break
    if body is None:
        for rx, fn in SPOT:
            if hint and _re.search(rx, hint, _re.I):
                body = fn(a, b)
                break
    if body is None:
        body = plate(PA, a)
    rot = (h >> 5) % 21 - 10
    bgc = [YE, PK, BL][(h >> 9) % 3]
    body = body.replace('id="lc"', 'id="lc%s"' % uid).replace('url(#lc)', 'url(#lc%s)' % uid)
    return ('<svg viewBox="-150 -150 300 300" aria-hidden="true"><circle cx="%d" cy="%d" r="120" fill="%s" opacity=".35"/><g style="mix-blend-mode:multiply" transform="rotate(%d) scale(.92)">%s</g></svg>') % (
        (h >> 3) % 60 - 30, (h >> 7) % 60 - 30, bgc, rot, body)
