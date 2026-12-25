"""Притча дня № 5 — «Почему нельзя бросать за метр до воды?»

A desert under the app's night sky, the ground below it shown cut open: sand, clay, a band of rock at 12 m and, 30 m
down, a layer of water; a bronze depth gauge runs down the middle. Two dig a well each for a month. Impatience
(terracotta) digs fast: at 9 m «здесь пусто», he climbs out and starts again; at 10 m «и тут пусто»; his third hole
hits the rock at 12 m — «31 м — и ни капли!» — and he sits down on his heap: 31 m dug in all, and nothing. Persistence
(marble) digs one well («по метру в день») and lines it with stone; in the rock it goes slowly and the shovel strikes
sparks («камень — копаю дальше»). On day 28 Impatience comes over and shouts down «брось, там пусто!»; a metre above
the water Persistence answers «ещё чуть-чуть», and on day 30 the spring breaks through: the water fills the well and
lifts him to the top, where he gets a laurel wreath while the night turns to dawn. The tablet: PERFER ET OBDVRA,
«Не меняй колодец. / Копай глубже.»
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
    ru=dict(t1='ПОЧЕМУ НЕЛЬЗЯ БРОСАТЬ', t2='ЗА МЕТР ДО ВОДЫ?', day='ДЕНЬ', unit='м',
            imp='НЕТЕРПЕНИЕ', per='УПОРСТВО', water='ВОДА', found='ВОДА!',
            meter='по метру в день', empty1='здесь пусто', empty2='и тут пусто', drop='31 м — и ни капли!',
            rock='камень — копаю дальше', quit='брось, там пусто!', more='ещё чуть-чуть',
            latx='Терпи и крепись. — Овидий', m1='Не меняй колодец.', m2='Копай глубже.'),
    ro=dict(t1='DE CE SĂ RENUNȚI', t2='LA UN METRU DE APĂ?', day='ZIUA', unit='m',
            imp='NERĂBDAREA', per='PERSEVERENȚA', water='APĂ', found='APĂ!',
            meter='câte un metru pe zi', empty1='nimic aici', empty2='nici aici nimic', drop='31 m — nicio picătură!',
            rock='piatră — sap mai departe', quit='lasă, nu-i nimic acolo!', more='încă puțin',
            latx='Rabdă și fii tare. — Ovidiu', m1='Nu schimba fântâna.', m2='Sapă mai adânc.'),
    en=dict(t1='WHY QUIT', t2='A METER SHORT?', day='DAY', unit='m',
            imp='IMPATIENCE', per='PERSISTENCE', water='WATER', found='WATER!',
            meter='a meter a day', empty1='nothing here', empty2='nothing here either', drop='31 m — not a drop!',
            rock='rock — keep digging', quit='give up, there’s nothing!', more='just a bit more',
            latx='Endure and hold firm. — Ovid', m1='Don’t switch wells.', m2='Dig deeper.'),
)
LAT = 'PERFER ET OBDVRA'

# ---------- the place ----------
SURF = 800                     # the desert floor; below it the ground is shown cut open
PXM = 25                       # px per metre down
AQ = SURF + 30 * PXM           # the water, 30 m down
AQ_BOT = AQ + 3 * PXM          # the bottom of the water layer
ROCK0, ROCK1 = 12.0, 13.6      # the band of rock, in metres
S = .9                         # the figures' scale
GX = 540                       # the depth gauge
HOLES = (270, 110, 430)        # Impatience's holes, in the order he digs them
DEEP = (9.0, 10.0, 12.0)       # … how deep each gets: 31 m in all, the last one down to the rock
SIDE = (-1, 1, 1)              # … the side he climbs out of each: towards where he goes next
HW = 44                        # half a hole's width
PX, WI, LT = 810, 46, 14       # Persistence's well: its middle, half its width inside, the stones lining it
SIT_X, SHOUT_X, BACK_X = 562, 700, 650   # where Impatience sits, shouts down the well, jumps back to
FIN_X = 928                    # Persistence at the end, on his heap
HEROES = ((270, 'imp', A.TERRA), (810, 'per', A.MARBLE))
FULL = 31.0                    # the bars under the names: metres dug


def dy(m):
    return SURF + m * PXM


# ---------- time: a month; slow when he gives up, in the rock and at the end ----------
INTRO, OUTRO = 48, 126
KEYS = ((0, 0.0), (54, 4.0), (96, 5.6), (108, 6.2), (142, 9.0), (182, 10.4), (196, 12.0), (260, 16.0), (300, 18.0),
        (356, 26.6), (414, 28.4), (446, 29.6), (476, 30.0))
STORY = KEYS[-1][0]
DAYS_END = INTRO + STORY
TOTAL = DAYS_END + OUTRO
BT = 446                       # the spring breaks through


def _slopes(keys):
    """the slopes of a monotone cubic through the keys (Fritsch–Carlson)"""
    xs, ys = [k[0] for k in keys], [k[1] for k in keys]
    dl = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
    m = [dl[0]] + [0.0] * (len(xs) - 2) + [dl[-1] * .4]
    for i in range(1, len(xs) - 1):
        h0, h1 = xs[i] - xs[i - 1], xs[i + 1] - xs[i]
        if dl[i - 1] * dl[i] > 0:
            w1, w2 = 2 * h1 + h0, h1 + 2 * h0
            m[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])
    return m


SLOPES = _slopes(KEYS)


def day(f):
    """the days gone by at frame f, a float: 0 in the intro, 30 from the end on"""
    x = f - INTRO
    if x <= 0:
        return 0.0
    if x >= STORY:
        return 30.0
    for i in range(len(KEYS) - 1):
        (x0, y0), (x1, y1) = KEYS[i], KEYS[i + 1]
        if x < x1:
            h = x1 - x0
            s = (x - x0) / h
            return ((2 * s ** 3 - 3 * s * s + 1) * y0 + (s ** 3 - 2 * s * s + s) * h * SLOPES[i]
                    + (3 * s * s - 2 * s ** 3) * y1 + (s ** 3 - s * s) * h * SLOPES[i + 1])


def lin(keys, x):
    if x <= keys[0][0]:
        return keys[0][1]
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return keys[-1][1]


# Persistence: a metre a day, slowly through the rock, the last metre slowest
PER_K = ((0.0, 0.0), (12.0, 12.0), (16.0, 13.6), (28.2, 29.0), (29.6, 30.0))


def per_depth(sf):
    return lin(PER_K, day(INTRO + sf)) if sf < BT else 30.0


# Impatience, in frames from the end of the intro
PLAN = ((0, 54, 'dig', 0), (54, 80, 'quit', 0), (80, 96, 'climb', 0), (96, 108, 'walk', 1),
        (108, 142, 'dig', 1), (142, 166, 'quit', 1), (166, 182, 'climb', 1), (182, 198, 'walk', 2),
        (198, 232, 'dig', 2), (232, 246, 'clang', 2), (246, 278, 'quit', 2), (278, 294, 'climb', 2),
        (294, 310, 'sitdown', 2), (310, 356, 'sit', None), (356, 374, 'go', None), (374, 448, 'shout', None),
        (448, 462, 'startle', None), (462, 10 ** 6, 'stand', None))
DIGS = tuple((f0, f1) for f0, f1, what, k in PLAN if what == 'dig')
I_PER, P_PER, P_PH = 10, 16, .35            # the strokes: Impatience's quick, Persistence's steady
CLANG_PER = 7


def phase(sf):
    for f0, f1, what, k in PLAN:
        if sf < f1:
            return f0, f1, what, k
    return PLAN[-1]


def imp_depths(sf):
    return [DEEP[k] * A.seg(sf, f0, f1) for k, (f0, f1) in enumerate(DIGS)]


def water_y(sf):
    """the top of the water in the well, once the spring is through"""
    if sf < BT:
        return AQ
    return A.lerp(AQ, SURF + 6, A.eout(A.seg(sf, BT, STORY - 2)))


# ---------- the poses (facing right; the shovel in both hands) ----------
DIG_A = dict(head=(16, -126), neck=(10, -98), hip=(-4, -52), le=(26, -76), lh=(32, -62), re=(22, -70), rh=(34, -40),
             lk=(10, -28), lf=(14, 0), rk=(-14, -26), rf=(-18, 0))           # the blade driven in
DIG_B = dict(head=(-4, -150), neck=(-2, -118), hip=(0, -62), le=(18, -112), lh=(20, -134), re=(26, -140),
             rh=(32, -170), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))           # the earth thrown up
SHRUG = dict(head=(0, -150), neck=(0, -118), hip=(0, -62), le=(-28, -108), lh=(-46, -120), re=(28, -108),
             rh=(46, -120), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
WORRY = dict(head=(0, -150), neck=(0, -118), hip=(0, -62), le=(-38, -124), lh=(-28, -158), re=(38, -124),
             rh=(28, -158), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
CLIMB1 = dict(head=(-4, -150), neck=(-2, -118), hip=(-4, -62), le=(10, -140), lh=(18, -170), re=(12, -108),
              rh=(18, -126), lk=(8, -44), lf=(14, -22), rk=(-10, -30), rf=(-8, 0))
CLIMB2 = dict(head=(-4, -150), neck=(-2, -118), hip=(-4, -62), le=(12, -108), lh=(18, -126), re=(10, -140),
              rh=(18, -170), lk=(-10, -30), lf=(-8, 0), rk=(8, -44), rf=(14, -22))
SITG = dict(head=(-12, -110), neck=(-8, -80), hip=(0, -26), le=(-24, -52), lh=(-36, -6), re=(10, -58), rh=(28, -42),
            lk=(28, -28), lf=(58, -8), rk=(32, -24), rf=(64, -6))             # on the ground, leaning back
SHOUT = dict(head=(24, -134), neck=(14, -106), hip=(-2, -60), le=(34, -104), lh=(52, -120), re=(22, -80),
             rh=(16, -50), lk=(8, -30), lf=(10, 0), rk=(-12, -30), rf=(-16, 0))


def dig_pose(sf, period, ph=0.0):
    """a stroke: the blade driven in and held, then the earth thrown up, then down again"""
    c = (sf / period + ph) % 1
    if c < .25:
        w = 0.0
    elif c < .6:
        w = (c - .25) / .35
    else:
        w = 1 - (c - .6) / .4
    return A.pose(DIG_A, DIG_B, w)


def since_stroke(sf, period, ph=0.0):
    """frames since the blade last went in, and which stroke it was"""
    c = sf / period + ph
    n = math.floor(c)
    return (c - n) * period, n


def walk_pose(sf):
    return A.pose('run1', 'run2', .5 + .5 * math.sin(sf * .8))


# ---------- the ground, drawn once ----------
def edge(m, x):
    """where the layer that begins m metres down begins at x: gently wavy, the rock's top and the water level"""
    if m <= 0:
        return float(SURF)
    if m in (ROCK0, 30.0):
        return dy(m)
    a = 2.0 if m == ROCK1 else 5.0
    return dy(m) + a * math.sin(x * .0115 + m * 1.7) + a * .5 * math.sin(x * .031 + m * .4)


