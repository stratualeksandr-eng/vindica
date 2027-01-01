"""Притча дня № 11 — «Куда утекают деньги?»

A terrace under the app's night sky: an old olive tree in the middle, tall cypresses at the edges. Two big amphorae
stand on stone drums, drawn cut open to show the coins in them, and both have the same three small holes low in their
left side. Every month each of the two throws a handful of ten coins into his own (+10) as the month begins. Careless
(bronze) stands on the far side of his, a cup in his hand, and never looks at the holes: the coins trickle out of
them and fall, and price tags on strings say where they go — «кофе», «подписки», «мелочи»; he waves it off:
«пустяки!». Careful (lapis) faces his amphora and its holes: «каждая монета на счету» — in month 2 he steps up and
plugs them with clay, one after another, and from then on his heap grows month by month. Month 6 is the turn:
СКИДКИ! lights up in the sky, Careless jumps — «надо брать!» — and a crack opens in the foot of his amphora (a fourth
tag: «скидки»), the coins pouring down the drum; Careful stays where he is: «мне не нужно». From then on every
month's ten coins run out of Careless's amphora long before the month is over («опять пусто…»), and in month 12 he
looks at its bare bottom: «уже дно…». The night turns to dawn; Careful's amphora is nearly full and glows, and he
gets a laurel wreath. The tablet: SERA PARSIMONIA IN FVNDO EST, «Маленькие траты — / большая течь.»
"""
import bisect
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'engine')]  # allegory.py: next to this file or in ../engine
import allegory as A  # noqa: E402
import cairocffi as cairo  # noqa: E402

W = A.Words(
    ru=dict(t1='КУДА УТЕКАЮТ', t2='ДЕНЬГИ?', month='МЕСЯЦ',
            careless='БЕСПЕЧНОСТЬ', careful='БЕРЕЖЛИВОСТЬ',
            coffee='кофе', subs='подписки', small='мелочи', sale='скидки',
            trifle='пустяки!', counts='каждая монета на счету', sales='СКИДКИ!', grab='надо брать!',
            noneed='мне не нужно', empty='опять пусто…', bottom='уже дно…',
            latx='Поздно беречь, когда показалось дно. — Сенека', m1='Маленькие траты —', m2='большая течь.'),
    ro=dict(t1='UNDE SE SCURG', t2='BANII?', month='LUNA',
            careless='NEPĂSAREA', careful='CHIBZUINȚA',
            coffee='cafea', subs='abonamente', small='mărunțișuri', sale='reduceri',
            trifle='fleacuri!', counts='fiecare ban contează', sales='REDUCERI!', grab='trebuie să profit!',
            noneed='nu-mi trebuie', empty='iar e gol…', bottom='am dat de fund…',
            latx='E prea târziu să economisești când ai dat de fund. — Seneca',
            m1='Cheltuieli mici —', m2='scurgere mare.'),
    en=dict(t1='WHERE DOES', t2='THE MONEY GO?', month='MONTH',
            careless='CARELESS', careful='CAREFUL',
            coffee='coffee', subs='subscriptions', small='small stuff', sale='sales',
            trifle='just pennies!', counts='every coin counts', sales='SALE!', grab='gotta grab it!',
            noneed='don’t need it', empty='empty again…', bottom='hit the bottom…',
            latx='Too late to save when you hit the bottom. — Seneca', m1='Small expenses —', m2='a big leak.'),
)
LAT = 'SERA PARSIMONIA IN FVNDO EST'

G = 1606                                   # the ground
S = 1.25                                   # the figures' scale
AS = 4.0                                   # the amphorae: 118 units, 472 px high
PED_W, PED_H = 110, 48                     # the stone drum each stands on
BASE = G - PED_H                           # where their feet are
A1X, A2X = 325, 835                        # Careless's amphora, Careful's
H1X, H2X, PX = 505, 665, 700               # where the two stand; where Careful stands to plug his holes
HEROES = ((300, 'careless', A.BRONZE), (810, 'careful', A.BLUE))   # the names below
GAPX = 580                                 # the middle of the gap between the amphorae, where the words go
MOUTH = BASE - 118 * AS
FLOOR, TOP, WALL = -16.0, -88.0, 4.2       # the opened belly, unit size: its floor, the cut at the shoulder, the clay
CAP, FULL = 120, 110                       # the coins that fill it to the cut; the scale of the bars below
HOLES = ('coffee', 'subs', 'small')        # the three small holes in the left side, high to low
HOLE_Y = {'coffee': -28.5, 'subs': -23.5, 'small': -19.0, 'sale': -16.6}
RATE = {'coffee': 5.0, 'subs': 5.0, 'small': 5.0, 'sale': 9.0}   # coins a month out of each while the heap is over it
CRACK_DT = 1 / 30                          # the crack runs as fast in every month; the holes drip slower in long ones
CRACK = (A1X - 6, BASE - 34)               # where the coins spill out of the crack in the foot
TAGR = 214                                 # the pointed right end of the price tags
TAGY = {'coffee': BASE - 188, 'subs': BASE - 128, 'small': BASE - 68, 'sale': BASE - 8}

LEN = {1: 72, 2: 60, 3: 33, 4: 27, 5: 27, 6: 72, 7: 27, 8: 27, 9: 51, 10: 27, 11: 27, 12: 48}
K = {1: 1.5, 2: 1.25, 6: 1.25}             # how slowly a month's handful flies: 1 in the quick months
INTRO, OUTRO = 48, 120
START = {}
f = INTRO
for m in range(1, 13):
    START[m] = f
    f += LEN[m]
MONTHS_END = f
TOTAL = f + OUTRO
NIGHT, DAWN = A.sky('night', seed=11), A.sky('dawn', seed=11, moon=False)

