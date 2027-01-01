"""Притча дня № 12 — «Когда начнётся настоящая жизнь?»

A year at a door under the app's night sky. On the left stands a stone doorway: two columns of drums, a lintel, a
pediment and a heavy wooden door; it stands alone in the field, no wall round it, nothing behind it but the hills. The
plaque on its lintel says С ПОНЕДЕЛЬНИКА. Behind it grows an almond tree, and over it the moon waxes and wanes once a
month. From the threshold a road winds up the hill on the right, faint, with a row of unlit lamps along it.
Later (lapis) sits down on a stone drum before the door and calls «подожди понедельника!»; Now (bronze) says «а я —
сегодня» and sets off up the road, and every lamp he passes lights up. The seasons go by over both: snow, almond
blossom, summer and fireflies, falling leaves, snow again. Every season Later finds his reason and the plaque changes:
«холодно…» → КОГДА ПОТЕПЛЕЕТ. In June the turn: ПОТЕПЛЕЛО! — the bell, the plaque glows and the door swings open by
itself, golden light pours out; Later gets up and steps onto the threshold, and Now, high on the road, turns and calls
«догоняй!». Later fans himself — «…жарко» — the plaque turns to ПОСЛЕ ОТПУСКА, he sits down again and the door slams
shut. In October «год всё равно прошёл» → С НОВОГО ГОДА, leaves pile round his drum, then snow settles on his head; and
as the year runs out, «…ну, с понедельника», the plaque reads С ПОНЕДЕЛЬНИКА once more. At dawn Now stands on the top
of the hill, every lamp of his road burning below him, and gets a laurel wreath. The numbers under the names are the
kilometres each one went. The tablet: DVM DIFFERTVR VITA TRANSCVRRIT, «Пока откладываем, / жизнь проходит.»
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
    ru=dict(t1='КОГДА НАЧНЁТСЯ', t2='НАСТОЯЩАЯ ЖИЗНЬ?', month='МЕСЯЦ', unit='км',
            later='ПОТОМ', now='СЕЙЧАС',
            s_mon='С ПОНЕДЕЛЬНИКА', s_warm='КОГДА ПОТЕПЛЕЕТ', s_vac='ПОСЛЕ ОТПУСКА', s_ny='С НОВОГО ГОДА',
            wait='подожди понедельника!', today='а я — сегодня', cold='холодно…', warmed='ПОТЕПЛЕЛО!',
            hot='…жарко', come='догоняй!', gone='год всё равно прошёл', again='…ну, с понедельника',
            latx='Пока мы медлим, жизнь проносится мимо. — Сенека', m1='Пока откладываем,', m2='жизнь проходит.'),
    ro=dict(t1='CÂND ÎNCEPE', t2='VIAȚA ADEVĂRATĂ?', month='LUNA', unit='km',
            later='MAI TÂRZIU', now='ACUM',
            s_mon='DE LUNI', s_warm='CÂND SE ÎNCĂLZEȘTE', s_vac='DUPĂ CONCEDIU', s_ny='DE ANUL NOU',
            wait='așteaptă până luni!', today='eu încep azi', cold='e frig…', warmed='S-A ÎNCĂLZIT!',
            hot='…e prea cald', come='hai, ajunge-mă!', gone='oricum anul s-a dus', again='…bine, de luni',
            latx='Cât amânăm, viața trece în goană. — Seneca', m1='Noi tot așteptăm —', m2='viața nu așteaptă.'),
    en=dict(t1='WHEN DOES', t2='REAL LIFE BEGIN?', month='MONTH', unit='km',
            later='LATER', now='NOW',
            s_mon='FROM MONDAY', s_warm='WHEN IT’S WARMER', s_vac='AFTER VACATION', s_ny='IN THE NEW YEAR',
            wait='wait till Monday!', today='why wait?', cold='too cold…', warmed='IT’S WARMER!',
            hot='…too hot', come='catch up!', gone='this year’s gone anyway', again='…fine, from Monday',
            latx='While we delay, life rushes by. — Seneca', m1='While we wait,', m2='life won’t.'),
)
LAT = 'DVM DIFFERTVR VITA TRANSCVRRIT'

# ---------- the place ----------
G = 1606                                   # the ground
S = 1.15                                   # the figures' scale by the door
HEROES = ((270, 'later', A.BLUE), (810, 'now', A.BRONZE))   # the names below
KM = 1460                                  # how far Now goes in the year: four kilometres a day
STONE = '#cdbfac'                          # the door's stone (the drums darken it towards the background)
WOOD, WOOD2 = '#4a3522', '#5c4329'
# the doorway, standing alone in the field
DX = 270                                   # its middle
LIN_L, LIN_R = 52, 488                     # the lintel
OP_L, OP_R = 146, 394                      # the opening
PIL = 58                                   # a column
OP_B = G - 26                              # the sill
OP_T = 1150                                # the top of the opening
LIN_T = 1064                               # the top of the lintel
COR_T = 1050                               # the top of the cornice
PED_T = 978                                # the top of the pediment
PLAQ = (72, 1077, 396, 62)                 # the plaque on the lintel: x, y, w, h
LX = 212                                   # Later's drum
SEAT_W, SEAT_H = 100, 48 * S
LSIT = G - 22 * S                          # where the sitting pose puts Later's feet on the ground
SILL = (300, OP_B)                         # where Later stands in the open door
MX, MY, MR = 448, 640, 42                  # the moon

# ---------- the time ----------
LEN = {1: 78, 2: 48, 3: 27, 4: 27, 5: 27, 6: 84, 7: 27, 8: 27, 9: 27, 10: 48, 11: 27, 12: 48}
INTRO, OUTRO = 48, 126
START = {}
f = INTRO
for m in range(1, 13):
    START[m] = f
    f += LEN[m]
MONTHS_END = f
TOTAL = f + OUTRO
NIGHT, DAWN = A.sky('night', seed=12, moon=False), A.sky('dawn', seed=12, moon=False)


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


def year(f):
    """months gone since the 1st of January"""
    m, u = month_at(f)
    return 0.0 if m == 0 else 12.0 if m == 13 else m - 1 + u


def seasons(Y):
    """how much of each season there is: snow, blossom, summer green, autumn"""
    snow = A.clamp(1 - A.ease(A.seg(Y, 1.6, 2.5)) + A.ease(A.seg(Y, 10.9, 11.6)))
    bloom = A.ease(A.seg(Y, 2.2, 2.9)) * (1 - A.ease(A.seg(Y, 4.6, 5.3)))
    green = A.ease(A.seg(Y, 4.6, 5.3)) * (1 - A.ease(A.seg(Y, 8.0, 8.7)))
    fall = A.ease(A.seg(Y, 8.0, 8.7)) * (1 - A.ease(A.seg(Y, 10.6, 11.3)))
    return snow, bloom, green, fall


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


# ---------- the hill and the road ----------
HILL = ((436, G + 2), (462, 1560), (488, 1498), (512, 1430), (536, 1350), (558, 1270), (582, 1192), (614, 1118),
        (662, 1058), (724, 1018), (800, 998), (870, 1002), (940, 1018), (1010, 1042), (1094, 1066))
FAR = ((340, 1600), (400, 1500), (452, 1380), (500, 1250), (548, 1140), (600, 1050), (660, 972), (726, 918),
       (790, 888), (850, 898), (910, 920), (970, 894), (1030, 870), (1094, 882))
FAR_EDGE = catmull(FAR, 10)
FAR_COL = '#2a2d42'
HILL_EDGE = catmull(HILL, 10)
HILL_COL = '#282129'
ROAD_PTS = ((412, 1594), (520, 1592), (680, 1570), (850, 1534), (960, 1504), (1000, 1484), (984, 1462),
            (890, 1442), (730, 1412), (626, 1388), (592, 1368), (610, 1348), (710, 1322), (850, 1290),
            (944, 1264), (966, 1244), (946, 1224), (850, 1202), (734, 1176), (666, 1158), (650, 1140),
            (672, 1122), (766, 1098), (872, 1070), (914, 1052), (896, 1034), (846, 1018), (812, 1004))
Y_FAR, Y_NEAR = 1004, 1594
SC_FAR = .64
ROAD_COL, LIT_COL = '#3d342d', '#8a6b40'
CYP = ((560, 1534, 74), (700, 1496, 58), (1046, 1444, 66), (872, 1370, 50), (1050, 1250, 50), (720, 1282, 44),
       (560, 1300, 40), (884, 1160, 38), (1020, 1120, 40), (718, 1090, 30), (872, 1004, 28), (894, 1010, 20))


def scale(y):
    """the farther up the hill, the smaller"""
    return A.lerp(SC_FAR, S, A.seg(y, Y_FAR, Y_NEAR))


def road_w(sc):
    return 6 + 14 * sc


def _road():
    pts = catmull(ROAD_PTS, 14)
    out, wl = [], 0.0
    for i, (x, y) in enumerate(pts):
        if i:
            px, py = pts[i - 1]
            wl += math.hypot(x - px, y - py) / scale((y + py) / 2)
        out.append([x, y, scale(y), wl])
    for o in out:
        o[3] /= wl
    return out, wl


ROAD, WLEN = _road()


def road_at(p):
    """the point of the road p of the way along (as walked), its scale, and which way the road runs there"""
    p = A.clamp(p)
    lo, hi = 0, len(ROAD) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ROAD[mid][3] <= p:
            lo = mid
        else:
            hi = mid
    a, b = ROAD[lo], ROAD[hi]
    v = (p - a[3]) / (b[3] - a[3]) if b[3] > a[3] else 0.0
    y = A.lerp(a[1], b[1], v)
    return A.lerp(a[0], b[0], v), y, scale(y), b[0] - a[0]


def hill_path(ctx):
    ctx.move_to(*HILL_EDGE[0])
    for p in HILL_EDGE[1:]:
        ctx.line_to(*p)
    ctx.line_to(1094, G + 2)
    ctx.close_path()


# Now walks the year: he sets off in January, stops in June to call back, and is on the top when the year runs out
WALK0, STOP0, STOP1, WALK_END = F(1, .6), F(6, .1), F(6, .56), MONTHS_END - 4


def _walk():
    v = []
    for f in range(TOTAL + 1):
        if WALK0 <= f < STOP0:
            v.append(A.seg(f, WALK0, WALK0 + 6) * (1 - A.seg(f, STOP0 - 6, STOP0)))
        elif STOP1 <= f < WALK_END:
            v.append(A.seg(f, STOP1, STOP1 + 6) * (1 - A.seg(f, WALK_END - 6, WALK_END)))
        else:
            v.append(0.0)
    cum = [0.0]
    for x in v:
        cum.append(cum[-1] + x)
    return [c / cum[-1] for c in cum], v


PROG, SPEED = _walk()
LAMPS = [(k - .4) / 12 for k in range(1, 13)]          # along the road, the same way apart as walked
LIT = [next(f for f in range(TOTAL + 1) if PROG[f] >= p) for p in LAMPS]


def post(ctx, x, y, sc, a=1.0):
    """a small stone post at the far edge of the road, with a clay lamp on it, unlit"""
    w, h = 8 * sc, 20 * sc
    by = y - road_w(sc) * .42
    A.rrect(ctx, x - w / 2, by - h, w, h, 2 * sc)
    ctx.set_source_rgba(*A.rgb(A.mix(A.MARBLE, A.BG, .64), a))
    ctx.fill()
    ell(ctx, x, by - h - 2 * sc, 7 * sc, 3.2 * sc)
    ctx.set_source_rgba(*A.rgb(A.mix(A.TERRA, A.BG, .62), a))
    ctx.fill()
    return x, by - h - 3 * sc


def flame(ctx, x, y, sc, k, t, ph=0.0):
    """a small flame on a post; k grows it as it is lit"""
    if k <= 0:
        return
    fh = 15 * sc * k * (1 + .08 * math.sin(t * 9 + ph))
    g = cairo.RadialGradient(x, y - fh * .5, 1, x, y - fh * .5, 30 * sc)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .5 * k))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.arc(x, y - fh * .5, 30 * sc, 0, A.TAU)
    ctx.fill()
    ctx.move_to(x, y - fh)
    ctx.curve_to(x + 5 * sc, y - fh * .45, x + 5 * sc, y, x, y + 1)
    ctx.curve_to(x - 5 * sc, y, x - 5 * sc, y - fh * .45, x, y - fh)
    ctx.set_source_rgba(*A.rgb(A.GLOW, k))
    ctx.fill()


def far_path(ctx):
    ctx.move_to(*FAR_EDGE[0])
    for p in FAR_EDGE[1:]:
        ctx.line_to(*p)
    ctx.line_to(1094, G)
    ctx.line_to(FAR[0][0], G)
    ctx.close_path()


def _far():
    """the mountains far beyond the hill, pale in the moonlight, and the low hills on the horizon"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, A.W, A.H)
    ctx = cairo.Context(s)
    far_path(ctx)
    ctx.set_source_rgba(*A.rgb(FAR_COL))
    ctx.fill()
    ctx.move_to(*FAR_EDGE[0])
    for p in FAR_EDGE[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*A.rgb(A.mix(FAR_COL, '#ffffff', .12)))
    ctx.set_line_width(2)
    ctx.stroke()
    A.hills(ctx, G - 10, '#221d24', seed=12, amp=60, alpha=.9)
    return s


