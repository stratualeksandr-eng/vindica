"""Притча дня № 13 — «Что сильнее: молот или капля?»

A year on two boulders of the same banded stone under the app's night sky, a dark vein of flint running through the
middle of both. Force (red) stands on the left one with a sledgehammer: «с одного удара!» — three blows on the first
day, sparks fly, the world shakes, and all there is to show for it is a white scratch. «Бесполезно!» — he lets the
hammer drop, steps back, sits down and dozes off. Drop (lapis) stands on the right one with a small clay jug and lets
one drop fall on the same spot every day: a wet dimple, a hole, then a channel going down through the stone (we see
into it, as in a section). Force lifts his head: «капля? смешно!»; Drop says only «кап.». The days fly. Then the
channel comes down onto the flint — КРЕМЕНЬ — and stops there for months while the drops keep falling and the count
under her name keeps growing. Force gets up: «полгода — и ничего!», picks up his hammer and holds it out to her: «на,
бей молотом!»; «кап.» — and the flint cracks (the bell), and the channel goes on, faster. On the last day of the year
the last drop falls all the way down and out of the bottom: the stone is holed right through — НАСКВОЗЬ! — and the
light of the dawn shows through it. Force drops his hammer; Drop raises her jug and gets a laurel wreath. Under the
names: the blows Force struck and the drops Drop let fall, 3 against 365. The tablet: GVTTA CAVAT LAPIDEM, «Камень
точит / не сила, а частота.»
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
    ru=dict(t1='ЧТО СИЛЬНЕЕ:', t2='МОЛОТ ИЛИ КАПЛЯ?', day='ДЕНЬ',
            force='СИЛА', drop='КАПЛЯ',
            boast='с одного удара!', useless='бесполезно!', mock='капля? смешно!', kap='кап.',
            nothing='полгода — и ничего!', take='на, бей молотом!', flint='КРЕМЕНЬ', through='НАСКВОЗЬ!',
            latx='Капля камень точит. — Овидий', m1='Камень точит', m2='не сила, а частота.'),
    ro=dict(t1='CE E MAI TARE:', t2='CIOCANUL SAU PICĂTURA?', day='ZIUA',
            force='FORȚA', drop='PICĂTURA',
            boast='dintr-o lovitură!', useless='degeaba!', mock='o picătură? serios?', kap='pic.',
            nothing='jumătate de an — nimic!', take='ține, dă cu ciocanul!', flint='CREMENE', through='DE PARTE-N PARTE!',
            latx='Picătura scobește piatra. — Ovidiu', m1='Nu contează cât de tare.', m2='Contează cât de des.'),
    en=dict(t1='WHAT’S STRONGER:', t2='HAMMER OR DROP?', day='DAY',
            force='FORCE', drop='DROP',
            boast='one blow will do!', useless='useless!', mock='a drop? seriously?', kap='drip.',
            nothing='six months — nothing!', take='here, use the hammer!', flint='FLINT', through='RIGHT THROUGH!',
            latx='Dripping water hollows out stone. — Ovid', m1='It’s not how hard.', m2='It’s how often.'),
)
LAT = 'GVTTA CAVAT LAPIDEM'

# ---------- the time ----------
DAYS = 365
INTRO, OUTRO = 48, 126
LEN1, LENS = 100, 14                       # day 1 (the three blows, the first drop); days 2..7, a drop each
START = {1: INTRO}
for _k in range(2, 9):
    START[_k] = INTRO + LEN1 + (_k - 2) * LENS
F_FAST1 = START[8]                         # days 8..150 fly by
F_PLAT = F_FAST1 + 66                      # days 150..260: the flint
F_FAST2 = F_PLAT + 110                     # days 260..365
F_LAST = F_FAST2 + 66                      # the last day: the last drop
DAYS_END = F_LAST + 48
TOTAL = DAYS_END + OUTRO
HIT = (INTRO + 28, INTRO + 48, INTRO + 68)  # Force's three blows
F_LETGO = INTRO + 76                       # he lets the hammer drop
F_CRACK = F_PLAT + 100                     # the flint gives way


def dayv(f):
    """the day frame f shows, with its fraction; 0 before the first"""
    if f < START[1]:
        return 0.0
    if f < START[2]:
        return 1 + (f - START[1]) / LEN1
    if f < F_FAST1:
        return 2 + (f - START[2]) / LENS
    if f < F_PLAT:
        u = (f - F_FAST1) / (F_PLAT - F_FAST1)
        return 8 + 142 * (.35 * u + .65 * u * u)
    if f < F_FAST2:
        return 150 + 110 * (f - F_PLAT) / (F_FAST2 - F_PLAT)
    if f < F_LAST:
        u = (f - F_FAST2) / (F_LAST - F_FAST2)
        return 260 + 105 * (.55 * u + .45 * u * u)
    return float(DAYS)


# ---------- small helpers ----------
def env(f, a, b, ramp):
    """0 before a - ramp, 1 from a to b, 0 again after b + ramp"""
    return A.seg(f, a - ramp, a) * (1 - A.seg(f, b, b + ramp))


def said(f, f0, f1):
    return A.seg(f, f0, f0 + 5) * (1 - A.seg(f, f1 - 5, f1))


def faded(ctx, alpha, draw):
    """draw() as one layer at alpha, so overlapping parts do not show through each other; returns what draw does"""
    if alpha >= 1:
        return draw()
    ctx.push_group()
    r = draw()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    return r


def ell(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, A.TAU)
    ctx.restore()


def catmull(pts, n=12):
    """a smooth curve through pts, n points to a span"""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            u = k / n
            out.append(tuple(.5 * (2 * p1[j] + (p2[j] - p0[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                   + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def lerp2(p, q, u):
    return A.lerp(p[0], q[0], u), A.lerp(p[1], q[1], u)


# ---------- the place ----------
G = 1606                                   # the ground
S = 1.5                                    # the figures' scale
HEROES = ((270, 'force', A.TERRA), (810, 'drop', A.BLUE))   # the names below
# one banded rock split in two by a cleft: each half runs off the frame on its outer side; an outline goes from its foot
# on the left, over the top, to its foot on the right
L_PTS = ((-40, G + 6), (-40, 1070), (6, 1034), (58, 1012), (124, 1000), (206, 994), (286, 992), (352, 996), (408, 1003),
         (448, 1018), (474, 1050), (490, 1108), (482, 1188), (494, 1290), (500, 1400), (494, 1500), (504, G + 6))
R_PTS = ((576, G + 6), (584, 1500), (578, 1396), (590, 1290), (582, 1196), (594, 1114), (622, 1054), (664, 1020),
         (726, 1003), (800, 996), (878, 998), (948, 1005), (1008, 1018), (1058, 1040), (1120, 1076), (1120, G + 6))
RISE = 45                                  # the rock a little higher than drawn above: less empty sky


def _raise(pts):
    return tuple((x, y - RISE * max(0.0, G - y) / (G - 990)) for x, y in pts)


L_PTS, R_PTS = _raise(L_PTS), _raise(R_PTS)
L_CURVE, R_CURVE = catmull(L_PTS, 5), catmull(R_PTS, 5)
BANDS = (1014, 1082, 1152, 1230, 1270, 1342, 1418, 1496)    # where each layer under the top one begins, at x 540
DIP = .05                                  # the layers dip a little to the right, the same in both halves
FLINT = 4                                  # layer 4, from BANDS[3] to BANDS[4], is flint
LAYER = ('#a39684', '#978a79', '#9d907e', '#8b7e6f', '#34323a', '#7f7366', '#877a6b', '#72685c', '#675d52')
FLINT_COL = LAYER[FLINT]


def wav(x, k):
    """the wave in the top of layer k"""
    return 3.2 * math.sin(x / 53 + k * 1.7) + 1.5 * math.sin(x / 17 + k * 2.9)


def band_y(k, x):
    return BANDS[k] + wav(x, k) + (x - 540) * DIP


def top_at(curve, x):
    """the top of a boulder at x"""
    best = None
    for (x0, y0), (x1, y1) in zip(curve, curve[1:]):
        if x0 != x1 and (x0 - x) * (x1 - x) <= 0:
            y = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            best = y if best is None else min(best, y)
    return best


def rock_path(ctx, curve):
    ctx.move_to(*curve[0])
    for p in curve[1:]:
        ctx.line_to(*p)
    ctx.close_path()


# ---------- Drop's jug, and where its drops fall ----------
CLAY, CLAY_D = A.mix(A.TERRA, A.BG, .22), A.mix(A.TERRA, A.INK, .55)
SPOUT = (30, -8)                           # the jug's lip, from the hand that holds it
TILT = math.radians(38)                    # tipped to let a drop go
HOLD = dict(A.POSE['stand'], re=(20, -96), rh=(40, -108))
POUR = dict(A.POSE['stand'], head=(3, -150), re=(28, -104), rh=(58, -114))
NOD = dict(POUR, head=(7, -145), neck=(2, -116))
CX = 800                                   # the channel: right under the jug's lip


JS = S * 1.15                              # the jug's scale


def spout_at(hx, hy, tilt, face, s=JS):
    px, py = SPOUT
    c, sn = math.cos(tilt), math.sin(tilt)
    return hx + face * s * (c * px - sn * py), hy + s * (sn * px + c * py)


def _place_drop():
    rx = CX + 110
    for _ in range(4):
        y = top_at(R_CURVE, rx) + 1
        sx, _sy = spout_at(rx - POUR['rh'][0] * S, y + POUR['rh'][1] * S, TILT, -1)
        rx += CX - sx
    y = top_at(R_CURVE, rx) + 1
    return rx, y, spout_at(rx - POUR['rh'][0] * S, y + POUR['rh'][1] * S, TILT, -1)[1]


RX, RY, SY = _place_drop()                 # where Drop stands, and the height her drops fall from
TOPC = top_at(R_CURVE, CX)                 # the mouth of the channel
HS = G - TOPC                              # the stone's height there
DF = band_y(FLINT - 1, CX) - TOPC          # the channel comes down onto the flint here
DF2 = band_y(FLINT, CX) - TOPC + 16        # and just through it

# ---------- the drops: when each one leaves the jug and when it lands ----------
G_ACC = 2.6                                # px per frame per frame


def fall_frames(h):
    return int(math.ceil(math.sqrt(2 * max(h, 1.0) / G_ACC)))


def _slow():
    """the first seven drops, a day apart: each lands, and the dimple is a little deeper"""
    out, d = [], 0.0
    for k, fl in enumerate([INTRO + 86] + [START[j] + 1 for j in range(2, 8)]):
        land = fl + fall_frames(TOPC + d - SY)
        d += 4.0 if k == 0 else 2.4
        out.append((fl, land, d))
    return out


SLOW = _slow()
D7 = SLOW[-1][2]


def depth(f):
    """how deep the channel under the jug is"""
    if f < F_FAST1:
        d = 0.0
        for _, land, dd in SLOW:
            if f >= land:
                d = dd
        return d
    day = dayv(f)
    if f < F_PLAT:
        return D7 + (DF - D7) * (day - 7) / (150 - 7)
    if f < F_CRACK:
        return DF + 2 * A.seg(day, 150, 250)
    if f < F_FAST2:
        return A.lerp(DF + 2, DF2, A.eout(A.seg(f, F_CRACK, F_CRACK + 8)))
    if f < F_LAST:
        return DF2 + (HS - 12 - DF2) * (day - 260) / 105
    return HS - 12 if f < F_HIT else HS + 10


def _fast():
    """the drops of the days that fly by: one after another, each to the bottom as it is then"""
    launches = list(range(F_FAST1 + 1, F_PLAT, 5)) + list(range(F_PLAT + 3, F_FAST2, 7)) + \
        list(range(F_FAST2 + 2, F_LAST - 18, 5))
    out = []
    for fl in launches:
        k = 1
        while SY + .5 * G_ACC * k * k < TOPC + depth(fl + k):
            k += 1
        out.append((fl, fl + k))
    return out


LAST_LAUNCH = F_LAST + 2
F_HIT = LAST_LAUNCH + fall_frames(TOPC + HS - 12 - SY)   # the last drop goes through
FAST = _fast()


def drops_count(f):
    if f < F_FAST1:
        return sum(1 for _, land, _ in SLOW if f >= land)
    if f < F_LAST:
        return max(7, min(DAYS - 1, int(dayv(f)) - 1))
    return DAYS if f >= F_HIT else DAYS - 1


def opened(f):
    """0 .. 1: the light through the holed stone"""
    return A.eout(A.seg(f, F_HIT, F_HIT + 12))


# ---------- the background and the boulders, drawn once ----------
NIGHT, DAWN = A.sky('night', seed=13), A.sky('dawn', seed=13, moon=False)


FAR = ((-20, 972), (50, 904), (112, 866), (160, 884), (232, 826), (296, 806), (348, 836), (418, 772), (470, 742),
       (522, 764), (580, 806), (640, 786), (702, 826), (764, 866), (832, 846), (902, 884), (962, 862), (1026, 904),
       (1100, 950))
FAR_EDGE = catmull(FAR, 8)


def far(ctx, dawn):
    """the mountains far behind the rock, dark against the sky, the moon on their left slopes"""
    ctx.move_to(FAR_EDGE[0][0], G)
    for p in FAR_EDGE:
        ctx.line_to(*p)
    ctx.line_to(FAR_EDGE[-1][0], G)
    ctx.close_path()
    g = cairo.LinearGradient(0, 740, 0, G)
    g.add_color_stop_rgba(0, *A.rgb(A.mix('#232638', '#3b3346', dawn)))
    g.add_color_stop_rgba(1, *A.rgb(A.mix('#1b1c29', '#5a4038', dawn)))
    ctx.set_source(g)
    ctx.fill()
    ctx.move_to(*FAR_EDGE[0])
    for p in FAR_EDGE[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*A.rgb(A.mix('#4a5070', '#b08a70', dawn), .8))
    ctx.set_line_width(2)
    ctx.stroke()


def _back():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, A.W, A.H)
    ctx = cairo.Context(s)
    A.hills(ctx, G - 10, '#221d24', seed=13, amp=70, alpha=.9)
    for x, h in ((522, 150), (550, 104), (566, 126)):
        A.cypress(ctx, x, G - 4, h)
    A.hills(ctx, G + 2, A.BG, seed=3, amp=16)
    ctx.rectangle(0, G, A.W, A.H - G)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    return s


def _rock(ctx, curve, seed, inner):
    """one half of the rock; inner is the side that faces the cleft: +1 its right (turned from the moon), -1 its left"""
    rnd = random.Random(seed)
    xs = [p[0] for p in curve]
    x0, x1 = min(xs) - 10, max(xs) + 10
    top = min(p[1] for p in curve)
    foot = x1 - 30 if inner > 0 else x0 + 30
    ell(ctx, foot, G + 4, 70, 12)
    ctx.set_source_rgba(*A.rgb(A.INK, .6))
    ctx.fill()
    ctx.save()
    rock_path(ctx, curve)
    ctx.clip()
    ctx.set_source_rgba(*A.rgb(LAYER[0]))
    ctx.paint()
    for k in range(1, len(LAYER)):               # the layers, each from its wavy top down
        ctx.move_to(x0, G + 20)
        x = x0
        while x <= x1:
            ctx.line_to(x, band_y(k - 1, x))
            x += 8
        ctx.line_to(x1, G + 20)
        ctx.close_path()
        ctx.set_source_rgba(*A.rgb(LAYER[k]))
        ctx.fill()
        x = x0
        ctx.move_to(x, band_y(k - 1, x))
        while x <= x1:
            ctx.line_to(x, band_y(k - 1, x))
            x += 8
        if k == FLINT:
            ctx.set_source_rgba(*A.rgb('#77757f', .55))
            ctx.set_line_width(2)
        else:
            ctx.set_source_rgba(*A.rgb(A.INK, .22))
            ctx.set_line_width(1.6)
        ctx.stroke()
    for _ in range(30):                          # the flint's glassy flecks
        fx = rnd.uniform(x0, x1)
        fy = rnd.uniform(band_y(FLINT - 1, fx) + 6, band_y(FLINT, fx) - 5)
        ell(ctx, fx, fy, rnd.uniform(3, 8), rnd.uniform(1, 2.2), rnd.uniform(-.3, .3))
        ctx.set_source_rgba(*A.rgb('#8d8b98', rnd.uniform(.15, .35)))
        ctx.fill()
    for _ in range(190):                         # grains and pebbles
        x, y = rnd.uniform(x0, x1), rnd.uniform(top, G)
        r = rnd.uniform(.8, 2.4)
        ctx.arc(x, y, r, 0, A.TAU)
        if rnd.random() < .6:
            ctx.set_source_rgba(*A.rgb(A.INK, rnd.uniform(.12, .3)))
        else:
            ctx.set_source_rgba(1, .96, .88, rnd.uniform(.06, .14))
        ctx.fill()
    for _ in range(10):
        x, y = rnd.uniform(x0 + 30, x1 - 30), rnd.uniform(top + 60, G - 40)
        if abs(y - (band_y(FLINT - 1, x) + band_y(FLINT, x)) / 2) < 30:
            continue
        ell(ctx, x, y, rnd.uniform(5, 11), rnd.uniform(3, 6), rnd.uniform(-.4, .4))
        ctx.set_source_rgba(*A.rgb(A.mix(LAYER[0], A.INK, rnd.uniform(.1, .35)), .8))
        ctx.fill()
    # the moon is high on the left: the left rock's inner side is in shadow, the right rock's is lit
    if inner > 0:
        g = cairo.LinearGradient(x1 - 150, 0, x1, 0)
        g.add_color_stop_rgba(0, *A.rgb(A.INK, 0))
        g.add_color_stop_rgba(1, *A.rgb(A.INK, .4))
    else:
        g = cairo.LinearGradient(x0, 0, x1, 0)
        g.add_color_stop_rgba(0, 1, .97, .9, .12)
        g.add_color_stop_rgba(.25, 1, .97, .9, 0)
        g.add_color_stop_rgba(.7, *A.rgb(A.INK, 0))
        g.add_color_stop_rgba(1, *A.rgb(A.INK, .22))
    ctx.set_source(g)
    ctx.paint()
    g = cairo.LinearGradient(0, G - 200, 0, G)
    g.add_color_stop_rgba(0, *A.rgb(A.INK, 0))
    g.add_color_stop_rgba(1, *A.rgb(A.INK, .45))
    ctx.set_source(g)
    ctx.paint()
    g = cairo.LinearGradient(0, top - 4, 0, top + 46)
    g.add_color_stop_rgba(0, 1, .97, .9, .16)
    g.add_color_stop_rgba(1, 1, .97, .9, 0)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    rock_path(ctx, curve)
    ctx.set_source_rgba(*A.rgb(A.INK, .85))
    ctx.set_line_width(3)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    rim = [p for p in curve if p[1] < top + 34 and -30 < p[0] < A.W + 30]
    ctx.move_to(*rim[0])
    for p in rim[1:]:
        ctx.line_to(p[0], p[1] + 1.5)
    ctx.set_source_rgba(*A.rgb('#e4d8c2', .4))
    ctx.set_line_width(2)
    ctx.stroke()


def _cracks(ctx, pts, a=.5):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*A.rgb(A.INK, a))
    ctx.set_line_width(1.6)
    ctx.stroke()


def _ammonite(ctx, x, y, r):
    ctx.move_to(x, y)
    for k in range(1, 60):
        a = k * .23
        rr = r * k / 59
        ctx.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    ctx.set_source_rgba(*A.rgb('#e4d8c2', .2))
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.arc(x, y, r + 1, 0, A.TAU)
    ctx.set_source_rgba(*A.rgb(A.INK, .18))
    ctx.set_line_width(1.4)
    ctx.stroke()


def _rocks():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, A.W, A.H)
    ctx = cairo.Context(s)
    _rock(ctx, L_CURVE, 21, 1)
    _rock(ctx, R_CURVE, 22, -1)
    _cracks(ctx, ((60, 1196), (78, 1232), (70, 1262), (90, 1296)))
    _cracks(ctx, ((470, 1430), (452, 1462), (462, 1494)))
    _cracks(ctx, ((1000, 1150), (982, 1188), (994, 1214)))
    _cracks(ctx, ((620, 1420), (640, 1452), (632, 1484), (650, 1512)))
    _ammonite(ctx, 150, 1470, 15)
    _ammonite(ctx, 968, 1520, 11)
    for x in (470, 498, 586, 612):                           # tufts of dry grass at the feet of the rock
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * .32
            ctx.move_to(x + k * 3 - 6, G + 2)
            ctx.line_to(x + k * 3 - 6 + 16 * math.cos(a), G + 2 + 16 * math.sin(a))
        ctx.set_source_rgba(*A.rgb('#2a261e'))
        ctx.set_line_width(2)
        ctx.stroke()
    return s


BACK, ROCKS = _back(), _rocks()

# ---------- Force and his hammer ----------
LH = 96                                    # the hammer's handle, s=1
LEAN = dict(A.POSE['stand'], le=(10, -100), lh=(22, -114), re=(16, -98), rh=(26, -112))
RAISE = dict(head=(-4, -150), neck=(-3, -118), hip=(0, -62), le=(-14, -156), lh=(-8, -192), re=(-2, -158),
             rh=(-4, -194), lk=(-12, -31), lf=(-18, 0), rk=(12, -31), rf=(20, 0))
STRIKE = dict(head=(26, -134), neck=(20, -106), hip=(2, -58), le=(32, -82), lh=(44, -62), re=(38, -80), rh=(48, -60),
              lk=(-10, -29), lf=(-22, 0), rk=(20, -29), rf=(24, 0))
SITG = dict(head=(-4, -104), neck=(-6, -74), hip=(-10, -18), le=(-24, -52), lh=(-34, -22), re=(6, -54), rh=(22, -44),
            lk=(16, -42), lf=(36, -2), rk=(22, -38), rf=(44, -2))
DOZE = dict(SITG, head=(8, -94), neck=(0, -70), re=(10, -50), rh=(26, -42))
MOCK = dict(SITG, head=(-2, -106), re=(20, -84), rh=(46, -96))
CALL = dict(A.POSE['stand'], head=(4, -151), re=(26, -104), rh=(48, -118), le=(-20, -88), lh=(-10, -64))
REACH = dict(A.POSE['crouch'], head=(14, -112), neck=(10, -84), re=(24, -40), rh=(31, -4), le=(20, -44), lh=(28, -10))
OFFER = dict(A.POSE['stand'], head=(4, -151), re=(26, -110), rh=(50, -122), le=(-20, -88), lh=(-8, -66))
GASP = dict(A.POSE['stand'], head=(0, -150), le=(-36, -148), lh=(-14, -176), re=(36, -148), rh=(14, -176))
PHI_RAISE, PHI_OFFER = math.radians(145), math.radians(-22)
LX0, LX1 = 170, 132                        # where he strikes, where he sits


def feet_l(x):
    return top_at(L_CURVE, x) + 1


def head_from_grip(gx, gy, phi, s=S):
    return gx + LH * s * math.cos(phi), gy + LH * s * math.sin(phi)


def face_of(hx, hy, phi):
    """the face of the head that strikes, for a handle at phi from the hands to the head"""
    return hx - 20 * S * math.sin(phi), hy + 20 * S * math.cos(phi)


def _solve_strike():
    """the handle's angle at the blow: the face right on the stone"""
    gx, gy = LX0 + STRIKE['rh'][0] * S, feet_l(LX0) + STRIKE['rh'][1] * S
    phi = math.radians(24)
    for _ in range(10):
        fx, fy = face_of(*head_from_grip(gx, gy, phi), phi)
        phi -= (fy - top_at(L_CURVE, fx)) / (LH * S * math.cos(phi) - 24 * S * math.sin(phi))
    return phi + A.TAU                             # over the top from behind his back