# poses facing right (+x); flip turns them left
TOSSP = dict(head=(3, -151), neck=(1, -119), hip=(0, -62), le=(-18, -92), lh=(-24, -64), re=(30, -136),
             rh=(50, -160), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
WAVE = dict(head=(-3, -150), neck=(0, -118), hip=(0, -62), le=(-19, -90), lh=(-25, -62), re=(30, -102),
            rh=(50, -124), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
LOOK = dict(head=(14, -146), neck=(8, -116), hip=(0, -61), le=(-12, -92), lh=(-18, -66), re=(28, -100),
            rh=(46, -88), lk=(-6, -30), lf=(-14, 0), rk=(10, -31), rf=(14, 0))
SHRUG = dict(head=(0, -147), neck=(0, -116), hip=(0, -62), le=(-30, -104), lh=(-48, -116), re=(30, -104),
             rh=(48, -116), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
WORK = dict(head=(10, -149), neck=(6, -118), hip=(0, -62), le=(-14, -92), lh=(-18, -64), re=(30, -110),
            rh=(48, -122), lk=(-9, -31), lf=(-14, 0), rk=(11, -31), rf=(16, 0))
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


def env(f, a, b, ramp):
    """0 before a - ramp, 1 from a to b, 0 again after b + ramp"""
    return A.seg(f, a - ramp, a) * (1 - A.seg(f, b, b + ramp))


def said(f, f0, f1):
    return A.seg(f, f0, f0 + 5) * (1 - A.seg(f, f1 - 5, f1))


# ---------- the amphora: its outline, the inside of its belly, how high n coins reach ----------
def _bez(p0, p1, p2, p3, t):
    a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
    return a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]


def _profile():
    """the right half of the outline as (y, x) from the foot up, in units (y negative up)"""
    pts = [(0, 10), (-5, 10), (-9, 6)]
    for sg in (((6, -9), (16, -20), (31, -36), (31, -58)), ((31, -58), (31, -74), (26, -84), (12, -95))):
        for k in range(1, 61):
            x, y = _bez(*sg, k / 60)
            pts.append((y, x))
    return pts + [(-110, 10), (-112, 14), (-118, 14)]


PROF = _profile()


def half(y):
    """the outline's half-width at height y (units)"""
    for (y0, x0), (y1, x1) in zip(PROF, PROF[1:]):
        if y1 <= y <= y0:
            return x0 if y0 == y1 else x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return 0.0


def inner(y):
    return max(0.0, half(y) - WALL)


def _volume():
    """the coins' room from the floor up: a round jar, so each slice holds as much as its width squared"""
    ys, vs, v, y = [], [], 0.0, FLOOR
    while y >= TOP - 1e-9:
        ys.append(y)
        vs.append(v)
        w0, w1 = inner(y), inner(y - .25)
        v += .25 * (w0 * w0 + w1 * w1) / 2
        y -= .25
    return ys, vs


VY, VV = _volume()


def heap_top(n):
    """the height (units) the top of a heap of n coins reaches"""
    v = A.clamp(n / CAP) * VV[-1]
    i = bisect.bisect_left(VV, v)
    if i <= 0:
        return VY[0]
    if i >= len(VV):
        return VY[-1]
    return VY[i - 1] + (VY[i] - VY[i - 1]) * (v - VV[i - 1]) / (VV[i] - VV[i - 1])


def hole_out(a, key):
    """where a hole of amphora a lets its coins out"""
    if key == 'sale':
        return CRACK
    ax = A1X if a == 1 else A2X
    return ax - half(HOLE_Y[key]) * AS, BASE + HOLE_Y[key] * AS


# ---------- the plan: the handfuls, the plugs, the crack ----------
# a month's handful is thrown at the end of the month before and lands as the month begins: МЕСЯЦ N, +10
STAG, FLY, DROP = .55, 12, 4               # frames, times K: between two coins, in the air, down inside
FAN = [((i * 37) % 9 * 9 - 36, (i * 53) % 7 * 14 - 42) for i in range(10)]   # how far each coin's curve swings
PLAN = {}
for m in range(1, 13):
    k = K.get(m, 1.0)
    PLAN[m] = dict(k=k, dep=[START[m] + 1 + STAG * k * i - (FLY + DROP) * k for i in range(10)])
PLUG = (('coffee', F(2, .3)), ('subs', F(2, .4)), ('small', F(2, .5)))
PLUGGED = dict(PLUG)
CRACK_AT = F(6, .44)
HAND1 = (H1X - 50 * S, G - 160 * S)       # where Careless's coins leave his hand, and Careful's
HAND2 = (H2X + 50 * S, G - 160 * S)
ARC1 = (HAND1, ((HAND1[0] + A1X) / 2 - 10, MOUTH - 300), (A1X, MOUTH - 4))
ARC2 = (HAND2, ((HAND2[0] + A2X) / 2 + 10, MOUTH - 300), (A2X, MOUTH - 4))


def landings(m):
    p = PLAN[m]
    return [d + (FLY + DROP) * p['k'] for d in p['dep']]


def _simulate():
    """frame by frame: the coins in each amphora, and when a coin falls out of which hole"""
    inflow = {}
    for m in range(1, 13):
        for L in landings(m):
            for j in range(3):
                inflow[int(L) + j] = inflow.get(int(L) + j, 0.0) + 1 / 3
    n = {1: 0.0, 2: 0.0}
    acc = {(a, key): .55 for a in (1, 2) for key in HOLES + ('sale',)}
    N, EMIT = {1: [], 2: []}, {1: [], 2: []}
    for f in range(TOTAL):
        m, _ = month_at(f)
        dt = 1 / LEN[m] if 1 <= m <= 12 else 1 / 30
        for a in (1, 2):
            n[a] += inflow.get(f, 0.0)
            top = heap_top(n[a])
            for key in HOLES + ('sale',):
                if key == 'sale' and (a == 2 or f < CRACK_AT):
                    continue
                if a == 2 and f >= PLUGGED[key]:
                    continue
                cover = A.clamp((HOLE_Y[key] + 1.3 - top) / 2.6)
                out = min(n[a], RATE[key] * (CRACK_DT if key == 'sale' else dt) * cover)
                n[a] -= out
                acc[(a, key)] += out
                while acc[(a, key)] >= 1:
                    acc[(a, key)] -= 1
                    EMIT[a].append((f, key))
            N[a].append(max(0.0, n[a]))
    return N, EMIT


N, EMIT = _simulate()
FIRST = {key: min(fe for fe, k in EMIT[1] if k == key) for key in HOLES + ('sale',)}   # a tag shows with its 1st coin
GRAV = .85


def _leaks():
    """every coin that falls out, as a path: [(frame, x, y, alpha, turn)], down to the ground, a hop, and gone"""
    rnd = random.Random(11)
    out = {1: [], 2: []}
    for a in (1, 2):
        for fe, key in EMIT[a]:
            x, y = hole_out(a, key)
            if key == 'sale':                # down the face of the drum
                vx, vy = -(.2 + .6 * rnd.random()), .5 * rnd.random()
            else:
                vx, vy = -(1.3 + 1.0 * rnd.random()), -.6 * rnd.random()
            ph, path, hit = rnd.uniform(0, A.TAU), [], None
            for k in range(60):
                if hit is None:
                    path.append((fe + k, x, y, 1.0, ph + k * .45))
                    x, y, vy = x + vx, y + vy, vy + GRAV
                    if y >= G - 5:
                        hit, y = k, G - 5
                else:
                    v = k - hit
                    if v >= 18:
                        break
                    path.append((fe + k, x, G - 5 - 10 * math.sin(math.pi * A.clamp(v / 8)), 1 - A.seg(v, 9, 18),
                                 ph + k * .3))
                    x += vx * .5
            out[a].append(path)
    return out


LEAKS = _leaks()


# ---------- things ----------
def ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, A.TAU)
    ctx.restore()


def coin(ctx, x, y, r=15, alpha=1.0, turn=0.35):
    """a gold coin turning over: turn .35 shows it lying flat, pi/2 facing us"""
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
    ctx.set_line_width(1.6)
    ctx.stroke()
    if ry > r * .5:
        ell(ctx, x, y, r * .6, ry * .6)
        ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .45), .75 * alpha))
        ctx.set_line_width(1.3)
        ctx.stroke()


