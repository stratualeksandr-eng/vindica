"""Притча дня № 2 — «На что ты тратишь силы?»

Two circles lie on the ground under the app's night sky, as the Stoics drew them: the inner one is МОИ ПОСТУПКИ, and
all round it is what is not ours: ПОГОДА (a cloud), ЧУЖОЕ МНЕНИЕ (two theatre masks), ПРОШЛОЕ (a broken amphora).
Two begin a column each in the inner circle. Anxiety (lapis) sets one drum, then runs round the outer circle from one
worry to the next («а вдруг дождь?», «что скажут?», «если бы тогда…»), faster and faster while its lamp burns down;
its column stays one drum high. The Stoic (bronze) sets two drums a month. In month 7 a storm (the weather) blows four
drums off his column — «я же говорил!» — and he says «что ж, дальше.» and goes on. In month 10 Anxiety sits down by
the broken amphora, its lamp out («сил нет…»); after month 12 the Stoic's column gets a capital and he a laurel
wreath, and the night turns to dawn. The tablet: FATA VOLENTEM DVCVNT, NOLENTEM TRAHVNT,
«Не всё в твоей власти. / Твой шаг — всегда.»
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'engine')]  # allegory.py: next to this file or in ../engine
import allegory as A  # noqa: E402
import cairocffi as cairo  # noqa: E402

W = A.Words(
    ru=dict(t1='НА ЧТО ТЫ ТРАТИШЬ', t2='СИЛЫ?', month='МЕСЯЦ', unit='м',
            anx='ТРЕВОГА', sto='СТОИК',
            mine='МОИ ПОСТУПКИ', weather='ПОГОДА', others='ЧУЖОЕ МНЕНИЕ', past='ПРОШЛОЕ',
            rain='а вдруг дождь?', say='что скажут?', ifonly='если бы тогда…', told='я же говорил!',
            calm='что ж, дальше.', spent='сил нет…',
            latx='Судьба ведёт согласного и тащит несогласного. — Сенека',
            m1='Не всё в твоей власти.', m2='Твой шаг — всегда.'),
    ro=dict(t1='PE CE ÎȚI CONSUMI', t2='ENERGIA?', month='LUNA', unit='m',
            anx='NELINIȘTEA', sto='STOICUL',
            mine='FAPTELE MELE', weather='VREMEA', others='GURA LUMII', past='TRECUTUL',
            rain='și dacă plouă?', say='ce-o să zică lumea?', ifonly='dacă atunci…', told='ți-am zis eu!',
            calm='asta e, mai departe.', spent='nu mai pot…',
            latx='Soarta îl duce pe cel ce vrea și-l târăște pe cel ce nu vrea. — Seneca',
            m1='Nu totul depinde de tine.', m2='Pasul tău — mereu.'),
    en=dict(t1='WHERE DOES YOUR', t2='ENERGY GO?', month='MONTH', unit='m',
            anx='WORRY', sto='STOIC',
            mine='MY ACTIONS', weather='WEATHER', others='WHAT OTHERS THINK', past='THE PAST',
            rain='what if it rains?', say='what will people say?', ifonly='if only I’d…', told='told you so!',
            calm='oh well, onward.', spent='I’m drained…',
            latx='Fate leads the willing and drags the unwilling. — Seneca',
            m1='Not everything is up to you.', m2='Your next step always is.'),
)
LAT = 'FATA VOLENTEM DVCVNT, NOLENTEM TRAHVNT'

# the two circles on the ground, seen from a little above: ellipses K times as tall as wide
CX, CY, K = 540, 1430, .22
R_OUT, R_PATH, R_IN = 500, 410, 240      # the outer circle, the path run round it, the inner circle (half-widths)
HOR = 1298                               # the horizon
BW, BH = 136, 28                         # a drum
AX, SX = 448, 636                        # Anxiety's column and the Stoic's, both in the inner circle
TOP = CY - 12                            # the top of a plinth
HEROES = ((270, 'anx', A.BLUE), (810, 'sto', A.BRONZE))
FULL = 20                                # the Stoic's drums at the end: the scale of the bars under the names

LEN = {1: 36, 2: 48, 3: 60, 4: 54, 5: 30, 6: 30, 7: 78, 8: 30, 9: 30, 10: 36, 11: 24, 12: 24}
INTRO, OUTRO = 48, 126
START = {}
f = INTRO
for m in range(1, 13):
    START[m] = f
    f += LEN[m]
MONTHS_END = f
TOTAL = f + OUTRO
LOST = 4                                 # the drums the storm takes

CLOUD, STORM_AT = (200, 862), (600, 720)     # the cloud at home and over the Stoic
MASKS = (906, 884)
AMPHORA = (150, 1514)
TH_CLOUD, TH_MASKS, TH_PAST = 195, 365, 490  # where Anxiety stops on the path, in degrees (365 = 5, 490 = 130)

NIGHT, DAWN = A.sky('night', seed=5), A.sky('dawn', seed=5, moon=False)

WORRY = dict(head=(0, -150), neck=(0, -118), hip=(0, -62), le=(-38, -124), lh=(-28, -158), re=(38, -124),
             rh=(28, -158), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
POINT = dict(head=(4, -150), neck=(2, -118), hip=(0, -62), le=(-19, -90), lh=(-25, -62), re=(34, -118),
             rh=(68, -130), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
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
    """the frame at progress u of month m (13: the end)"""
    return START[m] + u * LEN[m] if m <= 12 else MONTHS_END + u * OUTRO


def ellipse(ctx, rx, cx=CX, cy=CY):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, rx * K)
    ctx.arc(0, 0, 1, 0, A.TAU)
    ctx.restore()


def path_pt(th, r=R_PATH):
    a = math.radians(th)
    return CX + r * math.cos(a), CY + r * K * math.sin(a)


def depth(th):
    """-1 at the back of the circle, 1 at the front"""
    return math.sin(math.radians(th))


def scale_at(th):
    return .8 + .2 * (depth(th) + 1) / 2


def hop(u):
    """a step up onto the next drum: (lift above the old top, pose)"""
    if u < .14:
        return 0, A.pose('stand', 'crouch', u / .14)
    if u < .62:
        v = A.seg(u, .14, .62)
        p = A.pose('crouch', 'air', v / .3) if v < .3 else A.pose('air', 'crouch', (v - .7) / .3) if v > .7 else A.POSE['air']
        return BH * v + 160 * v * (1 - v), p
    return BH, A.pose('crouch', 'stand', A.seg(u, .62, .86))


# ---------- the Stoic: two drums a month, whatever the month ----------
def sto_base(m):
    """the Stoic's drums at the start of month m (13: the end)"""
    return 2 * (m - 1) - (LOST if m > 7 else 0)


