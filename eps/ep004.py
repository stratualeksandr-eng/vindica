"""Притча дня № 4 — «Куда уходят 3 часа в день?»

A year of evenings under the app's night sky. Over each of the two hangs an hourglass that runs three hours a day, and
its sand pours down into whatever the hands hold. The Feed (lapis) sits on a stone drum with a phone: his sand pours
into the screen and is gone («ещё одно видео…», «ещё пять минут…»). The Choice (marble) reads a chapter a day
(«по главе в день»), and every few days a finished scroll flies onto his stack; then the sand gathers into a bronze
kettlebell and he presses it. On day 180 the turn, a temptation: his own phone stands up on a stone beside him, lights
up («только глянь…») and pulls his sand towards it; he says «не сейчас», the screen goes dark and the sand comes back.
Then a vexillum grows out of the sand, a new language, А1 → В2. On day 365 the Feed looks up from the screen
(«куда ушёл год?»): both had the same 1095 hours. The Choice gets a laurel wreath while the night turns to dawn. The
tablet: OMNIA ALIENA SVNT, TEMPVS TANTVM NOSTRVM EST, «Время не тратится. / Оно куда-то вкладывается.»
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
    ru=dict(t1='КУДА УХОДЯТ', t2='3 ЧАСА В ДЕНЬ?', day='ДЕНЬ', unit='ч',
            feed='ЛЕНТА', choice='ВЫБОР',
            one_more='ещё одно видео…', five='ещё пять минут…', where='куда ушёл год?',
            chapter='по главе в день', peek='только глянь…', not_now='не сейчас', lang='новый язык',
            lv=('А1', 'А2', 'В1', 'В2'), both='У ОБОИХ — 1095 ЧАСОВ',
            latx='Всё чужое, лишь время наше. — Сенека', m1='Время не тратится.', m2='Оно куда-то вкладывается.'),
    ro=dict(t1='UNDE SE DUC', t2='3 ORE PE ZI?', day='ZIUA', unit='h',
            feed='FLUXUL', choice='ALEGEREA',
            one_more='încă un clip…', five='încă cinci minute…', where='unde s-a dus anul?',
            chapter='câte un capitol pe zi', peek='doar o privire…', not_now='nu acum', lang='o limbă nouă',
            lv=('A1', 'A2', 'B1', 'B2'), both='FIECARE — 1095 DE ORE',
            latx='Totul e străin, doar timpul e al nostru. — Seneca', m1='Timpul nu se cheltuie.',
            m2='Se investește — undeva.'),
    en=dict(t1='WHERE DO 3 HOURS', t2='A DAY GO?', day='DAY', unit='h',
            feed='FEED', choice='CHOICE',
            one_more='just one more video…', five='five more minutes…', where='where did the year go?',
            chapter='a chapter a day', peek='just a quick look…', not_now='not now', lang='a new language',
            lv=('A1', 'A2', 'B1', 'B2'), both='1,095 HOURS EACH',
            latx='Nothing is ours but time. — Seneca', m1='Time isn’t spent.', m2='It’s invested — somewhere.'),
)
LAT = 'OMNIA ALIENA SVNT, TEMPVS TANTVM NOSTRVM EST'

# ---------- the place ----------
G = 1606                      # the ground
S = 1.55                      # the figures' scale
FX, CX = 200, 770             # the Feed sits on a stone drum, the Choice stands (x of the feet)
SEAT_W, SEAT_H = 140, 48 * S  # the drum: the Feed's feet just reach the ground
FY = G - SEAT_H + 26 * S      # where the Feed's pose puts its feet (his hips rest on the drum)
HG_H, HG_Y = 330, 762         # the hourglasses: height and middle
HG_X = (270, 810)             # … over the Feed and over the Choice
HEROES = ((270, 'feed', A.BLUE), (810, 'choice', A.MARBLE))
STACK_X = 952                 # the Choice's finished scrolls
SR, SL = 12, 106              # a rolled scroll: radius and length
JIT = (0, 7, -5, 4, -8, 6, -3, 8, -6, 2)
STONE_X, STONE_H = 556, 28    # the stone his phone lies on
POLE_X = CX - 62 * S          # the vexillum, in his left hand
POLE_H = 500
CLOTH_W, CLOTH_H = 120, 104

# ---------- time: a year, slow at the start, at the temptation and at the end ----------
INTRO, OUTRO = 48, 126
KEYS = ((0, 0.0), (60, 3.0), (144, 100.0), (166, 110.0), (228, 180.0), (306, 183.0), (330, 200.0), (410, 335.0),
        (464, 365.0))
STORY = KEYS[-1][0]
DAYS_END = INTRO + STORY
TOTAL = DAYS_END + OUTRO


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
    """the days gone by at frame f, a float: 0 in the intro, 365 from the end on"""
    x = f - INTRO
    if x <= 0:
        return 0.0
    if x >= STORY:
        return 365.0
    for i in range(len(KEYS) - 1):
        (x0, y0), (x1, y1) = KEYS[i], KEYS[i + 1]
        if x < x1:
            h = x1 - x0
            s = (x - x0) / h
            return ((2 * s ** 3 - 3 * s * s + 1) * y0 + (s ** 3 - 2 * s * s + s) * h * SLOPES[i]
                    + (3 * s * s - 2 * s ** 3) * y1 + (s ** 3 - s * s) * h * SLOPES[i + 1])


# the story, in frames from the end of the intro
FLIP0, FLIP1 = 2, 16          # both hourglasses are turned over
RUN0 = 13                     # the sand starts to pour
LAND = tuple(70 + 8 * k for k in range(10))   # the Choice's scrolls land on his stack
FLY = 8
R_END = LAND[-1] - FLY        # the last scroll leaves his hands
KB0, KB1 = 146, 162           # the sand gathers into a kettlebell in his hand
PR0, PR1, NPR = 166, 228, 5   # he presses it
T0 = 228                      # the temptation, to T0 + 78
PUT0, PUT1, PUT2 = 306, 316, 328   # he sets the kettlebell down and takes the standard
POLE0, POLE1 = 312, 330       # the vexillum grows out of the sand
LV = (334, 358, 382, 406)     # А1, А2, В1, В2
LOOK0, LOOK1 = 414, 424       # the Feed looks up from his phone
TAIL0, TAIL1 = 452, 466       # the last sand falls

# ---------- the figures ----------
SIT_PHONE = dict(head=(10, -104), neck=(4, -80), hip=(0, -26), le=(-18, -54), lh=(-20, -28), re=(14, -50),
                 rh=(36, -56), lk=(-22, -14), lf=(-24, 22), rk=(22, -14), rf=(24, 22))
LOOK_UP = dict(head=(0, -113), neck=(0, -82), hip=(0, -26), le=(-20, -56), lh=(-20, -30), re=(16, -54),
               rh=(26, -36), lk=(-22, -14), lf=(-24, 22), rk=(22, -14), rf=(24, 22))
READ = dict(head=(2, -149), neck=(0, -118), hip=(0, -62), le=(-26, -88), lh=(-42, -98), re=(26, -88), rh=(42, -98),
            lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
PRESS_LO = dict(head=(-1, -150), neck=(0, -118), hip=(0, -62), le=(-24, -88), lh=(-17, -63), re=(30, -96),
                rh=(42, -122), lk=(-11, -31), lf=(-18, 0), rk=(11, -31), rf=(18, 0))
PRESS_HI = dict(PRESS_LO, re=(32, -146), rh=(46, -182))
PUT = dict(A.POSE['crouch'], re=(34, -58), rh=(46, -30))
FLAG = dict(head=(-3, -150), neck=(0, -118), hip=(0, -62), le=(-36, -104), lh=(-62, -118), re=(24, -88), rh=(17, -63),
            lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))


def mixp(a, b, t):
    """a pose between a and b, in a straight line"""
    return {k: (a[k][0] + (b[k][0] - a[k][0]) * t, a[k][1] + (b[k][1] - a[k][1]) * t) for k in a}


def look(p, dx):
    """the same pose with the head turned a little"""
    q = dict(p)
    q['head'] = (p['head'][0] + dx, p['head'][1])
    return q


def feed_pose(sf):
    return A.pose(SIT_PHONE, LOOK_UP, A.seg(sf, LOOK0, LOOK1))


def choice_pose(sf, q):
    if sf < R_END + 2:
        p = READ
    elif sf < PR0:
        p = A.pose(READ, PRESS_LO, A.seg(sf, R_END + 2, R_END + 14))
    elif sf < T0:
        ph = (sf - PR0) / ((PR1 - PR0) / NPR)
        p = mixp(PRESS_LO, PRESS_HI, .5 - .5 * math.cos(A.TAU * ph))
    elif sf < PUT0:
        turn = A.ease(A.seg(sf, T0 + 8, T0 + 16)) * (1 - A.ease(A.seg(sf, T0 + 42, T0 + 52)))
        p = look(mixp(PRESS_LO, PRESS_HI, math.sin(math.pi * A.seg(sf, T0 + 56, T0 + 76))), -9 * turn)
    elif sf < PUT1:
        p = A.pose(PRESS_LO, PUT, A.seg(sf, PUT0, PUT1))
    else:
        p = A.pose(PUT, FLAG, A.seg(sf, PUT1 + 2, PUT2))
    if q > 0:
        p = A.pose(p, 'win', A.seg(q, .05, .2))
    return p


# ---------- the hourglass ----------
def _edge(h):
    """the right edge of the lower bulb, from the neck down to the plate: a start and two cubic curves"""
    nk, wb, wt, yp = .03 * h, .245 * h, .2 * h, .43 * h
    return ((nk, .02 * h), (nk + .012 * h, .085 * h), (wb, .1 * h), (wb, .26 * h),
            (wb, .36 * h), (wt + .035 * h, yp), (wt, yp))


def _run(ctx, pts, mx=1, my=1, rev=False, move=False):
    p = [(x * mx, y * my) for x, y in (pts[::-1] if rev else pts)]
    (ctx.move_to if move else ctx.line_to)(*p[0])
    ctx.curve_to(*p[1], *p[2], *p[3])
    ctx.curve_to(*p[4], *p[5], *p[6])


def glass(ctx, h, part=0):
    """the outline of the glass round its neck at (0, 0): part 0 both bulbs, 1 the lower one, -1 the upper one"""
    E = _edge(h)
    ctx.new_path()
    if part == 0:
        _run(ctx, E, -1, -1, rev=True, move=True)
        _run(ctx, E, -1, 1)
        _run(ctx, E, 1, 1, rev=True)
        _run(ctx, E, 1, -1)
    elif part == 1:
        _run(ctx, E, -1, 1, move=True)
        _run(ctx, E, 1, 1, rev=True)
    else:
        _run(ctx, E, -1, -1, move=True)
        _run(ctx, E, 1, -1, rev=True)
    ctx.close_path()


def _bronze(ctx, h, up, alpha):
    """the frame: two turned posts and two plates; up is 1 while the hourglass stands as at first, -1 turned over"""
    yp, pw, ph, px = .43 * h, .33 * h, .07 * h, .29 * h
    for sx in (-1, 1):
        A.rrect(ctx, sx * px - .018 * h, -yp - 2, .036 * h, 2 * yp + 4, .018 * h)
        ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.BG, .42), alpha))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.INK, .7 * alpha))
        ctx.set_line_width(1.6)
        ctx.stroke()
        for ky in (-.22 * h, 0, .22 * h):
            ctx.save()
            ctx.translate(sx * px, ky)
            ctx.scale(1, .55)
            ctx.arc(0, 0, .034 * h, 0, A.TAU)
            ctx.restore()
            ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.BG, .22), alpha))
            ctx.fill_preserve()
            ctx.set_source_rgba(*A.rgb(A.INK, .6 * alpha))
            ctx.set_line_width(1.2)
            ctx.stroke()
    for sy in (-1, 1):
        y0 = sy * (yp + ph / 2) - ph / 2
        A.rrect(ctx, -pw, y0, 2 * pw, ph, ph * .35)
        g = cairo.LinearGradient(0, y0 if up > 0 else y0 + ph, 0, y0 + ph if up > 0 else y0)
        g.add_color_stop_rgba(0, *A.rgb(A.mix(A.BRONZE, '#ffffff', .14), alpha))
        g.add_color_stop_rgba(1, *A.rgb(A.mix(A.BRONZE, A.BG, .45), alpha))
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.INK, .75 * alpha))
        ctx.set_line_width(1.8)
        ctx.stroke()


def hourglass(ctx, cx, cy, h, level, k=0.0, flow=0.0, t=0.0, alpha=1.0):
    """an hourglass of glass and bronze round (cx, cy), h tall, turned over as k goes 0 → 1; `level` (0..1) of its
    sand lies in the bottom bulb before the turn and in the top one after it, and runs down as a thread (flow)"""
    if alpha <= 0:
        return
    yp, wb = .43 * h, .245 * h
    kk = A.ease(k)
    g = cairo.RadialGradient(cx, cy, 10, cx, cy, h)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .14 * alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.arc(cx, cy, h, 0, A.TAU)
    ctx.fill()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.pi * kk)
    glass(ctx, h)
    gg = cairo.LinearGradient(-wb, 0, wb, 0)
    for o, a in ((0, .15), (.45, .035), (1, .11)):
        gg.add_color_stop_rgba(o, 1, .98, .94, a * alpha)
    ctx.set_source(gg)
    ctx.fill()
    L = A.clamp(level) * .36 * h
    if L > .4:
        ctx.save()
        glass(ctx, h, 1)
        ctx.clip()
        ya = A.lerp(yp - L, .005 * h, kk)        # the end of the sand nearer the neck
        yb = A.lerp(yp + 4, .02 * h + L, kk)     # the far end
        top, bot = (ya, yb) if kk < .5 else (yb, ya)
        sg = cairo.LinearGradient(0, top, 0, bot)
        sg.add_color_stop_rgba(0, *A.rgb(A.mix(A.GLOW, '#ffffff', .15), alpha))
        sg.add_color_stop_rgba(.35, *A.rgb(A.GOLD, alpha))
        sg.add_color_stop_rgba(1, *A.rgb(A.mix(A.GOLD, A.BG, .3), alpha))
        n, xw = 18, wb * 1.2
        ctx.new_path()
        if kk >= 1:                              # turned over: the surface sinks in a little funnel as it runs
            dip = min(.03 * h, L * .6) * flow
            ctx.move_to(-xw, ya - 2)
            ctx.line_to(xw, ya - 2)
            for j in range(n + 1):
                x = xw * (1 - 2 * j / n)
                ctx.line_to(x, yb - dip * max(0.0, 1 - (x / (wb * .8)) ** 2))
        elif kk <= 0:                            # at rest in the bottom bulb: a low mound
            ctx.move_to(-xw, yb)
            ctx.line_to(xw, yb)
            for j in range(n + 1):
                x = xw * (1 - 2 * j / n)
                ctx.line_to(x, ya - .02 * h * max(0.0, 1 - (x / wb) ** 2))
        else:
            ctx.rectangle(-xw, ya, 2 * xw, yb - ya)
        ctx.close_path()
        ctx.set_source(sg)
        ctx.fill()
        ctx.restore()
    glass(ctx, h)
    ctx.set_source_rgba(*A.rgb(A.IVORY, .55 * alpha))
    ctx.set_line_width(2)
    ctx.stroke()
    side = -1 if kk < .5 else 1                  # the highlight stays on the left
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sy in (-1, 1):
        ctx.move_to(side * .175 * h, sy * .34 * h)
        ctx.curve_to(side * .218 * h, sy * .27 * h, side * .21 * h, sy * .17 * h, side * .13 * h, sy * .1 * h)
    ctx.set_source_rgba(1, 1, 1, .3 * alpha)
    ctx.set_line_width(3)
    ctx.stroke()
    _bronze(ctx, h, 1 if kk < .5 else -1, alpha)
    ctx.restore()
    if flow > 0 and k >= 1:                      # the thread through the neck and out under the glass
        y0, y1 = cy + .01 * h, cy + .5 * h
        ctx.move_to(cx, y0)
        ctx.line_to(cx, y1)
        ctx.set_source_rgba(*A.rgb(A.GLOW, .8 * flow * alpha))
        ctx.set_line_width(2.4)
        ctx.stroke()
        for j in range(6):
            u = (t * 2.2 + j / 6) % 1
            ctx.arc(cx + .8 * math.sin(t * 30 + j), y0 + u * (y1 - y0), 2.2, 0, A.TAU)
            ctx.set_source_rgba(*A.rgb(A.GLOW, flow * alpha))
            ctx.fill()


# ---------- the sand pouring down ----------
_rnd = random.Random(7)
GRAINS = [(_rnd.random(), _rnd.uniform(-1, 1), _rnd.uniform(2.2, 4.0), _rnd.random()) for _ in range(64)]


def _bez(p0, p1, p2, p3, u):
    v = 1 - u
    a, b, c, d = v * v * v, 3 * v * v * u, 3 * v * u * u, u * u * u
    return a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]


def stream(ctx, p0, p3, t, head=1.0, tail=0.0, bend=0.0, alpha=1.0, sink=0.0, ph=0.0):
    """the sand from under an hourglass (p0) pouring into what the hands hold (p3) along a curve that swings out by
    `bend` px before it comes in: a faint thread and grains running down it, between tail and head (0..1)"""
    if alpha <= 0 or head - tail < .01:
        return
    dy = p3[1] - p0[1]
    p1, p2 = (p0[0], p0[1] + .45 * dy), (p3[0] + bend, p3[1] - .3 * dy)
    ctx.new_path()
    for j in range(49):
        ctx.line_to(*_bez(p0, p1, p2, p3, tail + (head - tail) * j / 48))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*A.rgb(A.GLOW, .08 * alpha))     # a soft gold haze round it
    ctx.set_line_width(14)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*A.rgb(A.GOLD, .42 * alpha))
    ctx.set_line_width(3)
    ctx.stroke()
    for g0, off, r0, c in GRAINS:
        u = (t * .95 + g0 + ph) % 1
        if u < tail or u > head:
            continue
        x, y = _bez(p0, p1, p2, p3, u)
        x += off * 4.0 * math.sin(t * 6 + g0 * 30)
        r = r0 * (1 - .85 * sink * A.seg(u, .8, 1))
        a = alpha * A.seg(u, 0, .05) * (1 - .6 * sink * A.seg(u, .85, 1))
        ctx.arc(x, y, r, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.mix(A.GLOW, A.GOLD, c), .92 * a))
        ctx.fill()


# ---------- things ----------
_rnd = random.Random(21)
CARDS = [(j / 6 + _rnd.uniform(0, .08), _rnd.uniform(40, 150), [_rnd.uniform(12, 24) for _ in range(3)]) for j in range(6)]


def feed_cards(ctx, x, y, t, alpha=1.0):
    """the feed: little bright cards rise off his screen one after another, and are gone in a moment"""
    if alpha <= 0:
        return
    for j, (ph, dx, sw) in enumerate(CARDS):
        u = (t * .62 + ph) % 1
        a = alpha * math.sin(math.pi * u) ** 1.2
        if a <= .01:
            continue
        s = .55 + .5 * u
        cx = x + 8 + dx * u + 8 * math.sin(t * 1.7 + j * 2)
        cy = y - 24 - 300 * u
        w, h = 58 * s, 42 * s
        g = cairo.RadialGradient(cx, cy, 2, cx, cy, 46 * s)
        g.add_color_stop_rgba(0, *A.rgb(A.LAPIS, .18 * a))
        g.add_color_stop_rgba(1, *A.rgb(A.LAPIS, 0))
        ctx.set_source(g)
        ctx.arc(cx, cy, 46 * s, 0, A.TAU)
        ctx.fill()
        A.rrect(ctx, cx - w / 2, cy - h / 2, w, h, 6 * s)
        ctx.set_source_rgba(*A.rgb('#cfe0ff', .2 * a))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.LAPIS, .75 * a))
        ctx.set_line_width(1.6)
        ctx.stroke()
        A.rrect(ctx, cx - w / 2 + 6 * s, cy - h / 2 + 6 * s, 16 * s, h - 12 * s, 3 * s)
        ctx.set_source_rgba(*A.rgb(A.LAPIS, .45 * a))
        ctx.fill()
        ctx.set_line_width(2.2 * s)
        for k in range(3):
            yy = cy - h / 2 + (11 + k * 9) * s
            ctx.move_to(cx - w / 2 + 28 * s, yy)
            ctx.line_to(cx - w / 2 + (28 + sw[k]) * s, yy)
        ctx.set_source_rgba(*A.rgb('#cfe0ff', .6 * a))
        ctx.stroke()


def rolled(ctx, x, y, s=1.0, ang=0.0, alpha=1.0):
    """a rolled scroll lying on its side round (x, y): parchment, a red tie, the rod's knobs at its ends"""
    if alpha <= 0:
        return
    L, r = SL * s, SR * s
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    for sx in (-1, 1):
        ctx.arc(sx * (L / 2 + 2 * s), 0, 4.2 * s, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.INK, .45), alpha))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.INK, .8 * alpha))
        ctx.set_line_width(1.2)
        ctx.stroke()
    A.rrect(ctx, -L / 2, -r, L, 2 * r, r * .9)
    g = cairo.LinearGradient(0, -r, 0, r)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.PARCH, '#ffffff', .25), alpha))
    g.add_color_stop_rgba(.55, *A.rgb(A.PARCH, alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.PARCH, A.INK, .38), alpha))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .75 * alpha))
    ctx.set_line_width(1.6)
    ctx.stroke()
    for sx in (-1, 1):                           # the spiral at each end
        ctx.save()
        ctx.translate(sx * (L / 2 - r * .45), 0)
        ctx.scale(.4, 1)
        ctx.arc(0, 0, r * .55, 0, A.TAU)
        ctx.restore()
        ctx.set_source_rgba(*A.rgb(A.mix(A.PARCH, A.INK, .5), .8 * alpha))
        ctx.set_line_width(1.2)
        ctx.stroke()
    ctx.rectangle(-3.5 * s, -r, 7 * s, 2 * r)    # the tie
    ctx.set_source_rgba(*A.rgb(A.mix(A.TERRA, A.INK, .2), alpha))
    ctx.fill()
    ctx.restore()


