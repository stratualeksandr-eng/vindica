"""Притча дня № 8 — «Сколько недель в жизни?»

Two lives under the app's night sky. Above each of the two floats a stone stele with a grid carved in it: 52 weeks
across, 80 years down, 4160 cells, ten years to a band. A gold point, the present week, runs through both grids at
the same pace, and the counter above counts the weeks out of 4160. In childhood both grids fill with the same soft
colours while the two children hop and grow. At eighteen Later (lapis) sits down on a stone drum, and from then on
every week he passes flares up and goes out grey. Life offers both the same gifts, gold words in the air: «море»,
«друзья», «книги», «сад». Now (bronze) takes each one; it flies into the present week and his grid fills with its
colour, and all along a stream of gold motes rises from him into the year he is living. Later waves each gift off
(«потом…», «потом!», «и это — потом»): it flies into his future, far down his grid, and glows there. He calls «куда
спешишь?», and Now answers «я не спешу — я живу». At week 2080 the turn: a bell, a gold line across both grids at
forty, ПОЛОВИНА. Later jumps up with his hands at his head («уже половина?!»), Now opens his arms («ещё половина!»);
Later sits down again («ладно… потом») and pushes his plans further down; the garden goes to the bottom row («на
пенсии…»). Then the years fly and the hair of both goes grey. The present comes down Later's grid and pushes his plans
ahead of it until they fall off the bottom one by one, the first dream, the sea, last, into a grey heap at his feet
(«а жить — когда?»). After week 4160 Now's grid shines, he gets a laurel wreath and the night turns to dawn. The
numbers under the names are the weeks each one lived. The tablet: MEMENTO MORI, «Жизнь не коротка. / Мы делаем её
такой.»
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
    ru=dict(t1='СКОЛЬКО НЕДЕЛЬ', t2='В ЖИЗНИ?', week='НЕДЕЛЯ', half='ПОЛОВИНА',
            later='ПОТОМ', now='СЕЙЧАС',
            sea='море', friends='друзья', books='книги', garden='сад',
            l1='потом…', rush='куда спешишь?', l2='потом!', l3='и это — потом', gone='уже половина?!',
            okay='ладно… потом', pension='на пенсии…', when='а жить — когда?',
            live='я не спешу — я живу', togo='ещё половина!',
            latx='Помни о смерти', m1='Жизнь не коротка.', m2='Мы делаем её такой.'),
    ro=dict(t1='CÂTE SĂPTĂMÂNI', t2='ARE O VIAȚĂ?', week='SĂPTĂMÂNA', half='JUMĂTATE',
            later='MAI TÂRZIU', now='ACUM',
            sea='marea', friends='prietenii', books='cărțile', garden='grădina',
            l1='mai târziu…', rush='unde te grăbești?', l2='mai târziu!', l3='și asta — mai târziu',
            gone='deja jumătate?!', okay='bine… mai târziu', pension='la pensie…', when='și când să trăiesc?',
            live='nu mă grăbesc — trăiesc', togo='încă o jumătate!',
            latx='Amintește-ți că ești muritor', m1='Viața nu e scurtă.', m2='Noi o scurtăm.'),
    en=dict(t1='HOW MANY WEEKS', t2='IN A LIFE?', week='WEEK', half='HALFWAY',
            later='LATER', now='NOW',
            sea='the sea', friends='friends', books='books', garden='a garden',
            l1='later…', rush='what’s the rush?', l2='later!', l3='that too — later', gone='half gone?!',
            okay='oh well… later', pension='when I retire…', when='so when do I live?',
            live='not rushing — living', togo='half to go!',
            latx='Remember that you will die', m1='Life isn’t short.', m2='We cut it short.'),
)
LAT = 'MEMENTO MORI'

# ---------- the place ----------
G = 1606                                   # the ground
S, KID = 1.3, .78                          # the figures' scale grown up, and as children
LX, NX = 262, 810                          # Later sits on a stone drum, Now stands (x of the feet)
SEAT_W, SEAT_H = 124, 48 * S               # the drum: sitting on it, Later's feet just reach the ground
LY = G - 22 * S                            # where the sitting pose puts Later's feet
HEROES = ((270, 'later', A.BLUE), (810, 'now', A.BRONZE))   # the names below
COLS, ROWS = 52, 80                        # a life: weeks across, years down
WEEKS = COLS * ROWS                        # 4160
CHILD = 18 * COLS                          # the weeks of childhood, the same for both
P, CS = 7, 5                               # a cell: its pitch and its size
GW = (COLS - 1) * P + CS                   # 362: a grid's width
GH = (ROWS - 1) * P + CS + 7 * 3           # 579: its height, with a little more room after every ten years
GY = 656                                   # the top of both grids
GX = (270 - GW // 2, 810 - GW // 2)        # the left edge of Later's grid and of Now's
MG, PED = 20, 36                           # the stone round a grid; the height of the pediment over it
SY0, SY1 = GY - MG, GY + GH + MG           # the body of a stele: 636 … 1255; its pediment goes up to 600

# ---------- time: the weeks gone by, fast in childhood, slow at eighteen and at the half, fast in old age ----------
INTRO, OUTRO = 48, 126
KEYS = ((12, 0.0), (66, 936.0), (96, 1000.0), (300, 2080.0), (348, 2080.0), (426, 2600.0), (452, 3016.0),
        (470, 3328.0), (488, 3640.0), (506, 3952.0), (522, 4160.0))
STORY_END = KEYS[-1][0]
TOTAL = STORY_END + OUTRO
TURN, RESUME = 300, 348                    # the present stops at week 2080, then goes on
SIT0, SIT1 = 66, 76                        # at eighteen Later sits down
PUSH0, PUSH1 = 362, 380                    # «ладно… потом»: he pushes his plans further down
FALL_T = 20                                # frames a plan takes to fall from his grid onto the heap

# the gifts of life: key, when it appears, where Later's plan sits in his grid (x off the middle, row)
ITEMS = (('sea', 78, -70, 44), ('friends', 200, 62, 50), ('books', 248, -36, 56), ('garden', 394, 48, 78))
ITEM_COL = dict(sea=A.LAPIS, friends=A.TERRA, books=A.MARBLE, garden=A.GLOW)
OFFER_L, OFFER_N = (452, 1446), (668, 1424)    # where a gift appears in front of each
L_SAYS = ((86, 126, 'l1'), (130, 172, 'rush'), (208, 244, 'l2'), (256, 292, 'l3'), (304, 344, 'gone'),
          (352, 392, 'okay'), (402, 440, 'pension'), (508, 562, 'when'))
N_SAYS = ((156, 200, 'live'), (316, 356, 'togo'))
NIGHT, DAWN = A.sky('night', seed=5), A.sky('dawn', seed=5, moon=False)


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


def week(f):
    """the weeks gone by at frame f, a float: 0 before the story, 4160 from its end on"""
    if f <= KEYS[0][0]:
        return 0.0
    if f >= STORY_END:
        return float(WEEKS)
    for i in range(len(KEYS) - 1):
        (x0, y0), (x1, y1) = KEYS[i], KEYS[i + 1]
        if f < x1:
            h = x1 - x0
            s = (f - x0) / h
            return ((2 * s ** 3 - 3 * s * s + 1) * y0 + (s ** 3 - 2 * s * s + s) * h * SLOPES[i]
                    + (3 * s * s - 2 * s ** 3) * y1 + (s ** 3 - s * s) * h * SLOPES[i + 1])


def first_frame(w):
    """the first frame at which the present has reached week w"""
    for f in range(TOTAL):
        if week(f) >= w - 1e-6:
            return f
    return STORY_END


def env(f, a, b, ramp):
    """0 before a - ramp, 1 from a to b, 0 again after b + ramp"""
    return A.seg(f, a - ramp, a) * (1 - A.seg(f, b, b + ramp))


def said(f, f0, f1):
    return A.seg(f, f0, f0 + 5) * (1 - A.seg(f, f1 - 5, f1))


def bez(p0, p1, p2, u):
    return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])


# ---------- the grid ----------
def row_y(r):
    """the top of row r (a year)"""
    return GY + r * P + (r // 10) * 3


def word_y(r):
    """the middle of a row r that may be fractional, for the words that slide down a grid"""
    return GY + r * P + 3 * min(7.0, r / 10) + CS / 2


def cell_xy(k, w):
    """the top-left of week w in Later's grid (k = 0) or Now's (k = 1)"""
    w = min(int(w), WEEKS - 1)
    return GX[k] + (w % COLS) * P, row_y(w // COLS)


CHILD_COLS = tuple(A.mix(c, A.MARBLE, .25) for c in (A.GLOW, A.LAPIS, A.TERRA, A.GOLD, A.MARBLE, A.GLOW, A.LAPIS))
LIFE = (A.GOLD, A.GOLD, A.GOLD, A.BRONZE, A.BRONZE, A.GLOW, A.GLOW, A.TERRA, A.LAPIS, A.MARBLE)
ASH = '#5f5850'
FUT, FUT_EDGE = '#14110e', '#3b342c'


def _colours():
    """what every week becomes: childhood the same for both; then Now's weeks take the colours of life (most of all
    the colour of a gift for a year and a half after he takes it), Later's go out grey"""
    rnd = random.Random(8)
    now, later = [], []
    gifts = [(int(week(a + 24)), ITEM_COL[k]) for k, a, _, _ in ITEMS]
    for w in range(WEEKS):
        if w < CHILD:
            c = A.mix(rnd.choice(CHILD_COLS), A.BG, rnd.uniform(0, .18))
            now.append(c)
            later.append(c)
            continue
        c = rnd.choice(LIFE)
        for w0, ic in gifts:
            if w0 <= w < w0 + 90 and rnd.random() < .62:
                c = ic
        now.append(A.mix(c, A.BG, rnd.uniform(0, .2)))
        later.append(A.mix(ASH, A.BG if rnd.random() < .5 else A.MUTED, rnd.uniform(0, .18)))
    return now, later


