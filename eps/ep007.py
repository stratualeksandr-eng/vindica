"""Притча дня № 7 — «Кто к концу года богаче?»

A year at a night market under the app's sky. In the middle stands a stall: a striped awning, an oil lamp on a chain,
bread, a jug and pomegranates on its stone counter and a bronze bowl that takes the coins. Every month ten coins fall
in a beam of light onto a stone drum beside each of the two. Spend First (lapis) says «отложу, что останется», sends
all ten to the stall at once and at the end of the month looks into his amphora: «ничего не осталось…», «в следующем
месяце…». Save First (marble) first puts one coin of the ten into his own amphora («сначала — себе») and only then sends
the other nine to the stall («остальное — на жизнь»): his amphora, drawn cut open, fills with gold a coin a month.
In month 7 the turn: a black cloud, rain, ЧЁРНЫЙ ДЕНЬ, and no coins at all (+0). Save First takes one coin out of his
amphora and gets a loaf of bread («на чёрный день и копил»); Spend First finds his amphora empty and sits down in the
rain («ни монеты…»). The cloud passes and the months go on («вот разбогатею — отложу»); a cobweb grows in the empty
amphora. After month 12 («куда всё ушло?») Save First's amphora holds ten coins and glows, he gets a laurel wreath and
the night turns to dawn. The tablet: MAGNVM VECTIGAL EST PARSIMONIA, «Сначала отложи — / потом трать.»
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'engine')]  # allegory.py: next to this file or in ../engine
import allegory as A  # noqa: E402
import cairocffi as cairo  # noqa: E402

W = A.Words(
    ru=dict(t1='КТО К КОНЦУ ГОДА', t2='БОГАЧЕ?', month='МЕСЯЦ',
            spend='ТРАТЫ', save='СЕБЕ ПЕРВОМУ',
            rest='отложу, что останется', none='ничего не осталось…', next='в следующем месяце…',
            first='сначала — себе', life='остальное — на жизнь',
            black='ЧЁРНЫЙ ДЕНЬ', rainy='на чёрный день и копил', nocoin='ни монеты…',
            rich='вот разбогатею — отложу', where='куда всё ушло?',
            latx='Бережливость — большой доход. — Цицерон', m1='Сначала отложи —', m2='потом трать.'),
    ro=dict(t1='CINE E MAI BOGAT', t2='LA FINAL DE AN?', month='LUNA',
            spend='CHELTUIELILE', save='ÎNTÂI PENTRU TINE',
            rest='pun deoparte ce rămâne', none='n-a rămas nimic…', next='luna viitoare…',
            first='întâi pentru mine', life='restul — pentru trai',
            black='ZI NEAGRĂ', rainy='bani albi pentru zile negre', nocoin='niciun ban…',
            rich='când mă îmbogățesc, pun deoparte', where='unde s-a dus totul?',
            latx='Chibzuința e un mare venit. — Cicero', m1='Întâi pune deoparte —', m2='apoi cheltuiește.'),
    en=dict(t1='WHO ENDS THE YEAR', t2='RICHER?', month='MONTH',
            spend='SPEND FIRST', save='SAVE FIRST',
            rest='I’ll save what’s left', none='nothing left…', next='next month, then…',
            first='first, one for me', life='the rest is for living',
            black='RAINY DAY', rainy='saved for a rainy day', nocoin='not a coin…',
            rich='I’ll save once I’m rich', where='where did it all go?',
            latx='Thrift is a great income. — Cicero', m1='Save first —', m2='then spend.'),
)
LAT = 'MAGNVM VECTIGAL EST PARSIMONIA'
LAT1, LAT2 = 'MAGNVM VECTIGAL', 'EST PARSIMONIA'

G = 1606                                   # the ground
S = 1.3                                    # the figures' scale
HEROES = ((270, 'spend', A.BLUE), (810, 'save', A.MARBLE))   # the names below
PA, PX, PD = 100, 200, 330                 # Spend First's amphora, where he stands, the drum his coins fall on
VD, VX, VA = 750, 880, 980                 # Save First's drum, where he stands, his amphora
DW, DH = 96, 70                            # a drum
CR, CT = 17, 7                             # a coin: its radius and, in a pile, its thickness
AS = 1.75                                  # the amphorae: 206 px high
CAP = 12                                   # the coins that fill an amphora to the shoulder
CAV_BOT, CAV_TOP = -13.0, -84.0            # the opened belly of an amphora, unit size: above the foot to the shoulder
MOUTH = G - 118 * AS
TOP = G - 136                              # the top of the stall's counter
BOWL = (540, TOP - 24)                     # the rim of the bronze bowl the coins go into
LOAF = (634, TOP - 6)                      # the loaf Save First gets on the rainy day
Y_SKY = 560                                # where the month's coins start to fall
PAY, FULL = 10, 10                         # coins a month; Save First's at the end, the scale of the bars

LEN = {1: 66, 2: 48, 3: 36, 4: 30, 5: 30, 6: 30, 7: 90, 8: 30, 9: 30, 10: 30, 11: 30, 12: 40}
K = {1: 1.8, 2: 1.5, 3: 1.15}              # how slowly a month's coins move: 1 from month 4 on
INTRO, OUTRO = 48, 126
START = {}
f = INTRO
for m in range(1, 13):
    START[m] = f
    f += LEN[m]
MONTHS_END = f
TOTAL = f + OUTRO
STORM = 7
FALL, FLY, TOSS = 7, 8, 9                  # frames, times K: a coin falls onto a drum, flies to the stall, into the jar
NIGHT, DAWN = A.sky('night', seed=8), A.sky('dawn', seed=8, moon=False)

# poses facing right (+x); flip turns them left
GIVE = dict(head=(4, -150), neck=(2, -118), hip=(0, -62), le=(-18, -90), lh=(-22, -62), re=(30, -106),
            rh=(58, -112), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
TOSSP = dict(head=(3, -151), neck=(1, -119), hip=(0, -62), le=(-18, -92), lh=(-24, -64), re=(30, -136),
             rh=(50, -160), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
LOOK = dict(head=(16, -146), neck=(9, -116), hip=(0, -61), le=(26, -126), lh=(46, -140), re=(30, -122),
            rh=(52, -138), lk=(-6, -30), lf=(-14, 0), rk=(10, -31), rf=(14, 0))
HOLD = dict(head=(0, -150), neck=(0, -118), hip=(0, -62), le=(-19, -90), lh=(-25, -62), re=(24, -92),
            rh=(16, -110), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
SITG = dict(head=(18, -98), neck=(6, -72), hip=(-8, -18), le=(16, -52), lh=(30, -40), re=(22, -56), rh=(36, -44),
            lk=(22, -44), lf=(38, 0), rk=(28, -40), rf=(46, 0))


def month_at(f):
    """(month, progress in it); month 0 is the intro, 13 the end"""
    if f < INTRO:
        return 0, f / INTRO
    if f >= MONTHS_END:
        return 13, (f - MONTHS_END) / OUTRO
    for m in range(12, 0, -1):
        if f >= START[m]:
            return m, (f - START[m]) / LEN[m]


def F(m, u=0.0):
    return START[m] + u * LEN[m]


# ---------- the coins of every month ----------
PLAN = {}
for m in range(1, 13):
    if m == STORM:
        continue
    k, f0 = K.get(m, 1.0), START[m]
    t0 = f0 + 13.6 * k
    PLAN[m] = dict(
        k=k,
        lands=[f0 + FALL * k + .7 * k * i for i in range(PAY)],            # onto both drums, the bottom coin first
        toss=(t0, t0 + TOSS * k, t0 + (TOSS + 3) * k),                    # Save First's tenth: off the drum, at the
        vdep=[t0 + 10 * k + k * j for j in range(PAY - 1)],              # mouth, on the heap; then his other nine
        pdep=[f0 + 14 * k + k * j for j in range(PAY)])                  # all ten of Spend First's, at once
OUT = (F(7, .30), F(7, .35), F(7, .47))     # the rainy day: a coin leaves the heap, is at the mouth, is in the bowl
BREAD = (F(7, .49), F(7, .6))               # the loaf flies from the counter into Save First's hand
JIT = [(i * 37) % 23 - 11 for i in range(PAY)]  # how far off its drum each coin starts to fall
ARRIVALS = sorted([d + FLY * p['k'] for p in PLAN.values() for d in p['vdep'] + p['pdep']] + [OUT[2]])


def env(f, a, b, ramp):
    """0 before a - ramp, 1 from a to b, 0 again after b + ramp"""
    return A.seg(f, a - ramp, a) * (1 - A.seg(f, b, b + ramp))


def said(f, f0, f1):
    return A.seg(f, f0, f0 + 5) * (1 - A.seg(f, f1 - 5, f1))


def on_drum(f, who):
    """the coins lying on Spend First's ('p') or Save First's ('v') drum"""
    n = 0
    for p in PLAN.values():
        n += sum(1 for x in p['lands'] if x <= f)
        if who == 'p':
            n -= sum(1 for x in p['pdep'] if x <= f)
        else:
            n -= (p['toss'][0] <= f) + sum(1 for x in p['vdep'] if x <= f)
    return n


def jar(f, smooth=False):
    """the coins in Save First's amphora; smooth: the heap settling as each one drops in"""
    if smooth:
        n = sum(A.ease(A.seg(f, p['toss'][2], p['toss'][2] + 4)) for p in PLAN.values())
        return n - A.ease(A.seg(f, OUT[0], OUT[0] + 3))
    return sum(1 for p in PLAN.values() if p['toss'][2] <= f) - (1 if f >= OUT[0] else 0)