def bez2(p0, p1, p2, u):
    a, b, c = (1 - u) ** 2, 2 * u * (1 - u), u * u
    return a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]


def lerp2(p, q, u):
    return A.lerp(p[0], q[0], u), A.lerp(p[1], q[1], u)


def _amph(ctx):
    """the outline, its foot at (0, 0) and its rim at y = -118"""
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


def _amph_at(ctx, x):
    ctx.save()
    ctx.translate(x, BASE)
    ctx.scale(AS, AS)
    _amph(ctx)
    ctx.restore()


WIN_Y = [FLOOR - .5 * k for k in range(int((FLOOR - TOP) / .5) + 1)]


def window(ctx, x):
    """the opened belly: up the inside of the left wall, across the cut, down the right wall, round the floor"""
    ctx.new_path()
    for k, y in enumerate(WIN_Y):
        p = (x - inner(y) * AS, BASE + y * AS)
        if k == 0:
            ctx.move_to(*p)
        else:
            ctx.line_to(*p)
    for y in reversed(WIN_Y):
        ctx.line_to(x + inner(y) * AS, BASE + y * AS)
    w = inner(FLOOR) * AS
    yf = BASE + FLOOR * AS
    ctx.curve_to(x + w * .6, yf + 10, x - w * .6, yf + 10, x - w, yf)
    ctx.close_path()


def heap(ctx, x, y, alpha):
    """the coins in an amphora, drawn inside its opened belly, their top at y"""
    yb = BASE + FLOOR * AS + 14
    g = cairo.LinearGradient(0, y, 0, yb)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.GOLD, A.GLOW, .25), alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.GOLD, A.INK, .5), alpha))
    ctx.rectangle(x - 130, y, 260, yb - y)
    ctx.set_source(g)
    ctx.fill()
    row, yy = 0, y + 9
    while yy < yb:
        for c in range(-8, 9):
            ell(ctx, x + c * 17 + (8.5 if row % 2 else 0), yy, 8.5, 3.1)
        yy += 7
        row += 1
    ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .58), .6 * alpha))
    ctx.set_line_width(1.2)
    ctx.stroke()
    for c in range(-11, 12):                 # the coins on top, lying every which way
        cx, cy = x + c * 11, y + 2.5 * math.sin(c * 1.9)
        ell(ctx, cx, cy, 9, 3.4)
        ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.GLOW, .45), alpha))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .55), alpha))
        ctx.set_line_width(1.2)
        ctx.stroke()


def hole(ctx, x, key, alpha, plug=0.0):
    """a hole through the left wall at its height; plug (0..1): a clay plug pressed into it"""
    y = HOLE_Y[key]
    xo, xi, yc = x - half(y) * AS, x - inner(y) * AS, BASE + y * AS
    h = 2.6 * AS
    ctx.move_to(xo - 2, yc - h / 2 + 1)
    ctx.line_to(xi + 3, yc - h / 2 + 2)
    ctx.line_to(xi + 3, yc + h / 2 - 2)
    ctx.line_to(xo - 2, yc + h / 2 - 1)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.fill()
    if plug <= 0:
        return
    k = A.eback(plug)
    col = A.mix(A.TERRA, A.INK, .38)
    ctx.move_to(xo + 1, yc - h / 2 + 1)
    ctx.line_to(xi + 3, yc - h / 2 + 2)
    ctx.line_to(xi + 3, yc + h / 2 - 2)
    ctx.line_to(xo + 1, yc + h / 2 - 1)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(col, alpha * A.clamp(plug * 2)))
    ctx.fill()
    ell(ctx, xo - 3 * k, yc, 8 * k, 9 * k)                # the knob of clay outside
    ctx.set_source_rgba(*A.rgb(col, alpha))
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .8 * alpha))
    ctx.set_line_width(1.6)
    ctx.stroke()
    ell(ctx, xo - 6 * k, yc - 3 * k, 2.6 * k, 2.2 * k)
    ctx.set_source_rgba(*A.rgb(A.mix(A.TERRA, '#ffffff', .35), .7 * alpha))
    ctx.fill()