NOW_COL, LATER_COL = _colours()
COLOURS = (LATER_COL, NOW_COL)
BOX_X = tuple(GX[k] - MG - 12 for k in (0, 1))   # the surfaces a stele and its lived cells are drawn on
BOX_Y = SY0 - PED - 10
BOX_W, BOX_H = GW + 2 * MG + 24, SY1 + 16 - BOX_Y


def _stele(k):
    """a stele: dark stone with a gold rule, a low pediment, and the 4160 cells carved in it, none lived yet"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, BOX_W, BOX_H)
    ctx = cairo.Context(s)
    ctx.translate(-BOX_X[k], -BOX_Y)
    x0, x1 = GX[k] - MG, GX[k] + GW + MG
    cx = (x0 + x1) / 2
    A.rrect(ctx, x0 + 3, SY0 + 8, x1 - x0, SY1 - SY0, 6)
    ctx.set_source_rgba(0, 0, 0, .35)
    ctx.fill()
    stone = cairo.LinearGradient(0, SY0 - PED, 0, SY1)
    stone.add_color_stop_rgba(0, *A.rgb(A.mix(A.S2, A.SKY2, .25)))
    stone.add_color_stop_rgba(1, *A.rgb(A.mix(A.S1, A.BG, .3)))
    # the pediment
    ctx.move_to(x0 - 8, SY0)
    ctx.line_to(cx, SY0 - PED)
    ctx.line_to(x1 + 8, SY0)
    ctx.close_path()
    ctx.set_source(stone)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.GOLD, .55))
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.move_to(x0 + 30, SY0 - 7)
    ctx.line_to(cx, SY0 - PED + 11)
    ctx.line_to(x1 - 30, SY0 - 7)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb(A.GOLD, .25))
    ctx.set_line_width(1.2)
    ctx.stroke()
    ctx.arc(cx, SY0 - 15, 4.5, 0, A.TAU)
    ctx.set_source_rgba(*A.rgb(A.GOLD, .5))
    ctx.fill()
    # the body
    A.rrect(ctx, x0, SY0, x1 - x0, SY1 - SY0, 6)
    ctx.set_source(stone)
    ctx.fill_preserve()
    ctx.set_source_rgba(*A.rgb(A.GOLD, .55))
    ctx.set_line_width(2)
    ctx.stroke()
    A.rrect(ctx, x0 + 8, SY0 + 8, x1 - x0 - 16, SY1 - SY0 - 16, 4)
    ctx.set_source_rgba(*A.rgb(A.GOLD, .25))
    ctx.set_line_width(1.2)
    ctx.stroke()
    ctx.rectangle(x0 - 8, SY0 - 2, x1 - x0 + 16, 4)
    ctx.set_source_rgba(*A.rgb(A.GOLD, .5))
    ctx.fill()
    # the cells, carved and empty
    for w in range(WEEKS):
        x, y = cell_xy(k, w)
        ctx.rectangle(x, y, CS, CS)
    ctx.set_source_rgba(*A.rgb(FUT, .95))
    ctx.fill()
    for w in range(WEEKS):
        x, y = cell_xy(k, w)
        ctx.rectangle(x, y + CS - 1, CS, 1)
    ctx.set_source_rgba(*A.rgb(FUT_EDGE, .5))
    ctx.fill()
    return s


def _lived(k):
    """every cell of a grid as it is once lived, like the tesserae of a mosaic"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, BOX_W, BOX_H)
    ctx = cairo.Context(s)
    ctx.translate(-BOX_X[k], -BOX_Y)
    for w, c in enumerate(COLOURS[k]):
        x, y = cell_xy(k, w)
        ctx.rectangle(x, y, CS, CS)
        ctx.set_source_rgba(*A.rgb(c))
        ctx.fill()
        ctx.rectangle(x, y, CS, 1)
        ctx.set_source_rgba(*A.rgb(A.mix(c, '#ffffff', .22)))
        ctx.fill()
    return s