STRATA = ((0.0, A.mix(A.BRONZE, A.BG, .58)),                    # the sand on top, a little lit by the moon
          (0.7, A.mix(A.BRONZE, A.BG, .70)),
          (5.5, A.mix(A.TERRA, A.BG, .77)),                     # clay
          (ROCK0, A.mix(A.MUTED, A.BG, .60)),                   # rock
          (ROCK1, A.mix(A.BRONZE, A.BG, .78)),
          (21.0, A.mix(A.BRONZE, A.BG, .83)),
          (28.0, A.mix(A.mix(A.BRONZE, A.BG, .84), A.SKY2, .45)),  # damp, near the water
          (30.0, None))
SAND_LIT = A.mix(A.BRONZE, A.BG, .48)
VOID = '#0d0b0a'
WOOD, IRON = A.mix(A.BRONZE, A.INK, .38), A.mix(A.MUTED, A.IVORY, .25)
STONE = A.mix(A.MARBLE, A.BG, .5)
WATER_TOP, WATER_DEEP = A.mix(A.LAPIS, A.BG, .5), A.mix(A.LAPIS, A.BG, .72)


def layer_col(m):
    col = STRATA[0][1]
    for m0, c in STRATA[:-1]:
        if m >= m0:
            col = c
    return col


def _earth():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, A.W, A.H)
    ctx = cairo.Context(s)
    rnd = random.Random(21)
    xs = list(range(0, A.W + 11, 10))
    for (m0, col), (m1, _) in zip(STRATA, STRATA[1:]):
        ctx.move_to(xs[0], edge(m0, xs[0]))
        for x in xs[1:]:
            ctx.line_to(x, edge(m0, x))
        for x in reversed(xs):
            ctx.line_to(x, edge(m1, x) + 1)
        ctx.close_path()
        ctx.set_source_rgba(*A.rgb(col))
        ctx.fill()
    # the water, then the dark below it
    g = cairo.LinearGradient(0, AQ, 0, AQ_BOT + 36)
    g.add_color_stop_rgba(0, *A.rgb(WATER_TOP))
    g.add_color_stop_rgba(.6, *A.rgb(WATER_DEEP))
    g.add_color_stop_rgba(1, *A.rgb(A.BG))
    ctx.rectangle(0, AQ, A.W, AQ_BOT + 36 - AQ)
    ctx.set_source(g)
    ctx.fill()
    ctx.rectangle(0, AQ_BOT + 35, A.W, A.H - AQ_BOT - 35)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    # darker going down
    g = cairo.LinearGradient(0, SURF, 0, AQ)
    g.add_color_stop_rgba(0, *A.rgb(A.BG, 0))
    g.add_color_stop_rgba(1, *A.rgb(A.BG, .34))
    ctx.rectangle(0, SURF, A.W, AQ - SURF)
    ctx.set_source(g)
    ctx.fill()
    # fine lines in the sand and clay
    ctx.set_line_width(1.5)
    for m in (2.6, 4.2, 7.8, 10.1, 16.4, 18.9, 23.6, 26.2):
        ph = rnd.uniform(0, 6)
        ctx.move_to(0, dy(m))
        for x in xs[1:]:
            ctx.line_to(x, dy(m) + 3 * math.sin(x * .017 + ph) + 1.5 * math.sin(x * .05 + ph))
        ctx.set_source_rgba(*A.rgb(A.mix(layer_col(m), A.INK, .35), .45))
        ctx.stroke()
    # pebbles
    for _ in range(190):
        x, m = rnd.uniform(8, A.W - 8), rnd.uniform(.9, 29.5)
        if ROCK0 - .4 < m < ROCK1 + .3:
            continue
        y, r = dy(m) + rnd.uniform(-3, 3), rnd.uniform(2.4, 7.5)
        col = A.mix(layer_col(m), '#ffffff' if rnd.random() < .6 else A.INK, rnd.uniform(.08, .22))
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(rnd.uniform(-.5, .5))
        ctx.scale(1, rnd.uniform(.5, .75))
        ctx.arc(0, 0, r, 0, A.TAU)
        ctx.restore()
        ctx.set_source_rgba(*A.rgb(col, .9))
        ctx.fill()
    # the rock: a lit top, cracks through it
    y0 = dy(ROCK0)
    ctx.set_source_rgba(*A.rgb(A.mix(layer_col(ROCK0), '#ffffff', .22), .7))
    ctx.set_line_width(2.2)
    ctx.move_to(0, y0 + 1)
    ctx.line_to(A.W, y0 + 1)
    ctx.stroke()
    x = rnd.uniform(10, 40)
    ctx.set_line_width(1.6)
    while x < A.W:
        y1 = edge(ROCK1, x)
        ctx.move_to(x, y0 + 2)
        yy, xx = y0 + 2, x
        while yy < y1 - 2:
            yy = min(y1 - 1, yy + rnd.uniform(8, 14))
            xx += rnd.uniform(-5, 5)
            ctx.line_to(xx, yy)
        ctx.set_source_rgba(*A.rgb(A.INK, .5))
        ctx.stroke()
        if rnd.random() < .6:
            cy = rnd.uniform(y0 + 10, y1 - 8)
            ctx.move_to(x, cy)
            ctx.line_to(x + rnd.uniform(10, 22), cy + rnd.uniform(-3, 3))
            ctx.stroke()
        x += rnd.uniform(26, 58)
    # ripples in the water
    ctx.set_line_width(1.4)
    for k, yy in enumerate((AQ + 16, AQ + 34, AQ + 54)):
        ctx.move_to(0, yy)
        for x in xs[1:]:
            ctx.line_to(x, yy + 2.5 * math.sin(x * .03 + k * 2))
        ctx.set_source_rgba(*A.rgb(A.LAPIS, .16 - .04 * k))
        ctx.stroke()
    # the crust of the desert floor
    ctx.rectangle(0, SURF - 1, A.W, 2.5)
    ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.IVORY, .25), .4))
    ctx.fill()
    return s