def _hills():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, A.W, A.H)
    ctx = cairo.Context(s)
    hill_path(ctx)
    ctx.set_source_rgba(*A.rgb(HILL_COL))
    ctx.fill()
    ctx.move_to(*HILL_EDGE[0])
    for p in HILL_EDGE[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*A.rgb('#3c3442'))
    ctx.set_line_width(2.5)
    ctx.stroke()
    A.hills(ctx, G + 2, A.BG, seed=3, amp=16)
    ctx.rectangle(0, G, A.W, A.H - G)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    ctx.rectangle(0, G, A.W, 2)
    ctx.set_source_rgba(*A.rgb(A.mix(A.BG, '#ffffff', .06)))
    ctx.fill()
    return s


def _roadf():
    """the road, faint, as it is for both of them; the cypresses on the hill; the posts for the lamps"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, A.W, A.H)
    ctx = cairo.Context(s)
    for x, y, h in CYP:
        A.cypress(ctx, x, y, h * scale(y) / S, col='#141012')
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(1, len(ROAD)):
        x0, y0, _, _ = ROAD[i - 1]
        x1, y1, s1, _ = ROAD[i]
        ctx.move_to(x0, y0)
        ctx.line_to(x1, y1)
        ctx.set_line_width(road_w(s1))
        ctx.set_source_rgba(*A.rgb(ROAD_COL))
        ctx.stroke()
    for p in LAMPS:
        x, y, sc, _ = road_at(p)
        post(ctx, x, y, sc)
    return s


FARS, HILLS, ROADF = _far(), _hills(), _roadf()


def snow_edge(ctx, path, edge, sn, y0, y1, width):
    """snow along the top of a slope, thick near the top (y0) and none below y1"""
    ctx.save()
    path(ctx)
    ctx.clip()
    ctx.move_to(*edge[0])
    for p in edge[1:]:
        ctx.line_to(*p)
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *A.rgb('#eef2f7', .8 * sn))
    g.add_color_stop_rgba(1, *A.rgb('#eef2f7', 0))
    ctx.set_source(g)
    ctx.set_line_width(width)
    ctx.stroke()
    ctx.restore()


def far_season(ctx, sn):
    """snow on the far mountains in winter"""
    if sn > .01:
        snow_edge(ctx, far_path, FAR_EDGE, sn, 870, 1020, 46)


def hill_season(ctx, sn, bl, gr, fa):
    """the hill in its season: a tint, and snow along its top in winter"""
    for col, a in (('#5f7a4a', .10 * bl + .08 * gr), ('#8f6a35', .13 * fa), ('#dfe6ef', .05 * sn)):
        if a > .002:
            hill_path(ctx)
            ctx.set_source_rgba(*A.rgb(col, a))
            ctx.fill()
    if sn > .01:
        snow_edge(ctx, hill_path, HILL_EDGE, sn, 1000, 1320, 18)


def lit_road(ctx, p, t):
    """the road behind Now: warm, lit"""
    if p <= 0:
        return
    x, y, sc, _ = road_at(p)
    pts = [r for r in ROAD if r[3] < p] + [[x, y, sc, p]]
    if len(pts) < 2:
        return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(pts[0][0], pts[0][1])
    for r in pts[1:]:
        ctx.line_to(r[0], r[1])
    ctx.set_source_rgba(*A.rgb(A.GLOW, .08))
    ctx.set_line_width(40)
    ctx.stroke()
    for i in range(1, len(pts)):
        ctx.move_to(pts[i - 1][0], pts[i - 1][1])
        ctx.line_to(pts[i][0], pts[i][1])
        ctx.set_line_width(road_w(pts[i][2]))
        ctx.set_source_rgba(*A.rgb(LIT_COL))
        ctx.stroke()
    ctx.move_to(pts[0][0], pts[0][1])
    for r in pts[1:]:
        ctx.line_to(r[0], r[1])
    ctx.set_source_rgba(*A.rgb(A.GLOW, .5))
    ctx.set_line_width(2.4)
    ctx.stroke()


def lamps(ctx, f, t, a=1.0):
    for k, (p, lf) in enumerate(zip(LAMPS, LIT)):
        if f < lf:
            continue
        x, y, sc, _ = road_at(p)
        px, py = x, y - road_w(sc) * .42 - 27 * sc
        g = A.eback(A.seg(f, lf, lf + 7))
        flame(ctx, px, py, sc, A.clamp(g) * a, t, k)
        if f - lf < 8:
            A.sparkle(ctx, px, py - 12 * sc, 16 * sc * (1 - (f - lf) / 8), .9 * a)


# ---------- the almond tree behind the door ----------
TREE = ((((24, G + 2), (30, 1450), (42, 1290), (62, 1150)), 30, 17),
        (((62, 1150), (40, 1060), (8, 990), (-30, 950)), 16, 4),
        (((62, 1150), (92, 1040), (100, 950), (124, 856)), 16, 4),
        (((62, 1150), (132, 1078), (206, 1016), (290, 984)), 14, 4),
        (((96, 984), (62, 930), (30, 880)), 8, 3),
        (((104, 920), (150, 872), (204, 852)), 7, 3),
        (((150, 1062), (184, 990), (226, 938)), 8, 3),
        (((226, 1004), (272, 962), (330, 944)), 6, 2),
        (((30, 1080), (4, 1050), (-24, 1060)), 6, 2),
        (((116, 900), (90, 860), (70, 820)), 5, 2))
BARK = '#211915'


def _crown():
    rnd = random.Random(31)
    out = []
    for pts, _, _ in TREE[1:]:
        curve = catmull(pts, 8)
        for k in range(len(curve) * 3 // 5, len(curve)):
            for _ in range(3):
                x, y = curve[k]
                out.append((x + rnd.uniform(-34, 34), y + rnd.uniform(-30, 26), rnd.uniform(.75, 1.25),
                            rnd.randrange(3), rnd.random(), rnd.uniform(0, math.pi)))
    return out


CROWN = _crown()
BLOOM = ('#f6e2e3', '#fff4f2', '#eab9c4')
LEAF = ('#4f6a3e', '#62824b', '#719255')
AUTUMN = ('#c97f3a', '#dca744', '#a9492c')


def almond(ctx, Y, sn, bl, gr, fa):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for pts, w0, w1 in TREE:
        curve = catmull(pts, 8)
        n = len(curve) - 1
        for i in range(n):
            ctx.move_to(*curve[i])
            ctx.line_to(*curve[i + 1])
            ctx.set_line_width(A.lerp(w0, w1, i / n))
            ctx.set_source_rgba(*A.rgb(BARK))
            ctx.stroke()
    gone = A.seg(Y, 8.7, 10.9)                   # the autumn leaves fall one by one
    for x, y, z, c, h, rot in CROWN:
        if gr > .01:
            ell(ctx, x, y, 9 * z, 5.5 * z, rot)
            ctx.set_source_rgba(*A.rgb(LEAF[c], gr))
            ctx.fill()
        if fa > .01 and h > gone:
            ell(ctx, x, y, 9 * z, 5.5 * z, rot)
            ctx.set_source_rgba(*A.rgb(AUTUMN[c], fa))
            ctx.fill()
        if bl > .01:
            k = A.clamp((bl - h * .5) / .5)       # the blossom opens one flower at a time
            if k > 0:
                ctx.arc(x, y, 6 * z * A.eback(k), 0, A.TAU)
                ctx.set_source_rgba(*A.rgb(BLOOM[c], bl))
                ctx.fill()
    if sn > .01:                                 # snow along the tops of the boughs
        ctx.set_source_rgba(*A.rgb('#eef2f7', .85 * sn))
        for pts, w0, w1 in TREE[1:]:
            curve = catmull(pts, 8)
            ctx.move_to(curve[0][0], curve[0][1] - w0 * .45)
            for x, y in curve[1:]:
                ctx.line_to(x, y - w1 * .6)
            ctx.set_line_width(3.2)
            ctx.stroke()


# ---------- the door ----------
def door_open(f):
    """0 shut .. 1 wide open: it opens by itself in June and slams shut"""
    return A.eout(A.seg(f, F(6, .06), F(6, .2))) * (1 - A.ein(A.seg(f, F(6, .74), F(6, .84))))


def slab(ctx, x, y, w, h, a=1.0):
    A.rrect(ctx, x, y, w, h, 3)
    ctx.set_source_rgba(*A.rgb(A.mix(STONE, A.BG, .48), a))
    ctx.fill()
    ctx.rectangle(x + 2, y, w - 4, 2.5)
    ctx.set_source_rgba(*A.rgb(A.mix(STONE, '#ffffff', .1), .45 * a))
    ctx.fill()


def leaf(ctx, x0, x1, op, hinge_left, a=1.0):
    """one wing of the door, x0..x1; as it opens it turns edge on and darker"""
    w = x1 - x0
    if w < 1:
        return
    base = A.mix(WOOD, A.INK, .45 * op)
    ctx.rectangle(x0, OP_T, w, OP_B - OP_T)
    ctx.set_source_rgba(*A.rgb(base, a))
    ctx.fill()
    ctx.set_line_width(1.6)
    ctx.set_source_rgba(*A.rgb(A.mix(base, A.INK, .5), .8 * a))
    for k in (1, 2, 3):                          # the planks
        ctx.move_to(x0 + w * k / 4, OP_T + 3)
        ctx.line_to(x0 + w * k / 4, OP_B - 3)
    ctx.stroke()
    for by in (OP_T + 74, OP_B - 96):            # bronze bands and their studs
        ctx.rectangle(x0, by, w, 12)
        ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, base, .45 + .3 * op), a))
        ctx.fill()
        for k in range(4):
            cx = x0 + w * (k + .5) / 4
            ctx.arc(cx, by + 6, 2.8, 0, A.TAU)
            ctx.set_source_rgba(*A.rgb(A.GOLD, (.75 - .4 * op) * a))
            ctx.fill()
    if op < .4:                                  # the ring at the meeting edge
        rx = x1 - 20 if hinge_left else x0 + 20
        ctx.arc(rx, (OP_T + OP_B) / 2 + 20, 11, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.GOLD, .8 * (1 - op / .4) * a))
        ctx.set_line_width(3)
        ctx.stroke()
    ctx.rectangle(x1 - 2 if hinge_left else x0, OP_T, 2, OP_B - OP_T)
    ctx.set_source_rgba(*A.rgb(A.INK, .7 * a))
    ctx.fill()


def door_light(ctx, op, t):
    """the light that pours out of the open door, round its frame"""
    if op <= 0:
        return
    cx, cy = DX, OP_B - 170
    for k in range(9):                           # rays
        ang = math.radians(-180 + k * 22.5) + .05 * math.sin(t * 1.2 + k)
        da = math.radians(6 + 2 * math.sin(t * 1.7 + k * 2))
        r = 560 + 40 * math.sin(t * .9 + k)
        ctx.move_to(cx, cy)
        ctx.line_to(cx + r * math.cos(ang - da), cy + r * math.sin(ang - da))
        ctx.line_to(cx + r * math.cos(ang + da), cy + r * math.sin(ang + da))
        ctx.close_path()
        g = cairo.RadialGradient(cx, cy, 40, cx, cy, r)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .26 * op))
        g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(g)
        ctx.fill()
    g = cairo.RadialGradient(cx, cy, 20, cx, cy, 460)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .38 * op))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.arc(cx, cy, 460, 0, A.TAU)
    ctx.fill()


def door(ctx, f, t, sn):
    op = door_open(f)
    slab(ctx, LIN_L - 16, G - 14, LIN_R - LIN_L + 32, 14)
    slab(ctx, OP_L - 6, OP_B, OP_R - OP_L + 12, 12)
    if op > 0:                                   # inside the opening: the light
        ctx.save()
        ctx.rectangle(OP_L, OP_T, OP_R - OP_L, OP_B - OP_T)
        ctx.clip()
        g = cairo.RadialGradient(DX, OP_B - 160, 10, DX, OP_B - 160, 300)
        g.add_color_stop_rgba(0, *A.rgb('#fff3d2', .96 * op))
        g.add_color_stop_rgba(.55, *A.rgb(A.GLOW, .78 * op))
        g.add_color_stop_rgba(1, *A.rgb(A.GOLD, .5 * op))
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
    half = (OP_R - OP_L) / 2
    c = math.cos(math.radians(84) * op)
    leaf(ctx, OP_L, OP_L + half * c, op, True)
    leaf(ctx, OP_R - half * c, OP_R, op, False)
    n = 9
    top = OP_T + 26
    dh = (G - 14 - top) / n
    for x0 in (OP_L - PIL, OP_R):                # the columns, drum on drum
        for i in range(n):
            A.drum(ctx, x0, G - 14 - (i + 1) * dh, PIL, dh, STONE)
        A.capital(ctx, x0 + PIL / 2, top, PIL * .86, STONE)
    # the lintel, the cornice, the pediment
    g = cairo.LinearGradient(0, LIN_T, 0, OP_T)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(STONE, A.BG, .3)))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(STONE, A.BG, .5)))
    ctx.rectangle(LIN_L, LIN_T, LIN_R - LIN_L, OP_T - LIN_T)
    ctx.set_source(g)
    ctx.fill()
    ctx.rectangle(LIN_L - 12, COR_T, LIN_R - LIN_L + 24, LIN_T - COR_T)
    ctx.set_source_rgba(*A.rgb(A.mix(STONE, A.BG, .25)))
    ctx.fill()
    ctx.move_to(LIN_L - 12, COR_T)
    ctx.line_to(DX, PED_T)
    ctx.line_to(LIN_R + 12, COR_T)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.mix(STONE, A.BG, .36)))
    ctx.fill()
    ctx.move_to(LIN_L + 30, COR_T - 8)
    ctx.line_to(DX, PED_T + 16)
    ctx.line_to(LIN_R - 30, COR_T - 8)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.mix(STONE, A.BG, .62)))
    ctx.fill()
    ctx.arc(DX, COR_T - 26, 9, 0, A.TAU)          # a small gold rosette in the gable
    ctx.set_source_rgba(*A.rgb(A.GOLD, .7))
    ctx.fill()
    if sn > .01:                                 # snow on the gable, the cornice and the step
        ctx.set_source_rgba(*A.rgb('#eef2f7', .9 * sn))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(5)
        ctx.move_to(LIN_L - 10, COR_T - 3)
        ctx.line_to(DX, PED_T - 3)
        ctx.line_to(LIN_R + 10, COR_T - 3)
        ctx.stroke()
        ctx.rectangle(LIN_L - 16, G - 16, LIN_R - LIN_L + 32, 4)
        ctx.fill()


# the plaque: what it says, and when it changes
SIGNS = ((0, 's_mon'), (F(2, .58), 's_warm'), (F(6, .62), 's_vac'), (F(10, .58), 's_ny'), (F(12, .7), 's_mon'))
CH = 16


def sign_text(ctx, s, alpha, col, dy=0.0, strike=0.0):
    if alpha <= 0:
        return
    x, y, w, h = PLAQ
    tr = 3.4
    z = A.fit(ctx, s, 36, w - 40, A.TITLE, tr)
    k = z / 36
    tw = A.measure(ctx, s, z, A.TITLE, tr * k)
    base = y + h / 2 + z * .36 + dy
    A.text(ctx, s, x + w / 2, base, z, col, family=A.TITLE, alpha=alpha, track=tr * k, shadow=0, stroke=.6)
    if strike > 0:
        sy = base - z * .34
        x0 = x + w / 2 - tw / 2 - 8
        ctx.set_source_rgba(*A.rgb(A.IVORY, .9 * alpha))
        ctx.set_line_width(3)
        ctx.move_to(x0, sy + 2)
        ctx.line_to(x0 + (tw + 16) * strike, sy - 2 * strike + 2)
        ctx.stroke()


def plaque(ctx, f, t):
    x, y, w, h = PLAQ
    glow = env(f, F(6, .02), F(6, .58), 4)       # in June it is warm: the plaque has come true
    if glow > 0:
        g = cairo.RadialGradient(x + w / 2, y + h / 2, 10, x + w / 2, y + h / 2, 260)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .45 * glow * (.85 + .15 * math.sin(t * 8))))
        g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(g)
        ctx.arc(x + w / 2, y + h / 2, 260, 0, A.TAU)
        ctx.fill()
    A.rrect(ctx, x, y, w, h, 6)
    ctx.set_source_rgba(*A.rgb(A.mix(A.S2, A.INK, .25)))
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.GOLD, .6))
    ctx.set_line_width(1.8)
    ctx.stroke()
    A.rrect(ctx, x + 6, y + 6, w - 12, h - 12, 4)
    ctx.set_source_rgba(*A.rgb(A.GOLD, .28))
    ctx.set_line_width(1)
    ctx.stroke()
    col = A.mix(A.GOLD, A.GLOW, glow)
    k = max(i for i, (f0, _) in enumerate(SIGNS) if f >= f0)
    f0, key = SIGNS[k]
    v = A.seg(f, f0, f0 + CH) if k else 1.0
    if v >= 1:
        sign_text(ctx, getattr(W, key), 1.0, col)
        return
    sign_text(ctx, getattr(W, SIGNS[k - 1][1]), 1 - A.seg(v, .5, .72), col, strike=A.ease(A.seg(v, 0, .42)))
    an = A.seg(v, .62, 1)
    sign_text(ctx, getattr(W, key), an, col, dy=-8 * (1 - A.eout(an)))
    if .6 < v < 1:
        A.sparkle(ctx, x + w - 26, y + 12, 14 * (1 - v) / .4, .9)


# ---------- the moon ----------
def moon(ctx, ph, alpha):
    """the moon at phase ph: 0 new, .5 full, waxing lit on the right"""
    if alpha <= 0:
        return
    k = math.cos(A.TAU * ph)
    lit = (1 - k) / 2
    g = cairo.RadialGradient(MX, MY, MR * .6, MX, MY, MR * 5)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, (.06 + .2 * lit) * alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.arc(MX, MY, MR * 5, 0, A.TAU)
    ctx.fill()
    ctx.arc(MX, MY, MR, 0, A.TAU)                # the dark of the moon, faintly there
    ctx.set_source_rgba(*A.rgb(A.mix(A.SKY1, '#F1EAD9', .16), .6 * alpha))
    ctx.fill()
    n = 40
    rows = [(-MR + 2 * MR * i / n, math.sqrt(max(0.0, MR * MR - (-MR + 2 * MR * i / n) ** 2))) for i in range(n + 1)]
    if ph < .5:
        right, left = [(s, y) for y, s in rows], [(k * s, y) for y, s in rows]
    else:
        right, left = [(-k * s, y) for y, s in rows], [(-s, y) for y, s in rows]
    ctx.move_to(MX + right[0][0], MY + right[0][1])
    for x, y in right[1:]:
        ctx.line_to(MX + x, MY + y)
    for x, y in reversed(left):
        ctx.line_to(MX + x, MY + y)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb('#F1EAD9', .95 * alpha))
    ctx.fill()


# ---------- the weather ----------
RP = random.Random(12)
FLAKES = [(RP.uniform(0, A.W), RP.random(), RP.uniform(.6, 1.3), RP.uniform(1.8, 4.2), RP.uniform(0, A.TAU))
          for _ in range(90)]
PETALS = [(RP.uniform(-120, 560), RP.random(), RP.uniform(.6, 1.2), RP.uniform(4, 6.5), RP.uniform(0, A.TAU))
          for _ in range(30)]
FALLING = [(RP.uniform(-80, 560), RP.random(), RP.uniform(.6, 1.2), RP.uniform(7, 10), RP.uniform(0, A.TAU),
            RP.randrange(3)) for _ in range(28)]
FLIES = [(RP.uniform(40, 1040), RP.uniform(1240, 1580), RP.uniform(0, A.TAU), RP.uniform(.5, 1.2)) for _ in range(22)]


def weather(ctx, t, sn, bl, gr, fa):
    top, span = 470, G - 466
    if sn > .01:
        for x0, y0, v, r, ph in FLAKES:
            y = top + (y0 * span + t * 80 * v) % span
            x = x0 + 16 * math.sin(t * 1.1 * v + ph)
            ctx.arc(x, y, r, 0, A.TAU)
            ctx.set_source_rgba(*A.rgb('#f1f4f8', .8 * sn * A.seg(y, top, top + 60)))
            ctx.fill()
    if bl > .01:
        t0, sp = 960, G - 956
        for x0, y0, v, r, ph in PETALS:
            y = t0 + (y0 * sp + t * 50 * v) % sp
            x = x0 + (y - t0) * .4 + 18 * math.sin(t * 1.7 + ph)
            ell(ctx, x, y, r, r * .55, t * 2 * v + ph)
            ctx.set_source_rgba(*A.rgb(BLOOM[int(ph) % 3], .9 * bl * A.seg(y, t0, t0 + 50)))
            ctx.fill()
    if fa > .01:
        t0, sp = 980, G - 976
        for x0, y0, v, r, ph, c in FALLING:
            y = t0 + (y0 * sp + t * 60 * v) % sp
            x = x0 + (y - t0) * .3 + 26 * math.sin(t * 2.1 * v + ph)
            ell(ctx, x, y, r, r * .45, math.sin(t * 3 * v + ph) * 1.2)
            ctx.set_source_rgba(*A.rgb(AUTUMN[c], .95 * fa * A.seg(y, t0, t0 + 50)))
            ctx.fill()
    if gr > .01:
        for x0, y0, ph, v in FLIES:
            x = x0 + 34 * math.sin(t * .7 * v + ph)
            y = y0 + 22 * math.cos(t * .9 * v + ph * 1.3)
            b = .5 + .5 * math.sin(t * 3.2 * v + ph * 2)
            g = cairo.RadialGradient(x, y, 1, x, y, 14)
            g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .6 * gr * b))
            g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
            ctx.set_source(g)
            ctx.arc(x, y, 14, 0, A.TAU)
            ctx.fill()
            ctx.arc(x, y, 2.4, 0, A.TAU)
            ctx.set_source_rgba(*A.rgb('#fff1c0', .95 * gr * b))
            ctx.fill()


PILE = [(LX + RP.uniform(-86, 86), G - RP.uniform(1, 9), RP.uniform(6, 9), RP.uniform(0, math.pi), RP.randrange(3),
         RP.random()) for _ in range(26)]


def ground(ctx, Y, sn):
    """the leaves that gathered round Later's drum since autumn, and snow on the ground in winter"""
    heap = A.seg(Y, 8.6, 10.8)
    for x, y, r, rot, c, h in PILE:
        if h < heap:
            ell(ctx, x, y, r, r * .42, rot * .3)
            ctx.set_source_rgba(*A.rgb(A.mix(AUTUMN[c], A.BG, .25)))
            ctx.fill()
    if sn > .01:
        ctx.rectangle(0, G - 3, A.W, 6)
        ctx.set_source_rgba(*A.rgb('#e9eef5', .5 * sn))
        ctx.fill()