def _solve_lean(x):
    """the handle's angle when he leans on the hammer at x: its head resting on the stone"""
    gx, gy = x + LEAN['rh'][0] * S, feet_l(x) + LEAN['rh'][1] * S
    phi = math.radians(73)
    for _ in range(10):
        hx, hy = head_from_grip(gx, gy, phi)
        low = S * (11 * abs(math.sin(phi)) + 20 * abs(math.cos(phi)))
        phi -= (hy + low - top_at(L_CURVE, hx)) / (LH * S * math.cos(phi))
    return phi


PHI_STRIKE = _solve_strike()
STRIKE_HEAD = head_from_grip(LX0 + STRIKE['rh'][0] * S, feet_l(LX0) + STRIKE['rh'][1] * S, PHI_STRIKE)
FACE = face_of(*STRIKE_HEAD, PHI_STRIKE)
PSI_REST = math.radians(165)               # the dropped hammer: on its face, the handle down on the stone


def _rest_head(psi):
    a = psi - math.pi / 2                      # from the head to the face it stands on
    return FACE[0] - 20 * S * math.cos(a), FACE[1] - 20 * S * math.sin(a)


LX2 = _rest_head(PSI_REST)[0] + LH * S * math.cos(PSI_REST) - REACH['rh'][0] * S   # where he picks it up again
PHI_LEAN0, PHI_LEAN2 = _solve_lean(LX0), _solve_lean(LX2)