EARTH = _earth()
NIGHT, DAWN = A.sky('night', seed=8), A.sky('dawn', seed=8, moon=False)


# ---------- the holes ----------
def jag(y, sd, rough):
    return rough * (2.6 * math.sin(y * .13 + sd) + 1.6 * math.sin(y * .37 + sd * 1.7))


def shaft(ctx, x0, x1, y1, rough, sd):
    """a shaft cut from the surface down to y1 between x0 and x1: a little moonlight at its top"""
    if y1 <= SURF + 1:
        return
    ys = [SURF + k * 8.0 for k in range(int((y1 - SURF) // 8) + 1)] + [y1]
    ctx.move_to(x0 + jag(SURF, sd, rough), SURF - .5)
    for y in ys:
        ctx.line_to(x0 + jag(y, sd, rough), y)
    ctx.curve_to(x0 + 8, y1 + 5, x1 - 8, y1 + 5, x1 - jag(y1, sd + 3, rough), y1)
    for y in reversed(ys):
        ctx.line_to(x1 - jag(y, sd + 3, rough), y)
    ctx.close_path()
    g = cairo.LinearGradient(0, SURF, 0, SURF + 240)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(VOID, A.SKY2, .5)))
    g.add_color_stop_rgba(1, *A.rgb(VOID))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.BG, .4), .35))
    ctx.set_line_width(1.6)
    ctx.stroke()


def hole(ctx, k, d):
    """one of Impatience's holes, dug in a hurry: rough sides and loose earth at the bottom"""
    if d <= .02:
        return
    x, y1 = HOLES[k], dy(d)
    shaft(ctx, x - HW, x + HW, y1, 1.0, k * 2.3)
    ctx.save()
    ctx.translate(x, y1 - 2)
    ctx.scale(1, .32)
    ctx.arc(0, 0, HW - 8, math.pi, A.TAU)
    ctx.restore()
    ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.BG, .62), .9))
    ctx.fill()