STELE = (_stele(0), _stele(1))
LIVED = (_lived(0), _lived(1))


def grid(ctx, k, w, alpha, t):
    """a stele with the weeks lived so far, the last ones still flaring, and the present week"""
    if alpha <= 0:
        return
    ctx.set_source_surface(STELE[k], BOX_X[k], BOX_Y)
    ctx.paint_with_alpha(alpha)
    n = int(w + 1e-6)
    if n > 0:
        r, c = divmod(n, COLS)
        ctx.save()
        ctx.new_path()
        if r > 0:
            ctx.rectangle(GX[k] - 1, GY - 1, GW + 2, row_y(r) - GY)
        if c > 0 and r < ROWS:
            ctx.rectangle(GX[k] - 1, row_y(r) - 1, c * P, CS + 2)
        ctx.clip()
        ctx.set_source_surface(LIVED[k], BOX_X[k], BOX_Y)
        ctx.paint_with_alpha(alpha)
        ctx.restore()
    # the trail: the weeks just gone flare up and settle, into colour or into ash
    for j in range(1, 15):
        m = n - j
        if m < 0:
            break
        hot = A.GLOW if (k == 1 or m < CHILD) else '#efe6d6'
        x, y = cell_xy(k, m)
        ctx.rectangle(x, y, CS, CS)
        ctx.set_source_rgba(*A.rgb(A.mix(COLOURS[k][m], hot, (1 - j / 15) ** 1.5), alpha))
        ctx.fill()
    if n < WEEKS:
        x, y = cell_xy(k, n)
        pulse = .8 + .2 * math.sin(t * 9)
        g = cairo.RadialGradient(x + CS / 2, y + CS / 2, 1, x + CS / 2, y + CS / 2, 20)
        g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .6 * pulse * alpha))
        g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
        ctx.set_source(g)
        ctx.arc(x + CS / 2, y + CS / 2, 20, 0, A.TAU)
        ctx.fill()
        ctx.rectangle(x - 1, y - 1, CS + 2, CS + 2)
        ctx.set_source_rgba(*A.rgb('#fff6e0', alpha))
        ctx.fill()


