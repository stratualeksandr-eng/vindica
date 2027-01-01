"""Притча дня № 9 — «Сколько весит «всего одна»?»

A wide stair of thirty stone steps climbs to a temple under the app's night sky, braziers burning at its sides. On the
top stands Temptation (terracotta) beside a krater and an amphora and throws temptations down the stair: a cup of
wine, dice, a honey cake («всего одну»). Weakness (lapis) catches the cup («ну, одну…») and drinks, and the cup turns
into an iron kettlebell chained to his ankle: it drops two steps and drags him down after it (−2). He climbs again,
asks for another himself («ещё одну — и всё»), and the honey cake becomes a second weight chained to the first and
drags him down again. Will (marble) lets each one land at his feet, says «не сегодня» and steps over it, a step a day;
what he does not take crumbles to dust, and each time Temptation is a little smaller. On day 15 the turn: Temptation
holds up a shining gold cup — «ты заслужил» — and throws it at Will's feet, and from below Weakness calls «одну —
можно!». Will stops and thinks; then НЕ СЕГОДНЯ, the bell, and he steps over it. The gold cup crumbles and Temptation
shrinks. Weakness takes «последнюю!», a third weight pulls him to the ground, and he sits among his chains («завтра
брошу…»); Temptation, small now, begs Will «ну хоть одну…» in vain and keeps shrinking as Will nears the top. On day
30 Will stands before the lit door of the temple in a laurel wreath while the night turns to dawn. The numbers under
the names are the steps each one stands on. The tablet: PRINCIPIIS OBSTA, «Не бывает «всего одной». / Бывает
первая.»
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
    ru=dict(t1='СКОЛЬКО ВЕСИТ', t2='«ВСЕГО ОДНА»?', day='ДЕНЬ',
            weak='СЛАБОСТЬ', will='ВОЛЯ', tempt='СОБЛАЗН',
            just='всего одну', deserve='ты заслужил', plead='ну хоть одну…',
            one='ну, одну…', more='ещё одну — и всё', fine='одну — можно!', last='последнюю!',
            tomorrow='завтра брошу…', no='не сегодня', notoday='НЕ СЕГОДНЯ',
            latx='Противься началу. — Овидий', m1='Не бывает «всего одной».', m2='Бывает первая.'),
    ro=dict(t1='CÂT CÂNTĂREȘTE', t2='„DOAR UNA”?', day='ZIUA',
            weak='SLĂBICIUNEA', will='VOINȚA', tempt='ISPITA',
            just='doar una', deserve='o meriți', plead='măcar una…',
            one='hai, doar una…', more='încă una — și gata', fine='una nu strică!', last='ultima!',
            tomorrow='mâine mă las…', no='nu azi', notoday='NU AZI',
            latx='Împotrivește-te de la început. — Ovidiu', m1='Nu există „doar una”.', m2='Există doar prima.'),
    en=dict(t1='HOW HEAVY IS', t2='“JUST ONE”?', day='DAY',
            weak='WEAKNESS', will='WILL', tempt='TEMPTATION',
            just='just one', deserve='you’ve earned it', plead='please… just one',
            one='well, just one…', more='one more — that’s it', fine='one won’t hurt!', last='the last one!',
            tomorrow='I’ll quit tomorrow…', no='not today', notoday='NOT TODAY',
            latx='Resist the beginnings. — Ovid', m1='There’s no “just one”.', m2='Only the first.'),
)
LAT = 'PRINCIPIIS OBSTA'


def steps_word(n):
    """«ступень» in the form that goes with n, in the language being drawn"""
    lg = A.lang()
    if lg == 'ru':
        if n % 10 == 1 and n % 100 != 11:
            return 'ступень'
        if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
            return 'ступени'
        return 'ступеней'
    if lg == 'ro':
        if n == 1:
            return 'treaptă'
        return 'trepte' if n % 100 < 20 else 'de trepte'
    return 'step' if n == 1 else 'steps'


# ---------- the place ----------
G = 1606                       # the ground in front of the stair
NST = 30                       # its steps
R, T = 26, 9                   # a step's height on the screen, and of that its tread, seen a little from above
TOP = G - NST * R              # 826: the front of the platform the temple stands on
TAPER = 5.6                    # each step is this much shorter at each end than the one below it
S = 1.1                        # the climbers' scale
XW, XV, XT = 270, 810, 540     # Weakness's lane, Will's, and Temptation's place on the platform
TY = TOP - 6                   # Temptation's feet
HEROES = ((XW, 'weak', A.BLUE), (XV, 'will', A.MARBLE))
ROW = tuple(XW - 62 - 46 * j for j in range(4))   # where Weakness's weights lie beside him, the first nearest
LAND_X = XV - 64               # where what is thrown at Will lands: at his feet
COLS = (386, 466, 614, 694)    # the temple's columns
BRAZIERS = ((10, -1), (10, 1), (20, -1), (20, 1), (NST, -1), (NST, 1))   # (step, side)


def xl(k):
    return 18 + TAPER * k


def xr(k):
    return A.W - 18 - TAPER * k


def fy(k):
    """the feet of someone standing on step k (0 is the ground in front; a fraction on the way up or down)"""
    return G + 6 - k * R


# ---------- time: a month, slow at the start and at the turn ----------
INTRO, OUTRO = 48, 126
KEYS = ((0, 0.0), (60, 3.0), (126, 6.0), (196, 10.0), (250, 13.0), (270, 14.0), (340, 15.0), (360, 16.0),
        (486, 30.0))
STORY = KEYS[-1][0]
DAYS_END = INTRO + STORY
TOTAL = DAYS_END + OUTRO


def _slopes(keys):
    """the slopes of a monotone cubic through the keys (Fritsch–Carlson)"""
    xs, ys = [k[0] for k in keys], [k[1] for k in keys]
    dl = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
    m = [dl[0]] + [0.0] * (len(xs) - 2) + [dl[-1]]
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


def env(f, a, b, ramp):
    """0 before a - ramp, 1 from a to b, 0 again after b + ramp"""
    return A.seg(f, a - ramp, a) * (1 - A.seg(f, b, b + ramp))


def said(f, f0, f1):
    return A.seg(f, f0, f0 + 5) * (1 - A.seg(f, f1 - 5, f1))


def bez(p0, p1, p2, u):
    a, b, c = (1 - u) ** 2, 2 * u * (1 - u), u * u
    return a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]


def lin(keys, x):
    """through the keys (x, y), eased between each two"""
    if x <= keys[0][0]:
        return keys[0][1]
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x <= x1:
            return A.lerp(y0, y1, A.ease((x - x0) / (x1 - x0))) if x1 > x0 else y1
    return keys[-1][1]


# ---------- the story, in frames from the end of the intro ----------
# what Temptation throws: when it shows in his hand, when he winds up, lets go, and when it lands
THROWS = (dict(item='cup', to='weak', show=30, wind=40, rel=46, land=64),
          dict(item='dice', to='will', show=96, wind=104, rel=110, land=126),
          dict(item='cake', to='will', show=150, wind=158, rel=164, land=180),
          dict(item='cake', to='weak', show=204, wind=208, rel=212, land=228),
          dict(item='gold', to='will', show=262, wind=294, rel=300, land=316),
          dict(item='cup', to='weak', show=380, wind=386, rel=390, land=406))
TWIST = 4                                       # the gold cup
PILL = (326, 364)                               # НЕ СЕГОДНЯ

# Weakness: (from, to, what, the step he is on at the start, at the end)
WPLAN = ((0, 60, 'climb', 0, 3), (60, 64, 'reach', 3, 3), (64, 88, 'drink', 3, 3), (88, 94, 'morph', 3, 3),
         (94, 102, 'drop', 3, 3), (102, 120, 'yank', 3, 1), (120, 132, 'sit', 1, 1), (132, 142, 'rise', 1, 1),
         (142, 196, 'climb', 1, 3), (196, 224, 'beckon', 3, 3), (224, 228, 'reach', 3, 3), (228, 246, 'drink', 3, 3),
         (246, 252, 'morph', 3, 3), (252, 260, 'drop', 3, 3), (260, 278, 'yank', 3, 1), (278, 300, 'sit', 1, 1),
         (300, 336, 'call', 1, 1), (336, 342, 'sit', 1, 1), (342, 352, 'rise', 1, 1), (352, 376, 'climb', 1, 2),
         (376, 402, 'beckon', 2, 2), (402, 406, 'reach', 2, 2), (406, 420, 'drink', 2, 2), (420, 426, 'morph', 2, 2),
         (426, 432, 'drop', 2, 2), (432, 448, 'yank', 2, 0), (448, 10 ** 6, 'sit', 0, 0))

T_SAYS = ((20, 58, 'just'), (90, 128, 'just'), (266, 324, 'deserve'), (440, 484, 'plead'))
W_SAYS = ((60, 98, 'one'), (196, 232, 'more'), (300, 336, 'fine'), (374, 410, 'last'), (464, 10 ** 6, 'tomorrow'))
V_SAYS = ((126, 162, 'no'),)
MINUS = tuple(s[0] for s in WPLAN if s[2] == 'yank')


def _weights():
    """each weight: born in a 'morph', falls in the 'drop' after it to the step the 'yank' after that ends on"""
    out = []
    catches = [d for d in THROWS if d['to'] == 'weak']
    for i, s in enumerate(WPLAN):
        if s[2] == 'morph':
            drop, yank = WPLAN[i + 1], WPLAN[i + 2]
            out.append(dict(m0=s[0], m1=s[1], d0=drop[0], d1=drop[1], to=yank[4], y1=yank[1],
                            item=catches[len(out)]['item'], land=catches[len(out)]['land']))
    return out


WEIGHTS = _weights()


# ---------- poses (facing right) ----------
ARMS = ('le', 'lh', 're', 'rh')
STAND = A.POSE['stand']
CATCH = dict(STAND, le=(-16, -140), lh=(-6, -168), re=(18, -140), rh=(10, -168))
DRINK = dict(STAND, head=(-3, -151), re=(22, -110), rh=(14, -140))
HOLDW = dict(STAND, le=(-20, -98), lh=(-6, -86), re=(20, -98), rh=(6, -86))
SHOCK = dict(STAND, le=(-30, -128), lh=(-48, -154), re=(30, -128), rh=(48, -154))
BECK = dict(STAND, head=(3, -150), re=(28, -126), rh=(46, -158))
HUNCH = dict(STAND, head=(7, -143), neck=(4, -112), hip=(0, -60), le=(-12, -86), lh=(-18, -60), re=(24, -84),
             rh=(30, -58))
SITD = dict(head=(12, -106), neck=(7, -76), hip=(-8, -22), le=(12, -48), lh=(28, -30), re=(15, -50), rh=(31, -32),
            lk=(20, -26), lf=(26, 8), rk=(25, -24), rf=(31, 10))          # sitting on a step, seen from the side
SITUP = dict(SITD, head=(8, -108), neck=(4, -80), le=(-8, -104), lh=(-22, -130), re=(22, -104), rh=(38, -128),
             lk=(20, -30), lf=(44, -14), rk=(24, -26), rf=(50, -6))        # thrown down, arms and legs up
SITCALL = dict(SITD, head=(13, -108), neck=(7, -78), re=(26, -92), rh=(48, -114))   # calling up the stair
REFUSE = dict(STAND, le=(-30, -110), lh=(-46, -136))
THINK = dict(STAND, head=(-5, -148), re=(21, -94), rh=(12, -124))
T_IDLE = dict(STAND, le=(-26, -84), lh=(-12, -66), re=(24, -96), rh=(48, -108))
T_HOLD = dict(T_IDLE, re=(24, -136), rh=(34, -172))
T_WIND = dict(T_IDLE, head=(-4, -150), re=(-14, -134), rh=(-32, -162))
T_REL = dict(T_IDLE, head=(5, -149), re=(32, -110), rh=(60, -98))
T_PLEAD = dict(STAND, head=(5, -146), le=(18, -98), lh=(44, -108), re=(26, -100), rh=(52, -114))


def blend(p, q, w, keys=ARMS):
    """p with the joints in keys moved towards q's by w"""
    if w <= 0:
        return p
    w = A.ease(w)
    r = dict(p)
    for k in keys:
        r[k] = (A.lerp(p[k][0], q[k][0], w), A.lerp(p[k][1], q[k][1], w))
    return r