def hammer(ctx, hx, hy, psi, s=S, a=1.0):
    """a sledgehammer: its head at (hx, hy), the handle running from it in the direction psi"""
    if a <= 0:
        return
    c, sn = math.cos(psi), math.sin(psi)
    ex, ey = hx + LH * s * c, hy + LH * s * sn
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(hx, hy)
    ctx.line_to(ex + 6 * s * c, ey + 6 * s * sn)
    ctx.set_source_rgba(*A.rgb(A.INK, a))
    ctx.set_line_width(10 * s)
    ctx.stroke()
    ctx.move_to(hx, hy)
    ctx.line_to(ex + 6 * s * c, ey + 6 * s * sn)
    ctx.set_source_rgba(*A.rgb('#7a5a36', a))
    ctx.set_line_width(5.5 * s)
    ctx.stroke()
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(psi)
    A.rrect(ctx, -11 * s, -20 * s, 22 * s, 40 * s, 4 * s)
    ctx.restore()
    ctx.set_source_rgba(*A.rgb(A.INK, a))
    ctx.set_line_width(4 * s)
    ctx.stroke_preserve()
    g = cairo.LinearGradient(hx - 18 * s, hy - 18 * s, hx + 18 * s, hy + 18 * s)
    g.add_color_stop_rgba(0, *A.rgb('#8e8c93', a))
    g.add_color_stop_rgba(1, *A.rgb('#3c3a40', a))
    ctx.set_source(g)
    ctx.fill()
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(psi)
    for yy in (-14, 14):
        ctx.rectangle(-11 * s, yy * s - 1.5 * s, 22 * s, 3 * s)
    ctx.restore()
    ctx.set_source_rgba(*A.rgb(A.BRONZE, .75 * a))
    ctx.fill()