def open_scroll(ctx, P, s, alpha=1.0):
    """an open scroll held in both hands: the sheet with lines of writing between its two rollers"""
    if alpha <= 0:
        return
    (x1, y1), (x2, y2) = P['lh'], P['rh']
    ym, hh = (y1 + y2) / 2 - 4 * s, 21 * s
    xa, xb = x1 + 3 * s, x2 - 3 * s
    ctx.rectangle(xa, ym - hh, xb - xa, 2 * hh)
    g = cairo.LinearGradient(xa, 0, xb, 0)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.PARCH, A.INK, .15), alpha))
    g.add_color_stop_rgba(.5, *A.rgb(A.mix(A.PARCH, '#ffffff', .2), alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.PARCH, A.INK, .15), alpha))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .6 * alpha))
    ctx.set_line_width(1.4)
    ctx.stroke()
    ctx.set_line_width(1.8)
    ctx.set_source_rgba(*A.rgb(A.PARCH_INK, .45 * alpha))
    for j, w in enumerate((.9, .75, .85, .6)):
        y = ym - hh + (10 + j * 9) * s
        ctx.move_to(xa + 7 * s, y)
        ctx.line_to(xa + 7 * s + (xb - xa - 14 * s) * w, y)
    ctx.stroke()
    for x in (x1, x2):
        A.rrect(ctx, x - 4.5 * s, ym - hh - 7 * s, 9 * s, 2 * hh + 14 * s, 4 * s)
        ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.INK, .45), alpha))
        ctx.fill_preserve()
        ctx.set_source_rgba(*A.rgb(A.INK, .8 * alpha))
        ctx.set_line_width(1.2)
        ctx.stroke()