# ---------- the two ----------
WALK_A = A.pose('stand', 'run1', .55)
WALK_B = A.pose('stand', 'run2', .55)
STRIDE = 92                                         # world px for a pair of steps
COLD = dict(A.POSE['sit'], head=(2, -108), le=(16, -64), lh=(-6, -78), re=(20, -60), rh=(-2, -72))
SHRUG = dict(A.POSE['sit'], le=(-28, -66), lh=(-46, -82), re=(28, -66), rh=(46, -82))
FAN = dict(A.POSE['stand'], head=(-3, -149), re=(26, -108), rh=(22, -146))
CALL = dict(A.POSE['stand'], head=(3, -151), re=(24, -140), rh=(34, -180), le=(-18, -92), lh=(-24, -64))


def walking(ph):
    c = math.sin(ph * A.TAU)
    return (A.pose('stand', WALK_A, c) if c >= 0 else A.pose('stand', WALK_B, -c)), abs(c)


def later(f, t):
    """Later: x, the figure's y, pose; he faces right the whole year"""
    if f < F(1, .02):
        return LX, G, A.POSE['stand']
    if f < F(1, .16):
        e = A.seg(f, F(1, .02), F(1, .16))
        return LX, A.lerp(G, LSIT, A.ease(e)), A.pose('stand', 'sit', e)
    if F(6, .1) <= f < F(6, .72):                   # the door opens: up, onto the sill, a fan, back, down
        up = A.seg(f, F(6, .1), F(6, .22))
        down = A.seg(f, F(6, .6), F(6, .72))
        if down > 0:
            return LX, A.lerp(G, LSIT, A.ease(down)), A.pose('stand', 'sit', down)
        if up < 1:
            return LX, A.lerp(LSIT, G, A.ease(up)), A.pose('sit', 'stand', up)
        go, back = A.seg(f, F(6, .22), F(6, .32)), A.seg(f, F(6, .5), F(6, .6))
        k = A.ease(go) * (1 - A.ease(back))
        x, y = A.lerp(LX, SILL[0], k), A.lerp(G, SILL[1], k)
        moving = max(env(f, F(6, .23), F(6, .31), 2), env(f, F(6, .51), F(6, .59), 2))
        if moving > 0:
            p, _ = walking((f - F(6, .22)) / 12)
            return x, y, A.pose('stand', p, moving)
        fan = env(f, F(6, .36), F(6, .48), 3)
        p = dict(A.pose('stand', FAN, fan))
        p['rh'] = (p['rh'][0] + 7 * fan * math.sin(t * 16), p['rh'][1] + 3 * fan * math.cos(t * 16))
        return x, y, p
    p = A.POSE['sit']
    cold = env(f, F(2, .04), F(2, .6), 4)
    if cold > 0:
        p = A.pose(p, COLD, cold)
        jit = 1.5 * cold * math.sin(t * 44)
        p = {k: (v[0] + jit, v[1]) for k, v in p.items()}
    sh = env(f, F(10, .1), F(10, .52), 5)
    if sh > 0:
        p = A.pose(p, SHRUG, sh)
    return LX, LSIT, p


