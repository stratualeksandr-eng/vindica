"""Притча дня № 6 — «Почему стена казалась огромной?»

Under the app's night sky the road runs to a wall of grey stone with battlements, nearly as high as the stars, and on
it the word СТРАХ. Doubt (lapis) stands with his hand at his chin; in his thought cloud the wall is higher still and
breaks out of the top of it («слишком высоко…», «а вдруг не выйдет?»). Resolve (bronze) says «посмотрим вблизи» and
walks towards it, twenty steps, and at every step the top of the wall crumbles into mist and the wall is lower. Halfway
there the turn: the wall rears up again, the word glows red, the drum sounds; Resolve crouches («страшно…»), Doubt
jumps back and sits down («я так и знал!») while the wall in his head grows to 85 m. Resolve gets up («…но иду»),
steps on, and the wall falls back and goes on shrinking while the night turns to dawn; behind it a hill with a small
temple comes into view, all that the wall hid. At its foot the wall is ПО КОЛЕНО: a low stone with the word on it.
He hops over it and gets a laurel wreath; Doubt sits where he was, waiting
(«подожду…»), the wall in his head 100 m high. The numbers under the names are how high the wall seems to each.
The tablet: NON QVIA DIFFICILIA SVNT NON AVDEMVS, «Трудно не потому, что трудно, — / а потому, что не решаемся.»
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
    ru=dict(t1='ПОЧЕМУ СТЕНА КАЗАЛАСЬ', t2='ОГРОМНОЙ?', step='ШАГ', unit='м', dec=',',
            doubt='СОМНЕНИЕ', res='РЕШИМОСТЬ', fear='СТРАХ',
            high='слишком высоко…', fail='а вдруг не выйдет?', knew='я так и знал!', wait='подожду…',
            look='посмотрим вблизи', scared='страшно…', go='…но иду', knee='ПО КОЛЕНО',
            latx='Мы не решаемся не потому, что трудно. — Сенека',
            m1='Трудно не потому, что трудно, —', m2='а потому, что не решаемся.'),
    ro=dict(t1='DE CE PĂREA ZIDUL', t2='URIAȘ?', step='PASUL', unit='m', dec=',',
            doubt='ÎNDOIALA', res='HOTĂRÂREA', fear='FRICA',
            high='prea înalt…', fail='și dacă nu iese?', knew='știam eu!', wait='mai aștept…',
            look='să vedem de aproape', scared='mi-e frică…', go='…dar merg', knee='PÂNĂ LA GENUNCHI',
            latx='Nu pentru că e greu nu îndrăznim. — Seneca',
            m1='Nu e greu pentru că e greu —', m2='ci pentru că nu îndrăznim.'),
    en=dict(t1='WHY DID THE WALL SEEM', t2='SO HUGE?', step='STEP', unit='m', dec='.',
            doubt='DOUBT', res='RESOLVE', fear='FEAR',
            high='way too high…', fail='what if I fail?', knew='I knew it!', wait='I’ll wait…',
            look='let’s see up close', scared='I’m scared…', go='…going anyway', knee='KNEE-HIGH',
            latx='It’s not because things are hard that we don’t dare. — Seneca',
            m1='It’s not hard because it’s hard —', m2='it’s hard because we don’t dare.'),
)
LAT = 'NON QVIA DIFFICILIA SVNT NON AVDEMVS'
LAT1, LAT2 = 'NON QVIA DIFFICILIA', 'SVNT NON AVDEMVS'     # on the tablet in two lines

# ---------- the place ----------
G = 1606                       # the ground
WX = 840                       # the middle of the wall
H_FAR, H_NEAR = 1000.0, 32.0   # the height of its stonework seen from afar and from its foot, px
W_FAR, W_NEAR = 470.0, 140.0   # … and its width
RH = 40                        # a course of stone
M_FAR, M_NEAR = 40.0, 0.5      # how high it seems, in metres, from afar and from its foot: knee-high
STONE = '#4a4552'              # grey stone, a little violet under the night sky
DX, DX_SIT = 150, 112          # Doubt, and where he sits down
RX0, RX1, RX2 = 330, 712, 960  # Resolve: at the start, at the foot of the wall, beyond it
NSTEP = 20
HEROES = ((270, 'doubt', A.BLUE), (810, 'res', A.BRONZE))
FULL = 100.0                   # the bars under the names: metres of wall

# Doubt's thought cloud, and the wall in it
CX, CY, CRX, CRY = 252, 1100, 150, 84
PUFFS = tuple((CX + CRX * math.cos(a), CY + CRY * math.sin(a), 50 + 9 * math.sin(3 * a + 1))
              for a in (k * A.TAU / 11 - math.pi / 2 for k in range(11)))
MINI_G = CY + 46               # the ground in his head
MINI_X, MINI_W, MINI_PXM = 318, 110, 4.6
HX, HT, HWID = 880, 1290, 340  # the hill behind the wall, with a temple on it: its middle, its top, half its width

# ---------- time ----------
INTRO, OUTRO = 48, 126
ROAR, GO = 186, 238            # the wall rears up; he steps on and it falls back
STEPS = []                     # (first frame, frames) of each of Resolve's steps, in frames of the story
_f = 52
for _k in range(1, NSTEP + 1):
    if _k == 11:
        _f = GO
    _n = 15 if _k in (1, 11, NSTEP) else 13
    STEPS.append((_f, _n))
    _f += _n
FOOT = _f                      # at the foot of the wall
PILL = (FOOT + 2, FOOT + 30)
HOP = (FOOT + 26, FOOT + 32, FOOT + 50, FOOT + 56)   # he crouches, leaves the ground, lands, stands
STORY = HOP[3] + 4
DAYS_END = INTRO + STORY
TOTAL = DAYS_END + OUTRO
SURGE = 414.0                  # how much higher the wall rears up in the roar, px

DOUBT_M = ((0, 40.0), (100, 40.0), (112, 60.0), (190, 60.0), (204, 85.0), (292, 85.0), (306, 100.0))
THOUGHTS = ((0, 98, 'high'), (98, 188, 'fail'), (188, 290, 'knew'), (290, 10 ** 6, 'wait'))
RES_SAYS = ((36, 76, 'look', 20), (194, 228, 'scared', -10), (232, 270, 'go', -30))

NIGHT, DAWN = A.sky('night', seed=6), A.sky('dawn', seed=6, moon=False)


def steps(sf):
    """Resolve's steps so far, with a fraction while one is being taken"""
    for k, (s0, n) in enumerate(STEPS):
        if sf < s0:
            return float(k)
        if sf < s0 + n:
            return k + A.ease(A.seg(sf, s0 + .1 * n, s0 + .9 * n))
    return float(NSTEP)


