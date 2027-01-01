"""Притча дня № 3 — «Почему он вырос в конце?»

Twenty winters on a snowy slope under the app's night sky. Two roll a snowball each, one year at a time, and each ball
gathers snow as it goes. The Impatient (terracotta, on the far track) loses heart whenever his ball seems to grow too
slowly («слишком медленно!»), hops over it and packs a new one: his track is a row of small abandoned balls. The
Patient (bronze, on the near track) keeps rolling the one ball («потихоньку…»), and its furrow widens behind it. In
year 11 a thaw: warm rain, both balls lose some snow; the Impatient («всё тает!») gives his up, the Patient waits it
out («переждём») and rolls on. From then on his ball grows faster and faster («НАБИРАЕТ СИЛУ») while the night turns
to dawn; the Impatient, starting once more («опять медленно…»), never gets past a small one. After year 20 the
Patient's ball stands taller than he does, and he gets a laurel wreath. The tablet: VIRES ACQVIRIT EVNDO,
«Не прерывай рост — / он ускоряется.»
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
    ru=dict(t1='ПОЧЕМУ ОН ВЫРОС', t2='В КОНЦЕ?', year='ГОД', unit='см',
            imp='НЕТЕРПЕЛИВЫЙ', pat='ТЕРПЕЛИВЫЙ',
            slow='слишком медленно!', steady='потихоньку…', melt='всё тает!', wait='переждём',
            again='опять медленно…', gaining='НАБИРАЕТ СИЛУ',
            latx='Набирает силу на ходу. — Вергилий', m1='Не прерывай рост —', m2='он ускоряется.'),
    ro=dict(t1='DE CE A CRESCUT', t2='LA FINAL?', year='ANUL', unit='cm',
            imp='NERĂBDĂTORUL', pat='RĂBDĂTORUL',
            slow='prea încet!', steady='încet-încet…', melt='se topește tot!', wait='trece și asta',
            again='tot prea încet…', gaining='IA AVÂNT',
            latx='Prinde putere din mers. — Vergiliu', m1='Nu opri creșterea —', m2='ea prinde viteză.'),
    en=dict(t1='WHY DID IT GROW', t2='AT THE END?', year='YEAR', unit='cm',
            imp='IMPATIENT', pat='PATIENT',
            slow='too slow!', steady='slow and steady…', melt='it’s all melting!', wait='we’ll wait it out',
            again='still too slow…', gaining='GAINING MOMENTUM',
            latx='It gains strength as it goes. — Virgil', m1='Keep it rolling —', m2='let it snowball.'),
)
LAT = 'VIRES ACQVIRIT EVNDO'

# ---------- the slope: it falls to the right, and two tracks run down it ----------
HOR = 944                               # the distant hills, level; the mountains stand behind them
SL = .2                                 # the fall of the slope
SN, CS = SL / math.hypot(1, SL), 1 / math.hypot(1, SL)
CREST0 = 862                            # the top edge of the snow at x = 0
FAR0, NEAR0 = 950, 1330                 # the far track (the Impatient's) and the near one (the Patient's) at x = 0
NS, SF = 1.1, .94                       # the scale of all on the near track and on the far one
EDGE = 1618                             # the near edge of the snow; below it the dark ground with the names
TRACK = .18                             # how wide a furrow looks on the screen per px of the ball
SNOW_TOP, SNOW_BOT, FURROW = '#2E3546', '#3C455A', '#1E222C'
HEROES = ((270, 'imp', A.TERRA), (810, 'pat', A.BRONZE))


def far(x):
    return FAR0 + SL * x


def near(x):
    return NEAR0 + SL * x


def crest(x):
    return CREST0 + SL * x + 7 * math.sin(x / 140)


# ---------- time: twenty years ----------
LEN = {1: 18, 2: 18, 3: 18, 4: 14, 5: 40, 6: 16, 7: 16, 8: 14, 9: 14, 10: 14, 11: 66, 12: 16, 13: 14, 14: 14,
       15: 14, 16: 42, 17: 18, 18: 18, 19: 18, 20: 20}
INTRO, OUTRO = 48, 126
START = {}
f = INTRO
for d in range(1, 21):
    START[d] = f
    f += LEN[d]
YEARS_END = f
TOTAL = f + OUTRO


def year_at(f):
    """(year, progress in it); year 0 is the intro, 21 the end"""
    if f < INTRO:
        return 0, f / INTRO
    if f >= YEARS_END:
        return 21, (f - YEARS_END) / OUTRO
    for d in range(20, 0, -1):
        if f >= START[d]:
            return d, (f - START[d]) / LEN[d]


def F(d, u=0.0):
    """the frame at progress u of year d (21: the end)"""
    return START[d] + u * LEN[d] if d <= 20 else YEARS_END + u * OUTRO


def yt(f):
    """the years gone by frame f: 0 in the intro, 20 from the end on"""
    d, u = year_at(f)
    return 0.0 if d == 0 else 20.0 if d == 21 else d - 1 + u


# ---------- the snowballs: a ball gathers snow as it rolls, so it grows by the same share every year ----------
D0 = 30.0                               # a new ball: 30 cm across (px at scale 1)
CM = 1.0                                # px at scale 1 → cm
KEEP = .85                              # what the thaw leaves of a ball
THAW = (F(11, .12), F(11, .7))          # the balls melt
P_STOP, P_GO = F(11, .06), F(11, .86)   # the Patient lets go and waits the thaw out
P_LOST = yt(P_GO) - yt(P_STOP)
D_END = 300.0                           # the Patient's ball after twenty years
GROW = (D_END / (D0 * KEEP)) ** (1 / (20 - P_LOST))
PX0, PX1 = 130.0, 850.0                 # where the Patient's ball touches the snow at the start and at the end
VP = (PX1 - PX0) / (20 - P_LOST)        # how far a ball rolls in a year on the near track
VI = VP * SF / NS                       # … and on the far one
FULL = D_END * CM                       # the bars under the names

# the poses of rolling a ball: hands low on a small one, at the chest on a big one; legs as in a stride
PUSH_LO = dict(head=(20, -108), neck=(12, -80), hip=(-4, -36), le=(30, -54), lh=(46, -24), re=(32, -50),
               rh=(48, -20), lk=(20, -22), lf=(14, 0), rk=(-22, -20), rf=(-28, 0))
PUSH_HI = dict(head=(22, -146), neck=(14, -116), hip=(0, -62), le=(36, -104), lh=(60, -100), re=(38, -100),
               rh=(62, -96), lk=(12, -31), lf=(10, 0), rk=(-12, -30), rf=(-26, -4))
LO_H, HI_H = 22, 98                     # the hands' height in the two
SHRUG = dict(head=(0, -150), neck=(0, -118), hip=(0, -62), le=(-34, -110), lh=(-60, -112), re=(34, -110),
             rh=(60, -112), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
WORRY = dict(head=(0, -150), neck=(0, -118), hip=(0, -62), le=(-38, -124), lh=(-28, -158), re=(38, -124),
             rh=(28, -158), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
WAIT = dict(head=(2, -150), neck=(0, -118), hip=(0, -62), le=(-19, -90), lh=(-25, -62), re=(26, -98),
            rh=(50, -104), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
PACK = dict(head=(16, -108), neck=(9, -80), hip=(-4, -36), le=(28, -56), lh=(46, -26), re=(30, -52), rh=(48, -22),
            lk=(18, -22), lf=(12, 0), rk=(-18, -20), rf=(-24, 0))


def mixp(a, b, t):
    """a pose between a and b, in a straight line (the hands must land where the ball is)"""
    return {k: (a[k][0] + (b[k][0] - a[k][0]) * t, a[k][1] + (b[k][1] - a[k][1]) * t) for k in a}


def stride(p):
    """the same pose with the other foot in front"""
    q = dict(p)
    q['lk'], q['rk'], q['lf'], q['rf'] = p['rk'], p['lk'], p['rf'], p['lf']
    return q


def on_slope(p, w=1.0):
    """feet (and knees, half as much) set down on the slope instead of on the level"""
    q = dict(p)
    for k, m in (('lf', 1), ('rf', 1), ('lk', .5), ('rk', .5)):
        q[k] = (p[k][0], p[k][1] + SL * p[k][0] * m * w)
    return q


def push_at(X, dd, s, y0):
    """a figure rolling the ball dd px across (at scale 1) that touches the track y0 + SL·x at X, both drawn at
    scale s: (how far its pose is from PUSH_LO to PUSH_HI, x of its feet); the hands meet the ball at its middle when
    they can, on top of a small one, at the chest on a big one"""
    r = dd * s / 2
    cx, cy = X + r * SN, y0 + SL * X - r * CS
    xf, k = X - r - 60 * s, 0.0
    for _ in range(3):
        h = A.clamp(y0 + SL * xf - cy, LO_H * s, HI_H * s)
        k = (h / s - LO_H) / (HI_H - LO_H)
        hx = A.lerp(PUSH_LO['rh'][0], PUSH_HI['rh'][0], k) * s - 3 * s
        c0 = y0 + SL * (cx - hx) - h - cy          # the hand at (xf + hx, y0 + SL·xf − h), on the uphill side
        a2, b = 1 + SL * SL, 2 * SL * c0
        disc = b * b - 4 * a2 * (c0 * c0 - r * r)
        u = (-b - math.sqrt(disc)) / (2 * a2) if disc > 0 else -b / (2 * a2)
        xf = u - hx + cx
    return k, xf


def push_pose(k, phase):
    p = mixp(PUSH_LO, PUSH_HI, k)
    return mixp(p, stride(p), .5 - .5 * math.cos(math.pi * phase))


def pack_pose(t):
    """crouching, patting a new ball together"""
    w = 5 * math.sin(t * 22)
    p = dict(PACK)
    p['lh'] = (PACK['lh'][0], PACK['lh'][1] + w)
    p['rh'] = (PACK['rh'][0], PACK['rh'][1] - w)
    return p


def turned(rolled, v, s):
    """how far a ball has turned after rolling `rolled` years at v px a year, growing as it goes"""
    return 2 * v / (D0 * s) * (1 - GROW ** -rolled) / math.log(GROW)


def melt(f):
    return 1 - (1 - KEEP) * A.ease(A.seg(f, *THAW))


# ---------- the Patient: one ball, rolled every year; he waits the thaw out ----------
def p_rolled(f):
    return yt(f) - (yt(A.clamp(f, P_STOP, P_GO)) - yt(P_STOP))


def p_ball(f):
    """the Patient's ball: (where it touches the snow, diameter, turn)"""
    r = p_rolled(f)
    return PX0 + VP * r, D0 * GROW ** r * melt(f), turned(r, VP, NS)