def now(f, t):
    """Now: x, y, pose, flip, scale"""
    m, u = month_at(f)
    p = PROG[min(f, TOTAL)]
    x, y, s, dx = road_at(p)
    if m == 13:
        return x, y, A.pose('stand', 'win', A.seg(u, .05, .2)), False, s
    if f < F(1, .56):                               # facing Later while they talk
        return x, y, A.POSE['stand'], True, s
    call = env(f, F(6, .14), F(6, .5), 4)
    if call > 0:                                    # he turns back and calls
        pp = dict(A.pose('stand', CALL, call))
        pp['rh'] = (pp['rh'][0] + 9 * call * math.sin(t * 13), pp['rh'][1] + 2 * call * math.cos(t * 13))
        return x, y, pp, True, s
    v = SPEED[min(f, TOTAL)]
    if v > 0:
        wp, c = walking(p * WLEN / STRIDE)
        return x, y - 3 * s * (1 - c) * v, A.pose('stand', wp, v), dx < 0, s
    return x, y, A.POSE['stand'], dx < 0, s


def seat(ctx, sn, a=1.0):
    A.drum(ctx, LX - SEAT_W / 2, G - SEAT_H, SEAT_W, SEAT_H, STONE, a)
    if sn > .01:
        ell(ctx, LX, G - SEAT_H + 1, SEAT_W / 2 - 2, 4)
        ctx.set_source_rgba(*A.rgb('#eef2f7', .9 * sn * a))
        ctx.fill()