def ages(ctx, w, alpha, hl=0.0):
    """the ages between the two steles, at every ten years; the ones lived brighter; hl lights forty"""
    for k in range(1, 9):
        y = row_y(10 * k - 1) + CS + 1.5
        past = w >= 10 * k * COLS
        col, a = (A.IVORY, .85) if past else (A.MUTED, .6)
        if k == 4 and hl > 0:
            col, a = A.mix(col, A.GOLD, hl), max(a, hl)
        A.text(ctx, str(10 * k), 540, y + 10, 30, col, family=A.SERIF_B, alpha=a * alpha)


def half_line(ctx, f, alpha=1.0):
    """at the turn a gold line runs out across both grids at forty, and stays, fainter"""
    if f < TURN:
        return
    e = A.eout(A.seg(f, TURN, TURN + 12))
    a = (1 - .55 * A.seg(f, RESUME + 10, RESUME + 40)) * alpha
    y = row_y(39) + CS + 1.5
    half = (GX[1] + GW + 8 - (GX[0] - 8)) / 2
    for lw, la in ((7, .22), (2.2, .95)):
        ctx.set_source_rgba(*A.rgb(A.GLOW if lw > 3 else A.GOLD, la * a))
        ctx.set_line_width(lw)
        ctx.move_to(540 - half * e, y)
        ctx.line_to(540 + half * e, y)
        ctx.stroke()


def shine(ctx, t, q):
    """the end: the life Now lived glows, and sparks run over it"""
    gl = A.seg(q, .05, .3) * (.8 + .2 * math.sin(t * 3))
    if gl <= 0:
        return
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_ADD)
    cy = GY + GH / 2
    g = cairo.RadialGradient(810, cy, 30, 810, cy, 430)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .2 * gl))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, .04 * gl))
    ctx.rectangle(GX[1] - 4, GY - 4, GW + 8, GH + 8)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()
    rnd = random.Random(21)
    for j in range(16):
        x, y = GX[1] + rnd.uniform(10, GW - 10), GY + rnd.uniform(10, GH - 10)
        ph = rnd.uniform(0, A.TAU)
        A.sparkle(ctx, x, y, 7 + 4 * math.sin(t * 5 + ph), gl * max(0.0, math.sin(t * 2.6 + ph)))


# ---------- Later's plans: put off into his future, pushed ahead of the present, until they fall off ----------
def landed(key):
    a = next(it[1] for it in ITEMS if it[0] == key)
    return a + 30


def slot(key, f):
    """where Later last put a plan: the ones put off before the turn go 16 years further down at «ладно… потом»"""
    _, a, _, r = next(it for it in ITEMS if it[0] == key)
    return r + (16 * A.ease(A.seg(f, PUSH0, PUSH1)) if a < TURN else 0)


def _stack(f, fallen):
    """{key: row} of the plans in Later's grid at frame f: each at least 3 rows ahead of the present and 6 rows
    apart, the present pushing them down"""
    keys = sorted((k for k, *_ in ITEMS if landed(k) <= f and k not in fallen), key=lambda k: slot(k, f))
    c = week(f) / COLS
    out, prev = {}, None
    for k in keys:
        r = max(slot(k, f), c + 3)
        if prev is not None:
            r = max(r, prev + 6)
        out[k] = prev = r
    return out


def _falls():
    """the frame at which each plan is pushed past the last row and falls"""
    fall, gone = {}, set()
    for f in range(TOTAL):
        for k, r in _stack(f, gone).items():
            if r > ROWS - 1 and k not in gone:
                fall[k] = f
                gone.add(k)
    return fall