X_THAW = PX0 + VP * p_rolled(P_STOP)


def p_was(x):
    """the size of the Patient's ball when it rolled past x: its furrow"""
    return D0 * GROW ** ((x - PX0) / VP) * (KEEP if x > X_THAW + .5 else 1)


def pat(f, q):
    """the Patient: (feet x, pose)"""
    x, dd, _ = p_ball(f)
    k, xf = push_at(x, dd, NS, NEAR0)
    p = push_pose(k, x / (32 * NS))
    if P_STOP <= f < P_GO + 8:
        xs, ds, _ = p_ball(P_STOP)
        ks, xfs = push_at(xs, ds, NS, NEAR0)
        a = A.seg(f, P_STOP, P_STOP + 8) * (1 - A.seg(f, P_GO - 4, P_GO + 6))
        xf = A.lerp(xfs, xf, A.seg(f, P_GO - 4, P_GO + 6))
        p = A.pose(p if f >= P_GO else push_pose(ks, xs / (32 * NS)), WAIT, a)
    if q > 0:
        p = A.pose(A.pose(p, 'stand', A.seg(q, 0, .06)), 'win', A.seg(q, .05, .2))
    return xf, p


# ---------- the Impatient: a new ball whenever the old one seems too slow ----------
RESTARTS = (  # he stops; hops over the ball he leaves; packs a new one; rolls it
    dict(stop=F(5, .05), hop=(F(5, .5), F(5, .68)), make=(F(5, .7), F(5, .86)), go=F(5, .93), say='slow'),
    dict(stop=F(11, .04), hop=(F(11, .74), F(11, .9)), make=(F(11, .92), F(12, .25)), go=F(12, .35), say='melt'),
    dict(stop=F(16, .05), hop=(F(16, .45), F(16, .62)), make=(F(16, .64), F(16, .8)), go=F(16, .88), say='again'),
)
IX0 = 108.0                             # where his first ball touches the snow