def swing(f):
    """while Force strikes: (pose, the handle's angle from his hands to the head)"""
    r = f - INTRO
    if r < 4:
        return LEAN, PHI_LEAN0
    if r < 22:
        e = A.ease(A.seg(r, 4, 22))
        return A.pose(LEAN, RAISE, e), A.lerp(PHI_LEAN0, PHI_RAISE, e)
    for k, h in enumerate(HIT):
        h -= INTRO
        if r < h:                                  # coming down, faster and faster
            e = A.ein(A.seg(r, h - 6, h)) if r >= h - 6 else 0.0
            if r < h - 6:                          # lifting it again after the blow before
                e2 = A.ease(A.seg(r, HIT[k - 1] - INTRO + 4, h - 6))
                return A.pose(STRIKE, RAISE, e2), A.lerp(PHI_STRIKE, PHI_RAISE, e2)
            return A.pose(RAISE, STRIKE, e), A.lerp(PHI_RAISE, PHI_STRIKE, e)
        if r < h + 4:
            return STRIKE, PHI_STRIKE
    return STRIKE, PHI_STRIKE


def force(f, t):
    """Force: x, pose, and his hammer: ('held', angle) in his hands, or ('down', head x, head y, angle of the handle)"""
    if f < F_LETGO:
        p, phi = swing(f)
        return LX0, p, ('held', phi)
    down = ('down',) + dropped(f)
    if f < F_LETGO + 10:
        return LX0, A.pose(STRIKE, 'stand', A.seg(f, F_LETGO, F_LETGO + 10)), down
    if f < F_LETGO + 26:                           # two steps back
        u = A.seg(f, F_LETGO + 10, F_LETGO + 26)
        x = A.lerp(LX0, LX1, A.ease(u))
        c = math.sin(u * A.TAU)
        p = A.pose('stand', A.pose('stand', 'run2', .4), abs(c)) if c > 0 else A.pose('stand', A.pose('stand', 'run1', .4), -c)
        return x, p, down
    if f < F_LETGO + 38:
        return LX1, A.pose('stand', SITG, A.seg(f, F_LETGO + 26, F_LETGO + 38)), down
    if f < F_PLAT + 6:
        p = A.pose(SITG, DOZE, A.seg(f, 208, 222))
        mk = env(f, 172, 204, 8)                   # «капля? смешно!»
        if mk > 0:
            p = A.pose(p, MOCK, mk)
            p = dict(p, rh=(p['rh'][0] + 4 * mk * math.sin(t * 14), p['rh'][1]))
        return LX1, p, down
    if f < F_PLAT + 18:
        return LX1, A.pose(DOZE, SITG, A.seg(f, F_PLAT + 6, F_PLAT + 18)), down
    if f < F_PLAT + 30:
        return LX1, A.pose(SITG, 'stand', A.seg(f, F_PLAT + 18, F_PLAT + 30)), down
    if f < F_PLAT + 50:                            # «полгода — и ничего!»
        k = env(f, F_PLAT + 32, F_PLAT + 46, 4)
        p = dict(A.pose('stand', CALL, k))
        p['rh'] = (p['rh'][0] + 5 * k * math.sin(t * 11), p['rh'][1] + 2 * k * math.cos(t * 11))
        return LX1, p, down
    if f < F_PLAT + 64:                            # over to the hammer, and down to it
        u = A.seg(f, F_PLAT + 50, F_PLAT + 60)
        x = A.lerp(LX1, LX2, A.ease(u))
        c = math.sin(u * A.TAU) if u < 1 else 0.0
        p = A.pose('stand', A.pose('stand', 'run1', .4), abs(c)) if c > 0 else A.pose('stand', A.pose('stand', 'run2', .4), -c)
        p = A.pose(p, REACH, A.seg(f, F_PLAT + 58, F_PLAT + 64))
        return x, p, down
    if f < F_PLAT + 74:                            # up with it
        e = A.ease(A.seg(f, F_PLAT + 64, F_PLAT + 74))
        phi0 = dropped(f)[2] - math.pi
        return LX2, A.pose(REACH, OFFER, e), ('held', A.lerp(phi0, PHI_OFFER, e))
    if f < F_PLAT + 96:                            # «на, бей молотом!»
        return LX2, OFFER, ('held', PHI_OFFER + .06 * math.sin(t * 9) * env(f, F_PLAT + 76, F_PLAT + 92, 3))
    if f < F_PLAT + 108:
        e = A.ease(A.seg(f, F_PLAT + 96, F_PLAT + 108))
        return LX2, A.pose(OFFER, LEAN, e), ('held', A.lerp(PHI_OFFER, PHI_LEAN2, e))
    if f < F_HIT + 2:
        return LX2, LEAN, ('held', PHI_LEAN2)
    p = A.pose(LEAN, GASP, A.seg(f, F_HIT + 2, F_HIT + 9))   # he clutches his head, and then his arms drop
    if f >= DAYS_END:
        p = A.pose(p, 'slump', A.seg((f - DAYS_END) / OUTRO, .12, .3))
    return LX2, p, ('down',) + dropped(f)