def heap_y(n):
    """the top of a heap of n coins in an amphora"""
    return G + AS * (CAV_BOT - (CAV_BOT - CAV_TOP) * A.clamp(n / CAP))


def bez(p0, p1, p2, u):
    a, b, c = (1 - u) ** 2, 2 * u * (1 - u), u * u
    return a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]


def in_air(f):
    """the coins in the air, [(x, y, turn, alpha)], and the y of the one inside Save First's amphora or None"""
    air, inside = [], None
    for p in PLAN.values():
        k = p['k']
        for xd in (PD, VD):
            for i, ld in enumerate(p['lands']):
                a = ld - FALL * k
                if a <= f < ld:
                    u = (f - a) / (ld - a)
                    air.append((xd + JIT[i] * (1 - u), A.lerp(Y_SKY, G - DH - (i + 1) * CT, u * u), .35 + 7 * (1 - u),
                                A.seg(u, 0, .25)))
        t0, t1, t2 = p['toss']
        if t0 <= f < t1:
            u = (f - t0) / (t1 - t0)
            x, y = bez((VD, G - DH - PAY * CT), (VX - 20, G - 306), (VA, MOUTH - 8), u)
            air.append((x, y, .35 + 6 * u, 1.0))
        elif t1 <= f < t2:
            u = (f - t1) / (t2 - t1)
            inside = A.lerp(MOUTH, heap_y(jar(t1)), u * u)
        for xd, deps, top in ((VD, p['vdep'], PAY - 1), (PD, p['pdep'], PAY)):
            bx = BOWL[0] + (10 if xd > 540 else -10)
            for j, d in enumerate(deps):
                if d <= f < d + FLY * k:
                    u = (f - d) / (FLY * k)
                    y0 = G - DH - (top - j) * CT
                    x, y = bez((xd, y0), ((xd + bx) / 2, min(y0, BOWL[1]) - 130), (bx, BOWL[1] - 4), u)
                    air.append((x, y, .35 + 7 * u, 1.0))
    if OUT[0] <= f < OUT[1]:
        inside = A.lerp(heap_y(jar(OUT[0] - 1)), MOUTH, A.ease((f - OUT[0]) / (OUT[1] - OUT[0])))
    elif OUT[1] <= f < OUT[2]:
        u = (f - OUT[1]) / (OUT[2] - OUT[1])
        x, y = bez((VA, MOUTH - 8), (790, G - 340), (BOWL[0] + 10, BOWL[1] - 4), u)
        air.append((x, y, .35 + 6 * u, 1.0))
    return air, inside