def _plan():
    """his balls: (frame it starts rolling, frame it stops, where it touches the snow then); where he stops and
    where he lands after each hop"""
    att, lands, go, x0 = [], [], INTRO, IX0
    ahead = 500.0 - push_at(500.0, D0, SF, FAR0)[1]       # a new ball, ahead of his feet
    for k in range(4):
        stop = RESTARTS[k]['stop'] if k < 3 else YEARS_END
        att.append((go, stop, x0))
        if k == 3:
            break
        r = yt(stop) - yt(go)
        xe, de = x0 + VI * r, D0 * GROW ** r
        x_stop = push_at(xe, de, SF, FAR0)[1]
        rr = de * (KEEP if k == 1 else 1) * SF / 2
        land = xe + rr * (1 + SN) + 36 * SF             # his back foot clears the ball he leaves
        lands.append((x_stop, land))
        x0, go = land + ahead, RESTARTS[k]['go']
    return att, lands


ATT, LANDS = _plan()


def i_ball(k, f):
    """his k-th ball at frame f: (where it touches the snow, diameter, turn); diameter 0 before he packs it"""
    go, stop, x0 = ATT[k]
    r = yt(A.clamp(f, go, stop)) - yt(go)
    dd = D0 * GROW ** r
    if k == 1:
        dd *= melt(f)                   # the thaw catches his second ball
    if k > 0:
        m0, m1 = RESTARTS[k - 1]['make']
        dd *= A.lerp(.25, 1, A.eout(A.seg(f, m0, m1))) if f >= m0 else 0
    return x0 + VI * r, dd, turned(r, VI, SF)