def joints(x, y, p, s=1.0, flip=False):
    return {k: (x + (-v[0] if flip else v[0]) * s, y + v[1] * s) for k, v in p.items()}


L1 = 32.0                      # a thigh, a shin, in pose units


def knee(hip, foot, side):
    """where the knee goes when the hip and the foot are this far apart, bent out to side (-1 left, 1 right)"""
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    d = math.hypot(dx, dy) or 1.0
    h = math.sqrt(max(0.0, L1 * L1 - (d / 2) ** 2))
    px, py = -dy / d, dx / d
    if px * side < 0:
        px, py = -px, -py
    return hip[0] + dx / 2 + px * h, hip[1] + dy / 2 + py * h


def legs(p, lf, rf):
    q = dict(p)
    q['lf'], q['rf'] = lf, rf
    q['lk'] = knee(q['hip'], lf, -1)
    q['rk'] = knee(q['hip'], rf, 1)
    return q


def climb_pose(v, lead, base=STAND):
    """stepping up one step, v from 0 to 1: the leading foot goes up onto the next step, then the body follows it.
    Returns (how far up the body is, in steps; the pose). lead 0 leads with the right foot, 1 with the left."""
    sg = 1 if lead == 0 else -1
    r = R / S
    if v < .45:
        w = A.ease(v / .45)
        up = 0.0
        lead_f = (sg * (14 - 2 * w), -r * w - 9 * math.sin(math.pi * w))
        trail_f = (-sg * 14, 0.0)
    else:
        w = A.ease((v - .45) / .55)
        up = w
        lead_f = (sg * 12 + sg * 2 * w, -r * (1 - w))
        z = A.ease(A.seg(v, .5, .92))
        trail_f = (-sg * 14, r * w * (1 - z) - 8 * math.sin(math.pi * z))
    p = dict(base)
    sw = 5 * math.sin(math.pi * v)
    p['head'] = (base['head'][0] + 3 * math.sin(math.pi * v), base['head'][1])
    p['lh'] = (base['lh'][0] + sg * sw, base['lh'][1])
    p['rh'] = (base['rh'][0] - sg * sw, base['rh'][1])
    lf, rf = (trail_f, lead_f) if sg > 0 else (lead_f, trail_f)
    return up, legs(p, lf, rf)


# ---------- Will: a step a day; on day 15 only after he has turned the gold cup down ----------
def will_at(sf):
    """(the step he stands on, how far he is through stepping up to the next or None, the leg he leads with)"""
    d = day(INTRO + sf)
    n = int(d)
    if n >= NST:
        return NST, None, 0
    u = d - n
    a, b = (.80, .97) if n == 14 else (.28, .74)
    if u < a:
        return n, None, n % 2
    if u >= b:
        return n + 1, None, n % 2
    return n, (u - a) / (b - a), n % 2