def kettlebell(ctx, x, y, s=1.0, alpha=1.0, grow=1.0):
    """a bronze kettlebell whose handle is held at (x, y); the bell hangs below it"""
    if alpha <= 0 or grow <= .02:
        return
    s *= grow
    r = 17 * s
    by = y + 12 * s + r
    ctx.new_path()
    ctx.move_to(x - 11 * s, by - r * .5)
    ctx.line_to(x - 11 * s, y + 6 * s)
    ctx.curve_to(x - 11 * s, y - 2 * s, x + 11 * s, y - 2 * s, x + 11 * s, y + 6 * s)
    ctx.line_to(x + 11 * s, by - r * .5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(9 * s)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.BG, .3), alpha))
    ctx.set_line_width(4.6 * s)
    ctx.stroke()
    ctx.arc(x, by, r, 0, A.TAU)
    g = cairo.RadialGradient(x - r * .35, by - r * .4, r * .1, x, by, r * 1.05)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.BRONZE, '#ffffff', .3), alpha))
    g.add_color_stop_rgba(.5, *A.rgb(A.BRONZE, alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.BRONZE, A.BG, .55), alpha))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .85 * alpha))
    ctx.set_line_width(2.2)
    ctx.stroke()


KB_DROP = 46 * S              # from the hand on the handle down to the bottom of the bell