# ---------- things ----------
def ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, A.TAU)
    ctx.restore()


def coin(ctx, x, y, r=CR, alpha=1.0, turn=0.35):
    """a gold coin turning over: turn .35 shows it lying flat, as in a pile, pi/2 facing us"""
    if alpha <= 0:
        return
    ry = r * max(.34, abs(math.sin(turn)))
    ell(ctx, x, y, r, ry)
    g = cairo.LinearGradient(x, y - ry, x, y + ry)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.GOLD, A.INK, .22), alpha))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .6), alpha))
    ctx.set_line_width(1.8)
    ctx.stroke()
    if ry > r * .5:                          # the stamp on its face
        ell(ctx, x, y, r * .6, ry * .6)
        ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .45), .75 * alpha))
        ctx.set_line_width(1.5)
        ctx.stroke()


def pile(ctx, x, n, alpha=1.0):
    """n coins piled on the drum at x"""
    side, edge = A.mix(A.GOLD, A.INK, .32), A.mix(A.GOLD, A.INK, .6)
    for i in range(n):
        yb = G - DH - i * CT
        yt = yb - CT
        ell(ctx, x, yb, CR, CR * .34)
        ctx.rectangle(x - CR, yt, 2 * CR, CT)
        ctx.set_source_rgba(*A.rgb(side, alpha))
        ctx.fill()
        ell(ctx, x, yt, CR, CR * .34)
        ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.GLOW, .4), alpha))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(edge, alpha))
        ctx.set_line_width(1.2)
        ctx.stroke()


def beam(ctx, x, a):
    """the light the month's coins fall in"""
    if a <= 0:
        return
    vg = cairo.LinearGradient(0, Y_SKY - 60, 0, G - DH)
    vg.add_color_stop_rgba(0, *A.rgb(A.GLOW, 0))
    vg.add_color_stop_rgba(.45, *A.rgb(A.GLOW, .09 * a))
    vg.add_color_stop_rgba(1, *A.rgb(A.GLOW, .18 * a))
    hg = cairo.LinearGradient(x - 56, 0, x + 56, 0)
    hg.add_color_stop_rgba(0, 0, 0, 0, 0)
    hg.add_color_stop_rgba(.5, 0, 0, 0, 1)
    hg.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.save()
    ctx.rectangle(x - 56, Y_SKY - 60, 112, G - DH - Y_SKY + 60)
    ctx.clip()
    ctx.set_source(vg)
    ctx.mask(hg)
    ctx.restore()


def _amph(ctx):
    """an amphora, its foot at (0, 0) and its rim at y = -118"""
    ctx.move_to(-10, 0)
    ctx.line_to(10, 0)
    ctx.line_to(10, -5)
    ctx.line_to(6, -9)
    ctx.curve_to(16, -20, 31, -36, 31, -58)
    ctx.curve_to(31, -74, 26, -84, 12, -95)
    ctx.line_to(10, -110)
    ctx.line_to(14, -112)
    ctx.line_to(14, -118)
    ctx.line_to(-14, -118)
    ctx.line_to(-14, -112)
    ctx.line_to(-10, -110)
    ctx.line_to(-12, -95)
    ctx.curve_to(-26, -84, -31, -74, -31, -58)
    ctx.curve_to(-31, -36, -16, -20, -6, -9)
    ctx.line_to(-10, -5)
    ctx.close_path()


def _amph_at(ctx, x, s=AS, y=G):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    _amph(ctx)
    ctx.restore()


def _cavity(ctx, x):
    """the inside wall of the amphora standing at x"""
    ctx.save()
    ctx.translate(x, G)
    ctx.scale(AS, AS)
    ctx.translate(0, -56)
    ctx.scale(.8, .84)
    ctx.translate(0, 56)
    _amph(ctx)
    ctx.restore()


def heap(ctx, x, y, alpha):
    """a heap of coins in an amphora (drawn inside its clipped belly), its top at y"""
    g = cairo.LinearGradient(0, y, 0, G)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.GOLD, A.GLOW, .25), alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.GOLD, A.INK, .5), alpha))
    ctx.rectangle(x - 70, y, 140, G - y)
    ctx.set_source(g)
    ctx.fill()
    row, yy = 0, y + 9
    while yy < G:
        for c in range(-5, 6):
            ell(ctx, x + c * 17 + (8.5 if row % 2 else 0), yy, 8.5, 3.1)
        yy += 7
        row += 1
    ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .58), .6 * alpha))
    ctx.set_line_width(1.2)
    ctx.stroke()
    for c in range(-5, 6):                   # the coins on top, lying every which way
        cx, cy = x + c * 10, y + 2.5 * math.sin(c * 1.9)
        ell(ctx, cx, cy, 9, 3.4)
        ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.GLOW, .45), alpha))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .55), alpha))
        ctx.set_line_width(1.2)
        ctx.stroke()


def cobweb(ctx, x, y, a):
    """a cobweb in the upper corner of an empty amphora, its threads spreading from (x, y)"""
    if a <= 0:
        return
    angs = [math.radians(v) for v in (-4, 20, 44, 68, 92)]
    ctx.set_source_rgba(*A.rgb('#d9d1c2', .5 * a))
    ctx.set_line_width(1.1)
    for ang in angs:
        ctx.move_to(x, y)
        ctx.line_to(x + 54 * math.cos(ang), y + 54 * math.sin(ang))
    for r in (13, 25, 37, 49):
        for i, ang in enumerate(angs):
            px, py = x + r * math.cos(ang), y + r * math.sin(ang)
            if i == 0:
                ctx.move_to(px, py)
            else:
                pa = angs[i - 1]
                mx, my = x + r * .86 * math.cos((ang + pa) / 2), y + r * .86 * math.sin((ang + pa) / 2)
                ctx.curve_to(mx, my, mx, my, px, py)
    ctx.stroke()