def will_state(sf, end, q):
    n, v, lead = will_at(sf)
    if v is None:
        up, p = 0.0, STAND
    else:
        up, p = climb_pose(v, lead)
    for k in (1, 2):                                   # the dice and the cake: a hand up, and on
        d = THROWS[k]
        p = blend(p, REFUSE, A.seg(sf, d['land'] - 12, d['land'] - 4) * (1 - A.seg(sf, d['land'] + 12, d['land'] + 20)))
    d = THROWS[TWIST]                                   # the gold cup: he stops and thinks, then turns it down
    p = blend(p, THINK, A.seg(sf, d['land'] + 1, d['land'] + 7) * (1 - A.seg(sf, PILL[0] - 2, PILL[0] + 3)),
              ARMS + ('head',))
    p = blend(p, REFUSE, A.seg(sf, PILL[0], PILL[0] + 5) * (1 - A.seg(sf, PILL[0] + 18, PILL[0] + 26)))
    if end:
        p = A.pose(p, 'win', A.seg(q, .05, .2))
    return dict(x=XV, y=fy(n + up), p=p, lv=n + up)


# ---------- Weakness ----------
def wseg(sf):
    for s in WPLAN:
        if sf < s[1]:
            return s
    return WPLAN[-1]


def n_weights(sf):
    """the weights he carries: those that have landed"""
    return sum(1 for w in WEIGHTS if sf >= w['d1'])


def weak_state(sf, t):
    """x, feet y, the step he is on (a fraction on the way), the pose"""
    if sf < 0:
        return dict(x=XW, y=fy(0), lv=0.0, p=STAND)
    f0, f1, what, a, b = wseg(sf)
    heavy = n_weights(sf) > 0
    base = HUNCH if heavy else STAND
    if what == 'climb':
        n = b - a
        L = (f1 - f0) / n
        i = min(n - 1, int((sf - f0) // L))
        v = A.seg((sf - f0 - i * L) / L, .28, .74)
        if 0 < v < 1:
            up, p = climb_pose(v, (a + i) % 2, base)
        else:
            up, p = (1.0 if v >= 1 else 0.0), base
        lv = a + i + up
        return dict(x=XW, y=fy(lv), lv=lv, p=p)
    if what == 'reach':
        p0 = BECK if WPLAN[WPLAN.index((f0, f1, what, a, b)) - 1][2] == 'beckon' else base
        return dict(x=XW, y=fy(a), lv=float(a), p=A.pose(p0, CATCH, A.seg(sf, f0 - 2, f1)))
    if what == 'drink':
        return dict(x=XW, y=fy(a), lv=float(a), p=A.pose(CATCH, DRINK, A.seg(sf, f0, f0 + 6)))
    if what == 'morph':
        return dict(x=XW, y=fy(a), lv=float(a), p=A.pose(DRINK, HOLDW, A.seg(sf, f0, f1)))
    if what == 'drop':
        return dict(x=XW, y=fy(a), lv=float(a), p=A.pose(HOLDW, SHOCK, A.seg(sf, f0, f0 + 4)))
    if what == 'yank':
        n = a - b
        L = (f1 - f0) / n
        i = min(n - 1, int((sf - f0) // L))
        u = (sf - f0 - i * L) / L
        lv = a - i - A.ein(A.seg(u, .05, .45)) + .14 * math.sin(math.pi * A.seg(u, .45, .9))
        p = A.pose(SHOCK, SITUP, A.seg(sf, f0, f0 + 5))
        return dict(x=XW, y=fy(lv) - 2, lv=lv, p=p)
    if what == 'sit':
        prev = WPLAN[WPLAN.index((f0, f1, what, a, b)) - 1][2]
        p0 = SITUP if prev == 'yank' else SITCALL if prev == 'call' else SITD
        return dict(x=XW, y=fy(a) - 2, lv=float(a), p=A.pose(p0, SITD, A.seg(sf, f0, f0 + 8)))
    if what == 'call':
        p = A.pose(SITD, SITCALL, A.seg(sf, f0, f0 + 6))
        p = dict(p, rh=(p['rh'][0], p['rh'][1] + 5 * math.sin(t * 9)))
        return dict(x=XW, y=fy(a) - 2, lv=float(a), p=p)
    if what == 'rise':
        v = A.seg(sf, f0, f1)
        return dict(x=XW, y=fy(a) - 2 * (1 - v), lv=float(a), p=A.pose(SITD, base, v))
    # beckon: asks Temptation for one more
    p = A.pose(base, BECK, A.seg(sf, f0, f0 + 6))
    p = dict(p, rh=(p['rh'][0] + 4 * math.sin(t * 8), p['rh'][1]))
    return dict(x=XW, y=fy(a), lv=float(a), p=p)


def weak_hands(sf):
    st = weak_state(sf, sf / A.FPS)
    P = joints(st['x'], st['y'], st['p'], S)
    return (P['lh'][0] + P['rh'][0]) / 2, (P['lh'][1] + P['rh'][1]) / 2, P


def wlevel(sf):
    return weak_state(sf, 0.0)['lv']


def weight_pos(j, sf):
    """where weight j is: ('held' | 'fall' | 'lie', x, its bottom y) or None before it is made"""
    w = WEIGHTS[j]
    if sf < w['m0']:
        return None
    if sf < w['d0']:
        hx, hy, _ = weak_hands(sf)
        return 'held', hx, hy + 48
    if sf < w['d1']:
        hx, hy, _ = weak_hands(w['d0'])
        u = (sf - w['d0']) / (w['d1'] - w['d0'])
        x = A.lerp(hx, ROW[j], A.ease(u))
        y = A.lerp(hy + 48, fy(w['to']) - 4, u * u)
        return 'fall', x, y
    if sf < w['y1'] + 3:
        bump = 6 * math.sin(math.pi * A.seg(sf, w['d1'], w['d1'] + 5))
        return 'lie', ROW[j], fy(w['to']) - 4 - bump
    lv = wlevel(sf - 3)
    fr = lv - math.floor(lv)
    return 'lie', ROW[j], fy(lv) - 4 - 14 * math.sin(math.pi * fr) * (fr > .02)


# ---------- Temptation ----------
def _crumbles():
    """when each thing thrown at Will turns to dust: as soon as he has stepped up past it"""
    out = {}
    for k, d in enumerate(THROWS):
        if d['to'] != 'will':
            continue
        n0 = will_at(d['land'])[0]
        sf = d['land']
        while will_at(sf)[0] == n0 and sf < STORY:
            sf += 1
        out[k] = sf + 2
    return out


CRUMBLE = _crumbles()
TS = ((0, 1.3), (CRUMBLE[1], 1.3), (CRUMBLE[1] + 12, 1.2), (CRUMBLE[2], 1.2), (CRUMBLE[2] + 12, 1.1),
      (CRUMBLE[TWIST], 1.1), (CRUMBLE[TWIST] + 16, .8), (STORY, .48))


def tscale(sf):
    return lin(TS, sf)


def current_throw(sf):
    k = None
    for i, d in enumerate(THROWS):
        if sf >= d['show'] - 6:
            k = i
    return k


def tempt_state(sf, t, end, q):
    s = tscale(sf)
    k = current_throw(sf)
    bob = 5 * math.sin(t * 4)
    p = dict(T_IDLE, rh=(T_IDLE['rh'][0], T_IDLE['rh'][1] + bob))
    flip, held = True, None
    if k is not None:
        d = THROWS[k]
        flip = d['to'] == 'weak'
        if sf < d['wind']:
            p = blend(p, T_HOLD, A.seg(sf, d['show'] - 6, d['show']))
            held = A.seg(sf, d['show'] - 4, d['show'] + 2)
        elif sf < d['rel']:
            v = A.seg(sf, d['wind'], d['rel'])
            p = A.pose(T_HOLD, T_WIND, v / .6) if v < .6 else A.pose(T_WIND, T_REL, (v - .6) / .4)
            held = 1.0
        else:
            p = A.pose(T_REL, p, A.seg(sf, d['rel'] + 2, d['rel'] + 12))
    for kk, c in CRUMBLE.items():                       # sulks when Will walks past what he threw
        p = A.pose(p, 'slump', .6 * env(sf, c, c + 10, 6)) if env(sf, c, c + 10, 6) > 0 else p
    if sf >= T_SAYS[3][0] - 6:
        flip = False
        p = A.pose(p, dict(T_PLEAD, lh=(44, -108 + bob), rh=(52, -114 + bob)), A.seg(sf, T_SAYS[3][0] - 6, T_SAYS[3][0]))
    if end:
        p = A.pose(p, 'slump', A.seg(q, .05, .25))
    return dict(x=XT, y=TY, s=s, p=p, flip=flip, k=k, held=held)


def thrown_from(k):
    """Temptation's hand as he lets throw k go"""
    d = THROWS[k]
    P = joints(XT, TY, T_REL, tscale(d['rel']), d['to'] == 'weak')
    return P['rh'][0], P['rh'][1] - 6


REST = dict(cup=23, dice=13, cake=14, gold=29)   # from the middle of a thing down to what it stands on


def target(k):
    d = THROWS[k]
    if d['to'] == 'weak':
        hx, hy, _ = weak_hands(d['land'])
        return hx, hy - 10
    return LAND_X, fy(will_at(d['land'])[0]) - REST[d['item']]


FROM = {k: thrown_from(k) for k in range(len(THROWS))}
TO = {k: target(k) for k in range(len(THROWS))}


def flying(k, sf):
    """(x, y, turn) of throw k in the air"""
    d = THROWS[k]
    u = (sf - d['rel']) / (d['land'] - d['rel'])
    p0, p2 = FROM[k], TO[k]
    p1 = (A.lerp(p0[0], p2[0], .45), min(p0[1], p2[1]) - 120)
    x, y = bez(p0, p1, p2, u)
    spin = dict(cup=.5 * math.sin(math.pi * u), dice=7 * u, cake=4 * u, gold=.3 * math.sin(math.pi * u))[d['item']]
    return x, y, spin


# ---------- things ----------
WINE = A.mix(A.RED, A.INK, .55)
IRON = '#2f2e38'


def _ink(ctx, col, alpha, lw=2.2):
    if isinstance(col, str):
        ctx.set_source_rgba(*A.rgb(col, alpha))
    else:
        ctx.set_source(col)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .9 * alpha))
    ctx.set_line_width(lw)
    ctx.stroke()


def ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, A.TAU)
    ctx.restore()


def cup(ctx, x, y, s=1.0, alpha=1.0, ang=0.0):
    """a wine cup, a kylix: a wide shallow bowl on a short stem, two little handles and wine in it"""
    if alpha <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    body = A.mix(A.BRONZE, A.BG, .08)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):
        ctx.new_path()
        ctx.arc(sx * 30, -1, 5.5, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.INK, alpha))
        ctx.set_line_width(5)
        ctx.stroke_preserve()
        ctx.set_source_rgba(*A.rgb(body, alpha))
        ctx.set_line_width(2.4)
        ctx.stroke()
    ctx.rectangle(-3, 7, 6, 12)
    ell(ctx, 0, 20, 13, 3.6)
    _ink(ctx, A.mix(body, A.BG, .2), alpha, 1.8)
    ctx.move_to(-29, -4)
    ctx.curve_to(-26, 13, 26, 13, 29, -4)
    ctx.close_path()
    g = cairo.LinearGradient(-29, 0, 29, 0)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(body, '#ffffff', .25), alpha))
    g.add_color_stop_rgba(.5, *A.rgb(body, alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(body, A.BG, .45), alpha))
    _ink(ctx, g, alpha)
    ctx.set_source_rgba(*A.rgb(A.INK, .6 * alpha))       # a black band, as on a painted cup
    ctx.set_line_width(2.4)
    ctx.move_to(-24, 3)
    ctx.curve_to(-14, 8, 14, 8, 24, 3)
    ctx.stroke()
    ell(ctx, 0, -4, 28, 4.6)
    _ink(ctx, WINE, alpha, 1.6)
    ctx.restore()


