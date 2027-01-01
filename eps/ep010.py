"""Притча дня № 10 — «Чего мы боимся больше?»

A road at night under a pale cliff, under the app's sky; on the road lies a small stone with a dry thistle in a crack.
Imagination (terracotta) holds his lamp out and points: «там кто-то есть…». His light throws the stone's shadow up the
cliff, and the shadow grows with every word he says: a hunched beast, then horns and spines («у него рога!»), then a
toothy maw and glowing eyes («и клыки!»); at every new thing he steps back. Sight (marble) asks «что там?» and walks
to the stone, his lamp before him. The turn: Imagination shouts «стой! оно тебя съест!», crouches and puts his lamp down
on the ground, and with the light that low the shadow leaps to twelve metres and lunges, a clawed hand reaching out
over the road; the frame drum; Sight flinches and his flame gutters. Then he raises his lamp high («покажись!»), takes two more
steps and holds it right over the stone, and with the light from above the beast falls back into its stone: ПРОСТО
КАМЕНЬ, the bell, and the counter turns from ТЕНЬ 12 м to КАМЕНЬ 30 см. He steps over it and walks on while the night
turns to dawn («иди, это камень!»); Imagination, his hands over his eyes, steps back once more («а вдруг их там
два?»). The counter is the height of the shadow, the numbers under the names the steps each one took (Imagination's
backwards). The tablet: SAEPIVS OPINIONE QVAM RE LABORAMVS, «Страшнее всего — / то, что мы себе представили.»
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
    ru=dict(t1='ЧЕГО МЫ БОИМСЯ', t2='БОЛЬШЕ?', shadow='ТЕНЬ', stone='КАМЕНЬ', m='м', cm='см',
            imag='ВООБРАЖЕНИЕ', look='ВЗГЛЯД',
            there='там кто-то есть…', horns='у него рога!', fangs='и клыки!', stop='стой! оно тебя съест!',
            two='а вдруг их там два?', what='что там?', show='покажись!', come='иди, это камень!',
            just='ПРОСТО КАМЕНЬ',
            latx='Мы чаще страдаем в воображении, чем наяву. — Сенека',
            m1='Страшнее всего —', m2='то, что мы себе представили.'),
    ro=dict(t1='CE NE SPERIE', t2='MAI TARE?', shadow='UMBRA', stone='PIATRA', m='m', cm='cm',
            imag='IMAGINAȚIA', look='PRIVIREA',
            there='e cineva acolo…', horns='are coarne!', fangs='și colți!', stop='stai! te mănâncă!',
            two='și dacă sunt doi?', what='ce-i acolo?', show='arată-te!', come='vino, e o piatră!',
            just='DOAR O PIATRĂ',
            latx='Suferim mai des în închipuire decât în realitate. — Seneca',
            m1='Cel mai tare ne sperie', m2='ce ne imaginăm.'),
    en=dict(t1='WHAT DO WE FEAR', t2='MORE?', shadow='SHADOW', stone='STONE', m='m', cm='cm',
            imag='IMAGINATION', look='SIGHT',
            there='something’s there…', horns='it has horns!', fangs='and fangs!', stop='stop! it’ll eat you!',
            two='what if there are two?', what='what’s that?', show='show yourself!', come='come on, it’s a stone!',
            just='JUST A STONE',
            latx='We suffer more in imagination than in reality. — Seneca',
            m1='What scares us most', m2='is what we imagine.'),
)
LAT = 'SAEPIVS OPINIONE QVAM RE LABORAMVS'
LAT1, LAT2 = 'SAEPIVS OPINIONE', 'QVAM RE LABORAMVS'     # on the tablet in two lines

# ---------- the place ----------
G = 1606                       # the front edge of the road, where the feet are
CB = G - 44                    # the foot of the cliff: the back edge of the road
SX, SW, SH = 610, 96, 60       # the stone: its middle, width and height
MX = 780                       # the middle of the shadow's foot on the cliff
PXM = 54                       # px of shadow on the cliff for a metre
M_MAX = 12.0
STONE_CM = 30
HEROES = ((270, 'imag', A.TERRA), (810, 'look', A.MARBLE))
NMAX = 10                      # the bars under the names: steps
CLIFF = ((282, CB), (286, 1500), (296, 1420), (290, 1384), (300, 1300), (304, 1200), (312, 1100), (305, 1062),
         (318, 1000), (334, 900), (354, 840), (347, 812), (376, 742), (414, 690), (464, 650), (520, 626), (566, 610),
         (620, 618), (672, 640), (720, 652), (770, 676), (820, 700), (870, 716), (920, 708), (960, 690), (1000, 670),
         (1040, 648), (1080, 640), (1080, CB))
FISSURES = ((404, 760, 420), (470, 662, 760), (556, 630, 300), (640, 636, 900), (735, 662, 520), (812, 702, 860),
            (900, 716, 300), (980, 690, 760), (1046, 654, 520))     # x and y at the top, and how far down
LEDGES = ((900, 1060, 905), (330, 432, 1105), (690, 860, 1292), (870, 1050, 1424))   # from x, to x, at y
SHRUBS = ((1034, 905, 1.0), (918, 905, .8), (348, 1105, .9), (414, 1105, .7), (1040, 1424, .8))
SCREEN = (610, 1180, 820)      # where Imagination's lamp lights the cliff: the middle of the light and its reach

# ---------- time, in frames of the story (after the intro) ----------
INTRO, STORY, OUTRO = 48, 436, 126
DAYS_END = INTRO + STORY
TOTAL = DAYS_END + OUTRO
IX0, IST = 215, 28             # Imagination at the start, and a step back
BACK = ((100, 12), (146, 12), (178, 14), (400, 14))   # his steps back: (first frame, frames)
LX = (360, 389, 418, 447, 476, 505, 525, 545, 690, 720, 750)   # Sight after each of his steps
STEPS = ((56, 20), (76, 20), (96, 20), (116, 20), (136, 20), (212, 18), (230, 18), (290, 28), (322, 18), (340, 18))
HOP = 7                        # the step over the stone
SET = (166, 176)               # Imagination puts his lamp on the ground
LUNGE = (170, 182)             # … and the shadow leaps
REVEAL = 256                   # the light over the stone: the beast falls back into it
PILL = (260, 306)
SAYS = (('imag', 'there', 6, 50), ('look', 'what', 50, 84), ('imag', 'horns', 80, 120), ('imag', 'fangs', 124, 162),
        ('imag', 'stop', 158, 202), ('look', 'show', 206, 246), ('look', 'come', 350, 394), ('imag', 'two', 390, 434))
DAWN0 = 300

NIGHT, DAWN = A.sky('night', seed=10), A.sky('dawn', seed=10, moon=False)

# ---------- the poses (facing right, towards the stone) ----------
HOLD = dict(head=(3, -150), neck=(0, -118), hip=(0, -62), le=(-18, -90), lh=(-22, -63), re=(20, -94), rh=(40, -90),
            lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))                   # the lamp held out before him
POINT = dict(HOLD, le=(18, -114), lh=(50, -128))                                   # … and the other hand points
AFRAID = dict(head=(-9, -146), neck=(-6, -116), hip=(0, -62), le=(8, -128), lh=(28, -150), re=(16, -90), rh=(36, -84),
              lk=(-8, -30), lf=(-16, 0), rk=(10, -30), rf=(16, 0))                # leaning back, a hand before his face
AFRAID2 = dict(head=(-15, -138), neck=(-11, -108), hip=(-3, -56), le=(6, -122), lh=(28, -140), re=(14, -84),
               rh=(36, -80), lk=(-14, -28), lf=(-18, 0), rk=(10, -28), rf=(16, 0))  # further back, knees bent
CALL = dict(head=(9, -148), neck=(6, -117), hip=(0, -62), le=(28, -110), lh=(62, -116), re=(18, -92), rh=(38, -86),
            lk=(-9, -31), lf=(-16, 0), rk=(11, -31), rf=(18, 0))                  # leaning out, a hand up: stop!
PUT = dict(head=(18, -104), neck=(10, -78), hip=(-6, -40), le=(14, -56), lh=(18, -32), re=(32, -50), rh=(46, -16),
           lk=(-22, -22), lf=(-16, 0), rk=(22, -22), rf=(16, 0))                  # crouching, the lamp put down
HIDE = dict(head=(8, -106), neck=(2, -80), hip=(-6, -38), le=(30, -80), lh=(38, -112), re=(34, -74), rh=(41, -100),
            lk=(-22, -22), lf=(-14, 0), rk=(22, -22), rf=(14, 0))                 # crouching, hands over his eyes
CARRY = dict(head=(3, -150), neck=(0, -118), hip=(0, -62), le=(-18, -90), lh=(-22, -63), re=(20, -96), rh=(40, -98),
             lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))                  # the lamp before him, chest high
FLINCH = dict(head=(-11, -144), neck=(-8, -114), hip=(0, -62), le=(10, -126), lh=(30, -148), re=(12, -94),
              rh=(28, -100), lk=(-6, -30), lf=(-16, 0), rk=(12, -30), rf=(20, 0))  # starting back, an arm up
UP = dict(head=(2, -150), neck=(0, -118), hip=(0, -62), le=(-18, -90), lh=(-22, -63), re=(20, -148), rh=(30, -194),
          lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))                     # the lamp raised high
BEND = dict(head=(20, -138), neck=(11, -110), hip=(0, -60), le=(4, -84), lh=(12, -60), re=(42, -134), rh=(68, -156),
            lk=(-8, -31), lf=(-14, 0), rk=(12, -30), rf=(18, 0))                  # bent over the stone, the lamp above it
WALK_A = A.pose('stand', 'run1', .55)
WALK_B = A.pose('stand', 'run2', .55)


def arm(p, src):
    """pose p with the lamp arm (the right one) of src"""
    return dict(p, re=src['re'], rh=src['rh'])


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


def joints(x, y, p):
    return {k: (x + v[0], y + v[1]) for k, v in p.items()}


# ---------- Imagination ----------
def back(sf):
    """his steps back so far, with a fraction while one is being taken"""
    n = 0.0
    for b0, bn in BACK:
        n += A.ease(A.seg(sf, b0, b0 + bn))
    return n


def back_count(sf):
    return sum(1 for b0, bn in BACK if sf >= b0 + bn * .55)


def imag(sf, t, end):
    """Imagination: x, feet y, pose, and whether the lamp is still in his hand"""
    x = IX0 - IST * back(sf)
    shake = 1.6 * math.sin(t * 47) * A.seg(sf, 76, 86)
    if sf < 14:
        p = A.pose(HOLD, POINT, A.seg(sf, 6, 14))
    elif sf < 100:
        p = A.pose(POINT, AFRAID, A.seg(sf, 76, 86))
    elif sf < 146:
        p = A.pose(AFRAID, AFRAID2, A.seg(sf, 122, 130))
    elif sf < SET[0]:
        p = A.pose(AFRAID2, CALL, A.seg(sf, 156, 164))
    elif sf < 186:
        p = A.pose(CALL, PUT, A.seg(sf, SET[0], SET[1]))
    else:
        p = A.pose(PUT, HIDE, A.seg(sf, 186, 196))
        shake = 1.2 * math.sin(t * 41) * (.4 if end else 1)
    for b0, bn in BACK:                                   # a little hop on each step back
        if b0 <= sf < b0 + bn:
            v = (sf - b0) / bn
            lift = 9 * math.sin(math.pi * v)
            p = {k: (vv[0], vv[1] - (lift if k not in ('lf', 'rf') else lift * .6)) for k, vv in p.items()}
    if shake:
        p = {k: (v[0] + (shake if k in ('head', 'lh', 'rh', 'le') else 0), v[1]) for k, v in p.items()}
    return x, G, p, sf < SET[0] + 6


def lamp_ground(sf):
    """where Imagination's lamp stands once he has put it down"""
    x = IX0 - IST * back(SET[0])
    return x + PUT['rh'][0] + 18, G - 6