def crack(ctx, x, a, alpha):
    """the crack in the foot of the amphora, running up from its base as a goes 0..1"""
    if a <= 0:
        return
    pts = [(x + 16, BASE - 4), (x + 5, BASE - 14), (x + 12, BASE - 23), (x - 4, BASE - 30), (x + 3, BASE - 40),
           (x - 8, BASE - 49), (x - 1, BASE + FLOOR * AS + 2)]
    n = 1 + (len(pts) - 1) * A.clamp(a)
    k = int(n)
    ctx.move_to(*pts[0])
    for i in range(1, min(k + 1, len(pts))):
        ctx.line_to(*pts[i])
    if k < len(pts) - 1:
        fr = n - k
        ctx.line_to(A.lerp(pts[k][0], pts[k + 1][0], fr), A.lerp(pts[k][1], pts[k + 1][1], fr))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(3.6)
    ctx.stroke()
    if a > .6:                               # the gap the coins spill from
        ell(ctx, CRACK[0], CRACK[1] + 1, 9, 5 * A.seg(a, .6, 1))
        ctx.fill()


def pedestal(ctx, x, alpha=1.0):
    """the stone drum an amphora stands on: a plinth, a fluted drum, a slab on top"""
    A.rrect(ctx, x - PED_W / 2 - 14, G - 11, PED_W + 28, 13, 3)
    ctx.set_source_rgba(*A.rgb(A.mix(A.MARBLE, A.BG, .62), alpha))
    ctx.fill()
    A.drum(ctx, x - PED_W / 2, BASE + 8, PED_W, PED_H - 18, A.MARBLE, alpha)
    A.rrect(ctx, x - PED_W / 2 - 8, BASE, PED_W + 16, 10, 2)
    ctx.set_source_rgba(*A.rgb(A.mix(A.MARBLE, A.BG, .48), alpha))
    ctx.fill()


def amphora(ctx, a, f, t, alpha=1.0, glow=0.0):
    """an amphora on its drum, cut open to show its coins, with its holes (and, Careless's, the crack in its foot)"""
    x = A1X if a == 1 else A2X
    n = N[a][f]
    body, dark = A.mix(A.TERRA, A.BG, .3), A.mix(A.TERRA, A.INK, .62)
    if glow > 0:
        g = cairo.RadialGradient(x, MOUTH, 4, x, MOUTH, 250)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .55 * glow * alpha))
        g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(g)
        ctx.arc(x, MOUTH, 250, 0, A.TAU)
        ctx.fill()
    ell(ctx, x, G, 96, 12)
    ctx.set_source_rgba(0, 0, 0, .4 * alpha)
    ctx.fill()
    pedestal(ctx, x, alpha)
    ell(ctx, x, BASE + 2, 58, 7)
    ctx.set_source_rgba(0, 0, 0, .35 * alpha)
    ctx.fill()
    _amph_at(ctx, x)                         # the clay, lit from the left
    g = cairo.LinearGradient(x - 31 * AS, 0, x + 31 * AS, 0)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(body, A.BG, .25), alpha))
    g.add_color_stop_rgba(.35, *A.rgb(A.mix(body, '#ffffff', .1), alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(body, A.BG, .45), alpha))
    ctx.set_source(g)
    ctx.fill()
    ctx.save()                               # painted bands on the neck and the shoulder, a key round the foot
    _amph_at(ctx, x)
    ctx.clip()
    for y0, h in ((-106, 3), (-97, 6), (-7, 3)):
        ctx.rectangle(x - 140, BASE + AS * y0, 280, AS * h)
    ctx.set_source_rgba(*A.rgb(dark, alpha))
    ctx.fill()
    ctx.restore()
    A.meander(ctx, BASE + AS * -15, x - 26, x + 26, u=2.8, color=dark, alpha=.9 * alpha)
    # the belly, opened
    yt = BASE + AS * TOP
    ctx.save()
    window(ctx, x)
    ctx.clip()
    g = cairo.LinearGradient(0, yt, 0, BASE + AS * FLOOR)
    g.add_color_stop_rgba(0, *A.rgb(A.INK, alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(dark, A.INK, .45), alpha))
    ctx.set_source(g)
    ctx.paint()
    yf = BASE + AS * FLOOR                   # the bottom, which shows when the coins are gone
    ell(ctx, x, yf + 3, inner(FLOOR) * AS + 6, 9)
    ctx.set_source_rgba(*A.rgb(A.mix(dark, body, .4), alpha))
    ctx.fill()
    if n > .05:
        heap(ctx, x, BASE + AS * heap_top(n), alpha)
    for p in PLAN.values():                  # the coins dropping in from the neck
        k = p['k']
        for d in p['dep']:
            a0, a1 = d + FLY * k, d + (FLY + DROP) * k
            if a0 <= f < a1:
                u = (f - a0) / (a1 - a0)
                y1 = BASE + AS * heap_top(N[a][min(TOTAL - 1, int(a1))])
                coin(ctx, x + 14 * math.sin(d * 2.3), A.lerp(MOUTH, y1, u * u), 13, alpha, .35)
    ctx.move_to(x - 140, yt + 1)
    ctx.line_to(x + 140, yt + 1)
    ctx.set_source_rgba(*A.rgb(A.mix(body, '#ffffff', .2), .9 * alpha))
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()
    ctx.save()                               # the cut edge of the clay
    ctx.rectangle(x - 150, yt, 300, BASE - yt)
    ctx.clip()
    window(ctx, x)
    ctx.set_source_rgba(*A.rgb(A.mix(body, '#ffffff', .2), .9 * alpha))
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()
    for key in HOLES:
        pf = PLUGGED[key] if a == 2 else None
        hole(ctx, x, key, alpha, A.seg(f, pf, pf + 4) if pf is not None else 0.0)
    if a == 1:
        crack(ctx, x, A.eout(A.seg(f, CRACK_AT - 2, CRACK_AT + 5)), alpha)
    # the handles and the outline
    ctx.save()
    ctx.translate(x, BASE)
    ctx.scale(AS, AS)
    for sx in (-1, 1):
        ctx.move_to(sx * 24, -86)
        ctx.curve_to(sx * 40, -90, sx * 40, -108, sx * 11, -106)
    ctx.restore()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(15)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*A.rgb(body, alpha))
    ctx.set_line_width(6.5)
    ctx.stroke()
    _amph_at(ctx, x)
    ctx.set_source_rgba(*A.rgb(A.INK, .9 * alpha))
    ctx.set_line_width(3.6)
    ctx.stroke()
    if glow > .2 and n > 0:                  # light playing on the gold
        for k in range(4):
            ph = t * 2.2 + k * 1.7
            A.sparkle(ctx, x - 50 + 33 * k, BASE + AS * heap_top(n) - 2, 8 + 4 * math.sin(ph),
                      glow * (.5 + .5 * math.sin(ph)))