def dice(ctx, x, y, s=1.0, alpha=1.0, ang=0.0):
    """two dice of bone, a five and a three"""
    if alpha <= 0:
        return
    for dx, dy, a, pips in ((-12, 2, ang, ((-6, -6), (6, -6), (0, 0), (-6, 6), (6, 6))),
                            (12, -3, -ang * .8 + .45, ((-6, -6), (0, 0), (6, 6)))):
        ctx.save()
        ctx.translate(x + dx * s, y + dy * s)
        ctx.rotate(a)
        ctx.scale(s, s)
        A.rrect(ctx, -11, -11, 22, 22, 4.5)
        g = cairo.LinearGradient(-11, -11, 11, 11)
        g.add_color_stop_rgba(0, *A.rgb('#f3ecdf', alpha))
        g.add_color_stop_rgba(1, *A.rgb(A.mix(A.MARBLE, A.BG, .3), alpha))
        _ink(ctx, g, alpha, 2)
        for px, py in pips:
            ctx.arc(px, py, 2.3, 0, A.TAU)
            ctx.set_source_rgba(*A.rgb(A.INK, alpha))
            ctx.fill()
        ctx.restore()


def cake(ctx, x, y, s=1.0, alpha=1.0, ang=0.0):
    """a honey cake: a round flat bun, glazed, honey running down its side, sesame on top"""
    if alpha <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    side = A.mix(A.BRONZE, A.TERRA, .35)
    ctx.move_to(-25, -3)
    ctx.line_to(-25, 4)
    ctx.curve_to(-25, 18, 25, 18, 25, 4)
    ctx.line_to(25, -3)
    ctx.close_path()
    _ink(ctx, A.mix(side, A.BG, .3), alpha)
    ell(ctx, 0, -3, 25, 10)
    g = cairo.RadialGradient(-7, -7, 2, 0, -3, 26)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, alpha))
    g.add_color_stop_rgba(.55, *A.rgb(A.BRONZE, alpha))
    g.add_color_stop_rgba(1, *A.rgb(side, alpha))
    _ink(ctx, g, alpha, 2)
    ctx.move_to(10, 4)                                  # honey running down
    ctx.curve_to(12, 10, 14, 14, 12, 17)
    ctx.curve_to(10, 19, 8, 15, 9, 10)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.GLOW, .85 * alpha))
    ctx.fill()
    rnd = random.Random(3)
    for _ in range(8):
        ell(ctx, rnd.uniform(-17, 17), rnd.uniform(-8, 2), 2.2, 1.2)
        ctx.set_source_rgba(*A.rgb(A.IVORY, .9 * alpha))
        ctx.fill()
    ctx.restore()