def amphora(ctx, x, n, alpha=1.0, glow=0.0, web=0.0, inside=None, t=0.0):
    """an amphora cut open to show what is in it: n coins (a fraction while the heap settles); inside: the y of one
    coin dropping in or taken out; web (0..1): a cobweb in an empty one; glow: gold light from its mouth"""
    if alpha <= 0:
        return
    body, dark = A.mix(A.TERRA, A.BG, .3), A.mix(A.TERRA, A.INK, .62)
    if glow > 0:
        g = cairo.RadialGradient(x, MOUTH, 4, x, MOUTH, 170)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .55 * glow * alpha))
        g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(g)
        ctx.arc(x, MOUTH, 170, 0, A.TAU)
        ctx.fill()
    ell(ctx, x, G, 64, 11)
    ctx.set_source_rgba(0, 0, 0, .35 * alpha)
    ctx.fill()
    # the clay, lit from the left
    _amph_at(ctx, x)
    g = cairo.LinearGradient(x - 31 * AS, 0, x + 31 * AS, 0)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(body, A.BG, .25), alpha))
    g.add_color_stop_rgba(.35, *A.rgb(A.mix(body, '#ffffff', .1), alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(body, A.BG, .45), alpha))
    ctx.set_source(g)
    ctx.fill()
    # painted bands on the neck, the shoulder and round the foot, as on a vase
    ctx.save()
    _amph_at(ctx, x)
    ctx.clip()
    for y0, h in ((-106, 3), (-93, 5), (-10, 3)):
        ctx.rectangle(x - 60, G + AS * y0, 120, AS * h)
    ctx.set_source_rgba(*A.rgb(dark, alpha))
    ctx.fill()
    ctx.restore()
    # the belly, opened
    yt, yb = G + AS * CAV_TOP, G + AS * CAV_BOT
    ctx.save()
    _cavity(ctx, x)
    ctx.clip()
    ctx.rectangle(x - 70, yt, 140, yb - yt)
    ctx.clip()
    g = cairo.LinearGradient(0, yt, 0, yb)
    g.add_color_stop_rgba(0, *A.rgb(A.INK, alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(dark, A.INK, .45), alpha))
    ctx.set_source(g)
    ctx.paint()
    if n > 0:
        heap(ctx, x, heap_y(n), alpha)
    if inside is not None:
        coin(ctx, x, inside, 14, alpha, .35)
    cobweb(ctx, x - 26, yt + 12, web * alpha)
    ctx.move_to(x - 70, yt + 1)
    ctx.line_to(x + 70, yt + 1)
    ctx.set_source_rgba(*A.rgb(A.mix(body, '#ffffff', .2), .9 * alpha))
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()
    ctx.save()                               # the cut edge of the clay
    ctx.rectangle(x - 70, yt, 140, yb - yt)
    ctx.clip()
    _cavity(ctx, x)
    ctx.set_source_rgba(*A.rgb(A.mix(body, '#ffffff', .2), .9 * alpha))
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()
    # the handles and the outline
    ctx.save()
    ctx.translate(x, G)
    ctx.scale(AS, AS)
    for sx in (-1, 1):
        ctx.move_to(sx * 24, -86)
        ctx.curve_to(sx * 40, -90, sx * 40, -108, sx * 11, -106)
    ctx.restore()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(10)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*A.rgb(body, alpha))
    ctx.set_line_width(4)
    ctx.stroke()
    _amph_at(ctx, x)
    ctx.set_source_rgba(*A.rgb(A.INK, .9 * alpha))
    ctx.set_line_width(3)
    ctx.stroke()
    if glow > .2 and n > 0:                  # light playing on the gold
        for k in range(3):
            ph = t * 2.2 + k * 2.1
            A.sparkle(ctx, x - 22 + 22 * k, heap_y(n) - 2, 7 + 4 * math.sin(ph), glow * (.5 + .5 * math.sin(ph)))


def loaf(ctx, x, y, alpha=1.0, s=1.0):
    """a round loaf sitting on y"""
    if alpha <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(-24, 0)
    ctx.curve_to(-26, -21, 26, -21, 24, 0)
    ctx.close_path()
    g = cairo.LinearGradient(0, -16, 0, 0)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.BRONZE, A.GLOW, .35), alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.BRONZE, A.INK, .3), alpha))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .8 * alpha))
    ctx.set_line_width(2.2)
    ctx.stroke()
    ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.INK, .55), alpha))
    ctx.set_line_width(1.8)
    for dx in (-10, 0, 10):
        ctx.move_to(dx - 4, -5)
        ctx.line_to(dx + 4, -12)
    ctx.stroke()
    ctx.restore()


def jug(ctx, x, y):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(.46, .46)
    _amph(ctx)
    ctx.set_source_rgba(*A.rgb(A.mix(A.TERRA, A.BG, .38)))
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .9))
    ctx.set_line_width(4.5)
    ctx.stroke()
    ctx.rectangle(-32, -62, 64, 6)
    ctx.set_source_rgba(*A.rgb(A.mix(A.TERRA, A.INK, .62)))
    ctx.fill()
    ctx.restore()