# ---------- Sight ----------
def look_steps(sf):
    for k, (s0, n) in enumerate(STEPS):
        if sf < s0:
            return float(k)
        if sf < s0 + n:
            return k + A.ease(A.seg(sf, s0 + .1 * n, s0 + .9 * n))
    return float(len(STEPS))


def look_count(sf):
    return sum(1 for s0, n in STEPS if sf >= s0 + n * .55)


def look(sf, t, q, end):
    """Sight: x, feet y, pose"""
    if end:
        return LX[-1], G, A.pose(CARRY, 'win', A.seg(q, .05, .2))
    for k, (s0, n) in enumerate(STEPS):
        if s0 <= sf < s0 + n:
            u = (sf - s0) / n
            x = A.lerp(LX[k], LX[k + 1], A.ease(A.seg(u, .1, .9)))
            if k == HOP:                                  # over the stone
                if u < .2:
                    return LX[k], G, A.pose(BEND, arm(A.POSE['crouch'], UP), u / .2)
                if u < .8:
                    v = A.seg(u, .2, .8)
                    p = A.pose(arm(A.POSE['crouch'], UP), 'air', v / .3) if v < .3 else \
                        A.pose('air', arm(A.POSE['crouch'], CARRY), (v - .7) / .3) if v > .7 else A.POSE['air']
                    return A.lerp(LX[k], LX[k + 1], v), G - 74 * math.sin(math.pi * v), p
                return LX[k + 1], G, A.pose(arm(A.POSE['crouch'], CARRY), CARRY, A.seg(u, .8, 1))
            hand = UP if k in (5, 6) else CARRY
            a = hand if k in (0, 5, 8) else arm(WALK_A if k % 2 == 0 else WALK_B, hand)
            b = hand if k in (4, 6, 9) else arm(WALK_A if k % 2 else WALK_B, hand)
            return x, G - 4 * math.sin(math.pi * u), A.pose(a, b, u)
    x = LX[int(look_steps(sf))]
    if sf < LUNGE[0]:
        return x, G, CARRY
    if sf < STEPS[5][0]:                                  # the turn: he starts back, then raises his lamp
        p = A.pose(CARRY, FLINCH, A.seg(sf, LUNGE[0], LUNGE[0] + 8))
        p = A.pose(p, UP, A.seg(sf, 192, 206))
        sh = 1.6 * math.sin(sf * 2.7) * A.seg(sf, 176, 180) * (1 - A.seg(sf, 188, 192))
        return x, G, {k: (v[0] + sh, v[1]) for k, v in p.items()}
    if sf < STEPS[HOP][0]:
        return x, G, A.pose(UP, BEND, A.seg(sf, 248, 258))
    return x, G, CARRY


