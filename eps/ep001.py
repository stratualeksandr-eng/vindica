"""Притча дня № 1 — «Кто поднимется выше за 30 дней?»

Three raise a column a drum at a time, under the app's night sky turning to dawn as the month goes. Motivation (bronze)
leaps five drums on a good day and then sits with its phone («завтра…», «с понедельника», «нет настроения»);
Obsession (red) climbs three a day for a week while its lamp burns down, and on day 8 lies flat; Discipline (marble)
sets one drum every day, in the rain on day 12 as well, is ahead on day 22, and on day 30 its column gets a capital
and the figure a laurel wreath. The tablet: NVLLA DIES SINE LINEA, «Не нужно прыгать. Нужно не пропускать.»
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'engine')]  # allegory.py: next to this file or in ../engine
import allegory as A  # noqa: E402

W = A.Words(
    ru=dict(t1='КТО ПОДНИМЕТСЯ ВЫШЕ', t2='ЗА 30 ДНЕЙ?', day='ДЕНЬ', unit='м',
            mot='МОТИВАЦИЯ', disc='ДИСЦИПЛИНА', obs='ОДЕРЖИМОСТЬ',
            tomorrow='завтра…', monday='с понедельника', mood='нет настроения', faster='быстрее!', burnt='выгорел',
            rain='дождь — шаг всё равно', ahead='ВПЕРЕДИ',
            latx='Ни дня без строчки', m1='Не нужно прыгать.', m2='Нужно не пропускать.'),
    ro=dict(t1='CINE URCĂ MAI SUS', t2='ÎN 30 DE ZILE?', day='ZIUA', unit='m',
            mot='MOTIVAȚIA', disc='DISCIPLINA', obs='OBSESIA',
            tomorrow='mâine…', monday='de luni', mood='n-am chef', faster='mai repede!', burnt='epuizat',
            rain='plouă — tot un pas', ahead='ÎN FRUNTE',
            latx='Nicio zi fără o linie', m1='Fără salturi.', m2='Fără zile sărite.'),
    en=dict(t1='WHO CLIMBS HIGHER', t2='IN 30 DAYS?', day='DAY', unit='m',
            mot='MOTIVATION', disc='DISCIPLINE', obs='OBSESSION',
            tomorrow='tomorrow…', monday='from Monday', mood='not in the mood', faster='faster!', burnt='burned out',
            rain='rain — still a step', ahead='AHEAD',
            latx='No day without a line', m1='No need to leap.', m2='Just don’t skip.'),
)
LAT = 'NVLLA DIES SINE LINEA'

G = 1606                      # the ground the columns stand on
BW, BH = 150, 28              # a drum
COLS = ((210, 'mot', A.BRONZE), (540, 'disc', A.MARBLE), (870, 'obs', A.TERRA))
SLOW = set(range(1, 8)) | {12, 13, 21, 22, 23}
LEN = {d: 18 if d in SLOW else 9 for d in range(1, 31)}
INTRO, OUTRO = 48, 126
START = {}
f = INTRO
for d in range(1, 31):
    START[d] = f
    f += LEN[d]
DAYS_END = f
TOTAL = f + OUTRO
BURST = {1: 5, 7: 4, 15: 3, 26: 3}
NIGHT, DAWN = A.sky('night', seed=7), A.sky('dawn', seed=7, moon=False)


def day_at(f):
    """(day, progress in it); day 0 is the intro, 31 the end"""
    if f < INTRO:
        return 0, f / INTRO
    if f >= DAYS_END:
        return 31, (f - DAYS_END) / OUTRO
    for d in range(30, 0, -1):
        if f >= START[d]:
            return d, (f - START[d]) / LEN[d]


def hop(u):
    """a step up onto the next drum: (lift above the old top, pose)"""
    if u < .14:
        return 0, A.pose('stand', 'crouch', u / .14)
    if u < .62:
        v = A.seg(u, .14, .62)
        p = A.pose('crouch', 'air', v / .3) if v < .3 else A.pose('air', 'crouch', (v - .7) / .3) if v > .7 else A.POSE['air']
        return BH * v + 160 * v * (1 - v), p
    return BH, A.pose('crouch', 'stand', A.seg(u, .62, .86))


def disc(d, u):
    """Discipline: one drum a day, whatever the day"""
    if d == 0:
        return 0, 0, A.POSE['stand']
    if d == 31:
        return 30, 30 * BH + 26 * A.eout(A.seg(u, .02, .12)), A.pose('stand', 'win', A.seg(u, .05, .2))
    lift, p = hop(u)
    return d - 1 + A.ease(A.seg(u, .3, .48)), (d - 1) * BH + lift, p


def obs(d, u):
    """Obsession: three drums a day for a week, then flat out"""
    if d == 0:
        return 0, 0, A.POSE['stand']
    if d <= 7:
        k = min(2, int(u * 3))
        uu = u * 3 - k
        lift, p = hop(uu)
        if d == 7 and k == 2 and uu > .8:
            p = A.pose('stand', 'slump', A.seg(uu, .8, 1))
        return 3 * (d - 1) + k + A.ease(A.seg(uu, .3, .48)), (3 * (d - 1) + k) * BH + lift, p
    if d == 8:
        return 21, 21 * BH, A.pose('slump', 'lie', A.seg(u, .1, .7))
    return 21, 21 * BH, A.POSE['lie']


def mot_before(d):
    return sum(v for k, v in BURST.items() if k < d)


def mot(d, u):
    """Motivation: a great leap on a good day, the phone on all the others"""
    if d == 0:
        return 0, 0, A.POSE['stand'], False
    if d == 31:
        return 15, 15 * BH, A.POSE['sit'], True
    b0 = mot_before(d)
    if d in BURST:
        n = BURST[d]
        grow = A.ease(A.seg(u, .22, .72))
        blocks = b0 + n * grow
        if u < .12:
            p = A.pose('sit', 'stand', u / .12) if d > 1 else A.POSE['stand']
            return b0, b0 * BH, p, d > 1
        if u < .22:
            return b0, b0 * BH, A.pose('stand', 'crouch', A.seg(u, .12, .22)), False
        if u < .8:
            v = A.seg(u, .22, .8)
            return blocks, blocks * BH + 70 * math.sin(math.pi * v), A.POSE['air'], False
        return b0 + n, (b0 + n) * BH, A.pose('crouch', 'win', A.seg(u, .8, .95)), False
    p = A.pose('win', 'sit', A.seg(u, 0, .5)) if d - 1 in BURST else A.POSE['sit']
    return b0, b0 * BH, p, u > .3 or d - 1 not in BURST


def column(ctx, cx, n, col, dim=1.0, cap=0.0):
    """a plinth and n drums (the last one growing while it is set); a capital on top when cap > 0"""
    A.rrect(ctx, cx - BW / 2 - 16, G - 12, BW + 32, 14, 3)
    ctx.set_source_rgba(*A.rgb(A.mix(col, A.BG, .55), dim))
    ctx.fill()
    k = int(n)
    fr = n - k
    for i in range(k + (1 if fr > 0 else 0)):
        h = BH * (1 if i < k else A.clamp(fr * 1.6))
        w = BW * (1 if i < k else A.lerp(.7, 1, A.eback(fr)))
        y = G - 12 - (i + 1) * BH
        A.drum(ctx, cx - w / 2, y + (BH - h), w, h, col, dim)
    if cap > 0:
        A.capital(ctx, cx, G - 12 - k * BH, BW, col, cap * dim)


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
    dd = min(d, 30)
    lw = A.measure(ctx, W.day, 40, A.TITLE, 6)
    nw = A.measure(ctx, f' {dd}', 60, A.SERIF_B)
    sw = A.measure(ctx, ' / 30', 38, A.SERIF_B)
    x0 = 540 - (lw + nw + sw) / 2
    A.text(ctx, W.day, x0, 428, 40, A.GOLD, align='left', family=A.TITLE, alpha=a, track=6)
    A.text(ctx, f' {dd}', x0 + lw, 428, 60, A.IVORY, align='left', family=A.SERIF_B, alpha=a)
    A.text(ctx, ' / 30', x0 + lw + nw, 428, 38, A.MUTED, align='left', family=A.SERIF_B, alpha=a)
    ctx.set_source_rgba(*A.rgb(A.MUTED, .35 * a))
    ctx.rectangle(290, 452, 500, 3)
    ctx.fill()
    ctx.set_source_rgba(*A.rgb(A.GOLD, a))
    ctx.rectangle(290, 451, 500 * dd / 30, 5)
    ctx.fill()


def labels(ctx, counts, dims):
    for (cx, key, col), n, dm in zip(COLS, counts, dims):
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
            ctx.rectangle(cx - 100, 1789, 200 * min(1, n / 30), 5)
            ctx.fill()


def frame(ctx, i, f):
    t = f / A.FPS
    d, u = day_at(f)
    prog = 0 if d == 0 else 1 if d == 31 else (d - 1 + u) / 30
    ctx.set_source_surface(NIGHT, 0, 0)
    ctx.paint()
    dawn = A.ease(A.seg(prog, .35, 1)) * .85 + (.15 * A.seg(u, 0, .5) if d == 31 else 0)
    if dawn > 0:
        ctx.set_source_surface(DAWN, 0, 0)
        ctx.paint_with_alpha(dawn)
    A.stars_twinkle(ctx, t, n=30, ymax=.4)
    A.hills(ctx, G - 10, '#221d24', seed=11, amp=70, alpha=.9)
    for x, h in ((60, 120), (98, 86), (1010, 140), (1046, 96)):
        A.cypress(ctx, x, G - 4, h)
    A.hills(ctx, G + 2, A.BG, seed=3, amp=16)
    ctx.rectangle(0, G, A.W, A.H - G)
    ctx.set_source_rgba(*A.rgb(A.BG))
    ctx.fill()
    A.meander(ctx, 64, alpha=.5 * (1 - A.seg(u, .1, .2) if d == 31 else 1))
    A.meander(ctx, 1846, alpha=.42)

    q = u if d == 31 else 0
    dim_others = 1 - .55 * A.ease(A.seg(q, 0, .25)) if d == 31 else 1.0
    mb, my, mp, ph = mot(d, u)
    db, dy, dp = disc(d, u)
    ob, oy, op = obs(d, u)
    column(ctx, COLS[0][0], mb, COLS[0][2], dim_others)
    column(ctx, COLS[1][0], db, COLS[1][2], cap=A.eout(A.seg(q, .02, .12)) if d == 31 else 0)
    column(ctx, COLS[2][0], ob, COLS[2][2], dim_others)
    top = G - 12
    # Motivation
    mx = COLS[0][0]
    P = A.figure(ctx, mx, top - my, mp, COLS[0][2], alpha=dim_others)
    if ph and d >= 1:
        A.phone(ctx, P['rh'][0] + 4, P['rh'][1] - 8, 1.0, dim_others)
    if d in BURST and .2 < u < .9:
        for k in range(7):
            ang = k * 0.9 + t * 3
            r = 70 + 30 * math.sin(t * 5 + k)
            A.sparkle(ctx, mx + r * math.cos(ang), top - my - 90 + r * math.sin(ang), 10 + 6 * math.sin(t * 7 + k), .9)
    for (d0, d1, s) in ((3, 6, W.tomorrow), (9, 13, W.monday), (17, 24, W.mood)):
        if d0 <= d <= d1:
            a = A.seg(f, START[d0], START[d0] + 6) * (1 - A.seg(f, START[d1] + LEN[d1] - 5, START[d1] + LEN[d1]))
            A.bubble(ctx, s, mx + 10, top - my - 160, 28, alpha=a)
    # Obsession
    ox = COLS[2][0]
    P = A.figure(ctx, ox, top - oy, op, COLS[2][2], alpha=dim_others)
    if 1 <= d <= 8:
        lvl = 1 - min(21, ob) / 21
        A.lamp(ctx, ox - 6, top - oy - 214 if d < 8 else top - oy - 108, lvl,
               dim_others if d < 8 else (1 - A.seg(u, .5, 1)) * dim_others, .9)
    if 3 <= d <= 7:
        for k in range(3):
            w = (t * 2.4 + k / 3) % 1
            A.drop(ctx, P['head'][0] + (26 + 30 * w) * (1 if k % 2 else -1), P['head'][1] - 10 + w * 40, 7, (1 - w) * .9 * dim_others)
    if 2 <= d <= 4:
        a = A.seg(f, START[2], START[2] + 6) * (1 - A.seg(f, START[4] + LEN[4] - 5, START[4] + LEN[4]))
        A.bubble(ctx, W.faster, ox - 10, top - oy - 264, 28, alpha=a)
    if d >= 8:
        A.zz(ctx, ox - 70, top - oy - 52, t, (A.seg(u, .6, 1) if d == 8 else 1) * dim_others)
        if 9 <= d <= 11:
            a = A.seg(f, START[9], START[9] + 5) * (1 - A.seg(f, START[11] + LEN[11] - 4, START[11] + LEN[11]))
            A.bubble(ctx, W.burnt, ox - 20, top - oy - 72, 28, alpha=a)
    # Discipline
    dx = COLS[1][0]
    glow = .7 + .3 * math.sin(t * 4) if d == 31 else (.5 * (1 - A.seg(f, START[23] + LEN[23] - 6, START[23] + LEN[23])) if 22 <= d <= 23 else 0)
    P = A.figure(ctx, dx, top - dy, dp, COLS[1][2], glow=glow, wreath=A.seg(q, .14, .3) if d == 31 else 0)
    if d in (12, 13):
        a = A.seg(f, START[12], START[12] + 5) * (1 - A.seg(f, START[13] + LEN[13] - 5, START[13] + LEN[13]))
        cy = top - dy - 290
        A.rain(ctx, dx, cy + 20, t, 220, a)
        A.cloud(ctx, dx, cy, 1.15, a * .95)
        A.text(ctx, W.rain, dx, cy - 70, A.fit(ctx, W.rain, 36, 420, A.SERIF_BI), A.IVORY, family=A.SERIF_BI, alpha=a)
    if 22 <= d <= 23:
        a = A.eback(A.seg(f, START[22], START[22] + 8)) * (1 - A.seg(f, START[23] + LEN[23] - 5, START[23] + LEN[23]))
        A.pill(ctx, W.ahead, dx, top - dy - 220, 28, alpha=A.clamp(a))
    if d == 31:
        for k in range(10):
            ang = k * .63 + t * 1.6
            r = 110 + 20 * math.sin(t * 3 + k)
            A.sparkle(ctx, dx + r * math.cos(ang), top - dy - 100 + r * .8 * math.sin(ang), 9 + 5 * math.sin(t * 6 + k), .85)
    # the words
    if d == 0:
        a = A.eout(A.seg(u, 0, .45))
        title(ctx, a, (1 - a) * -40)
    elif d < 31:
        title(ctx, 1)
        counter(ctx, d, A.seg(f, START[1], START[1] + 6))
    else:
        title(ctx, 1 - A.seg(q, 0, .12))
        moral(ctx, A.seg(q, .14, .34))
    labels(ctx, (mb, db, ob), (dim_others, 1.0, dim_others))


def events():
    ev = []
    for d in range(1, 31):
        ev.append(((START[d] + LEN[d] * .4) / A.FPS, 'pop'))
        if d <= 7:
            for k in range(3):
                ev.append(((START[d] + LEN[d] * (k + .4) / 3) / A.FPS, 'tick'))
        if d in BURST:
            ev.append(((START[d] + LEN[d] * .3) / A.FPS, 'bell'))
    ev.append(((START[8] + LEN[8] * .5) / A.FPS, 'thud'))
    ev.append((START[22] / A.FPS, 'bell'))
    ev.append((DAYS_END / A.FPS, 'win'))
    return ev


SCENES = [(INTRO, frame), (DAYS_END - INTRO, frame), (OUTRO, frame)]

STILLS = (('intro', 40), ('d2', START[2] + 9), ('d5', START[5] + 8), ('d12', START[12] + 10), ('d22', START[22] + 12),
          ('end', DAYS_END + 90))

if __name__ == '__main__':
    A.main(SCENES, events, STILLS, poster=START[12] + 10)