def well(ctx, d, sf, t):
    """Persistence's well: one shaft, lined with stone as it goes down; water in it once the spring is through"""
    y1 = dy(d)
    shaft(ctx, PX - WI - LT, PX + WI + LT, y1, .35, 7.1)
    lined = max(0.0, d - 1.0)
    for side in (-1, 1):
        x0 = PX - WI - LT if side < 0 else PX + WI
        for k in range(int(lined + 1e-6)):
            y = SURF + k * PXM
            A.rrect(ctx, x0 + .5, y + 1.5, LT - 1, PXM - 3, 2.5)
            g = cairo.LinearGradient(x0, 0, x0 + LT, 0)
            g.add_color_stop_rgba(0, *A.rgb(A.mix(STONE, A.BG, .25 if side < 0 else 0)))
            g.add_color_stop_rgba(1, *A.rgb(A.mix(STONE, A.BG, 0 if side < 0 else .25)))
            ctx.set_source(g)
            ctx.fill()
            ctx.rectangle(x0 + 1.5, y + 1.5, LT - 3, 2)
            ctx.set_source_rgba(*A.rgb(A.mix(A.MARBLE, '#ffffff', .2), .35))
            ctx.fill()
    wy = water_y(sf)
    if wy < AQ:
        g = cairo.LinearGradient(0, wy, 0, AQ)
        g.add_color_stop_rgba(0, *A.rgb(A.mix(A.LAPIS, A.BG, .42), .95))
        g.add_color_stop_rgba(1, *A.rgb(A.mix(A.LAPIS, A.BG, .6), .95))
        ctx.rectangle(PX - WI, wy, 2 * WI, AQ - wy + 4)
        ctx.set_source(g)
        ctx.fill()
        ctx.set_line_width(2.4)
        ctx.move_to(PX - WI, wy)
        for k in range(1, 13):
            x = PX - WI + 2 * WI * k / 12
            ctx.line_to(x, wy + 2.2 * math.sin(x * .2 + t * 9))
        ctx.set_source_rgba(*A.rgb(A.mix(A.LAPIS, A.IVORY, .5), .85))
        ctx.stroke()
        rnd = random.Random(5)
        for _ in range(12):                    # bubbles rising in it
            bx, ph = rnd.uniform(PX - WI + 8, PX + WI - 8), rnd.random()
            by = AQ - ((t * 160 + ph * 700) % 700)
            if by > wy + 10:
                ctx.arc(bx, by, rnd.uniform(2, 4.5), 0, A.TAU)
                ctx.set_source_rgba(*A.rgb(A.IVORY, .35))
                ctx.fill()


def curb(ctx, grow):
    """the curb of the well, rising at the end: a low round wall of stone, the water glinting inside it"""
    if grow <= 0:
        return
    h = 44 * A.eback(grow)
    r = WI + LT + 14
    x0, x1, top = PX - r, PX + r, SURF - h
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(STONE, A.BG, .5)))
    g.add_color_stop_rgba(.38, *A.rgb(A.mix(STONE, '#ffffff', .1)))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(STONE, A.BG, .55)))
    ctx.rectangle(x0, top, 2 * r, h + 2)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .8))
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.set_source_rgba(*A.rgb(A.INK, .45))
    ctx.set_line_width(1.6)
    ctx.move_to(x0, top + h / 2)
    ctx.line_to(x1, top + h / 2)
    for deg, y0, y1 in ((-60, .5, 1), (-20, .5, 1), (20, .5, 1), (60, .5, 1), (-40, 0, .5), (0, 0, .5), (40, 0, .5)):
        x = PX + r * math.sin(math.radians(deg))
        ctx.move_to(x, top + h * y0)
        ctx.line_to(x, top + h * y1)
    ctx.stroke()
    ctx.save()
    ctx.translate(PX, top)
    ctx.scale(1, .16)
    ctx.arc(0, 0, r + 3, 0, A.TAU)
    ctx.restore()
    ctx.set_source_rgba(*A.rgb(A.mix(STONE, '#ffffff', .18)))
    ctx.fill()
    ctx.save()
    ctx.translate(PX, top + 1)
    ctx.scale(1, .16)
    ctx.arc(0, 0, r - 13, 0, A.TAU)
    ctx.restore()
    ctx.set_source_rgba(*A.rgb(A.mix(A.LAPIS, A.BG, .35)))
    ctx.fill()
    ctx.save()
    ctx.translate(PX - 14, top)
    ctx.scale(1, .2)
    ctx.arc(0, 0, 20, 0, A.TAU)
    ctx.restore()
    ctx.set_source_rgba(*A.rgb(A.IVORY, .35 * A.clamp(grow)))
    ctx.fill()


def heaps(dep, pd):
    """the earth dug out, piled beside each hole: (middle, half-width, height)"""
    out = []
    for k in range(3):
        d = dep[k]
        if d > .05:
            w, h = 24 + 3.2 * math.sqrt(d), 3 + 4.4 * math.sqrt(d)
            for s in (-1, 1):
                out.append((HOLES[k] + s * (HW + w * .92), w, h))
    if pd > .05:
        w, h = 34 + 5.2 * math.sqrt(pd), 3 + 4.8 * math.sqrt(pd)
        for s in (-1, 1):
            out.append((PX + s * (WI + LT + w * .92), w, h))
    return out


def mound_h(x, m):
    xc, w, h = m
    u = (x - xc) / w
    return h * (1 - u * u) ** 1.5 if abs(u) < 1 else 0.0


def ground_y(x, hp):
    return SURF - max([0.0] + [mound_h(x, m) for m in hp])


def cuts(dep, pd):
    out = [(HOLES[k] - HW, HOLES[k] + HW) for k in range(3) if dep[k] > .02]
    if pd > .02:
        out.append((PX - WI - LT, PX + WI + LT))
    return sorted(out)


def draw_heaps(ctx, hp, cs):
    ctx.save()
    prev = 0
    for a, b in cs:
        if a > prev:
            ctx.rectangle(prev, SURF - 140, a - prev, 143)
        prev = max(prev, b)
    ctx.rectangle(prev, SURF - 140, A.W - prev, 143)
    ctx.clip()
    for m in hp:
        xc, w, h = m
        ctx.move_to(xc - w, SURF + 1)
        for j in range(25):
            x = xc - w + 2 * w * j / 24
            ctx.line_to(x, SURF - mound_h(x, m))
        ctx.line_to(xc + w, SURF + 1)
        ctx.close_path()
        g = cairo.LinearGradient(0, SURF - h, 0, SURF)
        g.add_color_stop_rgba(0, *A.rgb(SAND_LIT))
        g.add_color_stop_rgba(1, *A.rgb(A.mix(A.BRONZE, A.BG, .66)))
        ctx.set_source(g)
        ctx.fill()
    ctx.restore()


def rope(ctx, x_stake, x_rope, y1, side):
    """a stake at the rim and a rope over the edge, down the side to y1"""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*A.rgb(A.INK))
    ctx.set_line_width(9)
    ctx.move_to(x_stake, SURF + 2)
    ctx.line_to(x_stake, SURF - 22)
    ctx.stroke()
    ctx.set_source_rgba(*A.rgb(WOOD))
    ctx.set_line_width(5)
    ctx.move_to(x_stake, SURF + 2)
    ctx.line_to(x_stake, SURF - 22)
    ctx.stroke()
    ctx.move_to(x_stake, SURF - 16)
    ctx.curve_to(x_stake - side * 10, SURF - 10, x_rope, SURF - 6, x_rope, SURF + 6)
    ctx.line_to(x_rope + 2, y1 - 4)
    ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.IVORY, .2), .8))
    ctx.set_line_width(2.6)
    ctx.stroke()