def two_hops(base, u, a=0.0, b=1.0):
    if u < a:
        return base, base * BH, A.POSE['stand']
    v = A.seg(u, a, b) * 2
    if v >= 2:
        return base + 2, (base + 2) * BH, A.POSE['stand']
    k = int(v)
    uu = v - k
    lift, p = hop(uu)
    return base + k + A.ease(A.seg(uu, .3, .48)), (base + k) * BH + lift, p


def sto(m, u):
    """(drums standing, lift of the feet above the plinth, pose)"""
    if m == 0:
        return 0, 0, A.POSE['stand']
    if m == 13:
        n = sto_base(13)
        return n, n * BH + 26 * A.eout(A.seg(u, .02, .12)), A.pose('stand', 'win', A.seg(u, .05, .2))
    if m != 7:
        return two_hops(sto_base(m), u)
    n = sto_base(7)                     # the storm
    if u < .26:
        return n, n * BH, A.pose('stand', 'crouch', A.seg(u, .12, .22))
    if u < .44:
        return n - LOST, A.lerp(n, n - LOST, A.ein(A.seg(u, .27, .36))) * BH, A.POSE['crouch']
    if u < .62:
        return n - LOST, (n - LOST) * BH, A.pose('crouch', 'stand', A.seg(u, .44, .56))
    return two_hops(n - LOST, u, .62, 1.0)


# where the storm's drums land: centre x, bottom y, angle; furthest first
FALLEN = ((846, 1386, .06), (790, 1402, 0.0), (804, 1376, -.3), (858, 1422, .04))


def fallen(ctx, f, dim):
    """the four top drums of the Stoic's column, blown off by the storm and lying where they fell"""
    if f < F(7, .26):
        return
    n = sto_base(7)
    for k in range(LOST):
        i = n - 1 - k                    # the top one goes first
        v = A.seg(f, F(7, .26 + .02 * k), F(7, .46 + .02 * k))
        x0, y0 = SX, TOP - (i + .5) * BH
        lx, ly, la = FALLEN[k]
        x = A.lerp(x0, lx, A.eout(v))
        y = A.lerp(y0, ly - BH / 2, v * v)
        ang = A.lerp(0, la, v) + .5 * math.sin(math.pi * v) * (1 if k % 2 else -1)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(ang)
        A.drum(ctx, -BW / 2, -BH / 2, BW, BH, A.BRONZE, dim)
        ctx.restore()