def phone_on_stone(ctx, x, up, lit, shake=0.0, alpha=1.0):
    """the Choice's own phone on its stone: lying face down and dark (up 0), or standing and lit (up 1, lit 1)"""
    A.drum(ctx, x - 38, G - STONE_H, 76, STONE_H, '#9a9087', alpha)
    y = G - STONE_H
    x += shake
    if lit > 0:
        cy = y - 24 * up
        g = cairo.RadialGradient(x, cy, 4, x, cy, 100)
        g.add_color_stop_rgba(0, *A.rgb(A.LAPIS, .55 * lit * alpha))
        g.add_color_stop_rgba(1, *A.rgb(A.LAPIS, 0))
        ctx.set_source(g)
        ctx.arc(x, cy, 100, 0, A.TAU)
        ctx.fill()
    w, h = A.lerp(46, 28, up), A.lerp(8, 48, up)
    A.rrect(ctx, x - w / 2, y - h, w, h, A.lerp(3, 6, up))
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.fill()
    if up > .3:
        A.rrect(ctx, x - w / 2 + 3.5, y - h + 4.5, w - 7, h - 9, 3)
        ctx.set_source_rgba(*A.rgb(A.mix('#1c2030', '#cfe0ff', lit), alpha * A.seg(up, .3, .6)))
        ctx.fill()