def i_now(f):
    """the ball he is working on"""
    return sum(1 for R in RESTARTS if f >= R['make'][0])


def i_was(k):
    x0 = ATT[k][2]
    return lambda x: D0 * GROW ** ((x - x0) / VI)


def imp(f, t):
    """the Impatient: (feet x, lift, pose)"""
    for j, R in enumerate(RESTARTS):
        if R['stop'] <= f < R['go']:
            x_stop, land = LANDS[j]
            xe, de, _ = i_ball(j, R['stop'])
            p0 = push_pose(push_at(xe, de, SF, FAR0)[0], xe / (30 * SF))
            h0, h1 = R['hop']
            m0, m1 = R['make']
            if f < h0:
                p = A.pose(p0, WORRY if R['say'] == 'melt' else SHRUG, A.seg(f, R['stop'], R['stop'] + 6))
                if R['say'] == 'melt':
                    p = A.pose(p, 'slump', A.seg(f, F(11, .56), F(11, .64)))
                return x_stop, 0.0, A.pose(p, 'crouch', A.seg(f, h0 - 6, h0))
            if f < h1:
                v = A.seg(f, h0, h1)
                p = (A.pose('crouch', 'air', v / .3) if v < .3 else
                     A.pose('air', 'crouch', (v - .7) / .3) if v > .7 else A.POSE['air'])
                return A.lerp(x_stop, land, A.ease(v)), 84 * SF * math.sin(math.pi * v), p
            if f < m1:
                return land, 0.0, A.pose('crouch', pack_pose(t), A.seg(f, h1, h1 + 4))
            x1 = ATT[j + 1][2]
            return land, 0.0, A.pose(pack_pose(t), push_pose(push_at(x1, D0, SF, FAR0)[0], x1 / (30 * SF)),
                                     A.seg(f, m1, R['go']))
    k = i_now(f)
    x, dd, _ = i_ball(k, f)
    kk, xf = push_at(x, dd, SF, FAR0)
    return xf, 0.0, push_pose(kk, x / (30 * SF))