FALL = _falls()
FALL_ORDER = sorted(FALL, key=FALL.get)
PILE = ((454, G - 12, -.03), (442, G - 52, .04), (460, G - 92, -.02), (448, G - 132, .03))   # the heap, in falling order
ASH_WORD = '#bdb4a7'                       # the colour of a plan that fell


def plans(ctx, f, t, alpha):
    gone = {k for k in FALL if FALL[k] <= f}
    rows = _stack(f, gone)
    for key, a, dx, _ in ITEMS:
        word = getattr(W, key)
        x = 270 + dx
        if key in rows:
            y = word_y(rows[key])
            ww = A.measure(ctx, word, 30, A.SERIF_BI)
            g = cairo.RadialGradient(x, y, 4, x, y, ww * .6 + 16)
            g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .2 * alpha))
            g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
            ctx.set_source(g)
            ctx.arc(x, y, ww * .6 + 16, 0, A.TAU)
            ctx.fill()
            A.text(ctx, word, x, y + 10, 30, A.GOLD, family=A.SERIF_BI, alpha=alpha)
        elif key in gone:
            px, py, ang = PILE[FALL_ORDER.index(key)]
            v = (f - FALL[key]) / FALL_T
            if v < 1:
                u = A.ein(v) * .55 + v * .45
                y0 = word_y(ROWS - 1) + 10
                x, y = bez((x, y0), (x + 40, y0 + 30), (px, py), u)
                ang *= u
                col = A.mix(A.GOLD, ASH_WORD, u)
            else:
                x, y, col = px, py, ASH_WORD
            ctx.save()
            ctx.translate(x, y)
            ctx.rotate(ang)
            A.text(ctx, word, 0, 0, 30, col, family=A.SERIF_BI, alpha=alpha)
            ctx.restore()


# ---------- the gifts, and what each one does with them ----------
def glow_word(ctx, s, x, y, size, alpha):
    """a gift of life: a gold word in the air, softly lit"""
    if alpha <= 0:
        return
    w = A.measure(ctx, s, size, A.SERIF_BI)
    cy = y - size * .3
    g = cairo.RadialGradient(x, cy, 4, x, cy, w * .7 + 22)
    g.add_color_stop_rgba(0, *A.rgb(A.GLOW, .38 * alpha))
    g.add_color_stop_rgba(1, *A.rgb(A.GLOW, 0))
    ctx.set_source(g)
    ctx.arc(x, cy, w * .7 + 22, 0, A.TAU)
    ctx.fill()
    A.text(ctx, s, x, y, size, A.GLOW, family=A.SERIF_BI, alpha=alpha)


def present(f):
    """the middle of the present week in Now's grid"""
    x, y = cell_xy(1, week(f))
    return x + CS / 2, y + CS / 2


def gifts(ctx, f, t):
    for key, a, dx, _ in ITEMS:
        word = getattr(W, key)
        ap = A.eout(A.seg(f, a, a + 6))
        # Later's: it waits while he waves it off, then flies far down his grid
        if a <= f < a + 14:
            glow_word(ctx, word, OFFER_L[0], OFFER_L[1] + 14 * (1 - ap), 40, ap)
        elif a + 14 <= f < a + 30:
            u = A.ease((f - a - 14) / 16)
            tx, ty = 270 + dx, word_y(slot(key, a + 30))
            x, y = bez(OFFER_L, (OFFER_L[0] + 16, ty + 60), (tx, ty + 10), u)
            glow_word(ctx, word, x, y, A.lerp(40, 30, u), 1.0)
        # Now's: he takes it, and it flies into the week he is living
        if a <= f < a + 10:
            glow_word(ctx, word, OFFER_N[0], OFFER_N[1] + 14 * (1 - ap), 40, ap)
        elif a + 10 <= f < a + 24:
            u = A.ease((f - a - 10) / 14)
            tx, ty = present(f)
            x, y = bez(OFFER_N, (OFFER_N[0] + 30, ty + 160), (tx, ty + 8), u)
            glow_word(ctx, word, x, y, A.lerp(40, 26, u), 1 - A.seg(u, .8, 1))
        # it bursts into the colour of the year
        if a + 24 <= f < a + 40:
            v = (f - a - 24) / 16
            bx, by = present(a + 24)
            for j in range(10):
                ang = j * A.TAU / 10 + .3
                r = 8 + 50 * A.eout(v)
                A.sparkle(ctx, bx + r * math.cos(ang), by + r * math.sin(ang), 9 * (1 - v) + 2, 1 - v,
                          ITEM_COL[key] if j % 2 else A.GLOW)
        # and Later's lands in his future with a spark
        if a + 30 <= f < a + 40:
            v = (f - a - 30) / 10
            A.sparkle(ctx, 270 + dx, word_y(slot(key, a + 30)), 14 * (1 - v), 1 - v)