def goldcup(ctx, x, y, s=1.0, alpha=1.0, ang=0.0, t=0.0, shine=1.0):
    """the great cup of the turn, a gold kantharos with tall handles, shining"""
    if alpha <= 0:
        return
    if shine > 0:
        g = cairo.RadialGradient(x, y, 6, x, y, 110 * s)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .5 * alpha * shine))
        g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(g)
        ctx.arc(x, y, 110 * s, 0, A.TAU)
        ctx.fill()
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    gold = A.mix(A.GOLD, A.GLOW, .3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):
        ctx.new_path()
        ctx.move_to(sx * 21, -2)
        ctx.curve_to(sx * 44, -4, sx * 40, -38, sx * 22, -16)
        ctx.set_source_rgba(*A.rgb(A.INK, alpha))
        ctx.set_line_width(7)
        ctx.stroke_preserve()
        ctx.set_source_rgba(*A.rgb(gold, alpha))
        ctx.set_line_width(3.4)
        ctx.stroke()
    ctx.rectangle(-4, 10, 8, 12)
    ell(ctx, 0, 24, 16, 4.5)
    _ink(ctx, A.mix(gold, A.BG, .25), alpha, 1.8)
    ctx.move_to(-25, -16)
    ctx.curve_to(-25, 16, 25, 16, 25, -16)
    ctx.close_path()
    g = cairo.LinearGradient(-25, 0, 25, 0)
    g.add_color_stop_rgba(0, *A.rgb('#fff1c8', alpha))
    g.add_color_stop_rgba(.4, *A.rgb(gold, alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(A.GOLD, A.BG, .4), alpha))
    _ink(ctx, g, alpha)
    ctx.set_source_rgba(*A.rgb(A.mix(A.GOLD, A.INK, .4), .8 * alpha))
    ctx.set_line_width(1.6)
    for k in range(-2, 3):                              # fluting on the bowl
        ctx.move_to(k * 8, -10)
        ctx.curve_to(k * 8, 0, k * 6, 8, k * 5, 10)
    ctx.stroke()
    ell(ctx, 0, -16, 25, 5.4)
    _ink(ctx, WINE, alpha, 1.8)
    ctx.restore()
    if shine > 0:
        for j in range(5):
            a = j * 1.26 + t * 2.2
            r = 44 + 8 * math.sin(t * 4 + j)
            A.sparkle(ctx, x + r * math.cos(a), y - 6 + r * .7 * math.sin(a), 7 + 4 * math.sin(t * 6 + j),
                      .9 * alpha * shine)


ITEMS = dict(cup=cup, dice=dice, cake=cake)


def thing(ctx, kind, x, y, s=1.0, alpha=1.0, ang=0.0, t=0.0):
    if kind == 'gold':
        goldcup(ctx, x, y, s, alpha, ang, t)
    else:
        ITEMS[kind](ctx, x, y, s, alpha, ang)


def weight(ctx, x, y, s=1.0, alpha=1.0):
    """an iron kettlebell standing on (x, y); returns where its chain is fastened, the top of its handle"""
    r = 18 * s
    by = y - r
    top = (x, y - 45 * s)
    if alpha <= 0:
        return top
    ctx.new_path()
    ctx.move_to(x - 10 * s, by - r * .55)
    ctx.curve_to(x - 13 * s, by - r - 15 * s, x + 13 * s, by - r - 15 * s, x + 10 * s, by - r * .55)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*A.rgb(A.INK, alpha))
    ctx.set_line_width(9 * s)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*A.rgb(A.mix(IRON, A.MUTED, .3), alpha))
    ctx.set_line_width(4.5 * s)
    ctx.stroke()
    ctx.arc(x, by, r, 0, A.TAU)
    g = cairo.RadialGradient(x - r * .35, by - r * .4, r * .1, x, by, r * 1.05)
    g.add_color_stop_rgba(0, *A.rgb(A.mix(IRON, A.MUTED, .6), alpha))
    g.add_color_stop_rgba(.55, *A.rgb(IRON, alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.mix(IRON, A.INK, .6), alpha))
    _ink(ctx, g, alpha, 2.2 * s)
    return top