def flare(sf):
    """Sight's light flaring up as he holds it over the stone"""
    return A.seg(sf, REVEAL - 8, REVEAL) * (1 - A.seg(sf, REVEAL + 10, REVEAL + 34))


def look_flame(sf):
    """the level of Sight's flame: it gutters when the shadow lunges, flares over the stone"""
    return .86 - .6 * A.seg(sf, 171, 175) * (1 - A.seg(sf, 184, 198)) + .14 * flare(sf)


# ---------- lamps and light ----------
LAMP_S = .8


def lamp_at(ctx, hand, level, alpha=1.0, s=LAMP_S):
    """a lamp in a hand (its handle there) or on the ground; returns where its flame is"""
    x, y = hand[0] + 22 * s, hand[1] + 5 * s
    A.lamp(ctx, x, y, level, alpha, s)
    return flame_of(hand, level, s)


def flame_of(hand, level, s=LAMP_S):
    x, y = hand[0] + 22 * s, hand[1] + 5 * s
    return x + 40 * s, y - 12 * s - (12 + 38 * level) * s * .45


def pool(ctx, x, y, r, a, col=A.GLOW):
    if a <= 0:
        return
    g = cairo.RadialGradient(x, y, 4, x, y, r)
    g.add_color_stop_rgba(0, *A.rgb(col, a))
    g.add_color_stop_rgba(.4, *A.rgb(col, a * .48))
    g.add_color_stop_rgba(1, *A.rgb(col, 0))
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, A.TAU)
    ctx.fill()