def motes(ctx, f, t, w):
    """the stream of gold motes that rises from Now into the year he is living"""
    a0 = A.seg(f, 72, 84) * (1 - A.seg(f, STORY_END - 6, STORY_END + 6))
    if a0 <= 0:
        return
    ty = row_y(min(ROWS - 1, int(w // COLS))) + CS / 2
    sx, sy = NX - 2, G - 116 * S
    for j in range(16):
        u = ((f - 72) / 28 + j / 16) % 1
        tx = GX[1] + 24 + ((j * 7) % 16) / 15 * (GW - 48)
        x, y = bez((sx, sy), (sx + (tx - sx) * .15, (sy + ty) / 2 + 60), (tx, ty), u)
        k = math.sin(math.pi * u)
        A.sparkle(ctx, x, y, 4 + 4.5 * k, a0 * .95 * k ** .7)


# ---------- the two ----------
# poses facing right (+x); flip turns them left
SITR = dict(head=(0, -112), neck=(0, -82), hip=(0, -26), le=(-22, -56), lh=(-24, -30), re=(22, -56), rh=(24, -30),
            lk=(-22, -14), lf=(-24, 22), rk=(22, -14), rf=(24, 22))
WAVE = dict(SITR, head=(-3, -112), re=(30, -78), rh=(48, -104))
BECKON = dict(SITR, head=(5, -112), neck=(2, -82), re=(34, -70), rh=(64, -78))
SLUMPS = dict(SITR, head=(9, -100), neck=(5, -73), le=(-16, -50), lh=(-14, -26), re=(20, -50), rh=(18, -26))
LOOKDOWN = dict(SLUMPS, head=(14, -98), neck=(7, -72))
SHOCK = dict(head=(0, -150), neck=(0, -118), hip=(0, -62), le=(-30, -110), lh=(-34, -148), re=(30, -110),
             rh=(34, -148), lk=(-11, -31), lf=(-18, 0), rk=(11, -31), rf=(18, 0))
REACH = dict(head=(4, -150), neck=(2, -118), hip=(0, -62), le=(-18, -92), lh=(-22, -64), re=(30, -108),
             rh=(58, -124), lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0))
PALM = dict(REACH, head=(2, -150), re=(28, -98), rh=(52, -92))
OPEN = dict(head=(0, -152), neck=(0, -120), hip=(0, -62), le=(-32, -116), lh=(-58, -128), re=(32, -116),
            rh=(58, -128), lk=(-9, -31), lf=(-15, 0), rk=(9, -31), rf=(15, 0))


def size(f):
    return A.lerp(KID, S, A.ease(A.seg(f, 12, SIT0)))


def hop(f, f0):
    """a child's hop on the spot from frame f0, three of them: (lift, pose)"""
    u = (f - f0) / 16
    if u < 0 or u >= 3:
        return 0.0, A.POSE['stand']
    u %= 1
    if u < .2:
        return 0.0, A.pose('stand', 'crouch', u / .2)
    if u < .75:
        v = A.seg(u, .2, .75)
        p = A.pose('crouch', 'air', v / .3) if v < .3 else A.pose('air', 'crouch', (v - .7) / .3) if v > .7 else A.POSE['air']
        return 46 * math.sin(math.pi * v), p
    return 0.0, A.pose('crouch', 'stand', A.seg(u, .75, 1))


def later(f):
    """Later: his pose and where his feet are"""
    if f < SIT0:
        lift, p = hop(f, 14)
        return p, LX, G - lift
    e = A.seg(f, SIT0, SIT1)
    p = A.pose('stand', SITR, e)
    y = A.lerp(G, LY, A.ease(e))
    for _, a, _, _ in ITEMS:
        we = env(f, a + 8, a + 14, 5)
        if we > 0:
            p = A.pose(p, dict(WAVE, rh=(48 + 7 * math.sin(f * .9), -104)), we)
    for e2, pz in ((env(f, 134, 166, 6), BECKON), (env(f, PUSH0, PUSH1 - 2, 5), WAVE),
                   (A.seg(f, 440, 500), SLUMPS), (A.seg(f, 506, 518), LOOKDOWN)):
        if e2 > 0:
            p = A.pose(p, pz, e2)
    ue = A.seg(f, TURN, TURN + 9) * (1 - A.seg(f, RESUME - 2, RESUME + 10))   # the turn: up on his feet, and down
    if ue > 0:
        p = A.pose(p, SHOCK, ue)
        y = A.lerp(y, G, A.ease(ue))
    return p, LX, y


def now(f):
    """Now: his pose, where his feet are, and whether he faces left, towards the gifts and Later"""
    if f < SIT0 + 6:
        lift, p = hop(f, 22)
        return p, NX, G - lift, False
    sw = math.sin(f / A.FPS * 2.2)
    p, flip = dict(A.POSE['stand'], head=(1.5 * sw, -150), lh=(-25 - 2.5 * sw, -62), rh=(25 - 2.5 * sw, -62)), False
    if f >= STORY_END:
        return A.pose('stand', 'win', A.seg((f - STORY_END) / OUTRO, .04, .16)), NX, G, False
    for _, a, _, _ in ITEMS:
        e1 = env(f, a + 8, a + 10, 6)
        if e1 > 0:
            p, flip = A.pose(p, REACH, e1), True
        e2 = env(f, a + 14, a + 18, 4)
        if e2 > 0:
            p = A.pose(p, 'win', e2)
    e = env(f, 160, 194, 6)
    if e > 0:
        p, flip = A.pose(p, PALM, e), True
    e = env(f, 316, 346, 6)
    if e > 0:
        p = A.pose(p, OPEN, e)
    return p, NX, G, flip


def grey(f):
    """how grey their hair is"""
    return .9 * A.ease(A.seg(week(f), 45 * COLS, 72 * COLS))


def hair(ctx, P, s, g, alpha):
    """grey over the dark hair a figure is drawn with"""
    if g <= 0 or alpha <= 0:
        return
    hx, hy = P['head']
    ctx.arc(hx, hy, 26 * s, math.pi * 1.08, math.pi * 1.92)
    ctx.close_path()
    ctx.set_source_rgba(*A.rgb('#d9d3c8', g * alpha))
    ctx.fill()


def faded(ctx, alpha, draw):
    """draw() as one layer at alpha, so overlapping parts do not show through each other; returns what draw does"""
    if alpha >= 1:
        return draw()
    ctx.push_group()
    r = draw()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    return r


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


def counter(ctx, w, a=1.0):
    """НЕДЕЛЯ N / 4160; the number sits in a slot as wide as its widest of as many digits, so it does not jitter"""
    if a <= 0:
        return
    n = int(min(WEEKS, w + 1e-6))
    num = str(n)
    tail = f' / {WEEKS}'
    lw = A.measure(ctx, W.week, 40, A.TITLE, 6)
    sp = A.measure(ctx, ' ', 60, A.SERIF_B)
    slot_w = max(A.measure(ctx, str(g) * len(num), 60, A.SERIF_B) for g in range(10))
    sw = A.measure(ctx, tail, 38, A.SERIF_B)
    x0 = 540 - (lw + sp + slot_w + sw) / 2
    A.text(ctx, W.week, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a, track=6)
    A.text(ctx, num, x0 + lw + sp + slot_w, 428, 60, A.IVORY, align='right', family=A.SERIF_B, alpha=a)
    A.text(ctx, tail, x0 + lw + sp + slot_w, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * n / WEEKS, 5)
    ctx.fill()


def cells_icon(ctx, x, y, a):
    """four lived cells, the mark before the weeks each one lived"""
    for i, c in enumerate((A.GOLD, A.GLOW, A.TERRA, A.GOLD)):
        A.rrect(ctx, x + (i % 2) * 16, y + (i // 2) * 16, 13, 13, 2)
        ctx.set_source_rgba(*A.rgb(c, a))
        ctx.fill()


def labels(ctx, counts, dims):
    """the names, the weeks each one lived and a bar of them"""
    for (cx, key, col), n, a in zip(HEROES, counts, dims):
        name = getattr(W, key)
        z = A.fit(ctx, name, 30, 440, A.TITLE, 4)
        w = A.measure(ctx, name, z, A.TITLE, 4)
        ctx.arc(cx - w / 2 - 15, 1682, 7, 0, A.TAU)
        ctx.set_source_rgba(*A.rgb(col, a))
        ctx.fill()
        A.text(ctx, name, cx + 4, 1692, z, A.IVORY, family=A.TITLE, alpha=a * .9, track=4, stroke=.6)
        num = str(int(n))
        slot_w = max(A.measure(ctx, str(g) * len(num), 58, A.SERIF_B) for g in range(10))
        x0 = cx - (29 + 14 + slot_w) / 2
        cells_icon(ctx, x0, 1734, a)
        A.text(ctx, num, x0 + 43 + slot_w, 1768, 58, A.IVORY, align='right', family=A.SERIF_B, alpha=a)
        ctx.set_source_rgba(*A.rgb(A.MUTED, .3 * a))
        ctx.rectangle(cx - 100, 1790, 200, 3)
        ctx.fill()
        if n > 0:
            ctx.set_source_rgba(*A.rgb(col, a))
            ctx.rectangle(cx - 100, 1789, 200 * min(1.0, n / WEEKS), 5)
            ctx.fill()


# ---------- a frame ----------
def frame(ctx, i, f):
    t = f / A.FPS
    w = week(f)
    n = int(w + 1e-6)
    end = f >= STORY_END
    q = (f - STORY_END) / OUTRO if end else 0.0
    dim = 1 - .55 * A.ease(A.seg(q, 0, .25)) if end else 1.0
    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = .85 * A.ease(A.seg(f, TURN, STORY_END)) + (.15 * A.seg(q, 0, .5) if end else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=30, ymax=.4)
    A.hills(ctx, G - 10, '#221d24', seed=11, amp=70, alpha=.9)
    for x, h in ((50, 120), (88, 86), (1014, 140), (1050, 96)):
        A.cypress(ctx, x, G - 4, h)
    A.hills(ctx, G + 2, A.BG, seed=3, amp=16)
    ctx.rectangle(0, G, A.W, A.H - G)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(q, .1, .2)) if end else .5)
    A.meander(ctx, 1846, alpha=.42)

    # the two lives
    a0 = A.seg(f, 0, 10)
    faded(ctx, dim, lambda: grid(ctx, 0, w, a0, t))
    grid(ctx, 1, w, a0, t)
    if end:
        shine(ctx, t, q)
    half_line(ctx, f, 1 - .5 * A.seg(q, 0, .3))
    ages(ctx, w, a0 * (1 - .4 * A.seg(q, 0, .3)), env(f, TURN + 4, RESUME + 6, 8))
    faded(ctx, dim, lambda: plans(ctx, f, t, 1.0))
    motes(ctx, f, t, w)

    # Later, on his drum
    lp, lx, ly = later(f)
    sz = size(f)

    def seated():
        A.drum(ctx, LX - SEAT_W / 2, G - SEAT_H, SEAT_W, SEAT_H, A.MARBLE)
        P = A.figure(ctx, lx, ly, lp, A.BLUE, s=sz)
        hair(ctx, P, sz, grey(f), 1.0)
        return P

    L = faded(ctx, dim, seated)
    # Now
    np_, nx, ny, flip = now(f)
    glow = .7 + .3 * math.sin(t * 4) if end else 0
    N = A.figure(ctx, nx, ny, np_, A.BRONZE, s=sz, flip=flip, glow=glow)
    hair(ctx, N, sz, grey(f), 1.0)
    if end:
        A.laurel(ctx, N['head'][0], N['head'][1] - 26 * sz * .15, 26 * sz, A.seg(q, .14, .3))
        for k in range(10):
            ang = k * .63 + t * 1.6
            r = 120 + 20 * math.sin(t * 3 + k)
            A.sparkle(ctx, NX + r * math.cos(ang), G - 120 * S + r * .8 * math.sin(ang), 9 + 5 * math.sin(t * 6 + k),
                      .85 * A.seg(q, .05, .2))
    gifts(ctx, f, t)

    # what they say
    for f0, f1, key in L_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            x, y = L['head']
            A.bubble(ctx, getattr(W, key), x - 8, y - 52, 28, alpha=a)
    for f0, f1, key in N_SAYS:
        a = said(f, f0, f1)
        if a > 0:
            x, y = N['head']
            A.bubble(ctx, getattr(W, key), x - 8, y - 52, 28, alpha=a, maxw=420)
    a = said(f, TURN + 2, RESUME + 4)
    if a > 0:
        A.pill(ctx, W.half, 540, 528, 32, alpha=A.clamp(A.eback(a)))
    if f < INTRO:
        a = A.eout(A.seg(f / INTRO, 0, .45))
        title(ctx, a, (1 - a) * -40)
        counter(ctx, w, A.seg(f, 12, 18))
    elif not end:
        title(ctx, 1)
        counter(ctx, w)
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (min(n, CHILD), n), (dim, 1.0))


def events():
    ev = []
    for k in range(3):
        ev.append(((14 + 16 * k + 6) / A.FPS, 'pop'))       # the children hop: the lyre climbs
        ev.append(((22 + 16 * k + 6) / A.FPS, 'tick'))
    ev.append(((SIT0 + 6) / A.FPS, 'tick'))                # Later sits down
    for _, a, _, _ in ITEMS:
        ev.append(((a + 2) / A.FPS, 'tick'))               # a gift appears
        ev.append(((a + 24) / A.FPS, 'pop'))               # Now lives it: a note higher
        ev.append(((a + 30) / A.FPS, 'tick'))              # Later's lands far down his grid
    for dec in (3, 5, 6, 7):
        ev.append((first_frame(dec * 10 * COLS) / A.FPS, 'pop'))
    ev.append((TURN / A.FPS, 'bell'))
    ev.append(((RESUME + 8) / A.FPS, 'thud'))             # Later drops back onto his drum
    for k in FALL_ORDER:                                  # Later's plans fall off his grid; the last, the sea, hardest
        last = k == FALL_ORDER[-1]
        ev.append((FALL[k] / A.FPS, 'thud' if last else 'tick'))
        if not last:
            ev.append(((FALL[k] + FALL_T) / A.FPS, 'tick'))
    ev.append((STORY_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (STORY_END - INTRO, frame), (OUTRO, frame)]

POSTER = 330
STILLS = (('intro', 40), ('kids', 54), ('sea', 92), ('sea2', 106), ('rush', 150), ('live', 182), ('books', 268),
          ('poster', POSTER), ('okay', 372), ('garden', 418), ('fall1', 462), ('fall4', 512), ('when', 530),
          ('end', STORY_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=POSTER)