# ---------- the shovel, the earth, the sparks ----------
def shovel(ctx, a, b, alpha=1.0):
    """a shovel: the handle from a to b, the blade on beyond b; returns the tip of the blade"""
    if alpha <= 0:
        return b
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay) or 1
    ux, uy = (bx - ax) / L, (by - ay) / L
    px, py = -uy, ux
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(ax, ay)
    ctx.line_to(bx, by)
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(8 * S)
    ctx.stroke()
    ctx.move_to(ax, ay)
    ctx.line_to(bx, by)
    ctx.set_source_rgba(*A.rgb(WOOD, alpha))
    ctx.set_line_width(4.4 * S)
    ctx.stroke()
    bw, bl = 11 * S, 30 * S
    tip = (bx + ux * bl, by + uy * bl)
    ctx.move_to(bx + px * bw * .75, by + py * bw * .75)
    ctx.curve_to(bx + px * bw * 1.1 + ux * bl * .6, by + py * bw * 1.1 + uy * bl * .6,
                 tip[0] + px * bw * .5, tip[1] + py * bw * .5, *tip)
    ctx.curve_to(tip[0] - px * bw * .5, tip[1] - py * bw * .5,
                 bx - px * bw * 1.1 + ux * bl * .6, by - py * bw * 1.1 + uy * bl * .6,
                 bx - px * bw * .75, by - py * bw * .75)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(IRON, alpha))
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(2.2)
    ctx.stroke()
    return tip


def tool_ends(P, mode, flip):
    """where the handle runs: through both hands when digging, hanging from the right hand when carried"""
    if mode == 'dig':
        (lx, ly), (rx, ry) = P['lh'], P['rh']
        L = math.hypot(rx - lx, ry - ly) or 1
        ux, uy = (rx - lx) / L, (ry - ly) / L
        return (lx - ux * 18 * S, ly - uy * 18 * S), (rx + ux * 12 * S, ry + uy * 12 * S)
    rx, ry = P['rh']
    sx = -1 if flip else 1
    if mode == 'raise':                        # held up, the blade on top
        return (rx - sx * 3 * S, ry + 40 * S), (rx + sx * 1 * S, ry - 16 * S)
    return (rx - sx * 2 * S, ry - 14 * S), (rx + sx * 8 * S, ry + 50 * S)


def planted(ctx, x, y=SURF, alpha=1.0, lean=3.0):
    """a shovel stuck upright in the ground at (x, y)"""
    shovel(ctx, (x + lean, y - 96 * S), (x, y - 26 * S), alpha)


def clods(ctx, x, y, sf, period, ph, seed, flip, alpha=1.0):
    """earth loosened by each stroke: a few clods jump from the blade"""
    tau, n = since_stroke(sf, period, ph)
    if tau > 11 or alpha <= 0:
        return
    rnd = random.Random(seed * 1000 + n)
    sx = -1 if flip else 1
    for _ in range(4):
        vx, vy, r = sx * rnd.uniform(-1.2, 2.6), rnd.uniform(3.2, 6.2), rnd.uniform(3, 5.5)
        cx, cy = x + sx * 34 * S + vx * tau, y - vy * tau + .34 * tau * tau
        ctx.arc(cx, cy, r, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(SAND_LIT, alpha * (1 - tau / 11)))
        ctx.fill()


def sparks(ctx, x, y, sf, period, ph, flip, alpha=1.0):
    """the blade on rock: sparks"""
    tau, n = since_stroke(sf, period, ph)
    if tau > 10 or alpha <= 0:
        return
    u = tau / 10
    sx = -1 if flip else 1
    tx, ty = x + sx * 34 * S, y + 2
    g = cairo.RadialGradient(tx, ty, 2, tx, ty, 48)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .55 * (1 - u) * alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.arc(tx, ty, 48, 0, A.TAU)
    ctx.fill()
    for j in range(6):
        a = -math.pi / 2 + (j - 2.5) * .5 + sx * .25
        r = 8 + 42 * u
        A.sparkle(ctx, tx + math.cos(a) * r, ty + math.sin(a) * r * .8, 14 * (1 - u), .95 * alpha)


# ---------- the two ----------
def exit_x(k):
    return HOLES[k] + SIDE[k] * (HW + 20)


def hop_over(x, dep):
    """how high he is lifted as he jumps over an open hole"""
    for k in range(3):
        if dep[k] > .02:
            u = (x - HOLES[k]) / (HW + 10)
            if abs(u) < 1:
                return 58 * (1 - u * u)
    return 0.0