def vexillum(ctx, x, rise, cloth, text, prev, mix_t, t, alpha=1.0):
    """a Roman standard planted at x: the pole grows out of the ground (rise 0..1), the red cloth unrolls from the
    crossbar (cloth 0..1) with the level on it; prev → text as mix_t goes 0 → 1"""
    if rise <= 0 or alpha <= 0:
        return
    top = G - POLE_H * A.ease(rise)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, G)
    ctx.line_to(x, top)
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(10)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.BG, .3), alpha))
    ctx.set_line_width(5.5)
    ctx.stroke()
    ctx.move_to(x, top - 38)                     # the gold spearhead
    ctx.curve_to(x + 12, top - 20, x + 8, top - 7, x, top - 1)
    ctx.curve_to(x - 8, top - 7, x - 12, top - 20, x, top - 38)
    ctx.set_source_rgba(*A.rgb(A.GOLD, alpha))
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .8 * alpha))
    ctx.set_line_width(1.6)
    ctx.stroke()
    if cloth <= 0:
        return
    cy, hw = top + 20, CLOTH_W / 2
    h = CLOTH_H * A.eout(cloth)
    ctx.move_to(x - hw, cy + 2)
    ctx.line_to(x + hw, cy + 2)
    for j in range(9):
        xx = x + hw - CLOTH_W * j / 8
        ctx.line_to(xx + 2 * math.sin(t * 2 + j * .3), cy + h + 4 * math.sin(t * 2.6 + j * .9))
    ctx.close_path()
    g = cairo.LinearGradient(x - hw, 0, x + hw, 0)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.TERRA, A.INK, .42), alpha))
    g.add_color_stop_rgba(.45, *A.rgb(A.mix(A.TERRA, A.INK, .18), alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.TERRA, A.INK, .4), alpha))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .8 * alpha))
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.set_line_width(2.2)                      # the gold fringe
    ctx.set_source_rgba(*A.rgb(A.GOLD, .85 * alpha))
    for j in range(13):
        xx = x - hw + 6 + (CLOTH_W - 12) * j / 12
        yy = cy + h + 4 * math.sin(t * 2.6 + (x + hw - xx) / CLOTH_W * 8 * .9) - 1
        ctx.move_to(xx, yy)
        ctx.line_to(xx, yy + 9 * cloth)
    ctx.stroke()
    ctx.move_to(x - hw - 9, cy)                  # the crossbar over it
    ctx.line_to(x + hw + 9, cy)
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(8)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*A.rgb(A.mix(A.BRONZE, A.BG, .2), alpha))
    ctx.set_line_width(4)
    ctx.stroke()
    for sx in (-1, 1):
        ctx.arc(x + sx * (hw + 10), cy, 5, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.GOLD, alpha))
        ctx.fill()
    if cloth > .6:
        a = A.seg(cloth, .6, 1) * alpha
        ty = cy + CLOTH_H * .64
        if prev and mix_t < 1:
            A.text(ctx, prev, x, ty, 46, A.GLOW, family=A.TITLE, alpha=a * (1 - mix_t), shadow=0, track=3, stroke=.9)
        if text:
            A.text(ctx, text, x, ty, 46, A.GLOW, family=A.TITLE, alpha=a * mix_t, shadow=0, track=3, stroke=.9)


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
    l1, l2 = LAT.split(', ')
    l1 += ','
    z = min(A.fit(ctx, l, 44, 820, A.TITLE, 44 * .14) for l in (l1, l2))
    A.caps(ctx, l1, 540, y0 + 82, z, A.GOLD, alpha=a, maxw=820, weight=.8)
    A.caps(ctx, l2, 540, y0 + 82 + z * 1.22, z, A.GOLD, alpha=a, maxw=820, weight=.8)
    ty = y0 + 82 + z * 1.22 + 56
    A.text(ctx, W.latx, 540, ty, A.fit(ctx, W.latx, 38, 820, A.SERIF_I), A.MUTED, family=A.SERIF_I, alpha=a, shadow=0)
    A.rule(ctx, 540, ty + 44, 260, a)
    z = min(A.fit(ctx, W.m1, 76, 840, A.SERIF_B), A.fit(ctx, W.m2, 76, 840, A.SERIF_B))
    A.text(ctx, W.m1, 540, ty + 130, z, A.IVORY, family=A.SERIF_B, alpha=a, shadow=0)
    A.text(ctx, W.m2, 540, ty + 130 + z * 1.12, z, A.GLOW, family=A.SERIF_B, alpha=a, shadow=0)