# ---------- drawing: mountains, snow, balls, furrows ----------
def snowball(ctx, X, yg, dd, ang, s=1.0, alpha=1.0, glow=0.0, warm=0.0):
    """a snowball dd px across (at scale 1) resting on the slope at (X, yg), turned by ang as it rolls"""
    r = dd * s / 2
    if r < .8 or alpha <= 0:
        return
    x, cy = X + r * SN, yg - r * CS
    ctx.save()
    ctx.translate(X + r * .3, yg + 1)
    ctx.rotate(math.atan(SL))
    ctx.scale(1, .2)
    ctx.arc(0, 0, r * 1.1, 0, A.TAU)
    ctx.restore()
    ctx.set_source_rgba(*A.rgb('#0c0f17', .4 * alpha))
    ctx.fill()
    if glow > 0:
        g = cairo.RadialGradient(x, cy, r * .7, x, cy, r * 1.8)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .42 * glow * alpha))
        g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(g)
        ctx.arc(x, cy, r * 1.8, 0, A.TAU)
        ctx.fill()
    lit, mid, shade = '#F3EFE6', '#C6CCD9', '#737E98'
    if warm > 0:
        lit, mid, shade = A.mix(lit, '#FCE4C4', warm), A.mix(mid, '#DCC8C0', warm * .7), A.mix(shade, '#86778A', warm * .6)
    g = cairo.RadialGradient(x - r * .38, cy - r * .42, r * .08, x - r * .1, cy - r * .1, r * 1.12)
    g.add_color_stop_rgba(0, *A.rgb(lit, alpha))
    g.add_color_stop_rgba(.5, *A.rgb(mid, alpha))
    g.add_color_stop_rgba(1, *A.rgb(shade, alpha))
    ctx.arc(x, cy, r, 0, A.TAU)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.INK, .85 * alpha))
    ctx.set_line_width(max(1.4, min(3.2, r * .1)))
    ctx.stroke()
    if r < 7:
        return
    ctx.save()                          # packed seams and lumps, turning as it rolls
    ctx.arc(x, cy, r - 1.5, 0, A.TAU)
    ctx.clip()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(max(1.0, r * .045))
    ctx.set_source_rgba(*A.rgb('#8A94AB', .6 * alpha))
    for k in range(3):
        a0 = ang + k * 2.09
        ctx.new_sub_path()
        ctx.arc(x, cy, r * (.5 + .14 * k), a0, a0 + 1.1)
    ctx.stroke()
    for k in range(5):
        a0 = ang + k * 1.26 + .4
        rr = r * (.25 + .13 * k)
        ctx.arc(x + rr * math.cos(a0), cy + rr * math.sin(a0), max(.9, r * .05), 0, A.TAU)
        ctx.set_source_rgba(1, 1, 1, .5 * alpha)
        ctx.fill()
    ctx.restore()


def ball_top(X, yg, dd, s):
    """the centre and the radius of a ball on the slope"""
    r = dd * s / 2
    return X + r * SN, yg - r * CS, r


def furrow(ctx, xa, xb, was, yfun, s, alpha=1.0):
    """the furrow a ball leaves in the snow from xa to xb, as wide as the ball was where it passed"""
    if xb - xa < 1 or alpha <= 0:
        return
    n = max(2, int((xb - xa) / 6))
    xs = [xa + (xb - xa) * i / n for i in range(n + 1)]
    tip = was(xb) * s * .3                              # under the ball it closes up
    hs = [was(x) * s * TRACK / 2 * math.sqrt(A.clamp((xb - x) / tip)) if tip > 0 else 0 for x in xs]
    ctx.move_to(xs[0], yfun(xs[0]) - hs[0])
    for x, h in zip(xs[1:], hs[1:]):
        ctx.line_to(x, yfun(x) - h)
    for x, h in zip(reversed(xs), reversed(hs)):
        ctx.line_to(x, yfun(x) + h)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(FURROW, .8 * alpha))
    ctx.fill()
    for sgn, a in ((1, .4), (-1, .22)):                 # the snow pushed up along its edges
        ctx.move_to(xs[0], yfun(xs[0]) + sgn * (hs[0] + 1.5))
        for x, h in zip(xs[1:], hs[1:]):
            ctx.line_to(x, yfun(x) + sgn * (h + 1.5))
        ctx.set_source_rgba(*A.rgb('#9AA3B9', a * alpha))
        ctx.set_line_width(2)
        ctx.stroke()


def drips(ctx, cx, cy, r, t, a):
    """a ball melting: water running off it"""
    if a <= 0 or r < 4:
        return
    for k in range(3):
        w = (t * 1.8 + k / 3) % 1
        A.drop(ctx, cx + (-.6 + .6 * k) * r, cy + r * .55 + w * 26, max(3.0, r * .07), a * (1 - w) * .9)


RIDGE = ((-40, 884), (70, 776), (150, 830), (262, 716), (362, 802), (470, 750), (562, 816), (690, 726), (800, 802),
         (930, 744), (1040, 808), (1120, 772))