def step_at(sf):
    """(k, u): the step being taken and how far into it, or (k, None) when he stands after step k"""
    for k, (s0, n) in enumerate(STEPS):
        if sf < s0:
            return k, None
        if sf < s0 + n:
            return k + 1, (sf - s0) / n
    return NSTEP, None


def surge(sf):
    up = A.eout(A.seg(sf, ROAR, ROAR + 12))
    down = A.ease(A.seg(sf, GO + 2, GO + 13))
    shake = 5 * math.sin(sf * 1.9) * A.seg(sf, ROAR + 6, ROAR + 12) * (1 - A.seg(sf, GO - 6, GO))
    return SURGE * up * (1 - down) + shake


def wall_h(sf):
    """the height of the stonework as Resolve sees it: lower at every step, but for the roar"""
    return A.lerp(H_FAR, H_NEAR, steps(sf - 3) / NSTEP) + surge(sf)   # the top crumbles as the foot comes down


def wall_w(h):
    return A.lerp(W_NEAR, W_FAR, A.clamp((h - H_NEAR) / (H_FAR - H_NEAR)))


def seen(h):
    """how high the wall seems to Resolve, in metres"""
    return M_NEAR + (M_FAR - M_NEAR) * max(0.0, h - H_NEAR) / (H_FAR - H_NEAR)


def doubt_m(sf):
    """how high it seems to Doubt: it grows every time he thinks about it"""
    for (f0, m0), (f1, m1) in zip(DOUBT_M, DOUBT_M[1:]):
        if sf < f1:
            return A.lerp(m0, m1, A.ease(A.seg(sf, f0, f1)))
    return DOUBT_M[-1][1]


def said(sf, f0, f1):
    return A.seg(sf, f0, f0 + 5) * (1 - A.seg(sf, f1 - 5, f1))