def chain(ctx, x0, y0, x1, y1, sag=8.0, alpha=1.0):
    """iron links from (x0, y0) to (x1, y1), hanging sag px in the middle"""
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 3 or alpha <= 0:
        return
    n = max(2, int(L / 8))
    pts = [(A.lerp(x0, x1, i / n), A.lerp(y0, y1, i / n) + sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    col = A.mix(A.MUTED, A.INK, .25)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        ctx.save()
        ctx.translate((ax + bx) / 2, (ay + by) / 2)
        ctx.rotate(math.atan2(by - ay, bx - ax))
        ctx.scale(1, .55 if i % 2 else .22)
        ctx.new_path()
        ctx.arc(0, 0, 5.4, 0, A.TAU)
        ctx.restore()
        ctx.set_source_rgba(*A.rgb(A.INK, .9 * alpha))
        ctx.set_line_width(3.8)
        ctx.stroke_preserve()
        ctx.set_source_rgba(*A.rgb(col, alpha))
        ctx.set_line_width(1.9)
        ctx.stroke()


def puff(ctx, x, y, u, alpha=1.0):
    """dark smoke where a temptation turns into a weight"""
    if alpha <= 0 or u <= 0 or u >= 1:
        return
    rnd = random.Random(5)
    for _ in range(10):
        a = rnd.uniform(0, A.TAU)
        dist = rnd.uniform(4, 26) * (.4 + u)
        r = rnd.uniform(9, 18) * (.5 + u)
        ctx.arc(x + math.cos(a) * dist, y + math.sin(a) * dist * .7 - 16 * u, r, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(A.mix(A.SKY2, A.MUTED, .3), .55 * alpha * math.sin(math.pi * u)))
        ctx.fill()


def dust(ctx, x, y, u, col, alpha=1.0, seed=1):
    """what was not taken falls to dust down the steps"""
    if u <= 0 or u >= 1 or alpha <= 0:
        return
    rnd = random.Random(seed)
    tt = u * 22
    for _ in range(22):
        px = x + rnd.uniform(-24, 24) + rnd.uniform(-1.4, 1.4) * tt
        py = y + rnd.uniform(-14, 10) + rnd.uniform(-2.2, .2) * tt + .2 * tt * tt
        ctx.arc(px, py, rnd.uniform(1.6, 3.8) * (1 - .5 * u), 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(col, alpha * (1 - u) * .9))
        ctx.fill()


DUST = dict(cup=A.BRONZE, dice=A.MARBLE, cake=A.BRONZE, gold=A.GLOW)


# ---------- the place, drawn once: the sky, the hills, the stair, the temple ----------
STONE = dict(night=dict(tread=A.mix('#6f6a70', A.BG, .1), riser='#46424c', nose='#8c8790', side='#3a3640',
                        col='#cfc8bd', wall='#1d1a20', frieze='#5a5560'),
             dawn=dict(tread='#8f7a6d', riser='#5b4a47', nose='#c7a487', side='#4a3c3a',
                       col='#e7cdb0', wall='#251c1b', frieze='#6e5a52'))


def _stairs(ctx, kind):
    c = STONE[kind]
    rnd = random.Random(17)
    ctx.rectangle(0, G, A.W, A.H - G)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    for k in range(1, NST + 1):
        y0 = G - k * R
        x0, x1 = xl(k), xr(k)
        g = cairo.LinearGradient(0, y0, 0, y0 + T)               # the tread: darker at the back, under the next step
        g.add_color_stop_rgb(0, *A.rgb(A.mix(c['tread'], A.BG, .3))[:3])
        g.add_color_stop_rgb(1, *A.rgb(c['tread'])[:3])
        ctx.rectangle(x0, y0, x1 - x0, T)
        ctx.set_source(g)
        ctx.fill()
        g = cairo.LinearGradient(0, y0 + T, 0, y0 + R)           # the riser: in the shadow of the nosing at the top
        g.add_color_stop_rgb(0, *A.rgb(A.mix(c['riser'], A.INK, .4))[:3])
        g.add_color_stop_rgb(.3, *A.rgb(c['riser'])[:3])
        g.add_color_stop_rgb(1, *A.rgb(A.mix(c['riser'], A.INK, .15))[:3])
        ctx.rectangle(x0, y0 + T, x1 - x0, R - T)
        ctx.set_source(g)
        ctx.fill()
        ctx.rectangle(x0, y0 + T - 1.6, x1 - x0, 1.8)            # the lit edge of the tread
        ctx.set_source_rgba(*A.rgb(c['nose'], .7))
        ctx.fill()
        lg = cairo.LinearGradient(x0, 0, x1, 0)                   # the moon on the left
        lg.add_color_stop_rgba(0, 1, 1, 1, .06)
        lg.add_color_stop_rgba(.5, 1, 1, 1, 0)
        lg.add_color_stop_rgba(1, 0, 0, 0, .14)
        ctx.rectangle(x0, y0, x1 - x0, R)
        ctx.set_source(lg)
        ctx.fill()
        ctx.set_line_width(1.4)                                  # the joints between the blocks
        ctx.set_source_rgba(*A.rgb(A.INK, .35))
        x = x0 + rnd.uniform(30, 120)
        while x < x1 - 24:
            ctx.move_to(x, y0 + T + 1)
            ctx.line_to(x, y0 + R - 1)
            x += rnd.uniform(90, 160)
        ctx.stroke()
        if rnd.random() < .4:                                    # a crack
            cx = rnd.uniform(x0 + 40, x1 - 40)
            ctx.move_to(cx, y0 + T + 1)
            for j in range(3):
                ctx.line_to(cx + rnd.uniform(-6, 6), y0 + T + 1 + (j + 1) * (R - T - 2) / 3)
            ctx.set_source_rgba(*A.rgb(A.INK, .3))
            ctx.set_line_width(1.2)
            ctx.stroke()
        for xe in (x0, x1):                                      # the ends of the step
            ctx.rectangle(xe - 1, y0, 2, R)
            ctx.set_source_rgba(*A.rgb(c['side'], .9))
            ctx.fill()
    y0 = TOP - 22                                                # the platform, going back to the temple
    g = cairo.LinearGradient(0, y0, 0, TOP)
    g.add_color_stop_rgb(0, *A.rgb(A.mix(c['tread'], A.BG, .45))[:3])
    g.add_color_stop_rgb(1, *A.rgb(c['tread'])[:3])
    ctx.rectangle(xl(NST), y0, xr(NST) - xl(NST), 22)
    ctx.set_source(g)
    ctx.fill()


def _temple(ctx, kind):
    c = STONE[kind]
    ctx.rectangle(360, 610, 360, 176)                          # the shadowed wall of the cella
    ctx.set_source_rgba(*A.rgb(c['wall']))
    ctx.fill()
    ctx.rectangle(498, 652, 84, 134)                           # the door and its frame
    ctx.set_source_rgba(*A.rgb(A.mix(c['col'], A.BG, .55)))
    ctx.fill()
    ctx.rectangle(508, 662, 64, 124)
    ctx.set_source_rgba(*A.rgb('#0e0b0a'))
    ctx.fill()
    for x, y, w, h in ((336, 796, 408, 10), (346, 786, 388, 10)):   # the steps of the temple itself
        ctx.rectangle(x, y, w, h)
        ctx.set_source_rgba(*A.rgb(c['tread']))
        ctx.fill()
        ctx.rectangle(x, y + h - 3, w, 3)
        ctx.set_source_rgba(*A.rgb(c['riser']))
        ctx.fill()
    for cx in COLS:
        A.drum(ctx, cx - 17, 638, 34, 148, c['col'])
        A.capital(ctx, cx, 638, 34, c['col'])
    ctx.rectangle(344, 590, 392, 22)                           # the architrave
    ctx.set_source_rgba(*A.rgb(A.mix(c['col'], A.BG, .25)))
    ctx.fill()
    ctx.rectangle(344, 608, 392, 4)
    ctx.set_source_rgba(*A.rgb(A.mix(c['col'], A.INK, .45)))
    ctx.fill()
    ctx.rectangle(344, 567, 392, 23)                           # the frieze, its triglyphs
    ctx.set_source_rgba(*A.rgb(c['frieze']))
    ctx.fill()
    for x in range(350, 730, 42):
        ctx.rectangle(x, 569, 16, 19)
        ctx.set_source_rgba(*A.rgb(A.mix(c['frieze'], A.INK, .45)))
        ctx.fill()
        for gx in (x + 5, x + 10):
            ctx.rectangle(gx, 569, 1.6, 19)
            ctx.set_source_rgba(*A.rgb(A.mix(c['frieze'], '#ffffff', .15)))
            ctx.fill()
    ctx.rectangle(334, 559, 412, 9)                            # the cornice
    ctx.set_source_rgba(*A.rgb(A.mix(c['col'], A.BG, .15)))
    ctx.fill()
    ctx.move_to(336, 559)                                      # the pediment
    ctx.line_to(540, 512)
    ctx.line_to(744, 559)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.mix(c['col'], A.BG, .2)))
    ctx.fill()
    ctx.move_to(366, 555)
    ctx.line_to(540, 521)
    ctx.line_to(714, 555)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(c['frieze']))
    ctx.fill()


def _vessels(ctx, kind):
    """Temptation's store on the platform: a krater of wine on the left, an amphora on the right"""
    c = A.mix(A.TERRA, A.BG, .35 if kind == 'night' else .2)
    x, y = 452, TOP - 8                                        # the krater: a wide bowl on a foot
    ctx.move_to(x - 34, y - 58)
    ctx.curve_to(x - 34, y - 22, x - 12, y - 18, x - 8, y - 14)
    ctx.line_to(x - 14, y)
    ctx.line_to(x + 14, y)
    ctx.line_to(x + 8, y - 14)
    ctx.curve_to(x + 12, y - 18, x + 34, y - 22, x + 34, y - 58)
    ctx.close_path()
    _ink(ctx, c, 1.0)
    ctx.set_line_width(2.6)
    ctx.set_source_rgba(*A.rgb(A.INK, .7))
    ctx.move_to(x - 30, y - 44)
    ctx.line_to(x + 30, y - 44)
    ctx.stroke()
    ell(ctx, x, y - 58, 34, 6)
    _ink(ctx, WINE, 1.0, 2)
    x, y = 628, TOP - 8                                        # the amphora
    ctx.move_to(x - 8, y - 82)
    ctx.line_to(x - 8, y - 70)
    ctx.curve_to(x - 30, y - 62, x - 26, y - 20, x - 6, y - 6)
    ctx.line_to(x - 7, y)
    ctx.line_to(x + 7, y)
    ctx.line_to(x + 6, y - 6)
    ctx.curve_to(x + 26, y - 20, x + 30, y - 62, x + 8, y - 70)
    ctx.line_to(x + 8, y - 82)
    ctx.close_path()
    _ink(ctx, c, 1.0)
    ctx.set_line_width(2.4)
    for sx in (-1, 1):
        ctx.move_to(x + sx * 8, y - 76)
        ctx.curve_to(x + sx * 24, y - 78, x + sx * 22, y - 64, x + sx * 16, y - 60)
    ctx.set_source_rgba(*A.rgb(A.INK, .9))
    ctx.stroke()
    ctx.set_line_width(2.6)
    ctx.set_source_rgba(*A.rgb(A.INK, .6))
    ctx.move_to(x - 22, y - 40)
    ctx.line_to(x + 22, y - 40)
    ctx.stroke()