def mountains(ctx, dawn):
    """snowy mountains far off, behind the hills"""
    ctx.move_to(-40, HOR + 60)
    for x, y in RIDGE:
        ctx.line_to(x, y)
    ctx.line_to(1120, HOR + 60)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.mix('#212433', '#2c2533', dawn), .96))
    ctx.fill()
    cap = A.mix('#5C6582', '#C49A92', dawn)
    for i in range(1, len(RIDGE) - 1):
        (x0, y0), (x1, y1), (x2, y2) = RIDGE[i - 1], RIDGE[i], RIDGE[i + 1]
        if not (y1 < y0 and y1 < y2):
            continue
        dl, dr = 30 / (y0 - y1) + .12, 30 / (y2 - y1) + .12
        lx, ly = A.lerp(x1, x0, dl), A.lerp(y1, y0, dl)
        rx, ry = A.lerp(x1, x2, dr), A.lerp(y1, y2, dr)
        ctx.move_to(x1, y1)
        ctx.line_to(lx, ly)
        for j in range(1, 4):                            # the snow line, jagged
            v = j / 4
            ctx.line_to(A.lerp(lx, rx, v), A.lerp(ly, ry, v) + (-9 if j % 2 else 6))
        ctx.line_to(rx, ry)
        ctx.close_path()
        ctx.set_source_rgba(*A.rgb(cap, .55))
        ctx.fill()


def ground(ctx, dawn, st):
    mountains(ctx, dawn)
    A.hills(ctx, HOR, '#221d24', seed=11, amp=44, alpha=.95)
    for x, h in ((600, 112), (636, 80), (972, 136), (1010, 96)):
        A.cypress(ctx, x, HOR + 4, h)
    top, bot = SNOW_TOP, SNOW_BOT
    if dawn > 0:
        top, bot = A.mix(top, '#463F4E', dawn), A.mix(bot, '#4E4653', dawn)
    if st > 0:
        top, bot = A.mix(top, '#262B38', .5 * st), A.mix(bot, '#2E3444', .5 * st)
    ctx.move_to(-10, crest(-10))
    for x in range(0, A.W + 41, 20):
        ctx.line_to(x, crest(x))
    ctx.line_to(A.W + 10, EDGE + 40)
    ctx.line_to(-10, EDGE + 40)
    ctx.close_path()
    g = cairo.LinearGradient(0, CREST0, 0, EDGE)
    g.add_color_stop_rgba(0, *A.rgb(top))
    g.add_color_stop_rgba(1, *A.rgb(bot))
    ctx.set_source(g)
    ctx.fill()
    ctx.move_to(-10, crest(-10))                          # moonlight along the crest
    for x in range(0, A.W + 41, 20):
        ctx.line_to(x, crest(x))
    ctx.set_source_rgba(*A.rgb(A.mix('#9AA3BA', A.GLOW, dawn * .6), .4))
    ctx.set_line_width(2)
    ctx.stroke()
    for x, y, w in ((170, 1180, 300), (640, 1260, 320), (330, 1560, 340), (900, 1592, 240)):
        g = cairo.RadialGradient(x, y, 4, x, y, w)          # soft drifts, a little lighter
        g.add_color_stop_rgba(0, *A.rgb('#58627C', .24))
        g.add_color_stop_rgba(1, *A.rgb('#58627C', 0))
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(math.atan(SL))
        ctx.scale(1, .16)
        ctx.translate(-x, -y)
        ctx.arc(x, y, w, 0, A.TAU)
        ctx.set_source(g)
        ctx.fill()
        ctx.restore()
    g = cairo.LinearGradient(0, EDGE - 28, 0, EDGE + 24)  # the snow gives way to the dark ground
    g.add_color_stop_rgba(0, *A.rgb(A.BG, 0))
    g.add_color_stop_rgba(1, *A.rgb(A.BG, 1))
    ctx.rectangle(0, EDGE - 28, A.W, A.H - EDGE + 28)
    ctx.set_source(g)
    ctx.fill()