def faded(ctx, alpha, draw):
    """draw() as one layer at alpha, so overlapping parts do not show through each other; returns what draw does"""
    if alpha >= 1:
        return draw()
    ctx.push_group()
    r = draw()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    return r


# ---------- the poses (facing right) ----------
THINK = dict(head=(3, -150), neck=(0, -118), hip=(0, -62), le=(-19, -90), lh=(-25, -62), re=(21, -94), rh=(13, -124),
             lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))                 # a hand at the chin
WORRY = dict(head=(0, -150), neck=(0, -118), hip=(0, -62), le=(-38, -124), lh=(-28, -158), re=(38, -124),
             rh=(28, -158), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))   # both hands to the head
HUDDLE = dict(head=(14, -100), neck=(8, -74), hip=(-8, -28), le=(22, -52), lh=(36, -40), re=(26, -46), rh=(38, -34),
              lk=(24, -56), lf=(30, 0), rk=(28, -52), rf=(36, -2))               # on the ground, hugging his knees
COWER = dict(head=(8, -108), neck=(2, -82), hip=(-6, -38), le=(28, -110), lh=(6, -140), re=(32, -100), rh=(16, -146),
             lk=(-22, -22), lf=(-14, 0), rk=(22, -22), rf=(14, 0))               # crouching, arms over the head
LOOK = dict(head=(10, -146), neck=(4, -116), hip=(0, -62), le=(-17, -90), lh=(-22, -62), re=(24, -98), rh=(48, -86),
            lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))                  # looking down at it, pointing
WALK_A = A.pose('stand', 'run1', .55)
WALK_B = A.pose('stand', 'run2', .55)


def doubt(sf, t):
    """Doubt: x, feet y, pose"""
    if sf < 188:
        return DX, G, dict(THINK, head=(THINK['head'][0] + 1.5 * math.sin(t * 1.3), THINK['head'][1]))
    if sf < 200:
        p = A.pose(THINK, WORRY, A.seg(sf, 188, 193))
        bob = 3 * math.sin(sf * 2.2) * A.seg(sf, 190, 193)
        return DX, G, {k: (v[0], v[1] + (bob if k in ('head', 'lh', 'rh') else 0)) for k, v in p.items()}
    if sf < 212:                                    # he jumps back
        v = A.seg(sf, 200, 212)
        p = A.pose(WORRY, 'air', A.seg(v, 0, .35)) if v < .7 else A.pose('air', 'stand', A.seg(v, .7, 1))
        return A.lerp(DX, DX_SIT, A.ease(v)), G - 30 * math.sin(math.pi * v), p
    p = A.pose('stand', HUDDLE, A.seg(sf, 212, 226))
    rock = 2 * math.sin(t * 1.6) * A.seg(sf, 222, 230)
    return DX_SIT, G, {k: (v[0] + (rock if k in ('head', 'neck', 'le', 'lh', 're', 'rh') else 0), v[1])
                       for k, v in p.items()}


def res(sf, q, end):
    """Resolve: x, feet y, pose"""
    if end:
        return RX2, G, A.pose('stand', 'win', A.seg(q, .05, .2))
    if sf < STEPS[0][0]:
        return RX0, G, A.POSE['stand']
    if sf >= HOP[0]:
        c0, c1, c2, c3 = HOP
        if sf < c1:
            return RX1, G, A.pose(LOOK, 'crouch', A.seg(sf, c0, c1))
        if sf < c2:                                 # over the wall
            v = A.seg(sf, c1, c2)
            p = A.pose('crouch', 'air', v / .25) if v < .25 else \
                A.pose('air', 'crouch', (v - .75) / .25) if v > .75 else A.POSE['air']
            return A.lerp(RX1, RX2, v), G - 66 * math.sin(math.pi * v), p
        return RX2, G, A.pose('crouch', 'stand', A.seg(sf, c2, c3))
    if sf >= FOOT:
        return RX1, G, A.pose('stand', LOOK, A.seg(sf, FOOT, FOOT + 8))
    k, u = step_at(sf)
    x = A.lerp(RX0, RX1, steps(sf) / NSTEP)
    if u is not None:
        a = 'stand' if k in (1, 11) else (WALK_A if k % 2 == 0 else WALK_B)
        b = 'stand' if k in (10, NSTEP) else (WALK_A if k % 2 else WALK_B)
        return x, G - 4 * math.sin(math.pi * u), A.pose(a, b, u)
    if ROAR <= sf < GO:                             # the roar: he crouches, shakes, gets up
        p = A.pose('stand', COWER, A.seg(sf, ROAR + 2, ROAR + 10))
        p = A.pose(p, 'stand', A.seg(sf, GO - 14, GO - 4))
        sh = 2 * math.sin(sf * 2.6) * A.seg(sf, ROAR + 6, ROAR + 10) * (1 - A.seg(sf, GO - 16, GO - 12))
        return x, G, {kk: (v[0] + sh, v[1]) for kk, v in p.items()}
    return x, G, A.POSE['stand']