def leaked(ctx, f, a, alpha):
    """the coins falling out of amphora a: down to the ground, a hop, and gone"""
    for path in LEAKS[a]:
        k = f - path[0][0]
        if 0 <= k < len(path):
            _, x, y, al, turn = path[k]
            coin(ctx, x, y, 10, alpha * al, turn)
            if path[k][2] >= G - 6 and al > .9 and k > 0 and path[k - 1][2] < G - 6:
                A.sparkle(ctx, x, G - 10, 8, .7 * alpha)


def _tag_path(ctx, x0, y, h):
    ctx.new_path()
    ctx.move_to(x0 + 8, y - h / 2)
    ctx.line_to(TAGR - 18, y - h / 2)
    ctx.line_to(TAGR, y)
    ctx.line_to(TAGR - 18, y + h / 2)
    ctx.line_to(x0 + 8, y + h / 2)
    ctx.curve_to(x0, y + h / 2, x0, y + h / 2, x0, y + h / 2 - 8)
    ctx.line_to(x0, y - h / 2 + 8)
    ctx.curve_to(x0, y - h / 2, x0, y - h / 2, x0 + 8, y - h / 2)
    ctx.close_path()


def price_tag(ctx, s, y, to, a, alpha):
    """a price tag on a string: its pointed end at TAGR, its middle at y; the string runs to `to`; a (0..1) shows it"""
    if a <= 0 or alpha <= 0:
        return
    k = A.eback(A.clamp(a))
    al = alpha * A.clamp(a * 2)
    z = A.fit(ctx, s, 31, TAGR - 22 - 50, A.SERIF_BI)
    w = A.measure(ctx, s, z, A.SERIF_BI) + 50
    h = 46
    hx = TAGR - 13
    ctx.save()
    ctx.translate(hx, y)
    ctx.scale(k, k)
    ctx.translate(-hx, -y)
    ctx.move_to(hx, y)                       # the string, sagging a little
    mx, my = (hx + to[0]) / 2, max(y, to[1]) + 12
    ctx.curve_to(mx, my, mx, my, to[0] + 2, to[1])
    ctx.set_source_rgba(*A.rgb(A.mix(A.PARCH, A.MUTED, .4), .85 * al))
    ctx.set_line_width(1.8)
    ctx.stroke()
    x0 = TAGR - w
    ctx.save()
    ctx.translate(2, 5)
    _tag_path(ctx, x0, y, h)
    ctx.set_source_rgba(0, 0, 0, .3 * al)
    ctx.fill()
    ctx.restore()
    _tag_path(ctx, x0, y, h)
    ctx.set_source_rgba(*A.rgb(A.PARCH, al))
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .35), .8 * al))
    ctx.set_line_width(1.6)
    ctx.stroke()
    ctx.arc(hx, y, 4.2, 0, A.TAU)            # the hole the string goes through
    ctx.set_source_rgba(*A.rgb(A.mix(A.PARCH_INK, A.PARCH, .2), al))
    ctx.fill()
    A.text(ctx, s, x0 + (w - 22) / 2 + 2, y + z * .32, z, A.PARCH_INK, family=A.SERIF_BI, alpha=al, shadow=0)
    ctx.restore()


def say(ctx, s, head, size=28, alpha=1.0, cx=GAPX, maxw=200, y_head=None):
    """a word said, on a slip of parchment in the gap between the amphorae, its point at the speaker's head"""
    if alpha <= 0:
        return
    z = size * 1.12
    lines = A.wrap(ctx, s, z, maxw, A.SERIF_BI)
    w = max(A.measure(ctx, l, z, A.SERIF_BI) for l in lines) + z * 1.0
    h = len(lines) * z * 1.1 + z * .62
    hx, hy = head[0], head[1] - 34 * S
    yb = (y_head if y_head is not None else hy) - 26
    bx = A.clamp(cx - w / 2, GAPX - 128, GAPX + 128 - w)
    by = yb - h
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, .3 * alpha)
    A.rrect(ctx, bx + 3, by + 6, w, h, 10)
    ctx.fill()
    A.rrect(ctx, bx, by, w, h, 10)
    tx = A.clamp(hx, bx + 22, bx + w - 22)
    ctx.move_to(tx - 11, yb - 1)
    ctx.line_to(hx, hy)
    ctx.line_to(tx + 11, yb - 1)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.PARCH, alpha))
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .35), .7 * alpha))
    ctx.set_line_width(1.6)
    ctx.stroke()
    for i, l in enumerate(lines):
        A.text(ctx, l, bx + w / 2, by + z * .98 + i * z * 1.1, z, A.PARCH_INK, family=A.SERIF_BI, alpha=alpha,
               shadow=0)
    ctx.restore()