def glints(ctx, t, a):
    """the snow glittering under the moon"""
    if a <= 0:
        return
    rnd = random.Random(44)
    for _ in range(50):
        x = rnd.uniform(14, A.W - 14)
        y = rnd.uniform(crest(x) + 16, EDGE - 34)
        v = .5 + .5 * math.sin(t * 1.9 + rnd.uniform(0, A.TAU))
        if v > .6:
            A.sparkle(ctx, x, y, 2.5 + 7 * (v - .6), a * (v - .45), color='#E4EAFF')


def snowfall(ctx, t, a):
    if a <= 0:
        return
    rnd = random.Random(31)
    for _ in range(90):
        x0, ph, sp, r = rnd.uniform(0, A.W), rnd.random(), rnd.uniform(28, 60), rnd.uniform(1.3, 3.3)
        y = (ph * 1640 + t * sp) % 1640
        x = (x0 + 22 * math.sin(t * .7 + ph * 9)) % A.W
        ctx.arc(x, y, r, 0, A.TAU)
        ctx.set_source_rgba(.95, .96, 1, a * (.25 + .45 * (r - 1.3) / 2))
        ctx.fill()


def thaw(f):
    """how much of the thaw is in the frame"""
    return A.ease(A.seg(f, F(11, 0), F(11, .12))) * (1 - A.ease(A.seg(f, F(11, .7), F(11, .86))))


def rainfall(ctx, t, a):
    if a <= 0:
        return
    rnd = random.Random(17)
    ctx.set_line_width(2.2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(160):
        x0, ph, sp = rnd.uniform(-40, A.W + 40), rnd.random(), rnd.uniform(.9, 1.3)
        u = (t * 1.5 * sp + ph) % 1
        y = 740 + u * 900
        if y > EDGE:
            continue
        x = x0 - u * 40
        ctx.move_to(x, y)
        ctx.line_to(x - 4, y + 24)
        ctx.set_source_rgba(*A.rgb('#C9D3EA', a * .55 * (1 - .5 * u)))
        ctx.stroke()


def clouds(ctx, t, a):
    if a <= 0:
        return
    for k, (x, y, s) in enumerate(((150, 708, 1.5), (430, 676, 1.9), (730, 700, 1.6), (980, 720, 1.4))):
        A.cloud(ctx, x - 120 * (1 - a), y + 4 * math.sin(t * 1.3 + k), s, a * .95, col=A.mix('#4a4f63', '#30333f', .5))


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


def counter(ctx, d, a=1.0):
    if a <= 0 or d < 1:
        return
    dd = min(d, 20)
    lw = A.measure(ctx, W.year, 40, A.TITLE, 6)
    nw = A.measure(ctx, f' {dd}', 60, A.SERIF_B)
    sw = A.measure(ctx, ' / 20', 38, A.SERIF_B)
    x0 = 540 - (lw + nw + sw) / 2
    A.text(ctx, W.year, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a, track=6)
    A.text(ctx, f' {dd}', x0 + lw, 428, 60, A.IVORY, align='left', family=A.SERIF_B, alpha=a)
    A.text(ctx, ' / 20', x0 + lw + nw, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * dd / 20, 5)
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


IMP_SAYS = ((F(5, .05), F(6, .3), 'slow'), (F(11, .1), F(11, .6), 'melt'), (F(16, .04), F(17, .4), 'again'))
PAT_SAYS = ((F(6, .3), F(8, .5), 'steady'), (F(11, .2), F(11, .78), 'wait'))
PILL = (F(17, .5), F(19, .9))


# ---------- a frame ----------
NIGHT, DAWN = A.sky('night', seed=8), A.sky('dawn', seed=8, moon=False)


def frame(ctx, i, f):
    t = f / A.FPS
    d, u = year_at(f)
    end = d == 21
    q = u if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    st = thaw(f)
    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(yt(f), 13, 20)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=30, ymax=.4)
    if st > 0:
        ctx.rectangle(0, 0, A.W, A.H)
        ctx.set_source_rgba(.02, .03, .06, .35 * st)
        ctx.fill()
    ground(ctx, dawn, st)
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)
    clouds(ctx, t, st)
    melting = A.seg(f, *THAW) * (1 - A.seg(f, THAW[1], THAW[1] + 6)) if THAW[0] <= f < THAW[1] + 6 else 0

    # the far track: the Impatient's balls, the ones he left and the one he rolls
    k_now = i_now(f)
    for k in range(k_now + 1):
        x, dd, ang = i_ball(k, f)
        if dd > 0:
            furrow(ctx, ATT[k][2], x, i_was(k), far, SF, dim)
    for k in range(k_now + 1):
        x, dd, ang = i_ball(k, f)
        snowball(ctx, x, far(x), dd, ang, SF, dim * (.85 if k < k_now else 1), warm=dawn * .5)
        if k == 1 and melting:
            drips(ctx, *ball_top(x, far(x), dd, SF), t, melting * dim)
    ix, lift, ip = imp(f, t)
    if end:
        ip = A.pose(ip, 'stand', A.seg(q, 0, .1))
    PI = A.figure(ctx, ix, far(ix) - lift, on_slope(ip, 1 - A.clamp(lift / 12)), A.TERRA, s=SF, alpha=dim)

    # the near track: the Patient's one ball
    px, pd, pang = p_ball(f)
    furrow(ctx, PX0, px, p_was, near, NS)
    glow = (.7 + .3 * math.sin(t * 4)) * A.seg(q, .02, .2) if end else 0
    snowball(ctx, px, near(px), pd, pang, NS, glow=glow, warm=dawn * .5)
    bx, by, br = ball_top(px, near(px), pd, NS)
    if melting:
        drips(ctx, bx, by, br, t + .3, melting)
    fx, fp = pat(f, q)
    PP = A.figure(ctx, fx, near(fx), on_slope(fp), A.BRONZE, s=NS, glow=glow, wreath=A.seg(q, .14, .3) if end else 0)

    glints(ctx, t, 1 - st)
    rainfall(ctx, t, st)
    snowfall(ctx, t, 1 - st)
    if end:
        for k in range(10):
            ang = k * .63 + t * 1.6
            r = br * 1.18 + 16 * math.sin(t * 3 + k)
            A.sparkle(ctx, bx + r * math.cos(ang), by + r * .8 * math.sin(ang), 9 + 5 * math.sin(t * 6 + k), .8)

    # what they say
    hx, hy = PI['head']
    for f0, f1, key in IMP_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx + 6, hy - 40 * SF, 28, alpha=a)
    hx, hy = PP['head']
    for f0, f1, key in PAT_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            A.bubble(ctx, getattr(W, key), hx + 4, hy - 40 * NS, 28, alpha=a)
    a = said(f, *PILL)
    if a > 0:
        A.pill(ctx, W.gaining, bx - br * .2, by - br - 42, 28, alpha=A.clamp(A.eback(A.seg(f, PILL[0], PILL[0] + 8)) * a))

    # the words
    if d == 0:
        a = A.eout(A.seg(u, 0, .45))
        title(ctx, a, (1 - a) * -40)
    elif not end:
        title(ctx, 1)
        counter(ctx, d, A.seg(f, START[1], START[1] + 6))
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (i_ball(k_now, f)[1] * CM, pd * CM), (dim, 1.0))