def pomegranates(ctx, x, y):
    for dx, dy in ((-12, -11), (12, -11), (0, -29)):
        cx, cy = x + dx, y + dy
        ctx.arc(cx, cy, 11, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.mix(A.TERRA, '#5e1c17', .4)))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.INK, .85))
        ctx.set_line_width(1.8)
        ctx.stroke()
        ctx.move_to(cx - 4, cy - 10)
        ctx.line_to(cx, cy - 16)
        ctx.line_to(cx + 4, cy - 10)
        ctx.close_path()
        ctx.fill()
        ctx.arc(cx - 4, cy - 4, 3, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.GLOW, .3))
        ctx.fill()


def bowl(ctx):
    """the bronze bowl on the counter, a few coins showing in it"""
    x, y = BOWL
    ell(ctx, x, y, 38, 8)
    ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.INK, .72)))
    ctx.fill()
    for dx, dy in ((-20, 1), (-6, -1), (8, 1), (21, 0), (-13, 3), (14, 3)):
        ell(ctx, x + dx, y + dy, 9, 3.2)
        ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.GLOW, .3)))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .55)))
        ctx.set_line_width(1)
        ctx.stroke()
    ctx.move_to(x - 38, y)
    ctx.curve_to(x - 34, y + 26, x + 34, y + 26, x + 38, y)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 8 / 38)
    ctx.arc(0, 0, 38, 0, math.pi)
    ctx.restore()
    ctx.close_path()
    g = cairo.LinearGradient(x - 38, 0, x + 38, 0)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.BRONZE, A.INK, .35)))
    g.add_color_stop_rgba(.35, *A.rgb(A.mix(A.BRONZE, A.GLOW, .25)))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.BRONZE, A.INK, .45)))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .85))
    ctx.set_line_width(2)
    ctx.stroke()


def stall(ctx, t, f):
    """the market stall in the middle: posts, a striped awning, the lamp, the counter and what is on it"""
    wood = A.mix(A.BRONZE, A.INK, .62)
    fl = 1 + .06 * math.sin(t * 11) + .04 * math.sin(t * 27 + 1)
    lx, ly = 540, G - 300
    g = cairo.RadialGradient(lx, ly, 10, lx, ly, 440)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .2 * fl))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.arc(lx, ly, 440, 0, A.TAU)
    ctx.fill()
    for px in (420, 660):
        A.rrect(ctx, px - 7, G - 424, 14, 424, 3)
    ctx.set_source_rgba(*A.rgb(wood))
    ctx.fill()
    # the awning: stripes with a scalloped hem, hanging from a beam
    x0, x1, y0, y1, n = 388, 692, G - 428, G - 376, 8
    sw = (x1 - x0) / n
    for k in range(n):
        xa = x0 + k * sw
        ctx.move_to(xa, y0)
        ctx.line_to(xa + sw, y0)
        ctx.line_to(xa + sw, y1)
        ctx.curve_to(xa + sw, y1 + sw * .6, xa, y1 + sw * .6, xa, y1)
        ctx.close_path()
        ctx.set_source_rgba(*A.rgb(A.mix(A.TERRA, A.BG, .3) if k % 2 == 0 else A.mix(A.PARCH, A.BG, .4)))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.INK, .45))
        ctx.set_line_width(1.5)
        ctx.stroke()
    g = cairo.LinearGradient(0, y0, 0, y0 + 26)
    g.add_color_stop_rgba(0, 0, 0, 0, .35)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.rectangle(x0, y0, x1 - x0, 26)
    ctx.set_source(g)
    ctx.fill()
    A.rrect(ctx, x0 - 16, y0 - 14, x1 - x0 + 32, 16, 4)
    ctx.set_source_rgba(*A.rgb(A.mix(wood, '#ffffff', .08)))
    ctx.fill()
    # the lamp on its chain
    ctx.move_to(514, y1 + 6)
    ctx.line_to(514, G - 298)
    ctx.set_source_rgba(*A.rgb(A.INK, .9))
    ctx.set_line_width(2)
    ctx.stroke()
    A.lamp(ctx, 508, G - 286, .82 + .08 * math.sin(t * 9), 1.0, .8)
    # the counter: a draped front with a key pattern, a stone slab
    A.rrect(ctx, 404, TOP + 8, 272, G - TOP - 8, 3)
    ctx.set_source_rgba(*A.rgb(A.mix(A.LAPIS, A.BG, .74)))
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.mix(A.LAPIS, A.INK, .72), .8))
    ctx.set_line_width(1.6)
    for k in range(1, 9):
        xx = 404 + k * 272 / 9
        ctx.move_to(xx, TOP + 56)
        ctx.curve_to(xx - 4, TOP + 84, xx + 4, G - 30, xx, G - 2)
    ctx.stroke()
    A.meander(ctx, TOP + 20, 414, 666, u=4.0, alpha=.5)
    A.rrect(ctx, 392, TOP - 6, 296, 18, 4)
    g = cairo.LinearGradient(0, TOP - 6, 0, TOP + 12)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.MARBLE, A.BG, .3)))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.MARBLE, A.BG, .62)))
    ctx.set_source(g)
    ctx.fill()
    # what is on it
    loaf(ctx, 446, TOP - 6)
    jug(ctx, 489, TOP - 6)
    pomegranates(ctx, 590, TOP - 6)
    back = A.seg(f, F(8, .35), F(8, .55))
    loaf(ctx, LOAF[0], LOAF[1], 1.0 if f < BREAD[0] else back)
    bowl(ctx)


def glints(ctx, f):
    """a coin dropping into the bowl"""
    for a in ARRIVALS:
        if 0 <= f - a < 6:
            v = (f - a) / 6
            A.sparkle(ctx, BOWL[0] + ((a * 13) % 28 - 14), BOWL[1] - 8 - 10 * v, 8 * (1 - v), .85 * (1 - v))


# ---------- weather and ground ----------
def storm(f):
    return A.ease(A.seg(f, F(7, 0), F(7, .1))) * (1 - A.ease(A.seg(f, F(7, .9), F(8, .3))))