def imp(sf, t, dep, hp):
    """Impatience: x, feet y, pose, flip, the tool ('dig', 'carry' or None), the hole whose rope he uses"""
    if sf < 0:
        return dict(x=HOLES[0], y=SURF - 9 * abs(math.sin(t * 7.5)), p=A.POSE['stand'], flip=False, tool='carry',
                    rope=None)
    f0, f1, what, k = phase(sf)
    v = A.seg(sf, f0, f1)
    if what == 'dig':
        return dict(x=HOLES[k], y=dy(dep[k]), p=dig_pose(sf, I_PER), flip=False, tool='dig', rope=k)
    if what == 'clang':
        return dict(x=HOLES[k], y=dy(dep[k]), p=dig_pose(sf - f0, CLANG_PER), flip=False, tool='dig', rope=k)
    if what == 'quit':
        last = dig_pose(14, CLANG_PER) if k == 2 else dig_pose(f0, I_PER)
        p = A.pose(last, WORRY if k == 2 else SHRUG, A.seg(sf, f0, f0 + 6))
        if k < 2:
            p = dict(p, head=(p['head'][0] + 4 * math.sin(sf * 1.1) * A.seg(sf, f0 + 4, f0 + 8), p['head'][1]))
        return dict(x=HOLES[k], y=dy(dep[k]), p=p, flip=False, tool='carry' if k < 2 else None, rope=k)
    if what == 'climb':
        side = SIDE[k]
        xr = HOLES[k] + side * (HW - 10)
        x = xr - side * 18 * S
        if v < .78:
            y = A.lerp(dy(dep[k]), SURF + 22, v / .78)
            p = A.pose(CLIMB1, CLIMB2, .5 + .5 * math.sin(sf * .78))
            p = A.pose(WORRY if k == 2 else SHRUG, p, A.seg(sf, f0, f0 + 4))
            return dict(x=A.lerp(HOLES[k], x, A.seg(sf, f0, f0 + 4)), y=y, p=p, flip=side < 0,
                        tool='carry' if k < 2 else None, rope=k)
        u = A.seg(v, .78, 1)
        x1 = exit_x(k)
        return dict(x=A.lerp(x, x1, u), y=A.lerp(SURF + 22, ground_y(x1, hp), u) - 30 * math.sin(math.pi * u),
                    p=A.pose(CLIMB1, 'stand', u), flip=side < 0, tool='carry' if k < 2 else None, rope=k)
    if what == 'walk':
        x0, x1 = exit_x(k - 1), HOLES[k]
        x = A.lerp(x0, x1, A.ease(v))
        lift = hop_over(x, dep)
        p = A.pose(walk_pose(sf), 'air', A.seg(lift, 2, 16))
        if v > .9:
            p = A.pose(p, 'stand', A.seg(v, .9, 1))
        return dict(x=x, y=ground_y(x, hp) - lift, p=p, flip=x1 < x0, tool='carry', rope=None)
    if what == 'sitdown':
        x = A.lerp(exit_x(2), SIT_X, A.ease(A.seg(v, 0, .55)))
        return dict(x=x, y=ground_y(x, hp), p=A.pose(walk_pose(sf), SITG, A.seg(v, .5, 1)), flip=False, tool=None,
                    rope=None)
    if what == 'sit':
        p = dict(SITG, head=(SITG['head'][0] + 2 * math.sin(t * 1.3), SITG['head'][1]))
        return dict(x=SIT_X, y=ground_y(SIT_X, hp), p=p, flip=False, tool=None, rope=None)
    if what == 'go':
        if v < .3:
            return dict(x=SIT_X, y=ground_y(SIT_X, hp), p=A.pose(SITG, 'stand', v / .3), flip=False, tool=None,
                        rope=None)
        u = A.seg(v, .3, 1)
        x = A.lerp(SIT_X, SHOUT_X, A.ease(u))
        return dict(x=x, y=ground_y(x, hp), p=walk_pose(sf), flip=False, tool=None, rope=None)
    if what == 'shout':
        p = A.pose('stand', SHOUT, A.seg(sf, f0, f0 + 6))
        bob = 2.5 * math.sin(t * 9) * A.seg(sf, f0 + 4, f0 + 8) * (1 - A.seg(sf, 420, 426))
        p = dict(p, head=(p['head'][0], p['head'][1] + bob), lh=(p['lh'][0], p['lh'][1] + bob))
        return dict(x=SHOUT_X, y=ground_y(SHOUT_X, hp), p=p, flip=False, tool=None, rope=None)
    if what == 'startle':
        x = A.lerp(SHOUT_X, BACK_X, A.ease(v))
        p = A.POSE['air'] if v < .7 else A.pose('air', 'stand', A.seg(v, .7, 1))
        return dict(x=x, y=ground_y(x, hp) - 40 * math.sin(math.pi * v), p=p, flip=False, tool=None, rope=None)
    return dict(x=BACK_X, y=ground_y(BACK_X, hp), p=A.POSE['stand'], flip=False, tool=None, rope=None)


def per(sf, t, q, end, hp):
    """Persistence: x, feet y, pose, flip, the tool"""
    if sf < 0:
        return dict(x=PX - 4, y=SURF, p=A.POSE['stand'], flip=True, tool='carry')
    if sf < BT:
        return dict(x=PX - 4, y=dy(per_depth(sf)), p=dig_pose(sf, P_PER, P_PH), flip=True, tool='dig')
    if not end:
        p = A.pose(dig_pose(BT, P_PER, P_PH), 'air', A.seg(sf, BT, BT + 6))
        return dict(x=PX - 4 + 4 * A.seg(sf, BT, BT + 10), y=water_y(sf) - 1, p=p, flip=True,
                    tool='raise' if sf >= BT + 3 else 'dig')
    u = A.seg(q, 0, .09)
    y1 = ground_y(FIN_X, hp)
    x = A.lerp(PX, FIN_X, A.ease(u))
    y = A.lerp(SURF + 5, y1, u) - 70 * math.sin(math.pi * u)
    if u < 1:
        p = A.POSE['air'] if u < .8 else A.pose('air', 'crouch', A.seg(u, .8, 1))
    else:
        p = A.pose('crouch', 'win', A.seg(q, .09, .18))
    return dict(x=x, y=y, p=p, flip=True, tool='raise' if u < 1 else None)


def faded(ctx, alpha, draw):
    """draw() as one layer at alpha, so overlapping parts do not show through each other; returns what draw does"""
    if alpha >= 1:
        return draw()
    ctx.push_group()
    r = draw()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    return r


# ---------- the sky over the desert, the water layer, the gauge ----------
def horizon(ctx, dawn):
    """the warm band low over the dunes, as at the bottom of the app's sky; brighter at dawn"""
    g = cairo.LinearGradient(0, SURF - 320, 0, SURF)
    g.add_color_stop_rgba(0, *A.rgb('#2a2632', 0))
    g.add_color_stop_rgba(.72, *A.rgb(A.mix('#2a2632', '#b07a5e', dawn), .5 + .15 * dawn))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.SKY3, '#e6b27c', dawn), .75))
    ctx.rectangle(0, SURF - 320, A.W, 320)
    ctx.set_source(g)
    ctx.fill()
    if dawn > 0:
        rg = cairo.RadialGradient(540, SURF, 20, 540, SURF, 620)
        rg.add_color_stop_rgba(0, *A.rgb(A.GLOW, .3 * dawn))
        rg.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(rg)
        ctx.rectangle(0, SURF - 620, A.W, 620)
        ctx.fill()


def dunes(ctx):
    A.hills(ctx, SURF - 4, '#221d24', seed=11, amp=46, alpha=.9)
    for x, h in ((54, 112), (90, 80), (1016, 128), (1052, 88)):
        A.cypress(ctx, x, SURF - 2, h)


def shimmer(ctx, t, lit):
    """the water layer moving a little; brighter round the well once the spring is through"""
    ctx.set_line_width(2)
    for k in range(3):
        yy = AQ + 10 + 19 * k
        ctx.move_to(0, yy)
        for j in range(1, 55):
            x = j * 20
            ctx.line_to(x, yy + 3 * math.sin(x * .021 - t * (1.4 + .3 * k) + k * 1.9))
        ctx.set_source_rgba(*A.rgb(A.mix(A.LAPIS, A.IVORY, .3), .2 - .05 * k))
        ctx.stroke()
    if lit > 0:
        ctx.save()
        ctx.translate(PX, AQ + 30)
        ctx.scale(1, .2)
        rg = cairo.RadialGradient(0, 0, 10, 0, 0, 460)
        rg.add_color_stop_rgba(0, *A.rgb(A.mix(A.LAPIS, A.GLOW, .3), .55 * lit))
        rg.add_color_stop_rgba(1, *A.rgb(A.LAPIS, 0))
        ctx.set_source(rg)
        ctx.arc(0, 0, 460, 0, A.TAU)
        ctx.fill()
        ctx.restore()