# ---------- Anxiety: one drum, then round and round the outer circle ----------
PATH = (  # frame from, frame to, angle from, angle to, what it does
    (F(2, .36), F(2, .55), 150, TH_CLOUD, 'run'),
    (F(2, .55), F(3, .30), TH_CLOUD, TH_CLOUD, 'worry'),
    (F(3, .30), F(3, .85), TH_CLOUD, TH_MASKS, 'run'),
    (F(3, .85), F(4, .30), TH_MASKS, TH_MASKS, 'worry'),
    (F(4, .30), F(4, .78), TH_MASKS, TH_PAST, 'run'),
    (F(4, .78), F(5, .32), TH_PAST, TH_PAST, 'sit'),
    (F(5, .32), F(7, .12), TH_PAST, TH_MASKS + 360, 'run'),
    (F(7, .12), F(7, .80), TH_MASKS + 360, TH_MASKS + 360, 'storm'),
    (F(7, .80), F(9, .75), TH_MASKS + 360, TH_PAST + 360, 'jog'),
    (F(9, .75), TOTAL + 1, TH_PAST + 360, TH_PAST + 360, 'end'),
)


def running(f, rate):
    v = .5 - .5 * math.cos(A.TAU * f / A.FPS * rate)
    return A.pose('run1', 'run2', v), 7 * abs(math.sin(math.pi * f / A.FPS * rate * 2))


def anx_drums(f):
    if f < F(1, .25):
        return 0
    return A.ease(A.seg(A.seg(f, F(1, .25), F(1, .75)), .3, .48))


def anx(f):
    """Anxiety: (x, feet y, pose, flip, scale, depth)"""
    if f < F(1, .25):
        return AX, TOP, A.POSE['stand'], False, 1.0, 0.0
    if f < F(1, .75):
        lift, p = hop(A.seg(f, F(1, .25), F(1, .75)))
        return AX, TOP - lift, p, False, 1.0, 0.0
    if f < F(2, .15):
        return AX, TOP - BH, A.POSE['stand'], f > F(1, .92), 1.0, 0.0
    if f < F(2, .36):                   # off the column, onto the path
        v = A.seg(f, F(2, .15), F(2, .36))
        w = A.seg(v, .12, .88)
        x1, y1 = path_pt(150)
        x = A.lerp(AX, x1, A.ease(w))
        y = A.lerp(TOP - BH, y1, w) - 90 * math.sin(math.pi * w)
        p = (A.pose('stand', 'crouch', v / .12) if v < .12 else
             A.pose('air', 'crouch', A.seg(v, .88, 1)) if v > .88 else A.pose('crouch', 'air', A.seg(v, .12, .3)))
        return x, y, p, True, A.lerp(1, scale_at(150), w), A.lerp(0, depth(150), w)
    for f0, f1, th0, th1, what in PATH:
        if f0 <= f < f1:
            break
    v = A.seg(f, f0, f1)
    if what in ('run', 'jog'):
        th = A.lerp(th0, th1, .5 * v + .5 * A.ease(v))
        p, bob = running(f, 3.4 if what == 'run' else 2.2)
        x, y = path_pt(th)
        return x, y - bob, p, depth(th) > 0, scale_at(th), depth(th)
    th = th0
    x, y = path_pt(th)
    out = A.seg(f, f1 - 6, f1)          # back on its feet before it runs on
    if what == 'worry':
        p = A.pose(A.pose('stand', WORRY, A.seg(f, f0, f0 + 6)), 'stand', out)
        flip = th == TH_MASKS            # it looks up at what it worries about
    elif what == 'sit':
        p = A.pose(A.pose('stand', SITG, A.seg(f, f0, f0 + 9)), 'stand', A.seg(f, f1 - 8, f1))
        flip = True
    elif what == 'storm':
        if f < F(7, .26):
            p = A.POSE['stand']
        elif f < F(7, .42):
            p = A.pose('stand', WORRY, A.seg(f, F(7, .26), F(7, .3)))
        elif f < F(7, .74):
            p = A.pose(WORRY, POINT, A.seg(f, F(7, .42), F(7, .47)))
        else:
            p = A.pose(POINT, 'stand', A.seg(f, F(7, .74), F(7, .8)))
        flip = True
    else:                                # the end: it slumps, then sits by the past
        p = A.pose(A.pose('stand', 'slump', A.seg(f, F(9, .75), F(9, .95))), SITG, A.seg(f, F(10, .05), F(10, .3)))
        flip = True
    return x, y, p, flip, scale_at(th), depth(th)