# ---------- the wall ----------
def stonework(ctx, cx, base, h, w, rh, alpha=1.0, seed=3):
    """a wall of squared stones standing on y = base, h high and w wide, in courses rh high, with a coping and seven
    merlons on top, lit from the left by the moon"""
    if h <= 0 or alpha <= 0:
        return
    x0, top = cx - w / 2, base - h
    u = w / 13
    mh, cop = u * .9, max(3.0, u * .3)

    def shape():
        ctx.new_path()
        ctx.rectangle(x0, top, w, h)
        ctx.rectangle(x0 - u * .2, top - cop, w + u * .4, cop)
        for k in range(7):
            ctx.rectangle(x0 + 2 * k * u, top - cop - mh, u, mh)

    lit, dark = A.mix(STONE, '#ffffff', .13), A.mix(STONE, A.INK, .5)
    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    shape()
    ctx.set_source_rgba(*A.rgb(A.INK, .85 * alpha))
    ctx.set_line_width(max(2.0, rh * .12))
    ctx.stroke()
    g = cairo.LinearGradient(x0, 0, x0 + w, 0)
    g.add_color_stop_rgba(0, *A.rgb(lit, alpha))
    g.add_color_stop_rgba(.5, *A.rgb(STONE, alpha))
    g.add_color_stop_rgba(1, *A.rgb(dark, alpha))
    shape()
    ctx.set_source(g)
    ctx.fill()
    ctx.rectangle(x0, top, w, h)
    ctx.clip()
    bw = w / 3.5
    n = int(h // rh) + 1
    for i in range(n):                              # a tint for each stone
        y0 = base - (i + 1) * rh
        x, j = x0 - bw * .5 * (i % 2), 0
        while x < x0 + w:
            r = random.Random(seed * 1000 + i * 37 + j).random()
            ctx.rectangle(x + 1.5, y0 + 1.5, bw - 3, rh - 3)
            ctx.set_source_rgba(*((1, 1, 1, (r - .5) * .12 * alpha) if r > .5 else (0, 0, 0, (.5 - r) * .22 * alpha)))
            ctx.fill()
            x += bw
            j += 1
    ctx.set_source_rgba(*A.rgb(A.INK, .55 * alpha))  # the joints
    ctx.set_line_width(max(1.2, rh * .07))
    for i in range(n):
        y0 = base - (i + 1) * rh
        ctx.move_to(x0, y0)
        ctx.line_to(x0 + w, y0)
        x = x0 - bw * .5 * (i % 2) + bw
        while x < x0 + w:
            ctx.move_to(x, y0)
            ctx.line_to(x, y0 + rh)
            x += bw
    ctx.stroke()
    ctx.set_source_rgba(*A.rgb(lit, .3 * alpha))     # the lit top edge of each course
    ctx.set_line_width(max(1.0, rh * .05))
    for i in range(n):
        y0 = base - (i + 1) * rh + rh * .1
        ctx.move_to(x0 + 2, y0)
        ctx.line_to(x0 + w - 2, y0)
    ctx.stroke()
    ctx.restore()
    ctx.rectangle(x0 - u * .2, top - cop, w + u * .4, cop)
    ctx.set_source_rgba(*A.rgb(A.mix(lit, '#ffffff', .08), .9 * alpha))
    ctx.fill()


def inscription(ctx, h, w, red):
    """the word on the wall, as big as the wall: small when the wall is"""
    z = A.clamp(min(w * .8 / 4.1, h * .62), 28, 92)
    y = G - h * .5 + z * .34
    if red > 0:
        rg = cairo.RadialGradient(WX, y - z * .35, 4, WX, y - z * .35, z * 2.4)
        rg.add_color_stop_rgba(0, *A.rgb(A.RED, .5 * red))
        rg.add_color_stop_rgba(1, *A.rgb(A.RED, 0))
        ctx.set_source(rg)
        ctx.arc(WX, y - z * .35, z * 2.4, 0, A.TAU)
        ctx.fill()
    A.caps(ctx, W.fear, WX, y, z, A.mix(A.MUTED, A.RED, red), maxw=w * .86, weight=z * .02)


def crumbs(ctx, sf):
    """what comes off the top as the wall gets lower: grey mist rising and thinning out, a few chips of stone in it"""
    mist = A.mix(STONE, '#8a8494', .3)
    chip = A.mix(STONE, '#ffffff', .12)
    for b in range(int(sf) - 33, int(sf) + 1):
        if b < 1:
            continue
        hb = wall_h(b)
        drop = wall_h(b - 1) - hb
        if drop <= .6:
            continue
        age = sf - b
        w = wall_w(hb)
        top = G - hb - w / 13 * 1.2
        rnd = random.Random(b * 7 + 3)
        for _ in range(1 + int(min(5, drop / 8))):
            x = WX + rnd.uniform(-.5, .5) * w + rnd.uniform(-.8, .8) * age
            y = top - rnd.uniform(1.4, 2.6) * age + rnd.uniform(-6, 10)
            r = rnd.uniform(14, 26) + age * 1.3
            al = .34 * (1 - age / 34) ** 1.5
            g = cairo.RadialGradient(x, y, r * .1, x, y, r)
            g.add_color_stop_rgba(0, *A.rgb(mist, al))
            g.add_color_stop_rgba(1, *A.rgb(mist, 0))
            ctx.set_source(g)
            ctx.arc(x, y, r, 0, A.TAU)
            ctx.fill()
        if age < 22:
            for _ in range(2):
                x = WX + rnd.uniform(-.45, .45) * w
                y = top - rnd.uniform(1.5, 3.2) * age
                sz = rnd.uniform(4, 8) * (1 - age / 30)
                ctx.save()
                ctx.translate(x, y)
                ctx.rotate(rnd.uniform(0, 3) + age * .1)
                ctx.rectangle(-sz / 2, -sz / 2, sz, sz)
                ctx.set_source_rgba(*A.rgb(chip, .8 * (1 - age / 22)))
                ctx.fill()
                ctx.restore()


def roar_mist(ctx, t, h, w, a):
    """the fear rearing up: smoke, dark and a little red, boiling round the top of the wall"""
    if a <= 0:
        return
    top = G - h
    col = A.mix(A.RED, '#0a0910', .62)
    for k in range(10):
        ang = k * .63 + t * 2.4
        x = WX + math.cos(ang) * w * .62
        y = top + 10 + math.sin(ang * 1.4 + k) * 70
        r = 80 + 26 * math.sin(t * 3.1 + k)
        g = cairo.RadialGradient(x, y, r * .1, x, y, r)
        g.add_color_stop_rgba(0, *A.rgb(col, .42 * a))
        g.add_color_stop_rgba(1, *A.rgb(col, 0))
        ctx.set_source(g)
        ctx.arc(x, y, r, 0, A.TAU)
        ctx.fill()


# ---------- the hill behind the wall ----------
def hill_y(x):
    """the top of the hill at x: flat where the temple stands, falling off smoothly to the plain"""
    v = A.clamp((abs(x - HX) / HWID - .3) / .7)
    return G - 6 - (G - 6 - HT) * math.cos(v * math.pi / 2) ** 2


def hill(ctx, dawn):
    """what the wall hid: a hill with a small Doric temple on it, dark against the sky, its edges lit by the dawn"""
    ctx.move_to(HX - HWID, G)
    x = HX - HWID
    while x <= HX + HWID:
        ctx.line_to(x, hill_y(x))
        x += 8
    ctx.line_to(HX + HWID, G)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.mix('#1f1a22', '#3b303c', .7 * dawn), .97))
    ctx.fill()
    if dawn > 0:                                           # the dawn along its top
        x = HX - HWID * .92
        ctx.move_to(x, hill_y(x))
        while x <= HX + HWID * .92:
            ctx.line_to(x, hill_y(x) + 1)
            x += 8
        ctx.set_source_rgba(*A.rgb(A.GLOW, .3 * dawn))
        ctx.set_line_width(2)
        ctx.stroke()
    col = A.mix('#1d1920', A.MARBLE, .12)
    y = HT
    ctx.new_path()
    for k, ww in enumerate((196, 184, 172)):               # three steps
        ctx.rectangle(HX - ww / 2, y - 6 * (k + 1), ww, 6.5)
    yb = y - 18
    for j in range(6):                                     # six columns
        ctx.rectangle(HX - 78 + j * 31.2 - 6, yb - 66, 12, 66.5)
    ctx.rectangle(HX - 88, yb - 82, 176, 16.5)             # the architrave and the frieze
    ctx.move_to(HX - 94, yb - 82)                          # the pediment
    ctx.line_to(HX, yb - 108)
    ctx.line_to(HX + 94, yb - 82)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(col))
    ctx.fill()
    if dawn > 0:
        ctx.set_source_rgba(*A.rgb(A.GLOW, .45 * dawn))
        ctx.set_line_width(1.6)
        ctx.move_to(HX - 94, yb - 82)
        ctx.line_to(HX, yb - 108)
        ctx.line_to(HX + 94, yb - 82)
        ctx.stroke()
        for j in range(6):
            ctx.move_to(HX - 78 + j * 31.2 + 6, yb - 64)
            ctx.line_to(HX - 78 + j * 31.2 + 6, yb - 1)
        ctx.set_source_rgba(*A.rgb(A.GLOW, .22 * dawn))
        ctx.stroke()