def counter(ctx, d, a=1.0):
    """ДЕНЬ N / 365; the number sits in a slot as wide as its widest of as many digits, so it does not jitter"""
    if a <= 0:
        return
    dd = min(365, int(d) + 1)
    num = str(dd)
    lw = A.measure(ctx, W.day, 40, A.TITLE, 6)
    sp = A.measure(ctx, ' ', 60, A.SERIF_B)
    slot = max(A.measure(ctx, str(g) * len(num), 60, A.SERIF_B) for g in range(10))
    sw = A.measure(ctx, ' / 365', 38, A.SERIF_B)
    x0 = 540 - (lw + sp + slot + sw) / 2
    A.text(ctx, W.day, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a, track=6)
    A.text(ctx, num, x0 + lw + sp + slot, 428, 60, A.IVORY, align='right', family=A.SERIF_B, alpha=a)
    A.text(ctx, ' / 365', x0 + lw + sp + slot, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * min(1.0, d / 365), 5)
    ctx.fill()


def labels(ctx, hours, dims):
    for (cx, key, col), n, dm in zip(HEROES, hours, dims):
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
            ctx.rectangle(cx - 100, 1789, 200 * min(1, n / 1095), 5)
            ctx.fill()


def said(sf, f0, f1):
    return A.seg(sf, f0, f0 + 5) * (1 - A.seg(sf, f1 - 5, f1))


FEED_SAYS = ((16, 62, 'one_more'), (100, 150, 'five'), (LOOK1 - 4, STORY + 6, 'where'))
CHOICE_SAYS = ((8, 56, 'chapter', 22), (T0 + 30, T0 + 66, 'not_now', 22), (LV[0], LV[0] + 42, 'lang', 44))
PHONE_SAYS = (T0 + 8, T0 + 44)
PILL = (LOOK1 + 4, STORY + 6)

# ---------- a frame ----------
NIGHT, DAWN = A.sky('night', seed=12), A.sky('dawn', seed=12, moon=False)


def faded(ctx, alpha, draw):
    """draw() as one layer at alpha, so overlapping parts do not show through each other; returns what draw does"""
    if alpha >= 1:
        return draw()
    ctx.push_group()
    r = draw()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    return r


def ground(ctx):
    A.hills(ctx, G - 10, '#221d24', seed=11, amp=70, alpha=.9)
    for x, h in ((40, 118), (74, 84), (1046, 132), (1074, 92)):
        A.cypress(ctx, x, G - 4, h)
    g = cairo.LinearGradient(0, G - 6, 0, G + 70)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(A.S2, A.BG, .2)))
    g.add_color_stop_rgba(1, *A.rgb(A.BG))
    ctx.rectangle(0, G - 6, A.W, A.H - G + 6)
    ctx.set_source(g)
    ctx.fill()
    ctx.move_to(0, G - 6)
    ctx.line_to(A.W, G - 6)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .18))
    ctx.set_line_width(1.5)
    ctx.stroke()


def kb_state(sf, P):
    """the kettlebell: (x, y of the handle, grow); None before it gathers"""
    if sf < KB0 - 4:
        return None
    grow = A.eback(A.seg(sf, KB0, KB1)) if sf < KB1 else 1.0
    if sf < PUT1:
        x, y = P['rh'][0] + 2 * S, P['rh'][1] - 2 * S
        return x, min(y, G - KB_DROP), grow
    return CX + PUT['rh'][0] * S + 2 * S, G - KB_DROP, 1.0