def clouds(ctx, t, st):
    dy = -180 * (1 - A.eout(st))
    for x, y, s in ((200, 690, 1.7), (560, 640, 2.4), (900, 680, 1.8), (380, 740, 1.4), (740, 730, 1.5)):
        A.cloud(ctx, x + 8 * math.sin(t * .7 + x), y + dy, s, .96 * st, col='#2b2f3e')


def rain(ctx, t, a):
    if a <= 0:
        return
    rnd = random.Random(12)
    ctx.set_line_width(2.2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    y0 = 820
    for _ in range(110):
        x, ph, sp = rnd.uniform(-60, A.W + 60), rnd.random(), rnd.uniform(.85, 1.2)
        v = (t * 1.3 * sp + ph) % 1
        y = y0 + v * (G - y0)
        xx = x - 70 * v
        ctx.move_to(xx, y)
        ctx.line_to(xx - 5, y + 24)
        ctx.set_source_rgba(*A.rgb('#c9d3ea', a * .5 * min(1.0, (1 - v) * 5) * min(1.0, v * 6)))
        ctx.stroke()


def far(ctx):
    """the hills on the horizon, seen between the columns"""
    A.hills(ctx, G - 10, '#221d24', seed=11, amp=70, alpha=.9)


STOA = (0, 270, 540, 810, 1080)            # the colonnade at the back of the market: its columns
CW, CH, NDR = 72, 48, 14                   # a column's drums: width, height, how many
ST_BASE = G - 48                           # the top of its steps
ST_TOP = ST_BASE - NDR * CH - 26           # the top of the capitals, where the architrave rests
SCOL = A.mix(A.MARBLE, A.SKY1, .7)         # its stone, dim in the night


def stoa(ctx):
    """the colonnade: three steps, columns of drums with capitals, an architrave, a frieze of triglyphs, a cornice"""
    base = A.mix(SCOL, A.BG, .38)
    for k in range(3):                       # the steps, the lowest in front
        y = ST_BASE + k * 16
        ctx.rectangle(-10, y, A.W + 20, 16)
        ctx.set_source_rgba(*A.rgb(A.mix(base, A.BG, .15 + .12 * k)))
        ctx.fill()
        ctx.rectangle(-10, y, A.W + 20, 2)
        ctx.set_source_rgba(*A.rgb(A.mix(base, '#ffffff', .1), .6))
        ctx.fill()
    for cx in STOA:
        for i in range(NDR):
            A.drum(ctx, cx - CW / 2, ST_BASE - (i + 1) * CH, CW, CH, SCOL)
        A.capital(ctx, cx, ST_BASE - NDR * CH, CW, SCOL)
    y = ST_TOP
    g = cairo.LinearGradient(0, y - 88, 0, y)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(base, A.BG, .3)))
    g.add_color_stop_rgba(1, *A.rgb(base))
    ctx.rectangle(-10, y - 34, A.W + 20, 34)                 # the architrave
    ctx.rectangle(-10, y - 76, A.W + 20, 40)                 # the frieze
    ctx.set_source(g)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.mix(base, A.INK, .45)))
    ctx.rectangle(-10, y - 36, A.W + 20, 3)
    for k in range(-1, 9):                                   # the triglyphs, over each column and between them
        tx = k * 135 - 15
        ctx.rectangle(tx, y - 74, 30, 36)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.mix(base, '#ffffff', .08)))
    for k in range(-1, 9):
        tx = k * 135 - 15
        for gx in (6, 13, 20):
            ctx.rectangle(tx + gx, y - 70, 3, 28)
    ctx.fill()
    A.rrect(ctx, -20, y - 90, A.W + 40, 14, 2)              # the cornice
    ctx.set_source_rgba(*A.rgb(A.mix(base, '#ffffff', .06)))
    ctx.fill()
    ctx.rectangle(-10, y - 76, A.W + 20, 5)
    ctx.set_source_rgba(0, 0, 0, .3)
    ctx.fill()


def ground(ctx):
    ctx.rectangle(0, G, A.W, A.H - G)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    ctx.rectangle(0, G, A.W, 2)
    ctx.set_source_rgba(*A.rgb(A.mix(A.BG, '#ffffff', .06)))
    ctx.fill()


# ---------- the two ----------
def spender(f):
    """Spend First's pose, and whether he faces left, towards his amphora"""
    m, u = month_at(f)
    if m == 0:
        return A.POSE['stand'], False
    if m == 13:
        return A.pose(A.pose('stand', LOOK, A.seg(u, .02, .1)), SITG, A.seg(u, .14, .3)), True
    a0, a1 = F(1, .86), F(2, .22)            # the end of month 1: a look into the amphora
    if a0 - 1 <= f < a1 + 6:
        return A.pose(A.pose('stand', LOOK, A.seg(f, a0, a0 + 6)), 'stand', A.seg(f, a1, a1 + 6)), True
    if m == STORM:
        p = A.pose('stand', LOOK, A.seg(f, F(7, .18), F(7, .25)))
        p = A.pose(p, 'slump', A.seg(f, F(7, .5), F(7, .56)))
        return A.pose(p, SITG, A.seg(f, F(7, .56), F(7, .68))), True
    if m == STORM + 1 and u < .3:
        return A.pose(SITG, 'stand', A.seg(u, 0, .22)), True
    for pm in (m, m - 1):
        p = PLAN.get(pm)
        if p:
            e = env(f, p['pdep'][0], p['pdep'][-1], 4)
            if e > 0:
                return A.pose('stand', GIVE, e), False
    return A.POSE['stand'], False