# ---------- Doubt's thought cloud ----------
def cloud_path(ctx):
    for x, y, r in PUFFS:
        ctx.new_sub_path()
        ctx.arc(x, y, r, 0, A.TAU)
    ctx.new_sub_path()
    ctx.save()
    ctx.translate(CX, CY)
    ctx.scale(CRX, CRY)
    ctx.arc(0, 0, 1, 0, A.TAU)
    ctx.restore()


def thought(ctx, sf, head, alpha):
    """a parchment cloud over his head: himself before a wall higher than the cloud can hold, and what he thinks"""
    a_in = A.eout(A.seg(sf, 0, 14))
    if a_in <= 0 or alpha <= 0:
        return
    sc = .72 + .28 * a_in
    rim = A.mix(A.GOLD, A.INK, .35)

    def zoom():
        ctx.translate(CX, CY)
        ctx.scale(sc, sc)
        ctx.translate(-CX, -CY)

    def draw():
        hx, hy = head
        tx, ty = CX - 80, CY + CRY + 40
        dots = [(A.lerp(hx + 4, tx, k), A.lerp(hy - 36, ty, k), r * (.6 + .4 * a_in))
                for k, r in ((.18, 6), (.48, 9.5), (.8, 13))]

        def shapes():
            ctx.new_path()
            for x, y, r in dots:
                ctx.new_sub_path()
                ctx.arc(x, y, r, 0, A.TAU)
            ctx.save()
            zoom()
            cloud_path(ctx)
            ctx.restore()

        shapes()
        ctx.set_source_rgba(*A.rgb(rim, .75))
        ctx.set_line_width(3.2)
        ctx.stroke()
        shapes()
        ctx.set_source_rgba(*A.rgb(A.PARCH))
        ctx.fill()
        ctx.save()
        zoom()
        ctx.save()
        ctx.new_path()
        cloud_path(ctx)
        ctx.clip()
        ctx.set_source_rgba(*A.rgb(A.PARCH_INK, .45))
        ctx.set_line_width(2)
        ctx.move_to(CX - 200, MINI_G)
        ctx.line_to(CX + 200, MINI_G)
        ctx.stroke()
        A.figure(ctx, MINI_X - 104, MINI_G, THINK, A.BLUE, s=.26)
        for f0, f1, key in THOUGHTS:
            a = said(sf, f0, f1)
            if a > 0:
                s = getattr(W, key)
                A.text(ctx, s, CX, CY + 94, A.fit(ctx, s, 31, 290, A.SERIF_BI), A.PARCH_INK, family=A.SERIF_BI,
                       alpha=a, shadow=0)
        ctx.restore()
        stonework(ctx, MINI_X, MINI_G, MINI_PXM * doubt_m(sf), MINI_W, 16, seed=8)   # it does not fit in the cloud
        ctx.restore()

    faded(ctx, alpha * a_in, draw)