def phone_state(sf):
    """the Choice's phone on its stone: (up, lit, shake)"""
    s = sf - T0
    up = A.ease(A.seg(s, 0, 8)) * (1 - A.ease(A.seg(s, 46, 54)))
    lit = A.seg(s, 0, 6) * (1 - A.seg(s, 36, 48))
    buzz = (s >= 0 and s < 12) or (18 <= s < 28)
    return up, lit, 2.2 * math.sin(s * 2.7) if buzz else 0.0


def frame(ctx, i, f):
    t = f / A.FPS
    sf = f - INTRO
    d = day(f)
    end = f >= DAYS_END
    q = (f - DAYS_END) / OUTRO if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(d, 190, 365)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=30, ymax=.4)
    ground(ctx)
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)

    # the hourglasses: turned over on day 1, emptied by day 365
    k = A.seg(sf, FLIP0, FLIP1)
    level = 1 - d / 365
    flow = A.seg(sf, RUN0, RUN0 + 4) * (1 - A.seg(sf, TAIL0 - 6, TAIL0 + 2))
    head, tail = A.ease(A.seg(sf, RUN0, RUN0 + 12)), A.seg(sf, TAIL0, TAIL1)
    spout = []
    for j, hx in enumerate(HG_X):
        hy = HG_Y + 5 * math.sin(t * 1.3 + j * 2.1)
        faded(ctx, dim if j == 0 else 1.0, lambda: hourglass(ctx, hx, hy, HG_H, level, k, flow, t))
        spout.append((hx, hy + HG_H * .5))

    # the Choice's things on the ground: his scrolls, his phone, the standard, the kettlebell once set down
    for n in range(10):
        if sf >= LAND[n]:
            rolled(ctx, STACK_X + JIT[n], G - SR - 6 - n * (2 * SR - 1))
    up, lit, shake = phone_state(sf)
    phone_on_stone(ctx, STONE_X, up, lit, shake)
    rise = A.seg(sf, POLE0, POLE1)
    nlv = sum(1 for x in LV if sf >= x)
    cloth = A.seg(sf, LV[0] - 4, LV[0] + 6)
    mix_t = A.seg(sf, LV[nlv - 1], LV[nlv - 1] + 5) if nlv else 0
    vexillum(ctx, POLE_X, rise, cloth, W.lv[nlv - 1] if nlv else '', W.lv[nlv - 2] if nlv > 1 else '',
             mix_t if nlv > 1 else 1.0, t)
    cp = choice_pose(sf, q)
    P0 = {kk: (CX + v[0] * S, G + v[1] * S) for kk, v in cp.items()}
    kb = kb_state(sf, P0)
    if kb and sf >= PUT1:
        kettlebell(ctx, kb[0], kb[1], S)

    # the Feed on his drum, the phone in his hand
    def feed():
        A.rrect(ctx, FX - SEAT_W / 2 - 10, G - 10, SEAT_W + 20, 12, 3)
        ctx.set_source_rgba(*A.rgb(A.mix('#9a9087', A.BG, .55)))
        ctx.fill()
        A.drum(ctx, FX - SEAT_W / 2, G - SEAT_H - 6, SEAT_W, SEAT_H, '#9a9087')
        P = A.figure(ctx, FX, FY - 6, feed_pose(sf), A.BLUE, s=S)
        A.phone(ctx, P['rh'][0] + 3, P['rh'][1] - 12, 1.2, 1 - .5 * A.seg(q, .3, .6))
        return P

    PF = faded(ctx, dim, feed)
    ph_x, ph_y = PF['rh'][0] + 3, PF['rh'][1] - 12

    # the Choice
    glow = (.7 + .3 * math.sin(t * 4)) * A.seg(q, .02, .2) if end else 0
    PC = A.figure(ctx, CX, G, cp, A.MARBLE, s=S, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)
    if sf < R_END + 1:
        open_scroll(ctx, PC, S, 1 - A.seg(sf, R_END - 1, R_END + 1))
    if kb and sf < PUT1:
        kettlebell(ctx, kb[0], kb[1], S, grow=kb[2])

    # the sand: the Feed's into his phone, and out of it the feed, gone at once; the Choice's into what he holds
    feed_cards(ctx, ph_x, ph_y, t, A.seg(sf, RUN0, RUN0 + 10) * (1 - A.seg(sf, LOOK0 - 6, LOOK0 + 4)))
    stream(ctx, spout[0], (ph_x + 2, ph_y - 12), t, head, tail, bend=70, alpha=dim, sink=1.0)
    tgt, bend, sink = (PC['rh'][0] - 2, PC['rh'][1] - 30 * S), 64.0, .4
    if kb:
        kx, ky = kb[0], kb[1] + (12 * S + 17 * S) * kb[2]
        w = A.ease(A.seg(sf, R_END, R_END + 12))
        tgt = (A.lerp(tgt[0], kx, w), A.lerp(tgt[1], ky - 6, w))
    pull = A.ease(A.seg(sf, T0 + 6, T0 + 22)) * (1 - A.ease(A.seg(sf, T0 + 36, T0 + 50)))
    if pull > 0:
        tgt = (A.lerp(tgt[0], STONE_X, pull), A.lerp(tgt[1], G - STONE_H - 30, pull))
        bend = A.lerp(bend, -20, pull)
    if rise > 0:
        top = G - POLE_H * A.ease(rise)
        w = A.ease(A.seg(sf, PUT1, POLE1))
        aim = (A.lerp(POLE_X, POLE_X + 26, cloth), A.lerp(top - 12, top + 30, cloth))   # the top of the cloth
        tgt = (A.lerp(tgt[0], aim[0], w), A.lerp(tgt[1], aim[1], w))
        bend = A.lerp(bend, 10, w)
        sink = A.lerp(sink, .8, w)
    stream(ctx, spout[1], tgt, t, head, tail, bend=bend, ph=.37, sink=sink)

    # scrolls in flight, sparkles where something is made
    sx, sy = (READ['lh'][0] + READ['rh'][0]) / 2 * S + CX, G + (READ['lh'][1] - 4) * S
    for n in range(10):
        f0, f1 = LAND[n] - FLY, LAND[n]
        if f0 <= sf < f1:
            e = A.ease(A.seg(sf, f0, f1))
            ex, ey = STACK_X + JIT[n], G - SR - 6 - n * (2 * SR - 1)
            rolled(ctx, A.lerp(sx, ex, e), A.lerp(sy, ey, e) - 120 * math.sin(math.pi * e), A.lerp(.75, 1, e),
                   -.5 * (1 - e) * math.sin(math.pi * e * 2))
        if f1 <= sf < f1 + 7:
            u = A.seg(sf, f1, f1 + 7)
            ex, ey = STACK_X + JIT[n], G - SR - 6 - n * (2 * SR - 1)
            for j in range(4):
                a = j * 1.57 + .6
                A.sparkle(ctx, ex + math.cos(a) * (30 + 26 * u), ey + math.sin(a) * (12 + 16 * u), 9 * (1 - u), .9)
    if KB0 <= sf < KB1 + 8 and kb:
        u = A.seg(sf, KB0, KB1 + 8)
        for j in range(6):
            a = j * 1.05 + t * 2
            A.sparkle(ctx, kb[0] + math.cos(a) * (36 + 10 * u), kb[1] + 36 + math.sin(a) * 34, 10 * (1 - u), .85)
    for x in LV:
        if x <= sf < x + 9:
            u = A.seg(sf, x, x + 9)
            top = G - POLE_H + 20 + CLOTH_H * .5
            for j in range(6):
                a = j * 1.05 + .3
                A.sparkle(ctx, POLE_X + math.cos(a) * (60 + 30 * u), top + math.sin(a) * (50 + 20 * u), 11 * (1 - u), .9)
    if end:
        hx, hy = PC['neck']
        for j in range(10):
            a = j * .63 + t * 1.6
            r = 112 + 20 * math.sin(t * 3 + j)
            A.sparkle(ctx, hx + r * math.cos(a), hy - 10 + r * .8 * math.sin(a), 9 + 5 * math.sin(t * 6 + j), .85 * A.seg(q, .05, .2))

    # what they say
    hx, hy = PF['head']
    for f0, f1, key in FEED_SAYS:
        a = said(sf, f0, f1)
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx + 6, hy - 40 * S, 28, alpha=a * dim)
    hx, hy = PC['head']
    for f0, f1, key, dx in CHOICE_SAYS:      # a little to the right: clear of the standard and of his sand
        a = said(sf, f0, f1)
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx + dx, hy - 40 * S, 28, alpha=a)
    a = said(sf, *PHONE_SAYS)
    if a > 0:
        A.bubble(ctx, W.peek, STONE_X + shake, G - STONE_H - 58, 28, alpha=a)
    a = said(sf, *PILL)
    if a > 0:
        A.pill(ctx, W.both, 540, 1010, 28, alpha=A.clamp(A.eback(A.seg(sf, PILL[0], PILL[0] + 8)) * a))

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
    hrs = 3 * d
    labels(ctx, (hrs, hrs), (dim, 1.0))