def kylix(ctx, x, y, t, alpha=1.0):
    """a cup in the hand at (x, y), steam rising from it"""
    if alpha <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    for sx in (-1, 1):                       # the handles
        ctx.move_to(sx * 17, -10)
        ctx.curve_to(sx * 27, -12, sx * 27, -2, sx * 15, -4)
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.move_to(-19, -13)                    # the bowl, the stem, the foot
    ctx.curve_to(-17, 0, 17, 0, 19, -13)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.mix(A.TERRA, A.BG, .25), alpha))
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.rectangle(-2.5, -3, 5, 7)
    ctx.fill()
    ell(ctx, 0, 5, 8, 2.4)
    ctx.fill()
    ell(ctx, 0, -13, 19, 3.4)
    ctx.set_source_rgba(*A.rgb('#2a1a12', alpha))
    ctx.fill()
    ctx.set_line_width(1.8)                  # the steam
    for k in (-1, 1):
        ph = t * 2.6 + k
        ctx.move_to(k * 5, -18)
        ctx.curve_to(k * 5 + 6 * math.sin(ph), -28, k * 5 - 6 * math.sin(ph), -38, k * 5 + 3 * math.sin(ph), -48)
        ctx.set_source_rgba(*A.rgb(A.IVORY, .3 * alpha))
        ctx.stroke()
    ctx.restore()


# ---------- the still background: hills, cypresses, the olive tree, the ground ----------
def olive(ctx):
    """an old olive tree in the middle: a twisted trunk, boughs, and a wide crown, dark, silver-grey at the edges"""
    rnd = random.Random(21)
    bark, bark2 = '#1c1815', '#2b251f'
    ctx.move_to(548, G + 2)                  # the trunk
    ctx.curve_to(560, G - 90, 532, G - 170, 556, G - 260)
    ctx.curve_to(568, G - 300, 560, G - 330, 548, G - 352)
    ctx.line_to(604, G - 352)
    ctx.curve_to(612, G - 320, 606, G - 290, 614, G - 250)
    ctx.curve_to(626, G - 160, 630, G - 80, 624, G + 2)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(bark))
    ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (x0, y0), (x1, y1), (x2, y2), w0 in ((((560, G - 330), (500, G - 440), (440, G - 560), 26)),
                                             (((592, G - 330), (650, G - 460), (720, G - 580), 24)),
                                             (((576, G - 340), (560, G - 480), (590, G - 640), 22)),
                                             (((520, G - 420), (470, G - 470), (400, G - 500), 12)),
                                             (((660, G - 450), (720, G - 490), (780, G - 520), 11))):
        ctx.move_to(x0, y0)                  # the boughs, thinning as they go
        ctx.curve_to(x1, y1, x1, y1, x2, y2)
        ctx.set_source_rgba(*A.rgb(bark))
        ctx.set_line_width(w0)
        ctx.stroke()
    ctx.set_source_rgba(*A.rgb(bark2, .8))   # the twist of the bark
    ctx.set_line_width(2.2)
    for k in range(7):
        y0 = G - 26 - k * 44
        ctx.move_to(556 + 5 * math.sin(k), y0)
        ctx.curve_to(572, y0 - 16, 592, y0 - 10, 616 - 4 * math.sin(k), y0 - 30)
    ctx.stroke()
    cx, cy, rx, ry = 586, 860, 235, 150
    blobs = []
    for _ in range(34):
        a, rr = rnd.uniform(0, A.TAU), rnd.random() ** .6
        blobs.append((cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a), rnd.uniform(44, 78)))
    blobs += [(390, 930, 56), (785, 920, 58), (470, 760, 62), (700, 755, 64), (586, 720, 66)]
    for x, y, r in blobs:                    # the crown, dark against the sky
        ell(ctx, x, y, r * 1.3, r * .8)
        ctx.set_source_rgba(*A.rgb('#161b17'))
        ctx.fill()
    for x, y, r in blobs:                    # moonlight on the upper leaves
        ell(ctx, x - r * .22, y - r * .32, r * .95, r * .42)
        ctx.set_source_rgba(*A.rgb('#28312a', .6))
        ctx.fill()
    for _ in range(420):                     # the silver of single leaves, most on the edges of the clusters
        x, y, r = rnd.choice(blobs)
        a = rnd.uniform(math.pi * .9, math.pi * 2.1)
        rr = rnd.uniform(.55, 1.08)
        px, py = x + r * 1.25 * rr * math.cos(a), y + r * .78 * rr * math.sin(a)
        da = a + math.pi / 2 + rnd.uniform(-.5, .5)
        ctx.save()
        ctx.translate(px, py)
        ctx.rotate(da)
        ctx.scale(7.5, 2.3)
        ctx.new_path()
        ctx.arc(0, 0, 1, 0, A.TAU)
        ctx.restore()
        ctx.set_source_rgba(*A.rgb('#8b978a', rnd.uniform(.14, .34)))
        ctx.fill()
    for _ in range(12):                      # a few dark olives
        x, y, r = rnd.choice(blobs)
        ell(ctx, x + rnd.uniform(-r, r), y + rnd.uniform(0, r * .7), 3.4, 4.4)
        ctx.set_source_rgba(*A.rgb('#2a2f22', .9))
        ctx.fill()


def _back():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, A.W, A.H)
    ctx = cairo.Context(s)
    A.hills(ctx, G - 10, '#221d24', seed=13, amp=70, alpha=.9)
    for x, h in ((128, 96), (160, 70), (930, 110), (964, 82)):
        A.cypress(ctx, x, G - 8, h, col='#1a1517')
    A.hills(ctx, G + 2, A.BG, seed=3, amp=16)
    for x, h in ((34, 380), (84, 250), (1046, 430), (998, 280)):
        A.cypress(ctx, x, G + 2, h)
    olive(ctx)
    ctx.rectangle(0, G, A.W, A.H - G)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    ctx.rectangle(0, G, A.W, 2)
    ctx.set_source_rgba(*A.rgb(A.mix(A.BG, '#ffffff', .06)))
    ctx.fill()
    return s


BACK = _back()


# ---------- the two ----------
def tossing(f):
    """how far the throwing arm is up (0..1): it rises before a month's first coin leaves and drops after the last"""
    e = 0.0
    for p in PLAN.values():
        k = p['k']
        e = max(e, env(f, p['dep'][0] - k, p['dep'][-1] + k, max(5.0, 4 * k)))
    return e