def events():
    ev = []
    for d in range(1, 21):
        if d != 11:
            ev.append((F(d, .45) / A.FPS, 'pop'))
    for f0, f1, key in IMP_SAYS + PAT_SAYS:
        ev.append((f0 / A.FPS, 'tick'))
    for R in RESTARTS:
        ev.append((R['hop'][0] / A.FPS, 'tick'))
        ev.append(((R['make'][0] + 3) / A.FPS, 'tick'))
    ev.append((F(11, .02) / A.FPS, 'thud'))     # the thaw comes
    ev.append((F(11, .5) / A.FPS, 'thud'))      # he gives his ball up
    ev.append((P_GO / A.FPS, 'bell'))           # the Patient rolls on
    ev.append((PILL[0] / A.FPS, 'bell'))
    ev.append((YEARS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (YEARS_END - INTRO, frame), (OUTRO, frame)]

STILLS = (('intro', 40), ('y3', int(F(3, .5))), ('y5a', int(F(5, .3))), ('y5b', int(F(5, .55))), ('y6', int(F(6, .9))),
          ('y11a', int(F(11, .4))), ('y11b', int(F(11, .82))), ('y12', int(F(12, .1))), ('y16', int(F(16, .3))),
          ('y18', int(F(18, .5))), ('y20', int(F(20, .6))), ('end', YEARS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=int(F(16, .3)))