def gauge(ctx):
    """the depth gauge down the middle: a tick a metre, a number every five"""
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    ctx.set_source_rgba(*A.rgb(A.INK, .5))
    ctx.set_line_width(6)
    ctx.move_to(GX, SURF + 4)
    ctx.line_to(GX, AQ)
    ctx.stroke()
    col = A.mix(A.GOLD, A.BG, .2)
    ctx.set_source_rgba(*A.rgb(col, .9))
    ctx.set_line_width(2.4)
    ctx.move_to(GX, SURF + 4)
    ctx.line_to(GX, AQ)
    ctx.stroke()
    ctx.set_line_width(2)
    for m in range(1, 31):
        L = 14 if m % 5 == 0 else 6
        ctx.move_to(GX - L, dy(m))
        ctx.line_to(GX + L, dy(m))
    ctx.stroke()
    for m in (5, 10, 15, 20, 25):
        A.text(ctx, str(m), GX + 22, dy(m) + 10, 30, A.IVORY, align='left', family=A.SERIF_B, alpha=.8)
    A.text(ctx, f'30 {W.unit}', GX + 22, AQ + 10, 30, A.IVORY, align='left', family=A.SERIF_B, alpha=.95)
    A.caps(ctx, W.water, 200, AQ + 52, 30, A.mix(A.LAPIS, A.IVORY, .35), alpha=.9, maxw=300, weight=.4)


# ---------- the words: title, counter, names, tablet (as in ep001) ----------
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
    A.text(ctx, W.latx, 540, y0 + 140, A.fit(ctx, W.latx, 40, 820, A.SERIF_I), A.MUTED, family=A.SERIF_I, alpha=a, shadow=0)
    A.rule(ctx, 540, y0 + 186, 260, a)
    z = min(A.fit(ctx, W.m1, 76, 840, A.SERIF_B), A.fit(ctx, W.m2, 76, 840, A.SERIF_B))
    A.text(ctx, W.m1, 540, y0 + 278, z, A.IVORY, family=A.SERIF_B, alpha=a, shadow=0)
    A.text(ctx, W.m2, 540, y0 + 278 + z * 1.12, z, A.GLOW, family=A.SERIF_B, alpha=a, shadow=0)


def counter(ctx, d, a=1.0):
    """ДЕНЬ N / 30; the number sits in a slot as wide as its widest of as many digits, so it does not jitter"""
    if a <= 0:
        return
    dd = min(30, int(d) + 1)
    num = str(dd)
    lw = A.measure(ctx, W.day, 40, A.TITLE, 6)
    sp = A.measure(ctx, ' ', 60, A.SERIF_B)
    slot = max(A.measure(ctx, str(g) * len(num), 60, A.SERIF_B) for g in range(10))
    sw = A.measure(ctx, ' / 30', 38, A.SERIF_B)
    x0 = 540 - (lw + sp + slot + sw) / 2
    A.text(ctx, W.day, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a, track=6)
    A.text(ctx, num, x0 + lw + sp + slot, 428, 60, A.IVORY, align='right', family=A.SERIF_B, alpha=a)
    A.text(ctx, ' / 30', x0 + lw + sp + slot, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * min(1.0, d / 30), 5)
    ctx.fill()


def labels(ctx, dep, pd, dims, drop=0.0):
    """the names, the metres each has dug, and a bar: Impatience's in three pieces, one for each hole"""
    for (cx, key, col), dm in zip(HEROES, dims):
        a = dm
        name = getattr(W, key)
        z = A.fit(ctx, name, 30, 290, A.TITLE, 4)
        w = A.measure(ctx, name, z, A.TITLE, 4)
        ctx.arc(cx - w / 2 - 15, 1682, 7, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(col, a))
        ctx.fill()
        A.text(ctx, name, cx + 4, 1692, z, A.IVORY, family=A.TITLE, alpha=a * .9, track=4, stroke=.6)
        n = sum(dep) if key == 'imp' else pd
        s = f'{int(n + 1e-6)} {W.unit}'
        A.text(ctx, s, cx, 1768, 58, A.IVORY, family=A.SERIF_B, alpha=a)
        ctx.set_source_rgba(*A.rgb(A.MUTED, .3 * a))
        ctx.rectangle(cx - 100, 1790, 200, 3)
        ctx.fill()
        ctx.set_source_rgba(*A.rgb(col, a))
        if key == 'imp':
            x = cx - 100
            for d in dep:
                if d > 0:
                    ww = 200 * d / FULL
                    ctx.rectangle(x, 1789, max(0.0, ww - 4), 5)
                    x += ww
            ctx.fill()
        else:
            if pd > 0:
                ctx.rectangle(cx - 100, 1789, 200 * pd / FULL, 5)
                ctx.fill()
            if drop > 0:
                A.drop(ctx, cx + A.measure(ctx, s, 58, A.SERIF_B) / 2 + 24, 1752, 10, drop, A.LAPIS)


def said(sf, f0, f1):
    return A.seg(sf, f0, f0 + 5) * (1 - A.seg(sf, f1 - 5, f1))