def careless(f):
    """Careless's pose, whether he faces left (towards his amphora), and how high he jumps"""
    m, u = month_at(f)
    t = f / A.FPS
    e = tossing(f)
    if e > 0:
        return A.pose('stand', TOSSP, e), True, 0
    if m == 13:
        return A.pose('slump', SITG, A.seg(u, .02, .2)), True, 0
    if m == 1:
        e = env(f, F(1, .3), F(1, .54), 5)
        if e > 0:
            p = dict(A.pose('stand', WAVE, e))
            p['rh'] = (p['rh'][0] + 8 * e * math.sin(t * 15), p['rh'][1] + 3 * e * math.cos(t * 15))
            return p, False, 0
    if m == 6:
        a, b = F(6, .28), F(6, .44)
        if a - 4 <= f < b + 4:
            v = (f - a) / (b - a)
            if v < 0:
                return A.pose('stand', 'crouch', A.seg(f, a - 4, a)), False, 0
            if v < 1:
                return A.pose('crouch', 'air', A.seg(v, 0, .45)), False, -90 * math.sin(math.pi * v)
            return A.pose('air', 'crouch', A.seg(f, b, b + 4)), False, 0
        e = env(f, b + 10, F(6, .64), 6)       # up from the crouch, arms up: «надо брать!»
        if e > 0:
            return A.pose(A.pose('crouch', 'stand', A.seg(f, b + 4, b + 10)), 'win', e), False, 0
    if m == 9:
        e = env(f, F(9, .38), F(9, .5), 5)
        if e > 0:
            return A.pose('stand', SHRUG, e), False, 0
    if m == 12:
        p = A.pose('stand', LOOK, A.seg(f, F(12, .3), F(12, .4)))
        return A.pose(p, 'slump', A.seg(f, F(12, .52), F(12, .68))), True, 0
    return A.POSE['stand'], True, 0