def saver(f):
    """Save First's pose, and whether he faces left, towards the stall"""
    m, u = month_at(f)
    if m == 0:
        return A.POSE['stand'], False
    if m == 13:
        return A.pose('stand', 'win', A.seg(u, .04, .16)), False
    if m == STORM:
        if f < F(7, .36):
            p = A.pose('stand', LOOK, A.seg(f, F(7, .2), F(7, .27)))
            return A.pose(p, 'stand', A.seg(f, F(7, .32), F(7, .36))), False
        p = A.pose('stand', GIVE, A.seg(f, F(7, .36), F(7, .41)))
        p = A.pose(p, 'stand', A.seg(f, F(7, .46), F(7, .5)))
        return A.pose(p, HOLD, A.seg(f, F(7, .52), F(7, .6))), True
    if m == STORM + 1 and u < .32:
        return A.pose(HOLD, 'stand', A.seg(u, .14, .3)), True
    for pm in (m, m - 1):
        p = PLAN.get(pm)
        if not p:
            continue
        k, t0 = p['k'], p['toss'][0]
        e = env(f, t0, t0 + 4 * k, 3 * k)
        if e > 0:
            return A.pose('stand', TOSSP, e), False
        e = env(f, p['vdep'][0], p['vdep'][-1], 3 * k)
        if e > 0:
            return A.pose('stand', GIVE, e), True
    return A.POSE['stand'], False


# ---------- the words ----------
def title(ctx, a, slide=0.0):
    if a <= 0:
        return
    A.caps(ctx, W.t1, 540, 196 - slide, 66, A.IVORY, alpha=a, maxw=960, weight=1.6)
    A.caps(ctx, W.t2, 540, 318 - slide * .6, 108, A.GOLD, alpha=a, maxw=960, weight=2.2)


TAB_H = 458


def moral(ctx, a):
    """the tablet: the Latin in two lines, what it says, a rule, the moral"""
    if a <= 0:
        return
    k = 1 - A.eout(a)
    y0 = 72 + k * 30
    A.tablet(ctx, 70, y0, 940, TAB_H, a)
    z = min(A.fit(ctx, l, 44, 820, A.TITLE, 44 * .14) for l in (LAT1, LAT2))
    A.caps(ctx, LAT1, 540, y0 + 82, z, A.GOLD, alpha=a, maxw=820, weight=.8)
    A.caps(ctx, LAT2, 540, y0 + 82 + z * 1.22, z, A.GOLD, alpha=a, maxw=820, weight=.8)
    ty = y0 + 82 + z * 1.22 + 56
    A.text(ctx, W.latx, 540, ty, A.fit(ctx, W.latx, 38, 820, A.SERIF_I), A.MUTED, family=A.SERIF_I, alpha=a, shadow=0)
    A.rule(ctx, 540, ty + 44, 260, a)
    z = min(A.fit(ctx, W.m1, 76, 840, A.SERIF_B), A.fit(ctx, W.m2, 76, 840, A.SERIF_B))
    A.text(ctx, W.m1, 540, ty + 130, z, A.IVORY, family=A.SERIF_B, alpha=a, shadow=0)
    A.text(ctx, W.m2, 540, ty + 130 + z * 1.12, z, A.GLOW, family=A.SERIF_B, alpha=a, shadow=0)


def counter(ctx, m, a=1.0):
    """МЕСЯЦ N / 12; the number sits in a slot as wide as its widest of as many digits, so it does not jitter"""
    if a <= 0 or m < 1:
        return
    mm = min(m, 12)
    num = str(mm)
    lw = A.measure(ctx, W.month, 40, A.TITLE, 6)
    sp = A.measure(ctx, ' ', 60, A.SERIF_B)
    slot = max(A.measure(ctx, str(g) * len(num), 60, A.SERIF_B) for g in range(10))
    sw = A.measure(ctx, ' / 12', 38, A.SERIF_B)
    x0 = 540 - (lw + sp + slot + sw) / 2
    A.text(ctx, W.month, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a, track=6)
    A.text(ctx, num, x0 + lw + sp + slot, 428, 60, A.IVORY, align='right', family=A.SERIF_B, alpha=a)
    A.text(ctx, ' / 12', x0 + lw + sp + slot, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * mm / 12, 5)
    ctx.fill()


def labels(ctx, counts, dims):
    """the names, the coins in each one's amphora and a bar of them"""
    for (cx, key, col), n, a in zip(HEROES, counts, dims):
        name = getattr(W, key)
        z = A.fit(ctx, name, 30, 440, A.TITLE, 4)
        w = A.measure(ctx, name, z, A.TITLE, 4)
        ctx.arc(cx - w / 2 - 15, 1682, 7, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(col, a))
        ctx.fill()
        A.text(ctx, name, cx + 4, 1692, z, A.IVORY, family=A.TITLE, alpha=a * .9, track=4, stroke=.6)
        s = str(int(n))
        nw = A.measure(ctx, s, 58, A.SERIF_B)
        x0 = cx - (36 + 12 + nw) / 2
        coin(ctx, x0 + 18, 1748, 18, a, math.pi / 2)
        A.text(ctx, s, x0 + 48, 1768, 58, A.IVORY, align='left', family=A.SERIF_B, alpha=a)
        ctx.set_source_rgba(*A.rgb(A.MUTED, .3 * a))
        ctx.rectangle(cx - 100, 1790, 200, 3)
        ctx.fill()
        if n > 0:
            ctx.set_source_rgba(*A.rgb(col, a))
            ctx.rectangle(cx - 100, 1789, 200 * min(1.0, n / FULL), 5)
            ctx.fill()


P_SAYS = ((F(1, .02), F(1, .5), 'rest'), (F(1, .86), F(2, .45), 'none'), (F(3, .3), F(4, .6), 'next'),
          (F(7, .58), F(8, .2), 'nocoin'), (F(9, .15), F(10, .85), 'rich'), (MONTHS_END + 4, MONTHS_END + 66, 'where'))