def anx_oil(f):
    pts = ((F(2, .2), 1.0), (F(5), .55), (F(7), .28), (F(9), .12), (F(10, .25), 0.0))
    if f <= pts[0][0]:
        return 1.0
    for (f0, a), (f1, b) in zip(pts, pts[1:]):
        if f < f1:
            return A.lerp(a, b, A.seg(f, f0, f1))
    return 0.0


def storm_env(f):
    """how much of the storm is in the frame"""
    return A.ease(A.seg(f, F(7, 0), F(7, .14))) * (1 - A.ease(A.seg(f, F(7, .5), F(7, .74))))


# ---------- what is not ours ----------
def mask(ctx, x, y, s, comic, alpha, ang):
    """a theatre mask: comic smiles, tragic grieves"""
    if alpha <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.move_to(0, -44)
    ctx.curve_to(27, -44, 35, -28, 34, -6)
    ctx.curve_to(33, 20, 18, 42, 0, 46)
    ctx.curve_to(-18, 42, -33, 20, -34, -6)
    ctx.curve_to(-35, -28, -27, -44, 0, -44)
    ctx.close_path()
    g = cairo.LinearGradient(-30, -44, 30, 46)
    face = A.MARBLE if comic else A.mix(A.MARBLE, A.LAPIS, .35)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(face, '#ffffff', .2), alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(face, A.BG, .25), alpha))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(3)
    ctx.stroke()
    ink = A.rgb(A.INK, alpha)
    for sx in (-1, 1):
        ctx.save()
        ctx.translate(sx * 13, -10)
        if comic:     # eyes laughing: arcs bent up
            ctx.move_to(-9, 3)
            ctx.curve_to(-4, -7, 4, -7, 9, 3)
            ctx.curve_to(4, -2, -4, -2, -9, 3)
        else:         # eyes grieving: slanting down outwards
            ctx.move_to(-9 * sx, -4)
            ctx.curve_to(-2 * sx, -2, 6 * sx, 2, 9 * sx, 7)
            ctx.curve_to(2 * sx, 6, -6 * sx, 4, -9 * sx, -4)
        ctx.set_source_rgba(*ink)
        ctx.fill()
        ctx.restore()
    if comic:
        ctx.move_to(-19, 14)
        ctx.curve_to(-10, 36, 10, 36, 19, 14)
        ctx.curve_to(8, 22, -8, 22, -19, 14)
    else:
        ctx.move_to(-16, 32)
        ctx.curve_to(-8, 14, 8, 14, 16, 32)
        ctx.curve_to(8, 26, -8, 26, -16, 32)
    ctx.set_source_rgba(*ink)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, .8 * alpha))      # the ribbon
    ctx.set_line_width(3)
    ctx.move_to(-33, -18)
    ctx.curve_to(-46, -10, -44, 6, -52, 14)
    ctx.stroke()
    ctx.restore()


def _amphora(ctx):
    """an amphora standing, its foot at (0, 0) and its rim at y = -118"""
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


CRACK = ((-40, -50), (-22, -57), (-12, -47), (0, -59), (10, -48), (22, -58), (40, -51))