def events():
    ev = [((INTRO + FLIP0 + 1) / A.FPS, 'tick'), ((INTRO + RUN0) / A.FPS, 'bell')]
    for n in (20, 40):
        ev.append(((INTRO + n) / A.FPS, 'pop'))
    for x in LAND:
        ev.append(((INTRO + x) / A.FPS, 'pop'))
    for f0, f1, key in FEED_SAYS[:2]:
        ev.append(((INTRO + f0) / A.FPS, 'tick'))
    for f0, f1, key, dx in CHOICE_SAYS[::2]:
        ev.append(((INTRO + f0) / A.FPS, 'tick'))
    ev.append(((INTRO + KB1 - 4) / A.FPS, 'pop'))
    per = (PR1 - PR0) / NPR
    for n in range(NPR):
        ev.append(((INTRO + PR0 + per * (n + .5)) / A.FPS, 'pop'))
    for s in (1, 5, 9, 19, 23):                  # the phone buzzes
        ev.append(((INTRO + T0 + s) / A.FPS, 'tick'))
    ev.append(((INTRO + T0 + 32) / A.FPS, 'bell'))   # «не сейчас»
    ev.append(((INTRO + T0 + 66) / A.FPS, 'pop'))
    ev.append(((INTRO + PUT1 - 2) / A.FPS, 'thud'))  # the kettlebell is set down
    for x in LV[:3]:
        ev.append(((INTRO + x) / A.FPS, 'pop'))
    ev.append(((INTRO + LV[3]) / A.FPS, 'bell'))
    ev.append(((INTRO + LOOK1 - 2) / A.FPS, 'thud'))  # «куда ушёл год?»
    ev.append((DAYS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (STORY, frame), (OUTRO, frame)]

POSTER = INTRO + T0 + 36       # the turn: his phone calls, his sand bends to it, «не сейчас»
STILLS = (('intro', 40), ('flip', INTRO + 10), ('d2', INTRO + 40), ('read', INTRO + 118), ('press', INTRO + 190),
          ('tempt', POSTER), ('back', INTRO + T0 + 62), ('put', INTRO + PUT1 + 4), ('lang', INTRO + 372),
          ('year', INTRO + 446), ('end', DAYS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