def _lean_head():
    gx, gy = LX2 + LEAN['rh'][0] * S, feet_l(LX2) + LEAN['rh'][1] * S
    return head_from_grip(gx, gy, PHI_LEAN2)


LEAN_HEAD = _lean_head()


def dropped(f):
    """the hammer on the stone: (head x, head y, the handle's direction from the head)"""
    if f < F_HIT:                                  # let go after the third blow: it stays on its face, the handle falls
        u = A.ein(A.seg(f, F_LETGO, F_LETGO + 6))
        b = .06 * math.sin(A.seg(f, F_LETGO + 6, F_LETGO + 12) * math.pi) if f >= F_LETGO + 6 else 0.0
        psi = A.lerp(PHI_STRIKE - math.pi, PSI_REST, u) - b
        return _rest_head(psi) + (psi,)
    u = A.ein(A.seg(f, F_HIT + 2, F_HIT + 9))      # let go in surprise: it falls over forwards
    return LEAN_HEAD[0], LEAN_HEAD[1], A.lerp(PHI_LEAN2 + math.pi, math.radians(367), u)


def draw_force(ctx, f, t):
    x, p, hs = force(f, t)
    P = A.figure(ctx, x, feet_l(x), p, A.TERRA, s=S)
    if hs[0] == 'held':
        gx, gy = P['rh']
        hx, hy = head_from_grip(gx, gy, hs[1])
        hammer(ctx, hx, hy, hs[1] + math.pi)
    else:
        hammer(ctx, hs[1], hs[2], hs[3])
    return P


def scratch(ctx, f):
    """all three blows leave: a white scratch"""
    n = sum(1 for h in HIT if f >= h)
    if n == 0:
        return
    x, y = FACE
    marks = ((-3, 1, -8, 7), (2, 1, 7, 8), (-1, 2, -2, 11), (5, 1, 12, 5), (-6, 1, -13, 4))[:(2, 3, 5)[n - 1]]
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for x0, y0, x1, y1 in marks:
        ctx.move_to(x + x0, y + y0)
        ctx.line_to(x + x1, y + y1)
    ctx.set_source_rgba(*A.rgb('#f3ece0', .85))
    ctx.set_line_width(2)
    ctx.stroke()


RS = random.Random(13)
SPARKS = [[(RS.uniform(-2.8, -.35), RS.uniform(8, 22), RS.uniform(.7, 1.4)) for _ in range(20)] for _ in HIT]
CHIPS = [[(RS.uniform(-2.5, -.6), RS.uniform(4, 9), RS.uniform(1.5, 3.2)) for _ in range(6)] for _ in HIT]


def sparks(ctx, f):
    x, y = FACE
    for k, h in enumerate(HIT):
        tau = f - h
        if not 0 <= tau < 15:
            continue
        u = tau / 15
        g = cairo.RadialGradient(x, y, 2, x, y, 160)
        g.add_color_stop_rgba(0, *A.rgb('#fff4d6', .95 * (1 - u) ** 2))
        g.add_color_stop_rgba(.25, *A.rgb(A.GLOW, .55 * (1 - u) ** 2))
        g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(g)
        ctx.arc(x, y, 160, 0, A.TAU)
        ctx.fill()
        for j in range(4):                         # stone dust
            r = 10 + 34 * A.eout(u) * (1 + .3 * j)
            ctx.arc(x + (j - 1.5) * 16 * u, y - 6 - 18 * u * (j % 2), r, 0, A.TAU)
            ctx.set_source_rgba(*A.rgb('#cfc3b0', .22 * (1 - u)))
            ctx.fill()
        if tau < 5:                                # the blow itself
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for j in range(7):
                a = -math.pi + j * math.pi / 6
                r0, r1 = 22 + 10 * tau, 44 + 18 * tau
                ctx.move_to(x + r0 * math.cos(a), y + r0 * math.sin(a))
                ctx.line_to(x + r1 * math.cos(a), y + r1 * math.sin(a))
            ctx.set_source_rgba(*A.rgb(A.IVORY, .8 * (1 - tau / 5)))
            ctx.set_line_width(3)
            ctx.stroke()
        for ang, sp, sz in SPARKS[k]:
            def pos(tt):
                return x + math.cos(ang) * sp * tt, y + math.sin(ang) * sp * tt + .55 * 1.3 * tt * tt
            px, py = pos(tau)
            qx, qy = pos(max(0.0, tau - 1.4))
            ctx.move_to(qx, qy)
            ctx.line_to(px, py)
            ctx.set_source_rgba(*A.rgb(A.GLOW, .9 * (1 - u)))
            ctx.set_line_width(2.6 * sz)
            ctx.stroke()
            A.sparkle(ctx, px, py, 14 * sz * (1 - u), .95 * (1 - u))
        for ang, sp, sz in CHIPS[k]:
            px = x + math.cos(ang) * sp * tau
            py = y + math.sin(ang) * sp * tau + .55 * 1.6 * tau * tau
            if py < y + 4:
                ctx.rectangle(px - sz / 2, py - sz / 2, sz, sz)
                ctx.set_source_rgba(*A.rgb('#c9bca9', .9 * (1 - u)))
                ctx.fill()


def shake(f):
    for h in HIT:
        tau = f - h
        if 0 <= tau < 9:
            k = (1 - tau / 9) ** 2
            return 6 * k * math.sin(tau * 2.4), 2 * k * math.cos(tau * 3.1)
    return 0.0, 0.0