def broken_amphora(ctx, x, y, alpha):
    """the past: an amphora fallen on its side and broken in two, shards round it; it lies on the ground at y,
    the break at x"""
    if alpha <= 0:
        return
    body, dark = A.mix(A.TERRA, A.BG, .25), A.mix(A.TERRA, A.INK, .6)
    ink = A.rgb(A.INK, alpha)

    def crack():
        ctx.move_to(*CRACK[0])
        for c in CRACK[1:]:
            ctx.line_to(*c)

    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # the foot end lies on its belly; the neck end, a little apart, tips its rim to the ground
    for low, cx, cy, rot in ((True, x + 14, y - 31, -math.pi / 2), (False, x - 2, y - 32, -math.pi / 2 - .2)):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(rot)
        ctx.translate(0, 53)
        crack()
        ctx.line_to(40, 20 if low else -140)
        ctx.line_to(-40, 20 if low else -140)
        ctx.close_path()
        ctx.clip()
        _amphora(ctx)
        ctx.set_source_rgba(*A.rgb(body, alpha))
        ctx.fill()
        ctx.save()
        _amphora(ctx)
        ctx.clip()
        ctx.set_source_rgba(*A.rgb(dark, alpha))       # painted bands, as on a vase
        ctx.rectangle(-40, -44, 80, 6)
        ctx.rectangle(-40, -76, 80, 3)
        ctx.fill()
        crack()
        ctx.set_source_rgba(*ink)
        ctx.set_line_width(2.6)
        ctx.stroke()
        ctx.restore()
        if not low:                                     # the handles
            for sx in (-1, 1):
                ctx.move_to(sx * 24, -86)
                ctx.curve_to(sx * 40, -90, sx * 40, -108, sx * 11, -106)
            ctx.set_source_rgba(*ink)
            ctx.set_line_width(6)
            ctx.stroke_preserve()
            ctx.set_source_rgba(*A.rgb(body, alpha))
            ctx.set_line_width(2.2)
            ctx.stroke()
        _amphora(ctx)
        ctx.set_source_rgba(*ink)
        ctx.set_line_width(2.6)
        ctx.stroke()
        ctx.restore()
    for sx, sy, r, s in ((-6, 2, .4, 1.0), (20, 4, -.3, .8), (-48, 3, .9, .7), (78, 2, .2, .9)):
        ctx.save()
        ctx.translate(x + sx, y + sy)
        ctx.rotate(r)
        ctx.scale(s, s)
        ctx.move_to(-9, 0)
        ctx.line_to(-3, -7)
        ctx.line_to(9, -4)
        ctx.line_to(6, 2)
        ctx.close_path()
        ctx.set_source_rgba(*A.rgb(body, alpha))
        ctx.fill_preserve()
        ctx.set_source_rgba(*ink)
        ctx.set_line_width(1.8)
        ctx.stroke()
        ctx.restore()
    ctx.restore()


def wind(ctx, t, a):
    """gusts blowing from the cloud to the right"""
    if a <= 0:
        return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(3)
    for k in range(10):
        y = 680 + k * 66 + 18 * math.sin(k * 1.7)
        ph = (t * 1.25 + k * .37) % 1
        x0 = -260 + ph * 1500
        ln = 170 + 40 * math.sin(k)
        ctx.move_to(x0, y)
        ctx.curve_to(x0 + ln * .4, y - 10, x0 + ln * .7, y + 6, x0 + ln, y - 8)
        ctx.curve_to(x0 + ln + 22, y - 14, x0 + ln + 14, y - 30, x0 + ln - 2, y - 22)
        ctx.set_source_rgba(*A.rgb(A.MUTED, .45 * a * math.sin(math.pi * ph)))
        ctx.stroke()


def tag(ctx, s, x, y, alpha, color=A.MUTED, size=30):
    """the name of a circle or of what lies on it, in the app's spaced capitals, kept 44 px inside the frame"""
    if alpha <= 0:
        return
    tr = size * .12
    z = A.fit(ctx, s, size, 340, A.TITLE, tr)
    w = A.measure(ctx, s, z, A.TITLE, tr * z / size)
    x = A.clamp(x, 44 + w / 2, A.W - 44 - w / 2)
    A.caps(ctx, s, x, y, z, color, alpha=alpha, maxw=340, track=tr * z / size, weight=.5)


# ---------- the ground and the circles ----------
def ground(ctx, dawn):
    A.hills(ctx, HOR - 8, '#221d24', seed=11, amp=56, alpha=.9)
    for x, h in ((60, 116), (98, 82), (1012, 136), (1048, 92)):
        A.cypress(ctx, x, HOR - 2, h)
    A.hills(ctx, HOR + 4, A.BG, seed=3, amp=12)
    ctx.rectangle(0, HOR + 2, A.W, A.H - HOR)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    g = cairo.LinearGradient(0, HOR, 0, HOR + 150)
    g.add_color_stop_rgba(0, *A.rgb(A.mix('#3a2e2a', '#6a4a3a', dawn), .55))
    g.add_color_stop_rgba(1, *A.rgb(A.BG, 0))
    ctx.rectangle(0, HOR, A.W, 150)
    ctx.set_source(g)
    ctx.fill()