# ---------- the cliff, the road, the stone ----------
def cliff_path(ctx):
    ctx.move_to(*CLIFF[0])
    for p in CLIFF[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def make_cliff(dawn):
    """the cliff drawn once: pale stone split into tall pillars by fissures, in layers, with ledges and a few shrubs
    and a pine on them, darker and bluer towards the top; at dawn the same stone, warm"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, A.W, A.H)
    ctx = cairo.Context(s)
    cliff_path(ctx)
    g = cairo.LinearGradient(0, 600, 0, CB)
    for o, c in ((0, '#b38c72'), (.5, '#94735f'), (1, '#715a4b')) if dawn else \
            ((0, '#2f2e3c'), (.55, '#3c3738'), (1, '#463e38')):
        g.add_color_stop_rgb(o, *A.rgb(c)[:3])
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    rnd = random.Random(21)
    light = .09 if dawn else .05
    for k, y in enumerate(range(660, CB, 64)):            # the layers of the stone
        for dy, col, a in ((0, A.INK, .16), (3, '#ffffff', light * .7)):
            ctx.move_to(270, y + dy)
            x = 270
            while x < A.W + 20:
                x += 30
                ctx.line_to(x, y + dy + 6 * math.sin(x / 83 + k * 1.7) + 3 * math.sin(x / 23 + k))
            ctx.set_source_rgba(*A.rgb(col, a))
            ctx.set_line_width(2)
            ctx.stroke()
    for x0, y0, ln in FISSURES:                           # tall fissures: the face in pillars
        pts = [(x0, y0 - 20)]
        x, y = x0, y0 - 20
        while y < y0 + ln:
            x += rnd.uniform(-9, 9)
            y += rnd.uniform(30, 48)
            pts.append((x, y))
        for dx, col, a, w in ((-3, '#ffffff', light, 2.2), (0, A.INK, .36, 2.8)):
            ctx.move_to(pts[0][0] + dx, pts[0][1])
            for px, py in pts[1:]:
                ctx.line_to(px + dx, py)
            ctx.set_source_rgba(*A.rgb(col, a))
            ctx.set_line_width(w)
            ctx.stroke()
        g = cairo.LinearGradient(x0, 0, x0 + 46, 0)       # the pillar's shaded side beside it, fading at both ends
        g.add_color_stop_rgba(0, *A.rgb(A.INK, .14))
        g.add_color_stop_rgba(1, *A.rgb(A.INK, 0))
        fade = cairo.LinearGradient(0, y0 - 20, 0, y0 + ln)
        for o, al in ((0, 0), (.12, 1), (.7, 1), (1, 0)):
            fade.add_color_stop_rgba(o, 0, 0, 0, al)
        ctx.set_source(g)
        ctx.mask(fade)
    for _ in range(10):                                   # small cracks
        x, y = rnd.uniform(360, 1060), rnd.uniform(680, 1450)
        ctx.move_to(x, y)
        for _ in range(4):
            x += rnd.uniform(-14, 14)
            y += rnd.uniform(16, 28)
            ctx.line_to(x, y)
        ctx.set_source_rgba(*A.rgb(A.INK, .26))
        ctx.set_line_width(1.6)
        ctx.stroke()
    for x0, x1, y in LEDGES:                              # ledges: a lit top and its shadow below
        ctx.move_to(x0, y + 2)
        x = x0
        while x < x1:
            x = min(x1, x + 16)
            ctx.line_to(x, y + 10 + rnd.uniform(4, 12))
        ctx.line_to(x1, y)
        ctx.close_path()
        ctx.set_source_rgba(*A.rgb(A.INK, .3))
        ctx.fill()
        ctx.move_to(x0, y)
        ctx.line_to(x1, y)
        ctx.set_source_rgba(1, .95, .85, light * 2.2)
        ctx.set_line_width(2.6)
        ctx.stroke()
    ctx.restore()
    dark = '#16120f'
    for x, y, sc in SHRUBS:                               # shrubs on the ledges
        for dx, dy, r in ((-14, -6, 10), (0, -12, 13), (14, -7, 10), (6, -3, 9), (-6, -2, 9)):
            ctx.arc(x + dx * sc, y + dy * sc, r * sc, 0, A.TAU)
            ctx.set_source_rgba(*A.rgb(dark, .95))
            ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)                # a pine leaning out from the top ledge
    ctx.move_to(968, 906)
    ctx.curve_to(972, 880, 984, 862, 998, 846)
    ctx.set_source_rgba(*A.rgb(dark))
    ctx.set_line_width(6)
    ctx.stroke()
    for cx, cy, rx, ry in ((996, 846, 46, 11), (1004, 832, 34, 9), (1010, 820, 22, 7), (972, 866, 22, 6)):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, A.TAU)
        ctx.restore()
        ctx.fill()
    # the lit rim of the top, from the sky
    ctx.move_to(*CLIFF[1])
    for p in CLIFF[2:-1]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*A.rgb('#ffd9a8' if dawn else '#9aa6c8', .45 if dawn else .2))
    ctx.set_line_width(2.5)
    ctx.stroke()
    for x, y, h in ((1000, 674, 78), (1034, 656, 56)):    # two cypresses on top
        A.cypress(ctx, x, y, h, '#120f0d')
    return s


CLIFF_N, CLIFF_D = make_cliff(False), make_cliff(True)

STONE = ((-.5, 0), (-.53, -.34), (-.43, -.72), (-.23, -.95), (-.08, -1.0), (.06, -.9), (.2, -.97), (.36, -.85),
         (.48, -.56), (.53, -.26), (.5, 0))


def smooth(ctx, pts, close=True):
    """a smooth line through the points (Catmull-Rom), closed straight back from the last to the first"""
    n = len(pts)
    ext = [(2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1])] + list(pts) + \
          [(2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1])]
    ctx.move_to(*pts[0])
    for i in range(1, n):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                     p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
    if close:
        ctx.close_path()


def stone(ctx, lit, small):
    """the stone itself: a field stone with two bumps on top and a dry thistle in a crack; lit from above by Sight's
    lamp, and then with its own small shadow under it"""
    if small > 0:
        ctx.save()
        ctx.translate(SX + 4, G + 1)
        ctx.scale(SW * .66, 9)
        ctx.arc(0, 0, 1, 0, A.TAU)
        ctx.restore()
        ctx.set_source_rgba(*A.rgb(A.INK, .55 * small))
        ctx.fill()
    pts = [(SX + u * SW, G - 2 + v * SH) for u, v in STONE]
    # the thistle, behind the stone
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (x0, y0), (x1, y1), r in (((SX + 18, G - 40), (SX + 52, G - 92), 7), ((SX + 24, G - 38), (SX + 70, G - 74), 6),
                                  ((SX + 12, G - 44), (SX + 30, G - 102), 6)):
        ctx.move_to(x0, y0)
        ctx.curve_to(x0 + 6, y0 - 20, x1 - 10, y1 + 14, x1, y1)
        ctx.set_source_rgba(*A.rgb('#2b2219'))
        ctx.set_line_width(3)
        ctx.stroke()
        ctx.arc(x1, y1, r * .55, 0, A.TAU)
        ctx.fill()
        for k in range(7):
            a = -math.pi * .95 + k * math.pi * .95 / 6
            ctx.move_to(x1, y1)
            ctx.line_to(x1 + math.cos(a) * r * 1.5, y1 + math.sin(a) * r * 1.5)
        ctx.set_line_width(1.6)
        ctx.stroke()
    smooth(ctx, pts)
    g = cairo.LinearGradient(0, G - SH, 0, G)
    g.add_color_stop_rgb(0, *A.rgb(A.mix('#6d6359', A.GLOW, .3 * lit))[:3])
    g.add_color_stop_rgb(1, *A.rgb(A.mix('#3b342e', A.GLOW, .1 * lit))[:3])
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .9))
    ctx.set_line_width(3)
    ctx.stroke()
    # a highlight on top, and a crack
    ctx.move_to(SX - 34, G - 40)
    ctx.curve_to(SX - 26, G - 54, SX - 14, G - 58, SX - 2, G - 56)
    ctx.set_source_rgba(1, .95, .85, .16 + .3 * lit)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.move_to(SX + 20, G - 46)
    ctx.line_to(SX + 14, G - 32)
    ctx.line_to(SX + 20, G - 20)
    ctx.set_source_rgba(*A.rgb(A.INK, .55))
    ctx.set_line_width(2)
    ctx.stroke()


# ---------- the shadow ----------
# its outline, from the foot of its back round over the head to the foot of its chest, as the stone's dome and as the
# beast it becomes, point for point, in units of its height (y up is negative); the beast faces left, towards the two
DOME = ((.5, 0), (.53, -.22), (.47, -.48), (.33, -.7), (.15, -.84), (-.02, -.9), (-.16, -.89), (-.3, -.83),
        (-.41, -.72), (-.47, -.6), (-.5, -.46), (-.53, -.22), (-.5, 0))


def beast(o):
    """the beast's outline; o opens its jaws: the lower one drops"""
    return ((.5, 0), (.57, -.3), (.48, -.57), (.3, -.77), (.1, -.83), (-.06, -.9), (-.22, -.99), (-.44, -.96),
            (-.6, -.86), (-.57, -.72 + .09 * o), (-.42, -.6), (-.36, -.46), (-.44, 0))


EYES = ((-.37, -.885), (-.24, -.915))
MAW = (-.3, -.765)             # the corner of the mouth
UPPER = ((.1, .066), (.3, .05), (.5, .04), (.7, .03))    # the upper teeth: where, from the front, and how long
LOWER = ((.3, .028), (.55, .036), (.8, .046))            # the lower ones, from the corner
SH_COL = '#120f16'


def qbez(p0, c, p1, n=12):
    return [((1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * c[0] + s * s * p1[0],
             (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * c[1] + s * s * p1[1]) for s in (i / (n - 1) for i in range(n))]


def taper(ctx, pts, w0, w1=0.0):
    """a band along the points, w0 wide at the first and w1 at the last"""
    left, right = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        (xa, ya), (xb, yb) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy) or 1
        w = A.lerp(w0, w1, i / (n - 1)) / 2
        left.append((x - dy / L * w, y + dx / L * w))
        right.append((x + dy / L * w, y - dx / L * w))
    ctx.move_to(*left[0])
    for p in left[1:]:
        ctx.line_to(*p)
    for p in reversed(right):
        ctx.line_to(*p)
    ctx.close_path()


def state(sf, t):
    """the shadow at story frame sf: its height in metres and the shape of it"""
    g0 = A.ease(A.seg(sf, 10, 42))
    horn = A.eback(A.seg(sf, 82, 98))
    fang = A.eback(A.seg(sf, 126, 142))
    lunge = A.eback(A.seg(sf, LUNGE[0], LUNGE[1]))
    creep = A.ease(A.seg(sf, 208, 250))
    fall = A.ease(A.seg(sf, REVEAL - 4, REVEAL + 10))
    m = (2 + 2 * g0 + 2 * horn + 2 * fang + 4 * lunge) * (1 - .2 * creep)
    m = A.lerp(m, STONE_CM / 100, fall)
    keep = 1 - fall
    trem = A.seg(sf, 70, 86) * (1 - A.seg(sf, SET[0], SET[1]))
    return dict(m=m, form=A.clamp(.3 * g0 + .4 * A.clamp(horn) + .3 * A.clamp(fang)) * keep,
                horn=A.clamp(horn) * keep, fang=A.clamp(fang) * keep * (1 - .4 * creep),
                claw=A.clamp(lunge) * (1 - .6 * creep) * keep,
                eyes=A.clamp(fang) * keep * (1 - .5 * creep) * (.8 + .2 * math.sin(t * 9.3)),
                lean=-.08 * lunge * (1 - .7 * creep) + .012 * math.sin(t * 31) * trem,
                breath=1 + .014 * math.sin(t * 2.3) * A.clamp(horn),
                alpha=.88 * (1 - A.ease(A.seg(fall, .4, 1))) * (1 - .25 * creep), fall=fall)


def shadow(ctx, st):
    """the stone's shadow: along the road to the foot of the cliff and up it, as big as he imagines it"""
    a = st['alpha']
    if a <= 0:
        return
    h = PXM * st['m'] * st['breath']
    th, f = st['lean'], st['form']
    c, s = math.cos(th), math.sin(th)

    def scr(u, v):
        return MX + h * (u * c - v * s), CB + h * (u * s + v * c)

    body = [(A.lerp(d[0], b[0], f), A.lerp(d[1], b[1], f)) for d, b in zip(DOME, beast(st['fang']))]
    ctx.save()
    cliff_path(ctx)
    ctx.rectangle(0, CB - 2, A.W, G - CB + 6)
    ctx.clip()
    ctx.push_group()
    # along the road, from the stone to the foot of the cliff
    (xl, _), (xr, _) = scr(body[-1][0], 0), scr(body[0][0], 0)
    ctx.move_to(SX - SW * .42, G - 3)
    ctx.line_to(SX + SW * .46, G - 3)
    ctx.line_to(xr, CB + 2)
    ctx.line_to(xl, CB + 2)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(SH_COL))
    ctx.fill()
    ctx.save()
    ctx.translate(MX, CB)
    ctx.rotate(th)
    ctx.scale(h, h)

    def shapes():
        ctx.new_path()
        smooth(ctx, body)
        if st['horn'] > 0:                                # horns sweeping back, and spines along the back
            k = st['horn']
            for r, tip, cc, w in (((-.31, -.95), (-.1, -1.34), (-.38, -1.22), .075),
                                  ((-.17, -.97), (.06, -1.28), (-.19, -1.19), .07)):
                t2 = (r[0] + (tip[0] - r[0]) * k, r[1] + (tip[1] - r[1]) * k)
                c2 = (r[0] + (cc[0] - r[0]) * k, r[1] + (cc[1] - r[1]) * k)
                taper(ctx, qbez(r, c2, t2), w, .006)
            for u0 in (.08, .28, .4, .5):
                i = min(range(len(body)), key=lambda j: abs(body[j][0] - u0) + (0 if body[j][1] < -.3 else 9))
                bx, by = body[i]
                dx, dy = bx - .05, by + .42
                L = math.hypot(dx, dy) or 1
                taper(ctx, [(bx - dx / L * .02, by - dy / L * .02), (bx + dx / L * .1 * k, by + dy / L * .1 * k)],
                      .07, .004)
        if st['claw'] > 0:                                # a clawed hand reaching down over the road
            k = st['claw']
            root = (-.3, -.56)

            def out(p):
                return root[0] + (p[0] - root[0]) * k, root[1] + (p[1] - root[1]) * k

            wr = out((-.5, -.33))
            taper(ctx, qbez(root, out((-.56, -.53)), wr), .09, .05)
            for tip, cc in (((-.6, -.22), (-.6, -.29)), ((-.53, -.19), (-.55, -.26)), ((-.45, -.22), (-.46, -.28))):
                taper(ctx, qbez(wr, out(cc), out(tip), 8), .04, .004)

    ctx.set_source_rgba(*A.rgb(SH_COL, .35))              # a soft edge
    shapes()
    ctx.set_line_width(.03)
    ctx.stroke()
    ctx.set_source_rgba(*A.rgb(SH_COL, .7))
    shapes()
    ctx.set_line_width(.014)
    ctx.stroke()
    ctx.set_source_rgba(*A.rgb(SH_COL))
    shapes()
    ctx.fill()
    # the maw and the eyes are holes in it: the lamp shines through
    ctx.set_operator(cairo.OPERATOR_DEST_OUT)
    o = st['fang']
    if o > .01:                                           # between the jaws, the teeth hanging into the gap
        ft, fb = (-.7, -.815), (-.7, -.815 + .16 * o)
        pts = [ft]
        for s0, dep in UPPER:
            for ds, dd in ((-.06, 0), (0, dep * o), (.06, 0)):
                pts.append((A.lerp(ft[0], MAW[0], s0 + ds), A.lerp(ft[1], MAW[1], s0 + ds) + dd))
        pts.append(MAW)
        for s0, dep in LOWER:
            for ds, dd in ((-.06, 0), (0, dep * o), (.06, 0)):
                pts.append((A.lerp(MAW[0], fb[0], s0 + ds), A.lerp(MAW[1], fb[1], s0 + ds) - dd))
        pts.append(fb)
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        ctx.fill()
    e = st['eyes']
    if e > .01:
        for ex, ey in EYES:
            ctx.save()
            ctx.translate(ex, ey)
            ctx.rotate(.32)
            ctx.scale(.036, .015 * min(1, e * 1.3))
            ctx.arc(0, 0, 1, 0, A.TAU)
            ctx.restore()
            ctx.fill()
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    # the light through the eyes
    if e > .01:
        col = A.mix(A.GLOW, A.RED, .5)
        for ex, ey in EYES:
            x, y = scr(ex, ey)
            r = max(6.0, h * .07)
            g = cairo.RadialGradient(x, y, 1, x, y, r)
            g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .9 * e * a))
            g.add_color_stop_rgba(.3, *A.rgb(col, .55 * e * a))
            g.add_color_stop_rgba(1, *A.rgb(col, 0))
            ctx.set_source(g)
            ctx.arc(x, y, r, 0, A.TAU)
            ctx.fill()
    ctx.restore()