def snowcap(ctx, P, sc, k, a=1.0):
    """snow settled on a head and shoulders that have not moved for a while"""
    if k <= .01:
        return
    hx, hy = P['head']
    r = 26 * sc
    ctx.set_source_rgba(*A.rgb('#f1f4f8', .95 * k * a))
    ctx.save()
    ctx.translate(hx, hy - r * .58)
    ctx.scale(1, .5)
    ctx.arc(0, 0, r * .86, math.pi, A.TAU)
    ctx.restore()
    ctx.close_path()
    ctx.fill()
    nx, ny = P['neck']
    for sx in (-1, 1):
        ell(ctx, nx + sx * 15 * sc, ny + 3 * sc, 9 * sc, 4 * sc)
        ctx.fill()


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
    """the names, the kilometres each one went and a bar of them"""
    for (cx, key, col), n, a in zip(HEROES, counts, dims):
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
            ctx.rectangle(cx - 100, 1789, 200 * min(1.0, n / KM), 5)
            ctx.fill()


L_SAYS = ((F(1, .06), F(1, .44), 'wait'), (F(2, .06), F(2, .62), 'cold'), (F(6, .36), F(6, .7), 'hot'),
          (F(10, .06), F(10, .6), 'gone'), (F(12, .34), MONTHS_END + 12, 'again'))