def horizon_light(ctx, a):
    """warm light low over the hills, as at the bottom of the app's sky"""
    if a <= 0:
        return
    g = cairo.LinearGradient(0, HOR - 330, 0, HOR)
    g.add_color_stop_rgba(0, *A.rgb('#b07a5e', 0))
    g.add_color_stop_rgba(.75, *A.rgb('#b07a5e', .28 * a))
    g.add_color_stop_rgba(1, *A.rgb('#e6b27c', .55 * a))
    ctx.rectangle(0, HOR - 330, A.W, 330)
    ctx.set_source(g)
    ctx.fill()
    rg = cairo.RadialGradient(CX, HOR, 20, CX, HOR, 640)
    rg.add_color_stop_rgba(0, *A.rgb(A.GLOW, .32 * a))
    rg.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(rg)
    ctx.rectangle(0, HOR - 640, A.W, 640)
    ctx.fill()


def circles(ctx, lit, out_a):
    """the outer circle (what is not ours) with the worn path round it, and the inner one (my actions)"""
    ellipse(ctx, R_OUT)
    ctx.set_source_rgba(*A.rgb(A.S1, .7))
    ctx.fill()
    ellipse(ctx, R_OUT)
    ctx.set_source_rgba(*A.rgb(A.GOLD, .3 * out_a))
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.set_dash([12, 12])
    ellipse(ctx, R_PATH)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .2 * out_a))
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.set_dash([])
    ctx.save()
    ctx.translate(CX, CY)
    ctx.scale(R_IN, R_IN * K)
    ctx.arc(0, 0, 1, 0, A.TAU)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .1 + .14 * lit))
    g.add_color_stop_rgba(1, *A.rgb(A.GOLD, .05 + .08 * lit))
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()
    ellipse(ctx, R_IN)
    ctx.set_source_rgba(*A.rgb(A.GOLD, .6 + .3 * lit))
    ctx.set_line_width(2.5)
    ctx.stroke()
    ellipse(ctx, R_IN * .92)
    ctx.set_source_rgba(*A.rgb(A.GOLD, .3))
    ctx.set_line_width(1.2)
    ctx.stroke()


def column(ctx, cx, n, col, dim=1.0, cap=0.0):
    """a plinth and n drums (the last one growing while it is set); a capital on top when cap > 0"""
    A.rrect(ctx, cx - BW / 2 - 16, TOP, BW + 32, 14, 3)
    ctx.set_source_rgba(*A.rgb(A.mix(col, A.BG, .55), dim))
    ctx.fill()
    k = int(n)
    fr = n - k
    for i in range(k + (1 if fr > 0 else 0)):
        h = BH * (1 if i < k else A.clamp(fr * 1.6))
        w = BW * (1 if i < k else A.lerp(.7, 1, A.eback(fr)))
        y = TOP - (i + 1) * BH
        A.drum(ctx, cx - w / 2, y + (BH - h), w, h, col, dim)
    if cap > 0:
        A.capital(ctx, cx, TOP - k * BH, BW, col, cap * dim)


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
    l1, l2 = LAT.split(' NOLENTEM')
    l2 = 'NOLENTEM' + l2
    z = min(A.fit(ctx, l, 44, 820, A.TITLE, 44 * .14) for l in (l1, l2))
    A.caps(ctx, l1, 540, y0 + 82, z, A.GOLD, alpha=a, maxw=820, weight=.8)
    A.caps(ctx, l2, 540, y0 + 82 + z * 1.22, z, A.GOLD, alpha=a, maxw=820, weight=.8)
    ty = y0 + 82 + z * 1.22 + 56
    A.text(ctx, W.latx, 540, ty, A.fit(ctx, W.latx, 38, 820, A.SERIF_I), A.MUTED, family=A.SERIF_I, alpha=a, shadow=0)
    A.rule(ctx, 540, ty + 44, 260, a)
    z = min(A.fit(ctx, W.m1, 76, 840, A.SERIF_B), A.fit(ctx, W.m2, 76, 840, A.SERIF_B))
    A.text(ctx, W.m1, 540, ty + 130, z, A.IVORY, family=A.SERIF_B, alpha=a, shadow=0)
    A.text(ctx, W.m2, 540, ty + 130 + z * 1.12, z, A.GLOW, family=A.SERIF_B, alpha=a, shadow=0)