BIRDS = ((850, 770, 170, 52, .9, 0.0, 16), (800, 742, 120, 40, 1.15, 2.1, 13), (910, 800, 200, 64, .75, 4.0, 15),
         (740, 712, 96, 34, 1.3, 1.2, 12))     # swifts: the middle of their circle, its radii, speed, phase, size


def birds(ctx, t, a):
    """swifts at dawn, circling over the top of the cliff, their wings beating"""
    if a <= 0:
        return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for k, (cx, cy, rx, ry, w, ph, s) in enumerate(BIRDS):
        ang = ph + t * w
        x, y = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        flap = math.sin(t * 13 + k * 1.7)
        ctx.move_to(x - s, y - s * (.15 + .45 * flap))
        ctx.curve_to(x - s * .6, y - s * (.35 + .3 * flap), x - s * .25, y - s * .25, x, y)
        ctx.curve_to(x + s * .25, y - s * .25, x + s * .6, y - s * (.35 + .3 * flap), x + s, y - s * (.15 + .45 * flap))
        ctx.set_source_rgba(*A.rgb('#141018', .85 * a))
        ctx.set_line_width(3.2)
        ctx.stroke()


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


def counter(ctx, m, out, inn, a=1.0):
    """ТЕНЬ N м, and from the moment of truth КАМЕНЬ 30 см: the first goes out (out 0 → 1), then the second comes in
    (inn 0 → 1); the bar is the height out of 12 m. The number sits in a slot as wide as its widest of as many digits,
    so it does not jitter"""
    if a <= 0:
        return
    for word, num, unit, al, z in ((W.shadow, str(int(round(max(1.0, m)))), W.m, 1 - out, 1.0),
                                   (W.stone, str(STONE_CM), W.cm, inn, A.lerp(1.22, 1, A.eout(inn)))):
        if al <= 0:
            continue
        ctx.save()
        ctx.translate(540, 410)
        ctx.scale(z, z)
        ctx.translate(-540, -410)
        lw = A.measure(ctx, word, 40, A.TITLE, 6)
        sp = A.measure(ctx, ' ', 60, A.SERIF_B)
        slot = max(A.measure(ctx, str(g) * len(num), 60, A.SERIF_B) for g in range(10))
        uw = A.measure(ctx, ' ' + unit, 38, A.SERIF_B)
        x0 = 540 - (lw + sp + slot + uw) / 2
        A.text(ctx, word, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a * al, track=6)
        A.text(ctx, num, x0 + lw + sp + slot, 428, 60, A.IVORY, align='right', family=A.SERIF_B, alpha=a * al)
        A.text(ctx, ' ' + unit, x0 + lw + sp + slot, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a * al)
        ctx.restore()
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * A.clamp(m / M_MAX), 5)
    ctx.fill()