# ---------- Drop ----------
def drop_state(f, t):
    """Drop: pose and the jug's tilt"""
    if f < INTRO + 76:
        return HOLD, 0.0
    if f < INTRO + 86:
        e = A.ease(A.seg(f, INTRO + 76, INTRO + 86))
        return A.pose(HOLD, POUR, e), TILT * e
    if f < F_FAST1:                                # each day she tips it a little further to let one go
        tip = max(env(f, fl - 3, fl, 3) for fl, _, _ in SLOW)
        return POUR, TILT - .16 * (1 - tip)
    if f < F_HIT + 4:
        p = POUR
        nod = env(f, F_PLAT + 80, F_PLAT + 84, 4)  # «кап.»
        if nod > 0:
            p = A.pose(POUR, NOD, nod)
        return p, TILT + .02 * math.sin(t * 7)
    if f < DAYS_END:
        e = A.ease(A.seg(f, F_HIT + 4, F_HIT + 16))
        return A.pose(POUR, 'stand', e), TILT * (1 - e)
    q = (f - DAYS_END) / OUTRO
    e = A.seg(q, .05, .2)
    return A.pose('stand', 'win', e), -.45 * A.ease(e)


def jug(ctx, x, y, tilt, face, s=JS, a=1.0):
    """a small clay jug held by its handle at (x, y); its lip points the way she faces and dips with tilt"""
    if a <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(face * s, s)
    ctx.rotate(tilt)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # the handle, from the lip back over the hand and down to the shoulder
    ctx.move_to(14, -2)
    ctx.curve_to(6, -10, -4, -4, 4, 14)
    ctx.set_source_rgba(*A.rgb(A.INK, a))
    ctx.set_line_width(7)
    ctx.stroke()
    ctx.move_to(14, -2)
    ctx.curve_to(6, -10, -4, -4, 4, 14)
    ctx.set_source_rgba(*A.rgb(CLAY, a))
    ctx.set_line_width(3.4)
    ctx.stroke()
    # the neck and the lip
    ctx.move_to(12, 14)
    ctx.line_to(14, 0)
    ctx.line_to(23, -1)
    ctx.line_to(31, -9)
    ctx.line_to(26, 3)
    ctx.line_to(25, 14)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(CLAY, a))
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, a))
    ctx.set_line_width(2.2)
    ctx.stroke()
    # the body, a black band round it and a gold line
    ell(ctx, 18, 27, 15, 15.5)
    g = cairo.RadialGradient(13, 21, 2, 18, 27, 17)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(CLAY, '#ffffff', .2), a))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(CLAY, A.INK, .25), a))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, a))
    ctx.set_line_width(2.4)
    ctx.stroke()
    ctx.save()
    ell(ctx, 18, 27, 15, 15.5)
    ctx.clip()
    ctx.rectangle(0, 27, 40, 7)
    ctx.set_source_rgba(*A.rgb(A.INK, .8 * a))
    ctx.fill()
    ctx.rectangle(0, 23.5, 40, 1.4)
    ctx.set_source_rgba(*A.rgb(A.GOLD, .9 * a))
    ctx.fill()
    ctx.restore()
    ctx.rectangle(12, 42, 12, 3)
    ctx.set_source_rgba(*A.rgb(CLAY_D, a))
    ctx.fill()
    ctx.restore()


def drop_at(ctx, x, y, r=7.0, a=1.0, glow=0.0):
    if a <= 0 or r < .6:
        return
    if glow > 0:
        g = cairo.RadialGradient(x, y, 1, x, y, r * 4)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW if glow > 1 else A.LAPIS, .5 * min(1, glow) * a))
        g.add_color_stop_rgba(1, *A.rgb(A.LAPIS, 0))
        ctx.set_source(g)
        ctx.arc(x, y, r * 4, 0, A.TAU)
        ctx.fill()
    A.drop(ctx, x, y, r, a, A.LAPIS)
    ctx.move_to(x, y - r * 1.8)
    ctx.curve_to(x + r * .9, y - r * .4, x + r, y + r * .2, x, y + r)
    ctx.curve_to(x - r, y + r * .2, x - r * .9, y - r * .4, x, y - r * 1.8)
    ctx.set_source_rgba(*A.rgb(A.INK, .55 * a))
    ctx.set_line_width(1.2)
    ctx.stroke()
    ell(ctx, x - r * .35, y - r * .05, r * .22, r * .34)
    ctx.set_source_rgba(1, 1, 1, .85 * a)
    ctx.fill()


def splash(ctx, x, y, tau, wide, a=1.0):
    """a drop landing: a ring and a crown of droplets"""
    if not 0 <= tau < 8:
        return
    u = tau / 8
    w = (18 if wide else 8) * A.eout(u)
    ell(ctx, x, y, 3 + w, 1.5 + w * .18)
    ctx.set_source_rgba(*A.rgb(A.LAPIS, .8 * (1 - u) * a))
    ctx.set_line_width(1.8)
    ctx.stroke()
    for sx, k in ((-1, 1.0), (1, 1.0), (-1, .55), (1, .6)):
        px = x + sx * (2 + w * k)
        py = y - (16 if wide else 11) * k * math.sin(math.pi * min(1, u * 1.2))
        ctx.arc(px, py, 2.4 * (1 - .5 * u), 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.LAPIS, (1 - u) * a))
        ctx.fill()


def drops(ctx, f):
    """the drops in the air, in the channel, and where they land"""
    bottom = TOPC + depth(f)
    flights = [(fl, land) for fl, land, _ in SLOW] + FAST
    for fl, land in flights:
        if fl - 5 <= f < fl:                       # forming on the lip
            k = A.seg(f, fl - 5, fl)
            drop_at(ctx, CX, SY + 4 * k, 7 * k, 1.0)
        elif fl <= f < land:
            k = f - fl
            drop_at(ctx, CX, SY + .5 * G_ACC * k * k, 7, 1.0, .6)
        elif land <= f < land + 8:
            splash(ctx, CX, bottom - 2, f - land, depth(f) < 26)
            if F_PLAT - 2 <= land < F_CRACK:       # on the flint it only glints
                A.sparkle(ctx, CX + 6, bottom - 4, 9 * (1 - (f - land) / 8), .9)
    if LAST_LAUNCH - 5 <= f < LAST_LAUNCH:
        drop_at(ctx, CX, SY + 4 * A.seg(f, LAST_LAUNCH - 5, LAST_LAUNCH), 8 * A.seg(f, LAST_LAUNCH - 5, LAST_LAUNCH), 1.0, 1.0)
    elif LAST_LAUNCH <= f < F_HIT:                 # the last one: all the way down, with a trail
        k = f - LAST_LAUNCH
        for j in (3, 2, 1):
            kk = max(0, k - j * .7)
            drop_at(ctx, CX, SY + .5 * G_ACC * kk * kk, 8 - j, .22 * (4 - j))
        drop_at(ctx, CX, SY + .5 * G_ACC * k * k, 8, 1.0, 1.4)


# ---------- the channel the drops make ----------
def wall(y, side):
    return 1.5 * math.sin(y / 11 + side) + 1.0 * math.sin(y / 5.3 + 2 * side)


def channel_path(ctx, d):
    y0 = TOPC
    if d < 30:
        mw = 6 + d * .7
        ctx.move_to(CX - mw, y0 - 2)
        ctx.curve_to(CX - mw, y0 + d / .75, CX + mw, y0 + d / .75, CX + mw, y0 - 2)
        ctx.close_path()
        return
    hw, mw, fd = 12, 20, 18
    yb = y0 + d - hw
    ctx.move_to(CX - mw, y0 - 2)
    ctx.curve_to(CX - mw * .55, y0 - 1, CX - hw, y0 + 6, CX - hw, y0 + fd)
    n = max(1, int((yb - y0 - fd) / 12))
    for i in range(1, n + 1):
        y = y0 + fd + (yb - y0 - fd) * i / n
        ctx.line_to(CX - hw - wall(y, 0), y)
    ctx.arc_negative(CX, yb, hw, math.pi, 0)
    for i in range(n, 0, -1):
        y = y0 + fd + (yb - y0 - fd) * i / n
        ctx.line_to(CX + hw + wall(y, 1), y)
    ctx.line_to(CX + hw, y0 + fd)
    ctx.curve_to(CX + hw, y0 + 6, CX + mw * .55, y0 - 1, CX + mw, y0 - 2)
    ctx.close_path()