def counter(ctx, m, a=1.0):
    if a <= 0 or m < 1:
        return
    mm = min(m, 12)
    lw = A.measure(ctx, W.month, 40, A.TITLE, 6)
    nw = A.measure(ctx, f' {mm}', 60, A.SERIF_B)
    sw = A.measure(ctx, ' / 12', 38, A.SERIF_B)
    x0 = 540 - (lw + nw + sw) / 2
    A.text(ctx, W.month, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a, track=6)
    A.text(ctx, f' {mm}', x0 + lw, 428, 60, A.IVORY, align='left', family=A.SERIF_B, alpha=a)
    A.text(ctx, ' / 12', x0 + lw + nw, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * mm / 12, 5)
    ctx.fill()


def labels(ctx, counts, dims):
    for (cx, key, col), n, dm in zip(HEROES, counts, dims):
        a = dm
        name = getattr(W, key)
        z = A.fit(ctx, name, 30, 290, A.TITLE, 4)
        w = A.measure(ctx, name, z, A.TITLE, 4)
        ctx.arc(cx - w / 2 - 15, 1682, 7, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(col, a))
        ctx.fill()
        A.text(ctx, name, cx + 4, 1692, z, A.IVORY, family=A.TITLE, alpha=a * .9, track=4, stroke=.6)
        A.text(ctx, f'{int(round(n))} {W.unit}', cx, 1768, 58, A.IVORY, family=A.SERIF_B, alpha=a)
        ctx.set_source_rgba(*A.rgb(A.MUTED, .3 * a))
        ctx.rectangle(cx - 100, 1790, 200, 3)
        ctx.fill()
        if n > 0:
            ctx.set_source_rgba(*A.rgb(col, a))
            ctx.rectangle(cx - 100, 1789, 200 * min(1, n / FULL), 5)
            ctx.fill()


def said(f, f0, f1):
    return A.seg(f, f0, f0 + 5) * (1 - A.seg(f, f1 - 5, f1))