def steps_word(n):
    """«шаг» in the form that goes with n, in the language being drawn"""
    lg = A.lang()
    if lg == 'ru':
        if n % 10 == 1 and n % 100 != 11:
            return 'шаг'
        if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
            return 'шага'
        return 'шагов'
    if lg == 'ro':
        if n == 1:
            return 'pas'
        return 'pași' if n % 100 < 20 else 'de pași'
    return 'step' if n == 1 else 'steps'


def labels(ctx, ns, dims):
    """the names, the steps each one took (Imagination's backwards, so his are below zero), and a bar of them"""
    for (cx, key, col), n, a in zip(HEROES, ns, dims):
        name = getattr(W, key)
        z = A.fit(ctx, name, 30, 290, A.TITLE, 4)
        w = A.measure(ctx, name, z, A.TITLE, 4)
        ctx.arc(cx - w / 2 - 15, 1682, 7, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(col, a))
        ctx.fill()
        A.text(ctx, name, cx + 4, 1692, z, A.IVORY, family=A.TITLE, alpha=a * .9, track=4, stroke=.6)
        num = ('−' if n < 0 else '') + str(abs(n))
        unit = steps_word(abs(n))
        nw = A.measure(ctx, num, 58, A.SERIF_B)
        sp = A.measure(ctx, ' ', 40, A.SERIF_B)
        uw = A.measure(ctx, unit, 38, A.SERIF_B)
        x0 = cx - (nw + sp + uw) / 2
        A.text(ctx, num, x0, 1768, 58, A.IVORY, align='left', family=A.SERIF_B, alpha=a)
        A.text(ctx, unit, x0 + nw + sp, 1768, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
        ctx.set_source_rgba(*A.rgb(A.MUTED, .3 * a))
        ctx.rectangle(cx - 100, 1790, 200, 3)
        ctx.fill()
        if n > 0:
            ctx.set_source_rgba(*A.rgb(col, a))
            ctx.rectangle(cx - 100, 1789, 200 * min(1.0, n / NMAX), 5)
            ctx.fill()


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    sf = f - INTRO
    end = f >= DAYS_END
    q = (f - DAYS_END) / OUTRO if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    st = state(sf, t)
    dawn = .85 * A.ease(A.seg(sf, DAWN0, STORY)) + (.15 * A.seg(q, 0, .5) if end else 0)
    night = 1 - dawn
    red = A.seg(sf, LUNGE[0], LUNGE[0] + 4) * (1 - A.seg(sf, 200, 230))

    # where the two are and where their lamps burn
    ix, iy, ip, holds = imag(sf, t, end)
    lx, ly, lp = look(sf, t, q, end)
    i_level = .9 + .1 * A.seg(sf, SET[0], SET[1]) * (1 - A.seg(sf, 200, 260))
    if holds:
        ihand = joints(ix, iy, ip)['rh']
        i_flame = flame_of(ihand, i_level)
    else:
        ihand = None
        i_flame = flame_of(lamp_ground(sf), i_level)
    l_level = look_flame(sf)
    l_flame = flame_of(joints(lx, ly, lp)['rh'], l_level)
    near = A.clamp(1 - math.hypot(l_flame[0] - SX, l_flame[1] - (G - SH)) / 260)   # Sight's light over the stone

    # the sky, the hills
    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=28, ymax=.4)
    if red > 0:                                           # the night darkens when the shadow lunges
        ctx.rectangle(0, 0, A.W, G)
        ctx.set_source_rgba(*A.rgb('#05060c', .28 * red))
        ctx.fill()
    A.hills(ctx, G - 10, '#221d24', seed=11, amp=70, alpha=.9)
    for x, hh in ((44, 128), (82, 92)):
        A.cypress(ctx, x, G - 4, hh)

    # the cliff, lit by Imagination's lamp: the screen the shadow is thrown on
    ctx.set_source_surface(CLIFF_N, 0, 0)
    ctx.paint()
    if dawn > 0:                                          # the sunlight comes down the cliff from its top
        sweep = A.lerp(560, CB + 200, A.ease(A.seg(f, INTRO + DAWN0, DAYS_END + 50)))
        mask = cairo.LinearGradient(0, sweep - 110, 0, sweep + 110)
        mask.add_color_stop_rgba(0, 0, 0, 0, A.clamp(dawn / .45))
        mask.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.set_source_surface(CLIFF_D, 0, 0)
        ctx.mask(mask)
    ctx.save()
    cliff_path(ctx)
    ctx.rectangle(0, CB - 2, A.W, G - CB + 6)
    ctx.clip()
    k_i = (.36 + .12 * red) * night * (1 - .45 * A.seg(sf, REVEAL, REVEAL + 40))
    pool(ctx, SCREEN[0], SCREEN[1], SCREEN[2], k_i)
    pool(ctx, i_flame[0], i_flame[1], 520, .22 * night)
    ctx.restore()
    ctx.rectangle(0, CB, A.W, G - CB)                     # the road
    ctx.set_source_rgba(*A.rgb('#2a2420'))
    ctx.fill()
    ctx.save()
    ctx.rectangle(0, CB, A.W, G - CB + 4)
    ctx.clip()
    pool(ctx, i_flame[0], i_flame[1], 420, .3 * night)
    ctx.restore()

    shadow(ctx, st)

    # Sight's light: it falls on the cliff and the road too, and fills the shadow where it reaches
    ctx.save()
    cliff_path(ctx)
    ctx.rectangle(0, CB - 2, A.W, G - CB + 6)
    ctx.clip()
    pool(ctx, l_flame[0], l_flame[1], 470, (.2 + .16 * near + .12 * flare(sf)) * night)
    ctx.restore()

    birds(ctx, t, A.seg(sf, 292, 330))

    A.hills(ctx, G + 2, A.BG, seed=3, amp=16)
    ctx.rectangle(0, G, A.W, A.H - G)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)

    # the stone
    small = max(near * A.seg(sf, REVEAL - 30, REVEAL), A.seg(sf, REVEAL, REVEAL + 20), dawn)
    stone(ctx, max(near, .6 * dawn), small)

    # Imagination, and his lamp
    def draw_imag():
        if not holds:
            lamp_at(ctx, lamp_ground(sf), i_level)
        P = A.figure(ctx, ix, iy, ip, A.TERRA)
        if holds:
            lamp_at(ctx, P['rh'], i_level)
        return P

    Pi = faded(ctx, dim, draw_imag)

    # Sight
    glow = (.7 + .3 * math.sin(t * 4)) * A.seg(q, .02, .2) if end else 0
    P = A.figure(ctx, lx, ly, lp, A.MARBLE, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)
    lamp_at(ctx, P['rh'], l_level)
    if end:
        hx, hy = P['neck']
        for j in range(10):
            a = j * .63 + t * 1.6
            r = 112 + 20 * math.sin(t * 3 + j)
            A.sparkle(ctx, hx + r * math.cos(a), hy - 10 + r * .8 * math.sin(a), 9 + 5 * math.sin(t * 6 + j),
                      .85 * A.seg(q, .05, .2))

    # what they say
    for who, key, f0, f1 in SAYS:
        a = said(sf, f0, f1)
        if a <= 0:
            continue
        Q = Pi if who == 'imag' else P
        hx, hy = Q['head']
        top = min(hy - 34, Q['lh'][1] - 14, Q['rh'][1] - 14)
        if who == 'look':
            top = min(top, Q['rh'][1] - 60)               # above his lamp too
        A.bubble(ctx, getattr(W, key), hx + (-10 if who == 'imag' else 10), top, 28,
                 alpha=a * (dim if who == 'imag' else 1))
    a = said(sf, *PILL)
    if a > 0:
        pw = A.measure(ctx, W.just, 30, A.TITLE, 30 * .14) + 42
        px = A.clamp(SX, 30 + pw / 2, A.W - 30 - pw / 2)
        A.pill(ctx, W.just, px, 1312, 30, alpha=A.clamp(A.eback(A.seg(sf, PILL[0], PILL[0] + 8)) * a))

    # the words
    out, inn = A.seg(sf, REVEAL - 2, REVEAL + 2), A.seg(sf, REVEAL + 3, REVEAL + 10)
    if sf < 0:
        a = A.eout(A.seg(f, 0, INTRO * .45))
        title(ctx, a, (1 - a) * -40)
        counter(ctx, st['m'], 0, 0, A.seg(f, INTRO * .3, INTRO * .6))
    elif not end:
        title(ctx, 1)
        counter(ctx, st['m'], out, inn)
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (-back_count(sf), look_count(sf)), (dim, 1.0))