CRACKS = (((0, 0), (-8, 8), (-5, 17), (-16, 26), (-12, 40)), ((0, 0), (9, 9), (6, 20), (17, 29), (13, 42)),
          ((-4, 0), (-20, 5), (-34, 2)), ((4, 0), (22, 6), (36, 3)))


def flint_cracks(ctx, f):
    if f < F_CRACK:
        return
    k = A.eout(A.seg(f, F_CRACK, F_CRACK + 5))
    x, y = CX, TOPC + DF + 2
    flash = 1 - A.seg(f, F_CRACK + 2, F_CRACK + 14)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for pts in CRACKS:
        n = len(pts) - 1
        m = n * k
        ctx.move_to(x + pts[0][0], y + pts[0][1])
        for i in range(1, n + 1):
            if i <= m:
                ctx.line_to(x + pts[i][0], y + pts[i][1])
            else:
                v = m - (i - 1)
                if v > 0:
                    ctx.line_to(x + A.lerp(pts[i - 1][0], pts[i][0], v), y + A.lerp(pts[i - 1][1], pts[i][1], v))
                break
        ctx.set_source_rgba(*A.rgb(A.mix(A.INK, A.GLOW, flash), .85))
        ctx.set_line_width(2.4)
        ctx.stroke()
    if flash > 0:
        g = cairo.RadialGradient(x, y + 16, 2, x, y + 16, 90)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .7 * flash))
        g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(g)
        ctx.arc(x, y + 16, 90, 0, A.TAU)
        ctx.fill()


def channel(ctx, f, t):
    d = depth(f)
    op = opened(f)
    if d > 1.5:                                    # the stone round the mouth is wet
        ell(ctx, CX, TOPC + 3, 26 + min(18, d * .5), 6)
        ctx.set_source_rgba(*A.rgb(A.mix(A.INK, A.LAPIS, .25), .3))
        ctx.fill()
    if d <= .5:
        return
    ctx.save()
    ctx.rectangle(0, 0, A.W, G + 5)
    ctx.clip()
    channel_path(ctx, d)
    g = cairo.LinearGradient(0, TOPC, 0, TOPC + d)
    g.add_color_stop_rgba(0, *A.rgb('#1f1a16'))
    g.add_color_stop_rgba(1, *A.rgb('#0c0a09'))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .7))
    ctx.set_line_width(1.6)
    ctx.stroke()
    if d >= 30 and op < 1:                         # a wet sheen down one wall, the lit edge of the other
        yb = TOPC + d - 12
        ctx.move_to(CX - 8, TOPC + 20)
        ctx.line_to(CX - 8, yb)
        ctx.set_source_rgba(*A.rgb(A.LAPIS, .22 * (1 - op)))
        ctx.set_line_width(1.6)
        ctx.stroke()
        ctx.move_to(CX + 13, TOPC + 18)
        ctx.line_to(CX + 13, yb)
        ctx.set_source_rgba(*A.rgb('#e4d8c2', .14 * (1 - op)))
        ctx.set_line_width(1.4)
        ctx.stroke()
    if d >= 3 and op < 1:                          # the water at the bottom
        rx = min(10, 3 + d * .5)
        ell(ctx, CX, TOPC + d - 2.6, rx, 2.6)
        ctx.set_source_rgba(*A.rgb(A.LAPIS, .7 * (1 - op)))
        ctx.fill()
        ell(ctx, CX - rx * .3, TOPC + d - 3.4, rx * .3, .9)
        ctx.set_source_rgba(1, 1, 1, .6 * (1 - op))
        ctx.fill()
    if op > 0:                                     # holed through: the dawn shows through it
        ctx.save()
        channel_path(ctx, d)
        ctx.clip()
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(op)
        g = cairo.LinearGradient(0, TOPC, 0, G)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .55 * op))
        g.add_color_stop_rgba(1, *A.rgb('#fff3d2', .95 * op * (.92 + .08 * math.sin(t * 7))))
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
        channel_path(ctx, d)
        ctx.set_source_rgba(*A.rgb(A.GLOW, .8 * op))
        ctx.set_line_width(2)
        ctx.stroke()
    ctx.restore()


def flint_tag(ctx, f):
    a = A.seg(f, F_PLAT - 2, F_PLAT + 8) * (1 - A.seg(f, F_CRACK + 8, F_CRACK + 18))
    if a <= 0:
        return
    y = (band_y(FLINT - 1, 912) + band_y(FLINT, 912)) / 2
    A.caps(ctx, W.flint, 912, y + 10, 28, A.GOLD, alpha=a, maxw=180, weight=.5, shadow=.3)


def light(ctx, f, t):
    """the light out of the holed stone: up out of its mouth, over the ground at its foot, and sparks in it"""
    op = opened(f)
    if op <= 0:
        return
    fade = 1 - .45 * A.seg(f, F_HIT + 40, F_HIT + 100)
    ctx.move_to(CX - 12, TOPC)
    ctx.line_to(CX - 80, TOPC - 440)
    ctx.line_to(CX + 80, TOPC - 440)
    ctx.line_to(CX + 12, TOPC)
    ctx.close_path()
    g = cairo.LinearGradient(0, TOPC, 0, TOPC - 440)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .5 * op * fade))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.fill()
    g = cairo.RadialGradient(CX, TOPC, 4, CX, TOPC, 120)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .55 * op))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.arc(CX, TOPC, 120, 0, A.TAU)
    ctx.fill()
    ctx.save()
    ctx.translate(CX, G + 2)
    ctx.scale(1, .16)
    g = cairo.RadialGradient(0, 0, 4, 0, 0, 220)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .75 * op))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.arc(0, 0, 220, 0, A.TAU)
    ctx.fill()
    ctx.restore()
    tau = f - F_HIT
    if 0 <= tau < 20:                              # the moment it goes through
        u = tau / 20
        ctx.arc(CX, G, 20 + 260 * A.eout(u), math.pi, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.GLOW, .8 * (1 - u)))
        ctx.set_line_width(3)
        ctx.stroke()
    for k in range(8):
        u = (t * .55 + k / 8) % 1
        x = CX + 34 * math.sin(k * 2.1 + t * 1.3) * u
        A.sparkle(ctx, x, TOPC - 16 - 230 * u, 11 * (1 - u), .9 * op * (1 - u))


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
    A.text(ctx, W.latx, 540, y0 + 140, A.fit(ctx, W.latx, 40, 820, A.SERIF_I), A.MUTED, family=A.SERIF_I, alpha=a, shadow=0)
    A.rule(ctx, 540, y0 + 186, 260, a)
    z = min(A.fit(ctx, W.m1, 76, 840, A.SERIF_B), A.fit(ctx, W.m2, 76, 840, A.SERIF_B))
    A.text(ctx, W.m1, 540, y0 + 278, z, A.IVORY, family=A.SERIF_B, alpha=a, shadow=0)
    A.text(ctx, W.m2, 540, y0 + 278 + z * 1.12, z, A.GLOW, family=A.SERIF_B, alpha=a, shadow=0)


def slot(ctx, n, size):
    """the width of the widest number with as many digits as n, so a running number does not jitter"""
    return max(A.measure(ctx, str(g) * len(str(n)), size, A.SERIF_B) for g in range(10))