def _back(kind):
    s = A.sky('night' if kind == 'night' else 'dawn', seed=9, moon=kind == 'night')
    ctx = cairo.Context(s)
    if kind == 'dawn':                                         # the sun coming up behind the temple
        g = cairo.LinearGradient(0, 470, 0, 900)
        g.add_color_stop_rgba(0, *A.rgb('#e6b27c', 0))
        g.add_color_stop_rgba(.7, *A.rgb('#e6b27c', .45))
        g.add_color_stop_rgba(1, *A.rgb('#f2c48c', .7))
        ctx.rectangle(0, 470, A.W, 430)
        ctx.set_source(g)
        ctx.fill()
        rg = cairo.RadialGradient(540, 800, 20, 540, 800, 520)
        rg.add_color_stop_rgba(0, *A.rgb(A.GLOW, .55))
        rg.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(rg)
        ctx.paint()
    A.hills(ctx, 890, '#221d24' if kind == 'night' else '#3a2c2c', seed=11, amp=60, alpha=.95)
    for x, h in ((58, 124), (100, 88), (1000, 140), (1042, 96)):
        A.cypress(ctx, x, 896, h)
    A.hills(ctx, 912, A.BG, seed=3, amp=14)
    ctx.rectangle(0, 912, A.W, A.H - 912)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    _stairs(ctx, kind)
    _temple(ctx, kind)
    _vessels(ctx, kind)
    return s


BACK_N, BACK_D = _back('night'), _back('dawn')


def door_light(ctx, lit, t):
    if lit <= 0:
        return
    fl = .92 + .08 * math.sin(t * 7.3) * math.sin(t * 2.9)
    g = cairo.LinearGradient(0, 662, 0, 786)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .3 * lit * fl))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, .7 * lit * fl))
    ctx.rectangle(508, 662, 64, 124)
    ctx.set_source(g)
    ctx.fill()
    rg = cairo.RadialGradient(540, 740, 10, 540, 740, 230)
    rg.add_color_stop_rgba(0, *A.rgb(A.GLOW, .3 * lit * fl))
    rg.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(rg)
    ctx.rectangle(310, 510, 460, 460)
    ctx.fill()


def brazier(ctx, x, y, t, ph=0.0):
    """a bronze tripod at the end of a step with a fire in its bowl"""
    rg = cairo.RadialGradient(x, y - 50, 4, x, y - 50, 120)
    rg.add_color_stop_rgba(0, *A.rgb(A.GLOW, .26))
    rg.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(rg)
    ctx.arc(x, y - 50, 120, 0, A.TAU)
    ctx.fill()
    br = A.mix(A.BRONZE, A.BG, .3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-12, 0, 12):
        ctx.move_to(x + dx * .4, y - 30)
        ctx.line_to(x + dx, y)
    ctx.set_source_rgba(*A.rgb(A.INK))
    ctx.set_line_width(5)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*A.rgb(br))
    ctx.set_line_width(2.4)
    ctx.stroke()
    ctx.move_to(x - 20, y - 40)
    ctx.curve_to(x - 18, y - 26, x + 18, y - 26, x + 20, y - 40)
    ctx.close_path()
    _ink(ctx, br, 1.0, 2)
    for k, (dx, h) in enumerate(((-8, 22), (0, 32), (8, 20))):
        fh = h * (.8 + .2 * math.sin(t * 9 + k * 2.1 + ph))
        sw = 3 * math.sin(t * 6 + k + ph)
        ctx.move_to(x + dx - 6, y - 40)
        ctx.curve_to(x + dx - 6, y - 40 - fh * .5, x + dx + sw, y - 40 - fh * .7, x + dx + sw, y - 40 - fh)
        ctx.curve_to(x + dx + sw, y - 40 - fh * .7, x + dx + 6, y - 40 - fh * .5, x + dx + 6, y - 40)
        ctx.close_path()
        ctx.set_source_rgba(*A.rgb(A.mix(A.RED, A.GLOW, .55 + .15 * k), .9))
        ctx.fill()


def brazier_at(k, side):
    m = 16 if k == NST else 28
    x = xl(k) + m if side < 0 else xr(k) - m
    return x, (TOP - 4 if k == NST else fy(k) - 3)


def faded(ctx, alpha, draw):
    """draw() as one layer at alpha, so overlapping parts do not show through each other; returns what draw does"""
    if alpha >= 1:
        return draw()
    ctx.push_group()
    r = draw()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    return r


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