# ---------- the words: title, counter, names, tablet (as in ep001) ----------
TAB_H = 458


def title(ctx, a, slide=0.0):
    if a <= 0:
        return
    A.caps(ctx, W.t1, 540, 196 - slide, 66, A.IVORY, alpha=a, maxw=960, weight=1.6)
    A.caps(ctx, W.t2, 540, 318 - slide * .6, 108, A.GOLD, alpha=a, maxw=960, weight=2.2)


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


def counter(ctx, k, s, a=1.0):
    """ШАГ N / 20; the number sits in a slot as wide as its widest of as many digits, so it does not jitter"""
    if a <= 0:
        return
    num = str(k)
    lw = A.measure(ctx, W.step, 40, A.TITLE, 6)
    sp = A.measure(ctx, ' ', 60, A.SERIF_B)
    slot = max(A.measure(ctx, str(g) * len(num), 60, A.SERIF_B) for g in range(10))
    sw = A.measure(ctx, f' / {NSTEP}', 38, A.SERIF_B)
    x0 = 540 - (lw + sp + slot + sw) / 2
    A.text(ctx, W.step, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a, track=6)
    A.text(ctx, num, x0 + lw + sp + slot, 428, 60, A.IVORY, align='right', family=A.SERIF_B, alpha=a)
    A.text(ctx, f' / {NSTEP}', x0 + lw + sp + slot, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * min(1.0, s / NSTEP), 5)
    ctx.fill()