def counter(ctx, d, a=1.0):
    """ДЕНЬ N / 365"""
    if a <= 0 or d < 1:
        return
    dd = min(d, DAYS)
    lw = A.measure(ctx, W.day, 40, A.TITLE, 6)
    sp = A.measure(ctx, ' ', 60, A.SERIF_B)
    sl = slot(ctx, dd, 60)
    tail = f' / {DAYS}'
    sw = A.measure(ctx, tail, 38, A.SERIF_B)
    x0 = 540 - (lw + sp + sl + sw) / 2
    A.text(ctx, W.day, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a, track=6)
    A.text(ctx, str(dd), x0 + lw + sp + sl, 428, 60, A.IVORY, align='right', family=A.SERIF_B, alpha=a)
    A.text(ctx, tail, x0 + lw + sp + sl, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * dd / DAYS, 5)
    ctx.fill()


def hammer_icon(ctx, x, y, a=1.0):
    """a small sledgehammer, leaning"""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(.7)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, -8)
    ctx.line_to(0, 22)
    ctx.set_source_rgba(*A.rgb('#b08a5a', a))
    ctx.set_line_width(4)
    ctx.stroke()
    A.rrect(ctx, -12, -17, 24, 12, 2.5)
    ctx.set_source_rgba(*A.rgb('#c9c6cf', a))
    ctx.fill()
    ctx.restore()


def labels(ctx, counts, dims):
    """the names, the blows struck and the drops let fall, and a bar of them"""
    for (cx, key, col), n, a in zip(HEROES, counts, dims):
        name = getattr(W, key)
        z = A.fit(ctx, name, 30, 290, A.TITLE, 4)
        w = A.measure(ctx, name, z, A.TITLE, 4)
        ctx.arc(cx - w / 2 - 15, 1682, 7, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(col, a))
        ctx.fill()
        A.text(ctx, name, cx + 4, 1692, z, A.IVORY, family=A.TITLE, alpha=a * .9, track=4, stroke=.6)
        s = str(int(n))
        sl = slot(ctx, int(n), 58)
        iw = 30
        x0 = cx - (iw + 14 + sl) / 2
        if key == 'force':
            hammer_icon(ctx, x0 + iw / 2, 1752, a)
        else:
            drop_at(ctx, x0 + iw / 2, 1752, 10, a)
        A.text(ctx, s, x0 + iw + 14, 1768, 58, A.IVORY, align='left', family=A.SERIF_B, alpha=a)
        ctx.set_source_rgba(*A.rgb(A.MUTED, .3 * a))
        ctx.rectangle(cx - 100, 1790, 200, 3)
        ctx.fill()
        if n > 0:
            ctx.set_source_rgba(*A.rgb(col, a))
            ctx.rectangle(cx - 100, 1789, max(3, 200 * min(1.0, n / DAYS)), 5)
            ctx.fill()


F_SAYS = ((30, 64, 'boast'), (F_LETGO - 4, START[2] + 18, 'useless'), (172, 206, 'mock'),
          (F_PLAT + 28, F_PLAT + 64, 'nothing'), (F_PLAT + 66, F_PLAT + 100, 'take'))
D_SAYS = ((200, 230, 'kap'), (F_PLAT + 78, F_PLAT + 106, 'kap'))


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    day = dayv(f)
    end = f >= DAYS_END
    q = (f - DAYS_END) / OUTRO if end else 0.0
    dimk = A.ease(A.seg(q, 0, .25)) if end else 0.0
    dim = 1 - .55 * dimk

    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(day / DAYS, .35, 1)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=30, ymax=.4)
    far(ctx, dawn)
    ctx.set_source_surface(BACK, 0, 0)
    ctx.paint()
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)

    sx, sy = shake(f)
    ctx.save()
    ctx.translate(sx, sy)
    ctx.set_source_surface(ROCKS, 0, 0)
    ctx.paint()
    if dimk > 0:                                   # Force's stone, still whole, goes into the dark
        rock_path(ctx, L_CURVE)
        ctx.set_source_rgba(*A.rgb(A.BG, .4 * dimk))
        ctx.fill()
    scratch(ctx, f)
    channel(ctx, f, t)
    flint_cracks(ctx, f)
    light(ctx, f, t)
    # Force
    PF = faded(ctx, dim, lambda: draw_force(ctx, f, t))
    x, p, _ = force(f, t)
    if 216 <= f < F_PLAT + 14:
        hx, hy = PF['head']
        A.zz(ctx, hx + 18, hy - 30, t, A.seg(f, 216, 226) * (1 - A.seg(f, F_PLAT + 4, F_PLAT + 14)))
    sparks(ctx, f)
    # Drop
    dp, tilt = drop_state(f, t)
    glow = (.7 + .3 * math.sin(t * 4)) if end else 0.0
    PD = A.figure(ctx, RX, RY, dp, A.BLUE, s=S, flip=True, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)
    jug(ctx, PD['rh'][0], PD['rh'][1], tilt, -1)
    drops(ctx, f)
    if end:
        for k in range(10):
            ang = k * .63 + t * 1.6
            r = 112 + 18 * math.sin(t * 3 + k)
            A.sparkle(ctx, RX + r * math.cos(ang), RY - 110 + r * .8 * math.sin(ang), 8 + 4 * math.sin(t * 6 + k),
                      .85 * A.seg(q, .05, .2))
    ctx.restore()

    # what they say
    flint_tag(ctx, f)
    for f0, f1, key in F_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            hx, hy = PF['head']
            A.bubble(ctx, getattr(W, key), hx + 10, hy - 26 * S - 8, 28, alpha=a)
    for f0, f1, key in D_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            hx, hy = PD['head']
            A.bubble(ctx, getattr(W, key), hx - 6, hy - 26 * S - 8, 28, alpha=a)
    a = said(f, F_HIT + 2, DAYS_END + 44)
    if a > 0:                                      # holed right through
        py = TOPC - 330
        A.pill(ctx, W.through, 770, py, 34, fg=A.GLOW, alpha=A.clamp(A.eback(a)))
        for k in range(8):
            ang = k * .785 + t * 1.3
            A.sparkle(ctx, 770 + 250 * math.cos(ang), py + 56 * math.sin(ang), 8 + 4 * math.sin(t * 7 + k), .8 * a)
    if f < INTRO:
        a = A.eout(A.seg(f / INTRO, 0, .45))
        title(ctx, a, (1 - a) * -40)
    elif not end:
        title(ctx, 1)
        counter(ctx, int(day), A.seg(f, START[1], START[1] + 6))
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (sum(1 for h in HIT if f >= h), drops_count(f)), (dim, 1.0))


def events():
    ev = [(h / A.FPS, 'thud') for h in HIT]                          # the three blows
    ev.append(((F_LETGO + 6) / A.FPS, 'tick'))                      # the hammer let fall
    ev += [(land / A.FPS, 'pop') for _, land, _ in SLOW]            # a drop a day: the lyre climbs
    ev += [(land / A.FPS, 'tick') for k, (_, land) in enumerate(FAST) if k % 2 == 0]
    ev.append((F_CRACK / A.FPS, 'bell'))                            # the flint gives way
    ev.append((F_HIT / A.FPS, 'bell'))                              # holed through
    ev.append((DAYS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (DAYS_END - INTRO, frame), (OUTRO, frame)]

POSTER = F_PLAT + 84                       # on the flint: «на, бей молотом!» — «кап.»
STILLS = (('intro', 40), ('blow1', HIT[0] + 1), ('blow3', HIT[2] + 2), ('useless', F_LETGO + 12),
          ('d2', START[2] + 8), ('mock', 192), ('fast1', F_FAST1 + 40), ('plat', F_PLAT + 40), ('poster', POSTER),
          ('crack', F_CRACK + 3), ('fast2', F_FAST2 + 40), ('fall', F_HIT - 6), ('through', F_HIT + 10),
          ('end', DAYS_END + 100))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