def labels(ctx, lv, nw, dims):
    """the names, the step each stands on, a bar of the thirty; beside Weakness's number the weights he drags"""
    for (cx, key, col), n, dm in zip(HEROES, lv, dims):
        a = dm
        name = getattr(W, key)
        z = A.fit(ctx, name, 30, 290, A.TITLE, 4)
        w = A.measure(ctx, name, z, A.TITLE, 4)
        ctx.arc(cx - w / 2 - 15, 1682, 7, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(col, a))
        ctx.fill()
        A.text(ctx, name, cx + 4, 1692, z, A.IVORY, family=A.TITLE, alpha=a * .9, track=4, stroke=.6)
        k = int(round(n))
        num, unit = str(k), steps_word(k)
        icons = nw if key == 'weak' else 0
        nw_ = A.measure(ctx, num, 58, A.SERIF_B)
        sp = A.measure(ctx, ' ', 40, A.SERIF_B)
        uw = A.measure(ctx, unit, 38, A.SERIF_B)
        iw = icons * 28 + (14 if icons else 0)
        x0 = cx - (nw_ + sp + uw + iw) / 2
        A.text(ctx, num, x0, 1768, 58, A.IVORY, align='left', family=A.SERIF_B, alpha=a)
        A.text(ctx, unit, x0 + nw_ + sp, 1768, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
        for j in range(icons):
            weight(ctx, x0 + nw_ + sp + uw + 28 + 28 * j, 1766, .5, a)
        ctx.set_source_rgba(*A.rgb(A.MUTED, .3 * a))
        ctx.rectangle(cx - 100, 1790, 200, 3)
        ctx.fill()
        if n > 0:
            ctx.set_source_rgba(*A.rgb(col, a))
            ctx.rectangle(cx - 100, 1789, 200 * min(1, n / NST), 5)
            ctx.fill()


def tag(ctx, s, x, y, alpha):
    """Temptation's name, cut into the stair below the platform"""
    if alpha <= 0:
        return
    z = A.fit(ctx, s, 30, 360, A.TITLE, 30 * .14)
    A.caps(ctx, s, x, y, z, A.mix(A.TERRA, A.IVORY, .4), alpha=alpha, maxw=360, weight=.5)


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    sf = f - INTRO
    d = day(f)
    end = f >= DAYS_END
    q = (f - DAYS_END) / OUTRO if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0

    ctx.set_source_surface(BACK_N, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(d, 12, 30)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(BACK_D, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=24, ymax=.25)
    door_light(ctx, .3 + .5 * A.ease(A.seg(d, 16, 30)) + .3 * A.seg(q, 0, .3), t)
    for j, (k, side) in enumerate(BRAZIERS):
        brazier(ctx, *brazier_at(k, side), t, j * 1.7)
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)
    tag(ctx, W.tempt, XT, TOP + 50, .9 * dim)

    # what was thrown at Will and lies at his feet, then falls to dust
    for k, c in CRUMBLE.items():
        dd = THROWS[k]
        if dd['land'] <= sf < c + 22:
            x, y = TO[k]
            a = 1 - A.seg(sf, c, c + 6)
            shake = 2 * math.sin(sf * 2.3) * A.seg(sf, c - 4, c)
            thing(ctx, dd['item'], x + shake, y, 1.0, a, 0.0, t)
            dust(ctx, x, y, A.seg(sf, c, c + 22), DUST[dd['item']], 1.0, k)

    # Temptation
    Tt = tempt_state(sf, t, end, q)

    def draw_t():
        P = A.figure(ctx, Tt['x'], Tt['y'], Tt['p'], A.TERRA, s=Tt['s'], flip=Tt['flip'])
        if Tt['held']:
            dd = THROWS[Tt['k']]
            hx, hy = P['rh']
            thing(ctx, dd['item'], hx, hy - 6, 1.0, Tt['held'], .2 if dd['item'] != 'dice' else .3, t)
        return P

    PT = faded(ctx, dim, draw_t)

    # Weakness, his weights and their chains: his ankle to the first, the first to the second…
    Wk = weak_state(sf, t)
    PW = joints(Wk['x'], Wk['y'], Wk['p'], S)
    links = [(j, weight_pos(j, sf)) for j in range(len(WEIGHTS)) if weight_pos(j, sf) is not None]
    nw = sum(1 for j, wp in links if wp[0] == 'lie')
    taut = wseg(sf)[2] in ('drop', 'yank')
    anchor = PW['lf']
    for j, (state, x, y) in links:
        w = WEIGHTS[j]
        top = (x, y - 45)
        chain(ctx, anchor[0], anchor[1], top[0], top[1], 0.0 if taut else 9.0, dim * A.seg(sf, w['m1'] - 3, w['m1'] + 2))
        anchor = top

    def draw_w():
        for j, (state, x, y) in links:
            w = WEIGHTS[j]
            weight(ctx, x, y, 1.0, A.seg(sf, w['m0'] + 2, w['m1']) if state == 'held' else 1.0)
        return A.figure(ctx, Wk['x'], Wk['y'], Wk['p'], A.BLUE, s=S)

    PW = faded(ctx, dim, draw_w)
    for j, w in enumerate(WEIGHTS):                          # what he caught: in his hands, at his mouth, then gone
        if w['land'] <= sf < w['m0'] + 5:
            v = A.seg(sf, w['land'], w['land'] + 6)
            mx, my = (PW['lh'][0] + PW['rh'][0]) / 2, (PW['lh'][1] + PW['rh'][1]) / 2 - 10
            x, y = A.lerp(mx, PW['rh'][0] + 4, v), A.lerp(my, PW['rh'][1] - 4, v)
            ang = (-.55 if w['item'] == 'cup' else -.2) * v
            thing(ctx, w['item'], x, y, 1.0, 1 - A.seg(sf, w['m0'], w['m0'] + 5), ang, t)
        if w['m0'] - 2 <= sf < w['m1'] + 6:
            puff(ctx, PW['rh'][0], PW['rh'][1] + 10, A.seg(sf, w['m0'] - 2, w['m1'] + 6), dim)

    # Will
    Vs = will_state(sf, end, q)
    glow = (.7 + .3 * math.sin(t * 4)) * A.seg(q, .02, .2) if end else 0
    PV = A.figure(ctx, Vs['x'], Vs['y'], Vs['p'], A.MARBLE, s=S, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)
    if end:
        hx, hy = PV['neck']
        for j in range(10):
            a = j * .63 + t * 1.6
            r = 112 + 20 * math.sin(t * 3 + j)
            A.sparkle(ctx, hx + r * math.cos(a), hy - 10 + r * .8 * math.sin(a), 9 + 5 * math.sin(t * 6 + j),
                      .85 * A.seg(q, .05, .2))

    # what is in the air
    for k, dd in enumerate(THROWS):
        if dd['rel'] <= sf < dd['land']:
            x, y, spin = flying(k, sf)
            thing(ctx, dd['item'], x, y, 1.0, 1.0, spin, t)

    # what they say
    for y0 in MINUS:
        if y0 <= sf < y0 + 34:
            u = A.seg(sf, y0, y0 + 34)
            hx, hy = PW['head']
            A.text(ctx, '−2', hx + 100, hy + 20 - 30 * A.eout(u), 54, A.RED, family=A.SERIF_B,
                   alpha=A.seg(u, 0, .12) * (1 - A.seg(u, .7, 1)))
    hx, hy = PT['head']
    for g0, g1, key in T_SAYS:
        a = said(sf, g0, g1)
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx, hy - 34 * Tt['s'] - 4, 28, alpha=a * dim)
    hx, hy = PW['head']
    for g0, g1, key in W_SAYS:
        a = said(sf, g0, g1) if g1 < 10 ** 6 else A.seg(sf, g0, g0 + 5) * (1 - A.seg(q, .22, .3))
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx, hy - 34 * S, 28, alpha=a * (dim if g1 < 10 ** 6 else 1))
    hx, hy = PV['head']
    for g0, g1, key in V_SAYS:
        a = said(sf, g0, g1)
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx, hy - 34 * S, 28, alpha=a)
    a = said(sf, *PILL)
    if a > 0:
        A.pill(ctx, W.notoday, XV, hy - 34 * S - 52, 30, alpha=A.clamp(A.eback(A.seg(sf, PILL[0], PILL[0] + 8)) * a))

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
    labels(ctx, (Wk['lv'], Vs['lv']), nw, (dim, 1.0))


def events():
    ev = []
    prev = 0
    for sf in range(STORY + 1):                                 # Will: a note for each step, climbing the scale
        n = will_at(sf)[0]
        if n > prev:
            ev.append(((INTRO + sf) / A.FPS, 'pop'))
            prev = n
    for s in WPLAN:                                             # Weakness: a soft one for each of his
        f0, f1, what, a, b = s
        if what == 'climb':
            L = (f1 - f0) / (b - a)
            for i in range(b - a):
                ev.append(((INTRO + f0 + i * L + .7 * L) / A.FPS, 'tick'))
        if what == 'yank':                                      # … a drum for each step he is dragged down
            L = (f1 - f0) / (a - b)
            for i in range(a - b):
                ev.append(((INTRO + f0 + i * L + .45 * L) / A.FPS, 'thud'))
    for w in WEIGHTS:                                           # the weight hits the step
        ev.append(((INTRO + w['d1']) / A.FPS, 'thud'))
    for dd in THROWS:
        ev.append(((INTRO + dd['rel']) / A.FPS, 'tick'))
    ev.append(((INTRO + PILL[0]) / A.FPS, 'bell'))
    ev.append((DAYS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (STORY, frame), (OUTRO, frame)]

POSTER = INTRO + 320           # the gold cup at Will's feet: «ты заслужил», «одну — можно!», he thinks
STILLS = (('intro', 40), ('throw', INTRO + 54), ('drink', INTRO + 80), ('yank', INTRO + 112), ('refuse', INTRO + 132),
          ('more', INTRO + 216), ('drag2', INTRO + 266), ('poster', POSTER), ('pill', INTRO + 334),
          ('last', INTRO + 412), ('plead', INTRO + 462), ('end', DAYS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