def reach(sh, tg, l1=34.0, l2=30.0):
    """the elbow and the hand of an arm from the shoulder sh reaching for tg (the elbow bends down)"""
    dx, dy = tg[0] - sh[0], tg[1] - sh[1]
    d = A.clamp(math.hypot(dx, dy), abs(l1 - l2) + 1, l1 + l2 - .5)
    a = math.atan2(dy, dx)
    b = math.acos(A.clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    elbow = (sh[0] + l1 * math.cos(a + b), sh[1] + l1 * math.sin(a + b))
    return elbow, (sh[0] + d * math.cos(a), sh[1] + d * math.sin(a))


def plug_target(f):
    """where Careful's right hand is while he plugs the holes, in his own units"""
    loc = [((x + 3 - PX) / S, (y - G) / S) for x, y in (hole_out(2, key) for key, _ in PLUG)]
    rest = WORK['rh']
    times = [pf for _, pf in PLUG]
    if f < times[0] - 1:
        return lerp2(rest, loc[0], A.ease(A.seg(f, times[0] - 8, times[0] - 1)))
    for i in range(len(times)):
        if f < times[i] + 2:
            return loc[i]
        if i + 1 < len(times) and f < times[i + 1] - 1:
            return lerp2(loc[i], loc[i + 1], A.ease(A.seg(f, times[i] + 2, times[i + 1] - 1)))
    return lerp2(loc[-1], rest, A.ease(A.seg(f, times[-1] + 2, times[-1] + 8)))


def careful(f):
    """Careful's pose and where he stands (he faces right, towards his amphora)"""
    m, u = month_at(f)
    e = tossing(f)
    if e > 0:
        return A.pose('stand', TOSSP, e), H2X
    if m == 13:
        return A.pose('stand', 'win', A.seg(u, .04, .16)), H2X
    if m == 1:
        e = env(f, F(1, .4), F(1, .56), 5)
        if e > 0:
            return A.pose('stand', LOOK, e), H2X
    if m == 2:
        k0, k1 = F(2, .14), F(2, .66)
        if k0 <= f < k1:
            up = A.ease(A.seg(f, k0 + 1, k0 + 8)) * (1 - A.ease(A.seg(f, k1 - 8, k1 - 1)))
            wp = dict(WORK)
            wp['re'], wp['rh'] = reach(WORK['neck'], plug_target(f))
            x = A.lerp(H2X, PX, A.ease(A.seg(f, k0, k0 + 7)) * (1 - A.ease(A.seg(f, k1 - 7, k1))))
            return A.pose('stand', wp, up), x
    e = env(f, F(6, .6), F(6, .66), 4)
    if e > 0:                                # a slow shake of the head
        p = dict(A.POSE['stand'])
        p['head'] = (5 * e * math.sin(f * .42), p['head'][1])
        return p, H2X
    return A.POSE['stand'], H2X


# ---------- the words ----------
def title(ctx, a, slide=0.0):
    if a <= 0:
        return
    A.caps(ctx, W.t1, 540, 196 - slide, 66, A.IVORY, alpha=a, maxw=960, weight=1.6)
    A.caps(ctx, W.t2, 540, 318 - slide * .6, 108, A.GOLD, alpha=a, maxw=960, weight=2.2)


def moral(ctx, a):
    """the tablet: the Latin, what it says, a rule, the moral"""
    if a <= 0:
        return
    k = 1 - A.eout(a)
    y0 = 72 + k * 30
    A.tablet(ctx, 70, y0, 940, 428, a)
    A.caps(ctx, LAT, 540, y0 + 86, 46, A.GOLD, alpha=a, maxw=820, weight=.8)
    A.text(ctx, W.latx, 540, y0 + 140, A.fit(ctx, W.latx, 38, 820, A.SERIF_I), A.MUTED, family=A.SERIF_I, alpha=a,
           shadow=0)
    A.rule(ctx, 540, y0 + 186, 260, a)
    z = min(A.fit(ctx, W.m1, 76, 840, A.SERIF_B), A.fit(ctx, W.m2, 76, 840, A.SERIF_B))
    A.text(ctx, W.m1, 540, y0 + 278, z, A.IVORY, family=A.SERIF_B, alpha=a, shadow=0)
    A.text(ctx, W.m2, 540, y0 + 278 + z * 1.12, z, A.GLOW, family=A.SERIF_B, alpha=a, shadow=0)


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
        s = str(int(round(n)))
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


P_SAYS = ((F(1, .3), F(1, .6), 'trifle'), (F(6, .44), F(6, .62), 'grab'), (F(9, .38), F(10, .4), 'empty'),
          (F(12, .46), MONTHS_END + 14, 'bottom'))
V_SAYS = ((F(1, .62), F(2, .6), 'counts'), (F(6, .64), F(7, .7), 'noneed'))


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    m, u = month_at(f)
    end = m == 13
    q = u if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(f, F(7), MONTHS_END)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=30, ymax=.4)
    ctx.set_source_surface(BACK, 0, 0)
    ctx.paint()
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)

    gl = A.seg(q, .05, .25) * (.6 + .2 * math.sin(t * 4)) if end else 0.0
    amphora(ctx, 1, f, t, dim)
    amphora(ctx, 2, f, t, 1.0, glow=gl)
    leaked(ctx, f, 1, dim)
    leaked(ctx, f, 2, 1.0)
    for key in HOLES + ('sale',):
        price_tag(ctx, getattr(W, key), TAGY[key], hole_out(1, key), A.seg(f, FIRST[key], FIRST[key] + 7), dim)

    # the two
    pp, pflip, jump = careless(f)
    P = A.figure(ctx, H1X, G + jump, pp, A.BRONZE, s=S, flip=pflip, alpha=dim)
    hand = P['lh'] if pflip else P['rh']      # the cup stays in the hand on his right, whichever way he turns
    kylix(ctx, hand[0], hand[1] - 4, t, dim)
    vp, vx = careful(f)
    glow = .7 + .3 * math.sin(t * 4) if end else 0
    V = A.figure(ctx, vx, G, vp, A.BLUE, s=S, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)
    for key, pf in PLUG:                      # a glint as each plug goes in
        if 0 <= f - pf < 7:
            x, y = hole_out(2, key)
            A.sparkle(ctx, x - 6, y - 4, 13 * (1 - (f - pf) / 7), .9)

    # the handfuls in the air, and +10 over each mouth as the month begins
    for pm, p in PLAN.items():
        k = p['k']
        for i, d in enumerate(p['dep']):
            if d <= f < d + FLY * k:
                v = (f - d) / (FLY * k)
                for arc, a, sx in ((ARC1, dim, -1), (ARC2, 1.0, 1)):
                    (x0, y0), (x1, y1), (x2, y2) = arc      # a handful spreads: each coin on its own curve
                    jx, jy = FAN[i]
                    x, y = bez2((x0, y0), (x1 + sx * jx, y1 + jy), (x2 + sx * jx * .18, y2), v)
                    coin(ctx, x, y, 15, a, .35 + 5 * v + i)
        a = said(f, START[pm] - 3, START[pm] + 24)
        if a > 0:
            A.text(ctx, '+10', A1X, MOUTH - 34, 46, A.GOLD, family=A.SERIF_B, alpha=a * dim)
            A.text(ctx, '+10', A2X, MOUTH - 34, 46, A.GOLD, family=A.SERIF_B, alpha=a)
    if end:
        for k in range(10):
            ang = k * .63 + t * 1.6
            r = 120 + 20 * math.sin(t * 3 + k)
            A.sparkle(ctx, vx + r * math.cos(ang), G - 120 * S + r * .8 * math.sin(ang), 9 + 5 * math.sin(t * 6 + k),
                      .85 * A.seg(q, .05, .2))

    # what they say, in the gap between the amphorae
    for f0, f1, key in P_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            say(ctx, getattr(W, key), P['head'], alpha=a * (dim if key != 'bottom' else 1), cx=GAPX - 20,
                y_head=G - 150 * S - 34 * S)
    for f0, f1, key in V_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            say(ctx, getattr(W, key), V['head'], alpha=a, cx=GAPX + 20, y_head=G - 150 * S - 34 * S)
    a = said(f, F(6, .2), F(6, .9))
    if a > 0:                                 # the sale: a lure lit in the sky
        A.pill(ctx, W.sales, 540, 572, 44, fg=A.GLOW, alpha=A.clamp(A.eback(a)))
        for k in range(8):
            ang = k * .785 + t * 1.3
            A.sparkle(ctx, 540 + 240 * math.cos(ang), 572 + 64 * math.sin(ang), 8 + 4 * math.sin(t * 7 + k), .8 * a)
    if m == 0:
        a = A.eout(A.seg(u, 0, .45))
        title(ctx, a, (1 - a) * -40)
    elif m < 13:
        title(ctx, 1)
        counter(ctx, m, A.seg(f, START[1], START[1] + 6))
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (N[1][f], N[2][f]), (dim, 1.0))


def events():
    ev = []
    for m in range(1, 13):
        ev.append((landings(m)[0] / A.FPS, 'pop'))           # a handful in: the lyre climbs a step
        ev.append((PLAN[m]['dep'][0] / A.FPS, 'tick'))
    for key in HOLES:
        ev.append((FIRST[key] / A.FPS, 'tick'))              # the first coins out of the holes
    for _, pf in PLUG:
        ev.append((pf / A.FPS, 'tick'))                      # a plug goes in
    ev.append((F(6, .2) / A.FPS, 'bell'))                    # the sale
    ev.append((CRACK_AT / A.FPS, 'thud'))                    # the crack
    ev.append((F(12, .54) / A.FPS, 'thud'))                  # the bottom
    ev.append((MONTHS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (MONTHS_END - INTRO, frame), (OUTRO, frame)]

POSTER = int(F(2, .42))
STILLS = (('intro', 40), ('m1a', int(F(1, .12))), ('m1b', int(F(1, .5))), ('m1c', int(F(1, .8))),
          ('poster', POSTER), ('m3', int(F(3, .5))), ('m5', int(F(5, .5))), ('m6a', int(F(6, .36))),
          ('m6b', int(F(6, .6))), ('m6c', int(F(6, .8))), ('m8', int(F(8, .5))), ('m9', int(F(9, .5))),
          ('m12', int(F(12, .8))), ('end', MONTHS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