def events():
    ev = []
    for s0, n in STEPS:                                   # a note for each of Sight's steps
        ev.append(((INTRO + s0 + n * .55) / A.FPS, 'pop'))
    for f0 in (12, 82, 126):                              # the shadow grows with each thing he imagines
        ev.append(((INTRO + f0 + 2) / A.FPS, 'tick'))
    for b0, bn in BACK:                                   # Imagination's steps back
        ev.append(((INTRO + b0 + bn * .6) / A.FPS, 'tick'))
    ev.append(((INTRO + LUNGE[0] + 1) / A.FPS, 'thud'))   # the shadow lunges
    ev.append(((INTRO + REVEAL) / A.FPS, 'bell'))         # just a stone
    ev.append(((INTRO + STEPS[HOP][0] + STEPS[HOP][1] * .8) / A.FPS, 'tick'))   # he lands beyond it
    ev.append((DAYS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (STORY, frame), (OUTRO, frame)]

POSTER = INTRO + 214           # «покажись!»: the lamp raised before the lunging shadow, Imagination hiding
STILLS = (('intro', 40), ('there', INTRO + 34), ('horns', INTRO + 104), ('fangs', INTRO + 148), ('lunge', INTRO + 186),
          ('show', POSTER), ('look', INTRO + 262), ('pill', INTRO + 280), ('hop', INTRO + 306), ('come', INTRO + 372),
          ('two', INTRO + 404), ('end', DAYS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