ANX_SAYS = ((F(2, .5), F(3, .3), 'rain'), (F(3, .85), F(4, .3), 'say'), (F(4, .8), F(5, .32), 'ifonly'),
            (F(7, .42), F(7, .74), 'told'), (F(10, .3), MONTHS_END, 'spent'))


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    m, u = month_at(f)
    q = u if m == 13 else 0
    end = m == 13
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    st = storm_env(f)
    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(f, F(8), MONTHS_END)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=30, ymax=.4)
    horizon_light(ctx, .25 + .75 * dawn)
    if st > 0:
        ctx.rectangle(0, 0, A.W, A.H)
        ctx.set_source_rgba(.02, .03, .06, .38 * st)
        ctx.fill()
    ground(ctx, dawn)
    circles(ctx, A.seg(q, .1, .3), 1.0)
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)

    # what is not ours: the weather, the masks, the past, each named when Anxiety first runs to it
    a_cl = A.seg(f, F(2, 0), F(2, .14)) * dim
    a_mk = A.seg(f, F(3, 0), F(3, .14)) * dim
    a_pa = A.seg(f, F(4, 0), F(4, .14)) * dim
    cx_, cy_ = A.lerp(CLOUD[0], STORM_AT[0], st), A.lerp(CLOUD[1], STORM_AT[1], st)
    cs = 1.05 + .7 * st
    if st > 0:
        A.rain(ctx, cx_ - 110, cy_ + 40, t, 250, st)
        A.rain(ctx, cx_ + 110, cy_ + 50, t + .37, 250, st)
    A.cloud(ctx, cx_, cy_ + 3 * math.sin(t * 1.3), cs, a_cl * (.92 + .08 * st), col=A.mix('#4a4f63', '#2e3142', st))
    tag(ctx, W.weather, CLOUD[0], CLOUD[1] - 94, a_cl * (1 - st))
    bob = 6 * math.sin(t * 2.1)
    mask(ctx, MASKS[0] - 34, MASKS[1] + bob, .95, True, a_mk, -.22 + .05 * math.sin(t * 1.7))
    mask(ctx, MASKS[0] + 36, MASKS[1] + 18 - bob, .95, False, a_mk, .2 - .05 * math.sin(t * 1.5))
    tag(ctx, W.others, MASKS[0], MASKS[1] - 84, a_mk)
    tag(ctx, W.mine, CX, CY + R_IN * K - 14, A.seg(f, 20, INTRO), A.GOLD)

    x, y, p, flip, s, dp = anx(f)
    n_a = anx_drums(f)

    def draw_anx():
        P = A.figure(ctx, x, y, p, A.BLUE, s=s, flip=flip, alpha=dim)
        hx, hy = P['head']
        oil = anx_oil(f)
        A.lamp(ctx, hx - 6 * s, hy - 64 * s, oil * (1 + .1 * math.sin(t * 21)) if oil > .02 else 0, dim, .9 * s)
        if F(5, .32) <= f < F(9, .75):
            for k in range(3):
                w = (t * 2.4 + k / 3) % 1
                A.drop(ctx, hx + (26 + 30 * w) * (1 if k % 2 else -1) * s, hy - 10 + w * 40, 7 * s, (1 - w) * .9 * dim)
        for f0, f1, key in ANX_SAYS:
            a = said(f, f0, f1)
            if a > 0:
                A.bubble(ctx, getattr(W, key), hx + 6, hy - 124 * s, 28, alpha=a * dim)

    if dp < 0:
        draw_anx()
    column(ctx, AX, n_a, A.BLUE, dim)
    sn, sl, sp = sto(m, u)
    fallen(ctx, f, dim)
    column(ctx, SX, sn, A.BRONZE, cap=A.eout(A.seg(q, .02, .12)) if end else 0)
    glow = .7 + .3 * math.sin(t * 4) if end else 0
    P = A.figure(ctx, SX, TOP - sl, sp, A.BRONZE, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)
    hx, hy = P['head']
    oil = 1 - .45 * st * (.5 + .5 * math.sin(t * 17))
    w = A.ease(A.seg(q, .04, .16)) if end else 0
    A.lamp(ctx, hx - 6, hy - 64, oil, 1 - w, .9)
    if w > 0:                            # in the end his lamp stands on the capital by his feet, burning on
        ctx.save()
        ctx.translate(SX - 54, TOP - sn * BH - 26 - 11)
        ctx.scale(-1, 1)
        A.lamp(ctx, 0, 0, oil, w, .9)
        ctx.restore()
    a = said(f, F(7, .46), F(7, .8))
    if a > 0:
        A.bubble(ctx, W.calm, hx + 10, hy - 124, 28, alpha=a)
    broken_amphora(ctx, AMPHORA[0], AMPHORA[1], a_pa)
    tag(ctx, W.past, AMPHORA[0] - 16, AMPHORA[1] + 68, a_pa)
    if dp >= 0:
        draw_anx()
    wind(ctx, t, A.seg(st, .4, 1) * (1 - A.seg(f, F(7, .5), F(7, .62))))
    if end:
        for k in range(10):
            ang = k * .63 + t * 1.6
            r = 110 + 20 * math.sin(t * 3 + k)
            A.sparkle(ctx, SX + r * math.cos(ang), TOP - sl - 100 + r * .8 * math.sin(ang), 9 + 5 * math.sin(t * 6 + k), .85)
    # the words
    if m == 0:
        a = A.eout(A.seg(u, 0, .45))
        title(ctx, a, (1 - a) * -40)
    elif m < 13:
        title(ctx, 1)
        counter(ctx, m, A.seg(f, START[1], START[1] + 6))
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (n_a, sn), (dim, 1.0))


def events():
    ev = [((F(1, .25) + .4 * (F(1, .75) - F(1, .25))) / A.FPS, 'pop')]
    for m in range(1, 13):
        a, b = (.62, 1.0) if m == 7 else (0, 1.0)
        for k in range(2):
            ev.append((F(m, a + (b - a) * (k + .4) / 2) / A.FPS, 'pop'))
    for f0, f1, key in ANX_SAYS:
        ev.append((f0 / A.FPS, 'tick'))
    for k in range(6):                       # its feet, running round and round
        ev.append((F(5, .4 + k * .27) / A.FPS, 'tick'))
    ev.append((F(7, .12) / A.FPS, 'thud'))      # the storm comes: thunder
    ev.append((F(7, .46) / A.FPS, 'thud'))
    ev.append((F(7, .48) / A.FPS, 'bell'))
    ev.append((F(10, .25) / A.FPS, 'thud'))
    ev.append((MONTHS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (MONTHS_END - INTRO, frame), (OUTRO, frame)]

STILLS = (('intro', 40), ('m2', int(F(2, .8))), ('m3', int(F(3, .95))), ('poster', int(F(4, .2))), ('m4', int(F(4, .95))),
          ('m6', int(F(6, .5))), ('m7a', int(F(7, .34))), ('m7b', int(F(7, .6))), ('m10', int(F(10, .7))),
          ('end', MONTHS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=int(F(4, .2)))