def metres(m):
    if m < .95:
        return f'{m:.1f}'.replace('.', W.dec) + ' ' + W.unit
    return f'{int(round(m))} {W.unit}'


def wall_glyph(ctx, x, y, a):
    """a little wall before the number under a name, to say what the number measures"""
    col = A.mix(A.MUTED, A.BG, .1)
    ctx.set_source_rgba(*A.rgb(col, a))
    w, rh, bw = 34.0, 8.0, 11.0
    for i in range(3):
        yy = y - (i + 1) * rh
        xx = x - (bw / 2 if i % 2 else 0)
        while xx < x + w - .5:
            a0, a1 = max(x, xx), min(x + w, xx + bw)
            ctx.rectangle(a0 + .8, yy + .8, a1 - a0 - 1.6, rh - 1.6)
            xx += bw
    u = w / 7
    for k in range(4):
        ctx.rectangle(x + 2 * k * u, y - 3 * rh - u * .9, u, u * .9)
    ctx.fill()


def labels(ctx, ms, dims):
    """the names, how high the wall seems to each, and a bar of it"""
    for (cx, key, col), m, a in zip(HEROES, ms, dims):
        name = getattr(W, key)
        z = A.fit(ctx, name, 30, 290, A.TITLE, 4)
        w = A.measure(ctx, name, z, A.TITLE, 4)
        ctx.arc(cx - w / 2 - 15, 1682, 7, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(col, a))
        ctx.fill()
        A.text(ctx, name, cx + 4, 1692, z, A.IVORY, family=A.TITLE, alpha=a * .9, track=4, stroke=.6)
        s = metres(m)
        nw = A.measure(ctx, s, 58, A.SERIF_B)
        x0 = cx - (34 + 14 + nw) / 2
        wall_glyph(ctx, x0, 1765, a)
        A.text(ctx, s, x0 + 48, 1768, 58, A.IVORY, align='left', family=A.SERIF_B, alpha=a)
        ctx.set_source_rgba(*A.rgb(A.MUTED, .3 * a))
        ctx.rectangle(cx - 100, 1790, 200, 3)
        ctx.fill()
        ctx.set_source_rgba(*A.rgb(col, a))
        ctx.rectangle(cx - 100, 1789, 200 * min(1.0, m / FULL), 5)
        ctx.fill()


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    sf = f - INTRO
    end = f >= DAYS_END
    q = (f - DAYS_END) / OUTRO if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    s = steps(sf)
    k, _ = step_at(sf)
    h = wall_h(sf)
    w = wall_w(h)
    red = A.seg(sf, ROAR, ROAR + 6) * (1 - A.seg(sf, GO + 2, GO + 12))

    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(s, 11, NSTEP)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=28, ymax=.4)
    if red > 0:                                       # the sky darkens in the roar
        ctx.rectangle(0, 0, A.W, G)
        ctx.set_source_rgba(*A.rgb('#05060c', .3 * red))
        ctx.fill()
    if dawn > 0:                                      # the first light, behind the wall
        rg = cairo.RadialGradient(WX + 40, G - 20, 20, WX + 40, G - 20, 720)
        rg.add_color_stop_rgba(0, *A.rgb(A.GLOW, .3 * dawn))
        rg.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(rg)
        ctx.rectangle(0, G - 720, A.W, 720)
        ctx.fill()
    A.hills(ctx, G - 10, '#221d24', seed=11, amp=70, alpha=.9)
    hill(ctx, dawn)
    for x, hh in ((56, 118), (92, 84), (1018, 130), (1052, 92)):
        A.cypress(ctx, x, G - 4, hh)
    A.hills(ctx, G + 2, A.BG, seed=3, amp=16)
    ctx.rectangle(0, G, A.W, A.H - G)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)

    # the wall
    roar_mist(ctx, t, h, w, red)
    stonework(ctx, WX, G, h, w, RH)
    inscription(ctx, h, w, red)
    crumbs(ctx, sf)

    # Doubt and the wall in his head
    dx, dy, dp = doubt(sf, t)
    thought(ctx, sf, (dx + dp['head'][0], dy + dp['head'][1]), dim)
    faded(ctx, dim, lambda: A.figure(ctx, dx, dy, dp, A.BLUE))

    # Resolve
    rx, ry, rp = res(sf, q, end)
    glow = (.7 + .3 * math.sin(t * 4)) * A.seg(q, .02, .2) if end else 0
    P = A.figure(ctx, rx, ry, rp, A.BRONZE, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)
    if end:
        hx, hy = P['neck']
        for j in range(10):
            a = j * .63 + t * 1.6
            r = 112 + 20 * math.sin(t * 3 + j)
            A.sparkle(ctx, hx + r * math.cos(a), hy - 10 + r * .8 * math.sin(a), 9 + 5 * math.sin(t * 6 + j),
                      .85 * A.seg(q, .05, .2))
    hx, hy = P['head']
    top = min(hy - 34, P['lh'][1] - 12, P['rh'][1] - 12)   # above his hands when they are over his head
    for g0, g1, key, off in RES_SAYS:
        a = said(sf, g0, g1)
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx + off, top, 28, alpha=a)
    a = said(sf, *PILL)
    if a > 0:
        pw = A.measure(ctx, W.knee, 30, A.TITLE, 30 * .14) + 42
        px = A.clamp(WX, 30 + pw / 2, A.W - 30 - pw / 2)
        A.pill(ctx, W.knee, px, 1392, 30, alpha=A.clamp(A.eback(A.seg(sf, PILL[0], PILL[0] + 8)) * a))

    # the words
    if sf < 0:
        a = A.eout(A.seg(f, 0, INTRO * .45))
        title(ctx, a, (1 - a) * -40)
    elif not end:
        title(ctx, 1)
        if k >= 1:
            counter(ctx, k, s, A.seg(sf, STEPS[0][0], STEPS[0][0] + 6))
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (doubt_m(sf), seen(h)), (dim, 1.0))


def events():
    ev = []
    for s0, n in STEPS:                              # a note for each step
        ev.append(((INTRO + s0 + n * .55) / A.FPS, 'pop'))
    for f0 in (100, 190, 292):                       # the wall in Doubt's head grows
        ev.append(((INTRO + f0 + 2) / A.FPS, 'tick'))
    ev.append(((INTRO + ROAR + 1) / A.FPS, 'thud'))  # the wall rears up
    ev.append(((INTRO + GO - 2) / A.FPS, 'bell'))    # «…но иду»
    ev.append(((INTRO + PILL[0] + 2) / A.FPS, 'bell'))   # knee-high
    ev.append(((INTRO + HOP[2]) / A.FPS, 'tick'))    # he lands beyond it
    ev.append((DAYS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (STORY, frame), (OUTRO, frame)]

POSTER = INTRO + 246           # «…но иду»: the wall falling back, Doubt sitting under the wall in his head
STILLS = (('intro', 40), ('high', INTRO + 30), ('look', INTRO + 64), ('fail', INTRO + 120), ('roar', INTRO + 206),
          ('go', POSTER), ('late', INTRO + 330), ('knee', INTRO + 388), ('hop', INTRO + 413), ('end', DAYS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