V_SAYS = ((F(1, .36), F(1, .8), 'first'), (F(2, .5), F(3, .32), 'life'), (F(7, .42), F(7, .98), 'rainy'))


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    m, u = month_at(f)
    end = m == 13
    q = u if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    st = storm(f)
    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(f, F(8), MONTHS_END)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=30, ymax=.4)
    if st > 0:
        ctx.rectangle(0, 0, A.W, A.H)
        ctx.set_source_rgba(.02, .03, .06, .45 * st)
        ctx.fill()
        clouds(ctx, t, st)
    far(ctx)
    stoa(ctx)
    if st > 0:                               # under the black cloud the colonnade goes dark as well
        ctx.rectangle(0, ST_TOP - 90, A.W, G - ST_TOP + 90)
        ctx.set_source_rgba(.02, .03, .06, .4 * st)
        ctx.fill()
    ground(ctx)
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)
    for p in PLAN.values():
        a = env(f, p['lands'][0] - FALL * p['k'], p['lands'][-1], 5)
        if a > 0:
            beam(ctx, PD, a * dim)
            beam(ctx, VD, a)
    stall(ctx, t, f)

    air, inside = in_air(f)
    n_v = jar(f, smooth=True)
    gl = .2 * A.clamp(n_v / FULL) + (A.seg(q, .05, .25) * (.55 + .2 * math.sin(t * 4)) if end else 0)
    amphora(ctx, PA, 0, dim, web=A.seg(f, F(9), F(11, .5)))
    amphora(ctx, VA, n_v, 1.0, glow=gl, inside=inside, t=t)
    for xd, who, a in ((PD, 'p', dim), (VD, 'v', 1.0)):
        A.drum(ctx, xd - DW / 2, G - DH, DW, DH, A.MARBLE, a)
        pile(ctx, xd, on_drum(f, who), a)
    for p in PLAN.values():                  # the month's pay, written on the drums
        a = said(f, p['lands'][0], p['lands'][-1] + 9 * p['k'])
        if a > 0:
            A.text(ctx, '+10', PD, G - 20, 44, A.GOLD, family=A.SERIF_B, alpha=a * dim)
            A.text(ctx, '+10', VD, G - 20, 44, A.GOLD, family=A.SERIF_B, alpha=a)
    a = said(f, F(7, .12), F(7, .55))
    if a > 0:
        A.text(ctx, '+0', PD, G - 20, 44, A.MUTED, family=A.SERIF_B, alpha=a)
        A.text(ctx, '+0', VD, G - 20, 44, A.MUTED, family=A.SERIF_B, alpha=a)

    pp, pflip = spender(f)
    P = A.figure(ctx, PX, G, pp, A.BLUE, s=S, flip=pflip, alpha=dim)
    vp, vflip = saver(f)
    glow = .7 + .3 * math.sin(t * 4) if end else 0
    V = A.figure(ctx, VX, G, vp, A.MARBLE, s=S, flip=vflip, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)
    hx, hy = V['rh']
    if BREAD[0] <= f < BREAD[1]:
        x, y = bez(LOAF, (760, G - 330), (hx, hy + 10), A.ease((f - BREAD[0]) / (BREAD[1] - BREAD[0])))
        loaf(ctx, x, y, 1.0, .8)
    elif BREAD[1] <= f < F(8, .3):
        loaf(ctx, hx, hy + 10, 1 - A.seg(f, F(8, .2), F(8, .3)), .8)
    for x, y, tn, a in air:
        coin(ctx, x, y, CR, a, tn)
    glints(ctx, f)
    rain(ctx, t, st)
    if end:
        for k in range(10):
            ang = k * .63 + t * 1.6
            r = 120 + 20 * math.sin(t * 3 + k)
            A.sparkle(ctx, VX + r * math.cos(ang), G - 120 * S + r * .8 * math.sin(ang), 9 + 5 * math.sin(t * 6 + k),
                      .85 * A.seg(q, .05, .2))

    # what they say
    for f0, f1, key in P_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            x, y = P['head']
            A.bubble(ctx, getattr(W, key), x + 8, y - 52, 28, alpha=a)
    for f0, f1, key in V_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            x, y = V['head']
            A.bubble(ctx, getattr(W, key), x - 8, y - 52, 28, alpha=a)
    a = said(f, F(7, .08), F(8, .15))
    if a > 0:
        A.pill(ctx, W.black, 540, 600, 34, alpha=A.clamp(A.eback(a)))
    if m == 0:
        a = A.eout(A.seg(u, 0, .45))
        title(ctx, a, (1 - a) * -40)
    elif m < 13:
        title(ctx, 1)
        counter(ctx, m, A.seg(f, START[1], START[1] + 6))
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (0, jar(f)), (dim, 1.0))


def events():
    ev = []
    for p in PLAN.values():
        ev.append((p['lands'][0] / A.FPS, 'tick'))
        ev.append((p['pdep'][0] / A.FPS, 'tick'))
        ev.append((p['toss'][2] / A.FPS, 'pop'))        # a coin into his own amphora: the lyre climbs a step
        ev.append((p['vdep'][0] / A.FPS, 'tick'))
    ev.append((F(7, .03) / A.FPS, 'thud'))              # the black cloud: thunder
    ev.append((F(7, .1) / A.FPS, 'bell'))
    ev.append((OUT[0] / A.FPS, 'tick'))
    ev.append((F(7, .5) / A.FPS, 'thud'))               # an empty amphora
    ev.append((MONTHS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (MONTHS_END - INTRO, frame), (OUTRO, frame)]

POSTER = int(F(7, .72))
STILLS = (('intro', 40), ('m1a', int(F(1, .3))), ('m1b', int(F(1, .5))), ('m1c', int(F(1, .92))),
          ('m2', int(F(2, .62))), ('m3', int(F(3, .6))), ('m5', int(F(5, .55))), ('m7a', int(F(7, .3))),
          ('poster', POSTER), ('m7c', int(F(7, .85))), ('m9', int(F(9, .7))), ('m12', int(F(12, .5))),
          ('where', MONTHS_END + 30), ('end', MONTHS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