IMP_SAYS = ((56, 92, 'empty1'), (144, 180, 'empty2'), (248, 288, 'drop'), (376, 420, 'quit'))
PER_SAYS = ((6, 48, 'meter'), (200, 244, 'rock'), (404, 446, 'more'))
PILL = (BT + 2, STORY + 16)


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    sf = f - INTRO
    d = day(f)
    end = f >= DAYS_END
    q = (f - DAYS_END) / OUTRO if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    dep = imp_depths(sf)
    pd = per_depth(sf) if sf >= 0 else 0.0
    hp = heaps(dep, pd)

    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(d, 9, 30)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=26, ymax=.36)
    horizon(ctx, dawn)
    dunes(ctx)
    ctx.set_source_surface(EARTH, 0, 0)
    ctx.paint()
    lit = A.seg(sf, BT, BT + 6) * (.55 + .45 * (1 - A.seg(sf, BT + 6, BT + 40)))
    shimmer(ctx, t, lit)
    gauge(ctx)
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)

    # the holes, the heaps beside them, the ropes
    for k in range(3):
        hole(ctx, k, dep[k])
    well(ctx, pd, sf, t)
    draw_heaps(ctx, hp, cuts(dep, pd))
    curb(ctx, A.seg(q, .03, .14) if end else 0)
    I = imp(sf, t, dep, hp)
    if I['rope'] is not None:
        k = I['rope']
        side = SIDE[k]
        rope(ctx, HOLES[k] + side * (HW + 9), HOLES[k] + side * (HW - 10), dy(dep[k]), side)
    if 0 <= sf < STORY:
        rope(ctx, PX + WI + LT + 10, PX + WI - 8, dy(pd), 1)

    # Impatience
    def draw_imp():
        P = A.figure(ctx, I['x'], I['y'], I['p'], A.TERRA, s=S, flip=I['flip'])
        if I['tool']:
            shovel(ctx, *tool_ends(P, I['tool'], I['flip']))
        return P

    if sf >= PLAN[10][0]:                      # his shovel, left stuck in the rock
        planted(ctx, HOLES[2] + 24, dy(DEEP[2]) + 4, lean=-8.0)
    if end:
        I['p'] = A.pose(I['p'], 'slump', A.seg(q, .12, .32))
    PI = faded(ctx, dim, draw_imp)
    f0, f1, what, k = phase(sf) if sf >= 0 else (0, 0, '', None)
    if what == 'dig':
        clods(ctx, I['x'], I['y'], sf, I_PER, 0, 3, False)
    if what == 'clang':
        sparks(ctx, I['x'], I['y'], sf - f0, CLANG_PER, 0, False)

    # Persistence
    Pp = per(sf, t, q, end, hp)
    glow = (.7 + .3 * math.sin(t * 4)) * A.seg(q, .02, .2) if end else 0
    PP = A.figure(ctx, Pp['x'], Pp['y'], Pp['p'], A.MARBLE, s=S, flip=Pp['flip'], glow=glow,
                  wreath=A.seg(q, .14, .3) if end else 0)
    if Pp['tool']:
        shovel(ctx, *tool_ends(PP, Pp['tool'], Pp['flip']))
    if end and q >= .09:
        planted(ctx, FIN_X + 58)
    if 0 <= sf < BT:
        if ROCK0 - .05 <= pd < ROCK1 - .05:
            sparks(ctx, Pp['x'], Pp['y'], sf, P_PER, P_PH, True)
        else:
            clods(ctx, Pp['x'], Pp['y'], sf, P_PER, P_PH, 7, True)
    if BT <= sf < STORY:                       # spray over the rising water
        wy = water_y(sf)
        rnd = random.Random(int(sf))
        for _ in range(9):
            A.drop(ctx, PX + rnd.uniform(-WI + 6, WI - 6), wy - rnd.uniform(6, 60), rnd.uniform(4, 7), .85,
                   A.mix(A.LAPIS, A.IVORY, .4))
    if end and q < .2:                         # it brims over: a splash at the top
        u = A.seg(q, 0, .2)
        rnd = random.Random(9)
        for _ in range(16):
            vx, vy = rnd.uniform(-5, 5), rnd.uniform(7, 13)
            tt = u * 26
            A.drop(ctx, PX + vx * tt, SURF - 4 - vy * tt + .55 * tt * tt, rnd.uniform(4, 7), .9 * (1 - u),
                   A.mix(A.LAPIS, A.IVORY, .4))
    if end:
        hx, hy = PP['neck']
        for j in range(10):
            a = j * .63 + t * 1.6
            r = 112 + 20 * math.sin(t * 3 + j)
            A.sparkle(ctx, hx + r * math.cos(a), hy - 10 + r * .8 * math.sin(a), 9 + 5 * math.sin(t * 6 + j),
                      .85 * A.seg(q, .05, .2))

    # what they say
    hx, hy = PI['head']
    for g0, g1, key in IMP_SAYS:
        a = said(sf, g0, g1)
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx, hy - 34 * S, 28, alpha=a * dim)
    hx, hy = PP['head']
    for g0, g1, key in PER_SAYS:
        a = said(sf, g0, g1)
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx, hy - 34 * S, 28, alpha=a)
    a = said(sf, *PILL)
    if a > 0:
        A.pill(ctx, W.found, PX, water_y(sf) - 150 * S - 84, 30,
               alpha=A.clamp(A.eback(A.seg(sf, PILL[0], PILL[0] + 8)) * a))

    # the words
    if sf < 0:
        a = A.eout(A.seg(f, 0, INTRO * .45))
        title(ctx, a, (1 - a) * -40)
    elif not end:
        title(ctx, 1)
        counter(ctx, d, A.seg(sf, 0, 6))
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, dep, pd, (dim, 1.0), A.seg(q, .1, .3) if end else 0)


def events():
    ev = []
    for k, (f0, f1) in enumerate(DIGS):          # Impatience's quick strokes
        n = math.ceil(f0 / I_PER)
        while n * I_PER < f1:
            ev.append(((INTRO + n * I_PER) / A.FPS, 'tick'))
            n += 1
    f0 = PLAN[9][0]
    for n in range(2):                           # his blade on the rock
        ev.append(((INTRO + f0 + n * CLANG_PER) / A.FPS, 'tick'))
    for f0, f1, what, k in PLAN:                 # he gives up
        if what == 'quit':
            ev.append(((INTRO + f0 + 1) / A.FPS, 'thud'))
    m, sf = 1, 0.0                               # Persistence: a note for each metre
    while sf < BT and m <= 29:
        if per_depth(sf) >= m:
            ev.append(((INTRO + sf) / A.FPS, 'pop'))
            m += 1
        sf += .25
    n = math.ceil(-P_PH)
    while (n - P_PH) * P_PER < BT:               # his blade on the rock
        s0 = (n - P_PH) * P_PER
        if s0 >= 0 and ROCK0 - .05 <= per_depth(s0) < ROCK1 - .05:
            ev.append(((INTRO + s0) / A.FPS, 'tick'))
        n += 1
    ev.append(((INTRO + BT) / A.FPS, 'bell'))    # the spring
    ev.append((DAYS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (STORY, frame), (OUTRO, frame)]

POSTER = INTRO + 410           # a metre above the water: «брось, там пусто!» — «ещё чуть-чуть»
STILLS = (('intro', 40), ('dig1', INTRO + 34), ('quit1', INTRO + 74), ('hop', INTRO + 190), ('rock', INTRO + 222),
          ('drop', INTRO + 262), ('sit', INTRO + 330), ('shout', POSTER), ('burst', INTRO + 462),
          ('end', DAYS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