N_SAYS = ((F(1, .46), F(1, .9), 'today'), (F(6, .14), F(6, .52), 'come'))


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    m, u = month_at(f)
    end = m == 13
    q = u if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    Y = year(f)
    sn, bl, gr, fa = seasons(Y)
    dawn = .5 * A.ease(A.seg(Y, 11, 12)) + (.5 * A.ease(A.seg(q, 0, .6)) if end else 0)
    op = door_open(f)

    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=30, ymax=.4)
    moon(ctx, (Y + .2) % 1, 1 - .8 * dawn)
    ctx.set_source_surface(FARS, 0, 0)
    ctx.paint()
    far_season(ctx, sn)
    ctx.set_source_surface(HILLS, 0, 0)
    ctx.paint()
    hill_season(ctx, sn, bl, gr, fa)
    ctx.set_source_surface(ROADF, 0, 0)
    ctx.paint()
    p = PROG[f]
    lit_road(ctx, p, t)
    lamps(ctx, f, t)
    almond(ctx, Y, sn, bl, gr, fa)
    door_light(ctx, op, t)
    door(ctx, f, t, sn)
    plaque(ctx, f, t)
    ground(ctx, Y, sn)
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)

    # Later, by the door
    seat(ctx, sn, dim)
    lx, ly, lp = later(f, t)
    PL = faded(ctx, dim, lambda: A.figure(ctx, lx, ly, lp, A.BLUE, s=S))
    sitting = abs(ly - LSIT) < 1
    snowcap(ctx, PL, S, sn * A.seg(Y, .3, 1.1) if Y < 6 else sn * sitting, dim)
    # Now, on his road
    nx, ny, np_, nflip, ns = now(f, t)
    glow = (.7 + .3 * math.sin(t * 4)) if end else 0
    PN = A.figure(ctx, nx, ny, np_, A.BRONZE, s=ns, flip=nflip, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)
    if end:
        for k in range(10):
            ang = k * .63 + t * 1.6
            r = 100 * ns + 18 * math.sin(t * 3 + k)
            A.sparkle(ctx, nx + r * math.cos(ang), ny - 100 * ns + r * .8 * math.sin(ang), 8 + 4 * math.sin(t * 6 + k),
                      .85 * A.seg(q, .05, .2))
    weather(ctx, t, sn, bl, gr, fa)

    # what they say
    for f0, f1, key in L_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            hx, hy = PL['head']
            A.bubble(ctx, getattr(W, key), hx + 8, hy - 26 * S - 8, 28, alpha=a * (dim if key != 'again' else 1))
    for f0, f1, key in N_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            hx, hy = PN['head']
            A.bubble(ctx, getattr(W, key), hx, hy - 26 * ns - 8, 28, alpha=a)
    a = said(f, F(6, .02), F(6, .46))
    if a > 0:                                       # it has got warm: the plaque has come true
        A.pill(ctx, W.warmed, DX, 978, 40, fg=A.GLOW, alpha=A.clamp(A.eback(a)))
        for k in range(8):
            ang = k * .785 + t * 1.3
            A.sparkle(ctx, DX + 210 * math.cos(ang), 978 + 56 * math.sin(ang), 8 + 4 * math.sin(t * 7 + k), .8 * a)
    if m == 0:
        a = A.eout(A.seg(u, 0, .45))
        title(ctx, a, (1 - a) * -40)
    elif m < 13:
        title(ctx, 1)
        counter(ctx, m, A.seg(f, START[1], START[1] + 6))
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (0, p * KM), (dim, 1.0))


def events():
    ev = [(fr / A.FPS, 'pop') for fr in LIT]                  # a lamp lit: the lyre climbs a step
    for f0, _ in SIGNS[1:]:
        ev.append(((f0 + 5) / A.FPS, 'tick'))                  # the plaque changes its mind
    ev.append((F(6, .02) / A.FPS, 'bell'))                     # it is warm: the door opens
    ev.append((F(6, .84) / A.FPS, 'thud'))                     # and slams shut
    ev.append((MONTHS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (MONTHS_END - INTRO, frame), (OUTRO, frame)]

POSTER = int(F(6, .42))
STILLS = (('intro', 40), ('m1a', int(F(1, .3))), ('m1b', int(F(1, .72))), ('m2', int(F(2, .4))),
          ('m2s', int(F(2, .7))), ('m4', int(F(4, .5))), ('m6a', int(F(6, .2))), ('poster', POSTER),
          ('m6c', int(F(6, .8))), ('m8', int(F(8, .5))), ('m10', int(F(10, .4))), ('m11', int(F(11, .5))),
          ('m12', int(F(12, .6))), ('end', MONTHS_END + 100))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
