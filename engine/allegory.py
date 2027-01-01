"""«Притча дня»: the engine for the app's video parables, 1080×1920 at 30 fps, in the look of «Верни себя себе».

The look is the app's own. Its night sky: deep blue going warm at the horizon, stars, soft clouds, the moon, and towards
the end of a story the first light of dawn. Ivory text; Latin and titles in Forum capitals, spaced out, ivory and
bronze-gold; numbers and the moral in Cormorant Garamond; a gold meander; and for the moral a stone tablet with a double
gold rule, like the app's «Из стоиков» card. The figures are drawn as on Greek vases: a short tunic with a belt, bare
arms and legs, hair dark, the winner in a laurel wreath; their colours are the app's: marble ivory, bronze, red, lapis.
Towers and pillars are stacks of fluted column drums. The sound is a lyre: plucked notes climbing a D minor
pentatonic scale over a soft drone, a frame drum for a fall, a bronze bell for the turn.

An episode is a list of scenes; each scene is a number of frames and a function that draws one of them. Every scene is
encoded into its own file with ffmpeg (raw frames through a pipe, H.264, CRF 20, veryfast), the files are joined with
the concat demuxer and the sound is put on with -c:v copy.

  import allegory as A
  A.render([(frames, draw), ...], '/path/out.mp4', events=[(t_seconds, 'pop'), ...])
  A.still(scenes, i, '/path/frame.png')   # one frame at full size, to look at before the full render
  A.main(SCENES, events, STILLS, poster=i)  # the command line of an episode file, see main()

Every episode is made in Russian, Romanian and English: the words live in W = A.Words(ru={...}, ro={...}, en={...})
and W.title is the word in the language being drawn. Measure text only while drawing a frame, never at import, and fit
anything that can grow in another language with A.fit(). Latin mottos stay Latin in every language, written as the app
writes them: V for U (NVLLA DIES SINE LINEA).
"""
import math
import os
import random
import shutil
import subprocess
import wave

import cairocffi as cairo
import numpy as np

W, H, FPS = 1080, 1920, 30
TAU = 2 * math.pi

# the app's colours (its dark theme)
BG, S1, S2, S3 = '#171411', '#211D19', '#2C2722', '#3E3730'
IVORY, MUTED, GOLD, GLOW, RED, LAPIS = '#ECE5D9', '#A89E91', '#D0A867', '#F7D48E', '#E0705E', '#99AFE0'
SKY1, SKY2, SKY3 = '#0F1626', '#1A2034', '#2C2421'
INK = '#0B0908'
# the figures: marble, bronze, terracotta red, lapis
MARBLE, BRONZE, TERRA, BLUE = '#E6DFD2', '#C9964F', '#D9694F', '#8EA6DA'
PARCH, PARCH_INK = '#E7DCC6', '#2A2017'

# fonts: (family, italic, bold)
TITLE = ('Forum', False, False)
SERIF = ('Cormorant Garamond', False, False)
SERIF_B = ('Cormorant Garamond', False, True)
SERIF_I = ('Cormorant Garamond', True, False)
SERIF_BI = ('Cormorant Garamond', True, True)
HEAVY, BOLD = TITLE, SERIF_B          # the names episodes of the first look used

LANGS = ('ru', 'ro', 'en')
_LANG = ['ru']


def _fonts():
    """Forum and Cormorant Garamond from fonts/ next to this file, when the machine has not got them"""
    try:
        have = subprocess.run(['fc-list', ':', 'family'], capture_output=True, text=True).stdout
    except OSError:
        have = ''
    if 'Forum' in have and 'Cormorant Garamond' in have:
        return
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
    if not os.path.isdir(src):
        raise SystemExit('the fonts are missing: put Forum and Cormorant Garamond .ttf into ' + src)
    dst = os.path.expanduser('~/.fonts/pritcha')
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.ttf'):
            shutil.copy(os.path.join(src, f), dst)
    subprocess.run(['fc-cache', '-f', dst], capture_output=True)


_fonts()


def lang():
    """the language being drawn now"""
    return _LANG[0]


class Words:
    """An episode's words in each language: W = Words(ru={...}, ro={...}, en={...}); W.key is the word in the
    language being drawn. Every language must have every key the Russian has."""

    def __init__(self, **by_lang):
        ru = by_lang.get('ru') or {}
        miss = {lg: sorted(set(ru) - set(by_lang.get(lg) or {})) for lg in LANGS}
        miss = {lg: m for lg, m in miss.items() if m}
        if miss:
            raise SystemExit(f'words missing: {miss}')
        self._w = by_lang

    def __getattr__(self, k):
        if k.startswith('_'):
            raise AttributeError(k)
        return self._w[_LANG[0]][k]


# ---------- numbers ----------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def seg(t, a, b):
    """0 before a, 1 after b, a straight line between"""
    return clamp((t - a) / (b - a)) if b != a else float(t >= b)


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def eout(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ein(t):
    t = clamp(t)
    return t ** 3


def eback(t, s=1.7):
    t = clamp(t) - 1
    return 1 + t * t * ((s + 1) * t + s)


def rgb(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def mix(c1, c2, t):
    a, b = rgb(c1), rgb(c2)
    return '#%02x%02x%02x' % tuple(int(round(255 * lerp(a[i], b[i], t))) for i in range(3))


# ---------- text ----------
def face(ctx, size, family=SERIF_B):
    if isinstance(family, str):
        family = (family, False, False)
    ctx.select_font_face(family[0], cairo.FONT_SLANT_ITALIC if family[1] else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if family[2] else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def measure(ctx, s, size, family=SERIF_B, track=0.0):
    face(ctx, size, family)
    return ctx.text_extents(s)[4] + track * max(0, len(s) - 1)


def fit(ctx, s, size, maxw, family=SERIF_B, track=0.0):
    """the size, at most `size`, at which s is no wider than maxw"""
    w = measure(ctx, s, size, family, track)
    return size if w <= maxw else size * maxw / w


def text(ctx, s, x, y, size, color=IVORY, align='center', family=SERIF_B, alpha=1.0, shadow=0.55, grad=None,
         track=0.0, stroke=0.0):
    """one line with its baseline at y; a dark halo round the letters (as the app's night text) keeps them readable
    on the sky; grad = (top colour, bottom colour); track spaces the letters out, as the app's Latin capitals"""
    if alpha <= 0 or not s:
        return 0
    w = measure(ctx, s, size, family, track)
    x0 = x - w / 2 if align == 'center' else x - w if align == 'right' else x

    def path():
        ctx.new_path()
        if track:
            cx = x0
            for ch in s:
                ctx.move_to(cx, y)
                ctx.text_path(ch)
                cx += ctx.text_extents(ch)[4] + track
        else:
            ctx.move_to(x0, y)
            ctx.text_path(s)

    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        path()
        ctx.set_source_rgba(*rgb('#06070c', shadow * alpha * .55))
        ctx.set_line_width(stroke + size * .16)
        ctx.stroke()
        path()
        ctx.set_source_rgba(*rgb('#06070c', shadow * alpha * .5))
        ctx.set_line_width(stroke + size * .07)
        ctx.stroke()
    path()
    if grad:
        g = cairo.LinearGradient(0, y - size * 0.8, 0, y)
        g.add_color_stop_rgba(0, *rgb(grad[0], alpha))
        g.add_color_stop_rgba(1, *rgb(grad[1], alpha))
        ctx.set_source(g)
    else:
        ctx.set_source_rgba(*rgb(color, alpha))
    ctx.fill_preserve()
    if stroke:
        ctx.set_line_width(stroke)
        ctx.stroke()
    ctx.new_path()
    return w


def caps(ctx, s, x, y, size, color=GOLD, alpha=1.0, maxw=980, track=None, shadow=0.55, weight=0.0):
    """Forum capitals spaced out, as the app writes MEMENTO MORI and VINDICA TE TIBI; fitted to maxw; weight (px)
    thickens the thin letters a little for a big title"""
    tr = size * .14 if track is None else track
    z = fit(ctx, s, size, maxw, TITLE, tr)
    return text(ctx, s, x, y, z, color, family=TITLE, alpha=alpha, track=tr * z / size, shadow=shadow,
                stroke=weight * z / size)


def wrap(ctx, s, size, maxw, family=SERIF_B):
    out, line = [], ''
    for word in s.split():
        t = (line + ' ' + word).strip()
        if line and measure(ctx, t, size, family) > maxw:
            out.append(line)
            line = word
        else:
            line = t
    if line:
        out.append(line)
    return out


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def bubble(ctx, s, x, y, size=30, alpha=1.0, tail='down', fg=PARCH_INK, bg=PARCH, maxw=320):
    """a word said, on a slip of parchment whose point touches (x, y)"""
    if alpha <= 0:
        return
    z = size * 1.12
    lines = wrap(ctx, s, z, maxw, SERIF_BI)
    w = max(measure(ctx, l, z, SERIF_BI) for l in lines) + z * 1.0
    h = len(lines) * z * 1.1 + z * 0.62
    bx = clamp(x - w / 2, 16, W - 16 - w)
    by = y - h - 20 if tail == 'down' else y + 20
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.3 * alpha)
    rrect(ctx, bx + 3, by + 6, w, h, 10)
    ctx.fill()
    rrect(ctx, bx, by, w, h, 10)
    ty = by + h if tail == 'down' else by
    tx = clamp(x, bx + 22, bx + w - 22)
    ctx.move_to(tx - 11, ty - (1 if tail == 'down' else -1))
    ctx.line_to(x, y)
    ctx.line_to(tx + 11, ty - (1 if tail == 'down' else -1))
    ctx.close_path()
    ctx.set_source_rgba(*rgb(bg, alpha))
    ctx.fill_preserve()
    ctx.set_source_rgba(*rgb(mix(GOLD, INK, .35), .7 * alpha))
    ctx.set_line_width(1.6)
    ctx.stroke()
    for i, l in enumerate(lines):
        text(ctx, l, bx + w / 2, by + z * 0.98 + i * z * 1.1, z, fg, family=SERIF_BI, alpha=alpha, shadow=0)
    ctx.restore()


# ---------- ornament: the meander and the tablet ----------
def meander(ctx, y, x0=60, x1=W - 60, u=7.0, color=GOLD, alpha=.55):
    """a running Greek key between x0 and x1, its top at y, with a rule above and below (as in the app's header)"""
    if alpha <= 0:
        return
    n = int((x1 - x0) // (5 * u))
    xs = x0 + ((x1 - x0) - n * 5 * u) / 2
    ctx.save()
    ctx.set_source_rgba(*rgb(color, alpha))
    ctx.set_line_width(u * .42)
    ctx.set_line_cap(cairo.LINE_CAP_SQUARE)
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    key = ((0, 4), (0, 0), (4, 0), (4, 3), (2, 3), (2, 2), (3, 2), (3, 1), (1, 1), (1, 4), (5, 4))
    for i in range(n):
        ox = xs + i * 5 * u
        ctx.move_to(ox + key[0][0] * u, y + u + key[0][1] * u)
        for kx, ky in key[1:]:
            ctx.line_to(ox + kx * u, y + u + ky * u)
    ctx.stroke()
    ctx.set_line_width(u * .3)
    for yy in (y, y + 6 * u):
        ctx.move_to(xs, yy)
        ctx.line_to(xs + n * 5 * u, yy)
    ctx.stroke()
    ctx.restore()


def tablet(ctx, x, y, w, h, alpha=1.0):
    """the stone tablet of the app's «Из стоиков» card: dark stone, a gold rule and a finer one inside it"""
    if alpha <= 0:
        return
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, .35 * alpha)
    rrect(ctx, x + 4, y + 10, w, h, 26)
    ctx.fill()
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *rgb(mix(S1, '#2a2620', .5), .93 * alpha))
    g.add_color_stop_rgba(1, *rgb(mix(S1, BG, .4), .93 * alpha))
    rrect(ctx, x, y, w, h, 26)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*rgb(GOLD, .5 * alpha))
    ctx.set_line_width(2)
    ctx.stroke()
    rrect(ctx, x + 12, y + 12, w - 24, h - 24, 16)
    ctx.set_source_rgba(*rgb(GOLD, .32 * alpha))
    ctx.set_line_width(1.2)
    ctx.stroke()
    ctx.restore()


def rule(ctx, x, y, w, alpha=1.0, color=GOLD):
    """a short gold rule with a dot in its middle"""
    if alpha <= 0:
        return
    ctx.set_source_rgba(*rgb(color, .6 * alpha))
    ctx.set_line_width(1.6)
    ctx.move_to(x - w / 2, y)
    ctx.line_to(x - 10, y)
    ctx.move_to(x + 10, y)
    ctx.line_to(x + w / 2, y)
    ctx.stroke()
    ctx.arc(x, y, 3.2, 0, TAU)
    ctx.fill()


# ---------- skies ----------
SKIES = {
    # the app's night: n1 #0F1626, n2 #1A2034, n3 #2C2421
    'night': ((0, SKY1), (.45, SKY2), (.8, '#2a2632'), (.87, SKY3), (1, BG)),
    'dawn': ((0, '#16213a'), (.4, '#2a3352'), (.66, '#5a4a5a'), (.8, '#b07a5e'), (.86, '#e6b27c'), (.88, '#3a2c26'), (1, BG)),
    'dusk': ((0, '#121a2e'), (.4, '#262b45'), (.68, '#4d3647'), (.8, '#9a5a48'), (.86, '#d08a5a'), (.88, '#33261f'), (1, BG)),
}


def sky(kind='night', seed=3, moon=True):
    """the still part of the background, drawn once: the gradient, stars, soft clouds and the moon"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(s)
    rnd = random.Random(seed)
    g = cairo.LinearGradient(0, 0, 0, H)
    for o, c in SKIES[kind]:
        g.add_color_stop_rgb(o, *rgb(c)[:3])
    ctx.set_source(g)
    ctx.paint()
    nst = {'night': 190, 'dawn': 90, 'dusk': 120}[kind]
    for _ in range(nst):
        x, y = rnd.uniform(0, W), H * .78 * rnd.random() ** 1.5
        ctx.arc(x, y, rnd.uniform(.8, 2.1), 0, TAU)
        ctx.set_source_rgba(1, .97, .9, rnd.uniform(.25, .8) * (1 - y / (H * .85)))
        ctx.fill()
    if kind != 'night':
        # the light low over the horizon
        rg = cairo.RadialGradient(W * .5, H * .86, 20, W * .5, H * .86, 760)
        rg.add_color_stop_rgba(0, *rgb(GLOW, .5 if kind == 'dawn' else .38))
        rg.add_color_stop_rgba(1, *rgb(GLOW, 0))
        ctx.set_source(rg)
        ctx.paint()
    # soft clouds, as the app's: dark, a little lighter at the edge
    for _ in range(7):
        cx, cy, sc = rnd.uniform(-100, W + 100), rnd.uniform(H * .2, H * .72), rnd.uniform(.8, 1.6)
        for _ in range(9):
            x, y, r = cx + rnd.uniform(-160, 160) * sc, cy + rnd.uniform(-26, 26) * sc, rnd.uniform(50, 110) * sc
            cg = cairo.RadialGradient(x, y, r * .1, x, y, r)
            col = mix(SKY2, '#8a7f86', .35)
            cg.add_color_stop_rgba(0, *rgb(col, .16))
            cg.add_color_stop_rgba(1, *rgb(col, 0))
            ctx.set_source(cg)
            ctx.arc(x, y, r, 0, TAU)
            ctx.fill()
    if moon:
        # half off the left edge, as on the app's «Сегодня», below the title and the counter
        mx, my, mr = 36, H * .31, 42
        mg = cairo.RadialGradient(mx, my, mr * .6, mx, my, mr * 5)
        mg.add_color_stop_rgba(0, *rgb(GLOW, .22))
        mg.add_color_stop_rgba(1, *rgb(GLOW, 0))
        ctx.set_source(mg)
        ctx.arc(mx, my, mr * 5, 0, TAU)
        ctx.fill()
        ctx.arc(mx, my, mr, 0, TAU)
        ctx.set_source_rgba(*rgb('#F1EAD9', .95))
        ctx.fill()
        ctx.arc(mx + mr * .42, my - mr * .2, mr * .92, 0, TAU)
        ctx.set_source_rgba(*rgb(mix(SKY1, SKY2, .4), .9))
        ctx.fill()
    return s


def hills(ctx, y, col=BG, seed=5, amp=34, alpha=1.0):
    rnd = random.Random(seed)
    ctx.move_to(0, H)
    ctx.line_to(0, y)
    x = 0
    pts = []
    while x <= W + 60:
        pts.append((x, y - rnd.uniform(0, amp)))
        x += rnd.uniform(70, 140)
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        ctx.curve_to(x0 + (x1 - x0) * .5, y0, x0 + (x1 - x0) * .5, y1, x1, y1)
    ctx.line_to(W, H)
    ctx.close_path()
    ctx.set_source_rgba(*rgb(col, alpha))
    ctx.fill()


def cypress(ctx, x, y, h, col='#120f0d', alpha=1.0):
    """a cypress, dark against the sky: the Mediterranean on the horizon"""
    w = h * .16
    ctx.move_to(x, y - h)
    ctx.curve_to(x + w * .9, y - h * .7, x + w, y - h * .2, x + w * .35, y)
    ctx.line_to(x - w * .35, y)
    ctx.curve_to(x - w, y - h * .2, x - w * .9, y - h * .7, x, y - h)
    ctx.set_source_rgba(*rgb(col, alpha))
    ctx.fill()


def stars_twinkle(ctx, t, seed=9, n=26, ymax=0.5):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, ph, r = rnd.uniform(0, W), rnd.uniform(0, H * ymax), rnd.uniform(0, TAU), rnd.uniform(1.2, 2.4)
        a = 0.3 + 0.35 * math.sin(t * 2.2 + ph)
        ctx.arc(x, y, r, 0, TAU)
        ctx.set_source_rgba(1, .96, .88, a)
        ctx.fill()


# ---------- column drums: towers, pillars, steps ----------
def drum(ctx, x, y, w, h, col, alpha=1.0, grow=1.0):
    """one fluted column drum, its top-left at (x, y); grow < 1 while it is being set in place"""
    if alpha <= 0 or h <= 1:
        return
    base = mix(col, BG, .38)
    g = cairo.LinearGradient(x, 0, x + w, 0)
    g.add_color_stop_rgba(0, *rgb(mix(base, BG, .35), alpha))
    g.add_color_stop_rgba(.35, *rgb(mix(base, '#ffffff', .12), alpha))
    g.add_color_stop_rgba(1, *rgb(mix(base, BG, .45), alpha))
    rrect(ctx, x, y, w, h - 2, 3)
    ctx.set_source(g)
    ctx.fill()
    ctx.set_line_width(1.4)
    ctx.set_source_rgba(*rgb(mix(base, INK, .5), .6 * alpha))
    for k in range(1, 6):
        fx = x + w * k / 6
        ctx.move_to(fx, y + 3)
        ctx.line_to(fx, y + h - 4)
    ctx.stroke()
    ctx.rectangle(x + 2, y, w - 4, 2.5)
    ctx.set_source_rgba(*rgb(mix(col, '#ffffff', .3), .55 * alpha))
    ctx.fill()


def capital(ctx, cx, y, w, col, alpha=1.0):
    """a Doric capital on a column whose top is at y: the echinus and the abacus above it"""
    if alpha <= 0:
        return
    base = mix(col, BG, .3)
    ctx.move_to(cx - w * .5, y)
    ctx.curve_to(cx - w * .5, y - 8, cx - w * .62, y - 12, cx - w * .66, y - 14)
    ctx.line_to(cx + w * .66, y - 14)
    ctx.curve_to(cx + w * .62, y - 12, cx + w * .5, y - 8, cx + w * .5, y)
    ctx.close_path()
    ctx.set_source_rgba(*rgb(base, alpha))
    ctx.fill()
    rrect(ctx, cx - w * .72, y - 26, w * 1.44, 12, 2)
    ctx.set_source_rgba(*rgb(mix(base, '#ffffff', .1), alpha))
    ctx.fill()


# ---------- figures, as on Greek vases ----------
# joints relative to the point between the feet, y up is negative; arms hang from the neck
POSE = {
    'stand': dict(head=(0, -150), neck=(0, -118), hip=(0, -62), le=(-19, -90), lh=(-25, -62), re=(19, -90), rh=(25, -62),
                  lk=(-9, -31), lf=(-14, 0), rk=(9, -31), rf=(14, 0)),
    'crouch': dict(head=(0, -116), neck=(0, -86), hip=(0, -38), le=(-22, -62), lh=(-30, -40), re=(22, -62), rh=(30, -40),
                   lk=(-24, -22), lf=(-14, 0), rk=(24, -22), rf=(14, 0)),
    'air': dict(head=(0, -160), neck=(0, -128), hip=(0, -70), le=(-26, -150), lh=(-36, -176), re=(26, -150), rh=(36, -176),
                lk=(-18, -46), lf=(-12, -20), rk=(18, -46), rf=(12, -20)),
    'win': dict(head=(0, -152), neck=(0, -120), hip=(0, -62), le=(-30, -142), lh=(-46, -176), re=(30, -142), rh=(46, -176),
                lk=(-9, -31), lf=(-15, 0), rk=(9, -31), rf=(15, 0)),
    'sit': dict(head=(0, -112), neck=(0, -82), hip=(0, -26), le=(-20, -58), lh=(-14, -34), re=(22, -60), rh=(12, -92),
                lk=(-22, -14), lf=(-24, 22), rk=(22, -14), rf=(24, 22)),
    'slump': dict(head=(10, -128), neck=(6, -104), hip=(0, -56), le=(-14, -78), lh=(-12, -50), re=(22, -76), rh=(24, -48),
                  lk=(-12, -28), lf=(-16, 0), rk=(12, -28), rf=(16, 0)),
    'lie': dict(head=(-82, -24), neck=(-54, -18), hip=(0, -12), le=(-40, -8), lh=(-20, -4), re=(-40, -30), rh=(-24, -40),
                lk=(28, -30), lf=(50, -8), rk=(30, -14), rf=(56, -6)),
    'run1': dict(head=(10, -146), neck=(8, -114), hip=(0, -60), le=(-12, -88), lh=(-30, -98), re=(28, -86), rh=(40, -66),
                 lk=(16, -34), lf=(4, -2), rk=(-12, -28), rf=(-30, -8)),
    'run2': dict(head=(10, -146), neck=(8, -114), hip=(0, -60), le=(28, -86), lh=(40, -66), re=(-12, -88), rh=(-30, -98),
                 lk=(-12, -28), lf=(-30, -8), rk=(16, -34), rf=(4, -2)),
}
LIMBS = (('neck', 'hip'), ('neck', 'le', 'lh'), ('neck', 're', 'rh'), ('hip', 'lk', 'lf'), ('hip', 'rk', 'rf'))


def pose(a, b=None, t=0.0):
    a = POSE[a] if isinstance(a, str) else a
    if b is None:
        return a
    b = POSE[b] if isinstance(b, str) else b
    t = ease(t)
    return {k: (lerp(a[k][0], b[k][0], t), lerp(a[k][1], b[k][1], t)) for k in a}


def _tunic(P, s):
    """the tunic: from the shoulders to a hem a little below the hips, flaring, whatever way the body lies"""
    (nx, ny), (hx, hy) = P['neck'], P['hip']
    vx, vy = hx - nx, hy - ny
    L = math.hypot(vx, vy) or 1
    ux, uy = vx / L, vy / L
    px, py = -uy, ux
    hcx, hcy = hx + ux * 26 * s, hy + uy * 26 * s
    sh, hm = 16 * s, 27 * s
    return [(nx + px * sh - ux * 2 * s, ny + py * sh - uy * 2 * s), (hcx + px * hm, hcy + py * hm),
            (hcx - px * hm, hcy - py * hm), (nx - px * sh - ux * 2 * s, ny - py * sh - uy * 2 * s)], (ux, uy, px, py)


def laurel(ctx, x, y, r, alpha=1.0, color=GOLD):
    """a laurel wreath round a head of radius r at (x, y): leaves climbing both sides towards the crown"""
    if alpha <= 0:
        return
    for side, a0, da in ((-1, 168, 15), (1, 12, -15)):
        for k in range(6):
            a = math.radians(a0 + da * k)
            lx, ly = x + math.cos(a) * (r + 3), y + math.sin(a) * (r + 3)
            ctx.save()
            ctx.translate(lx, ly)
            ctx.rotate(a + (math.pi / 2 if side < 0 else -math.pi / 2) + side * .35)
            ctx.scale(1, .4)
            ctx.arc(0, 0, r * .34, 0, TAU)
            ctx.restore()
            ctx.set_source_rgba(*rgb(color, alpha))
            ctx.fill()


def figure(ctx, x, y, p, color, s=1.0, flip=False, alpha=1.0, glow=0.0, wreath=0.0):
    """a figure as on a Greek vase standing at (x, y): a belted tunic, bare arms and legs, dark hair; glow lights it
    gold, wreath (0..1) crowns it with laurel; returns the joints in the frame"""
    P = {k: (x + (-v[0] if flip else v[0]) * s, y + v[1] * s) for k, v in p.items()}
    if glow > 0:
        gx, gy = P['neck']
        g = cairo.RadialGradient(gx, gy, 10, gx, gy, 210 * s)
        g.add_color_stop_rgba(0, *rgb(GLOW, .5 * glow))
        g.add_color_stop_rgba(1, *rgb(GLOW, 0))
        ctx.set_source(g)
        ctx.arc(gx, gy, 210 * s, 0, TAU)
        ctx.fill()
    tun, (ux, uy, px, py) = _tunic(P, s)
    hx, hy = P['head']
    r = 26 * s
    skin, cloth, dark = color, mix(color, '#ffffff', .1), mix(color, INK, .55)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    # the dark outline round everything, as the incised line on a vase
    ctx.set_source_rgba(*rgb(INK, alpha))
    ctx.set_line_width(20 * s)
    for L in LIMBS[1:]:
        ctx.move_to(*P[L[0]])
        for j in L[1:]:
            ctx.line_to(*P[j])
    ctx.stroke()
    ctx.move_to(*tun[0])
    for q in tun[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_line_width(7 * s)
    ctx.stroke_preserve()
    ctx.fill()
    ctx.arc(hx, hy, r + 3.5 * s, 0, TAU)
    ctx.fill()
    # arms and legs
    ctx.set_source_rgba(*rgb(skin, alpha))
    ctx.set_line_width(13 * s)
    for L in LIMBS[1:]:
        ctx.move_to(*P[L[0]])
        for j in L[1:]:
            ctx.line_to(*P[j])
    ctx.stroke()
    # the tunic, its folds and the belt
    ctx.move_to(*tun[0])
    for q in tun[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgba(*rgb(cloth, alpha))
    ctx.fill()
    ctx.set_source_rgba(*rgb(dark, .7 * alpha))
    ctx.set_line_width(2.2 * s)
    bx, by = P['hip'][0] - ux * 8 * s, P['hip'][1] - uy * 8 * s
    ctx.move_to(bx + px * 19 * s, by + py * 19 * s)
    ctx.line_to(bx - px * 19 * s, by - py * 19 * s)
    ctx.stroke()
    ctx.set_line_width(1.5 * s)
    for k in (-1, 0, 1):
        ctx.move_to(bx + px * k * 9 * s + ux * 6 * s, by + py * k * 9 * s + uy * 6 * s)
        ctx.line_to(bx + px * k * 13 * s + ux * 30 * s, by + py * k * 13 * s + uy * 30 * s)
    ctx.stroke()
    # the head and the hair
    g = cairo.RadialGradient(hx - r * .3, hy - r * .4, r * .1, hx, hy, r)
    g.add_color_stop_rgba(0, *rgb(mix(skin, '#ffffff', .25), alpha))
    g.add_color_stop_rgba(1, *rgb(skin, alpha))
    ctx.set_source(g)
    ctx.arc(hx, hy, r, 0, TAU)
    ctx.fill()
    ctx.set_source_rgba(*rgb(dark, alpha))
    ctx.arc(hx, hy, r, math.pi * 1.08, math.pi * 1.92)
    ctx.close_path()
    ctx.fill()
    if wreath > 0:
        laurel(ctx, hx, hy - r * .15, r, wreath * alpha)
    return P


# ---------- small things ----------
def sparkle(ctx, x, y, r, alpha=1.0, color=GLOW):
    if alpha <= 0 or r <= 0:
        return
    ctx.move_to(x, y - r)
    ctx.curve_to(x + r * .12, y - r * .12, x + r * .12, y - r * .12, x + r, y)
    ctx.curve_to(x + r * .12, y + r * .12, x + r * .12, y + r * .12, x, y + r)
    ctx.curve_to(x - r * .12, y + r * .12, x - r * .12, y + r * .12, x - r, y)
    ctx.curve_to(x - r * .12, y - r * .12, x - r * .12, y - r * .12, x, y - r)
    ctx.close_path()
    ctx.set_source_rgba(*rgb(color, alpha))
    ctx.fill()


def drop(ctx, x, y, r, alpha=1.0, color=LAPIS):
    ctx.move_to(x, y - r * 1.8)
    ctx.curve_to(x + r * .9, y - r * .4, x + r, y + r * .2, x, y + r)
    ctx.curve_to(x - r, y + r * .2, x - r * .9, y - r * .4, x, y - r * 1.8)
    ctx.close_path()
    ctx.set_source_rgba(*rgb(color, alpha))
    ctx.fill()


def phone(ctx, x, y, s=1.0, alpha=1.0):
    """a phone in the hand: a cold light in a warm world"""
    g = cairo.RadialGradient(x, y, 4, x, y, 70 * s)
    g.add_color_stop_rgba(0, *rgb(LAPIS, .45 * alpha))
    g.add_color_stop_rgba(1, *rgb(LAPIS, 0))
    ctx.set_source(g)
    ctx.arc(x, y, 70 * s, 0, TAU)
    ctx.fill()
    rrect(ctx, x - 11 * s, y - 19 * s, 22 * s, 38 * s, 5 * s)
    ctx.set_source_rgba(*rgb(INK, alpha))
    ctx.fill()
    rrect(ctx, x - 8 * s, y - 15 * s, 16 * s, 30 * s, 3 * s)
    ctx.set_source_rgba(*rgb('#cfe0ff', alpha))
    ctx.fill()


def lamp(ctx, x, y, level, alpha=1.0, s=1.0):
    """a clay oil lamp; its flame, tall and gold when full, shrinks and reddens as the oil runs out"""
    if alpha <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(-30, 0)
    ctx.curve_to(-30, -16, 18, -18, 30, -8)
    ctx.line_to(40, -10)
    ctx.curve_to(44, -6, 40, 0, 32, 2)
    ctx.curve_to(18, 12, -30, 12, -30, 0)
    ctx.close_path()
    ctx.set_source_rgba(*rgb(mix(TERRA, BG, .25), alpha))
    ctx.fill_preserve()
    ctx.set_source_rgba(*rgb(INK, .8 * alpha))
    ctx.set_line_width(2.5)
    ctx.stroke()
    lv = clamp(level)
    if lv > .02:
        fh = 12 + 38 * lv
        col = mix(RED, GLOW, clamp(lv * 1.3))
        g = cairo.RadialGradient(40, -12 - fh * .4, 2, 40, -12 - fh * .4, fh * 1.4)
        g.add_color_stop_rgba(0, *rgb(col, .45 * alpha))
        g.add_color_stop_rgba(1, *rgb(col, 0))
        ctx.set_source(g)
        ctx.arc(40, -12 - fh * .4, fh * 1.4, 0, TAU)
        ctx.fill()
        ctx.move_to(40, -12 - fh)
        ctx.curve_to(47, -12 - fh * .45, 47, -12, 40, -10)
        ctx.curve_to(33, -12, 33, -12 - fh * .45, 40, -12 - fh)
        ctx.set_source_rgba(*rgb(col, alpha))
        ctx.fill()
    else:
        ctx.set_source_rgba(*rgb(MUTED, .5 * alpha))
        ctx.set_line_width(2)
        ctx.move_to(40, -14)
        ctx.curve_to(36, -26, 46, -32, 40, -46)
        ctx.stroke()
    ctx.restore()


def battery(ctx, x, y, level, alpha=1.0, s=1.0):
    """strength running out: in this look an oil lamp"""
    lamp(ctx, x, y + 10 * s, level, alpha, s)


def zz(ctx, x, y, t, alpha=1.0):
    for i in range(3):
        u = (t * .6 + i / 3) % 1
        text(ctx, 'z', x + i * 16 + u * 20, y - u * 70, 28 + i * 8, IVORY, family=SERIF_I, alpha=alpha * (1 - u) * .9,
             shadow=0)


def cloud(ctx, x, y, s=1.0, alpha=1.0, col='#4a4f63'):
    for dx, dy, r in ((-60, 10, 42), (-20, -12, 56), (34, -4, 48), (72, 14, 34), (0, 18, 40)):
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, TAU)
    ctx.set_source_rgba(*rgb(col, alpha))
    ctx.fill()


def rain(ctx, x, y, t, w=200, alpha=1.0):
    rnd = random.Random(4)
    ctx.set_line_width(2.4)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(26):
        dx, ph = rnd.uniform(-w / 2, w / 2), rnd.uniform(0, 1)
        u = (t * 1.6 + ph) % 1
        yy = y + u * 300
        ctx.move_to(x + dx, yy)
        ctx.line_to(x + dx - 4, yy + 22)
        ctx.set_source_rgba(*rgb('#c9d3ea', alpha * .7 * (1 - u)))
        ctx.stroke()


def pill(ctx, s, x, y, size, bg=None, fg=GOLD, alpha=1.0):
    """a word in a capsule with a gold rim, Forum capitals: the moment of the story"""
    tr = size * .14
    w = measure(ctx, s, size, TITLE, tr) + size * 1.4
    h = size * 1.7
    rrect(ctx, x - w / 2, y - h / 2, w, h, h / 2)
    ctx.set_source_rgba(*rgb(S1, .9 * alpha))
    ctx.fill_preserve()
    ctx.set_source_rgba(*rgb(GOLD, .85 * alpha))
    ctx.set_line_width(2)
    ctx.stroke()
    text(ctx, s, x, y + size * .36, size, fg, family=TITLE, alpha=alpha, shadow=0, track=tr)


# ---------- sound: a lyre over a soft drone, made here, nothing borrowed ----------
PENTA = (293.66, 349.23, 392.0, 440.0, 523.25, 587.33, 698.46, 783.99)   # D minor pentatonic, from D4


def _pluck(f, L, sr, amp=1.0, decay=1.0):
    t = np.arange(L) / sr
    s = np.zeros(L)
    for k, (a, d) in enumerate(((1, 2.4), (.5, 3.6), (.28, 5.4), (.16, 7.8), (.08, 11))):
        s += a * np.sin(TAU * f * (k + 1) * t + k * .7) * np.exp(-t * d * decay)
    return amp * s * np.minimum(1, t / .004)


def soundtrack(path, dur, events=(), seed=1):
    sr = 44100
    n = int(dur * sr)
    t = np.arange(n) / sr
    # the drone: D and A, slowly breathing
    pad = (.5 * np.sin(TAU * 73.42 * t) + .35 * np.sin(TAU * 110.0 * t) + .2 * np.sin(TAU * 146.83 * t + .4))
    pad *= .1 * (.8 + .2 * np.sin(TAU * .11 * t)) * np.minimum(1, t / 2.5)
    # soft chords, one every four seconds: Dm, B♭, F, C
    chords = ((146.83, 174.61, 220.0), (116.54, 146.83, 174.61), (174.61, 220.0, 261.63), (130.81, 164.81, 196.0))
    for i in range(int(dur / 4) + 1):
        a, b = i * 4.0, i * 4.0 + 4.8
        m = (t >= a) & (t < b)
        if not m.any():
            continue
        tt = t[m] - a
        env = np.minimum(1, tt / 1.6) * np.minimum(1, (b - a - tt) / 1.4)
        for f in chords[i % 4]:
            pad[m] += .05 * env * (np.sin(TAU * f * tt) + .25 * np.sin(TAU * f * 2 * tt + .3))
    fx = np.zeros(n)
    step = 0
    for at, kind in sorted(events):
        i0 = int(at * sr)
        if i0 >= n:
            continue
        L = min(n - i0, int(sr * (2.2 if kind in ('win', 'bell') else 1.2)))
        if kind == 'pop':
            s = _pluck(PENTA[step % len(PENTA)], L, sr, .26)
            step += 1
        elif kind == 'tick':
            s = _pluck(PENTA[(step + 3) % len(PENTA)] * 2, L, sr, .06, 2.2)
        elif kind == 'thud':
            tt = np.arange(L) / sr
            s = (np.sin(TAU * (48 + 40 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 7) * .55
                 + np.random.default_rng(seed).normal(0, 1, L) * np.exp(-tt * 40) * .05)
        elif kind == 'bell':
            tt = np.arange(L) / sr
            s = sum(a * np.sin(TAU * 392.0 * r * tt) * np.exp(-tt * d) for r, a, d in
                    ((1, .5, 1.1), (2.0, .25, 1.6), (2.76, .18, 2.2), (5.4, .07, 3.5))) * .32
        else:  # 'win': the lyre's chord, plucked low to high, and the bell
            s = np.zeros(L)
            for j, f in enumerate((293.66, 349.23, 440.0, 587.33)):
                o = int(j * .09 * sr)
                s[o:] += _pluck(f, L - o, sr, .22, .6)
            tt = np.arange(L) / sr
            s += sum(a * np.sin(TAU * 587.33 * r * tt) * np.exp(-tt * d) for r, a, d in
                     ((1, .3, 1.0), (2.76, .1, 2.0))) * .25
        fx[i0:i0 + L] += s
    mixd = np.tanh((pad + fx) * 1.2) * .85
    st = np.stack([mixd, mixd], 1)
    data = (st * 32767).astype('<i2').tobytes()
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data)


# ---------- rendering ----------
def _encode(frames, draw, f0, path):
    tmp = path[:-4] + '.part.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for i in range(frames):
        ctx = cairo.Context(s)
        draw(ctx, i, f0 + i)
        s.flush()
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit('ffmpeg failed on ' + path)
    os.replace(tmp, path)


def render(scenes, out, events=(), work=None):
    """scenes: [(frames, draw(ctx, i_in_scene, i_global))]; events: [(seconds, kind)] for the sound"""
    out = os.path.abspath(out)
    work = os.path.abspath(work or os.path.splitext(out)[0] + '-parts')
    os.makedirs(work, exist_ok=True)
    parts, f0 = [], 0
    for k, (frames, draw) in enumerate(scenes):
        part = os.path.join(work, f'scene{k:02d}.mp4')
        _encode(frames, draw, f0, part)
        parts.append(part)
        f0 += frames
    lst = os.path.join(work, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    silent = os.path.join(work, 'video.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', silent], check=True)
    wav = os.path.join(work, 'sound.wav')
    soundtrack(wav, f0 / FPS + .2, events)
    tmp = out[:-4] + '.part.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)
    return f0


def still(scenes, i_global, path):
    """frame i_global of the episode at full size, as a PNG to look at"""
    f0 = 0
    for frames, draw in scenes:
        if i_global < f0 + frames:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            draw(cairo.Context(s), i_global - f0, i_global)
            s.write_to_png(path)
            return
        f0 += frames


def sheet(paths, out, w=270):
    """the stills side by side, w px each, to look at all of them in one picture"""
    ins = [a for p in paths for a in ('-i', p)]
    n = len(paths)
    vf = ''.join(f'[{k}:v]scale={w}:-1[s{k}];' for k in range(n)) + ''.join(f'[s{k}]' for k in range(n))
    vf += f'hstack=inputs={n}' if n > 1 else 'null'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', vf, out], check=True)


def main(scenes, events=(), stills=(), poster=None):
    """The command line of an episode file (epNNN.py, next to allegory.py or in ../engine):
         python3 ep007.py OUT              → OUT/ep007-ru.mp4, OUT/ep007-ro.mp4, OUT/ep007-en.mp4 and their posters
                                             OUT/ep007-ru.jpg …: frame `poster`, 540 px wide
         python3 ep007.py OUT stills       → full-size PNGs of `stills` ((name, frame), ...) in OUT/ep007-stills/,
                                             ru-<name>.png …, and each language's side by side in sheet-ru.png …
         a language at the end (ru, ro or en) makes only that one:  python3 ep007.py OUT stills ro
    """
    import sys
    args = sys.argv[1:]
    if not args:
        raise SystemExit('usage: python3 epNNN.py OUTDIR [stills] [ru|ro|en]')
    out = os.path.abspath(args[0])
    os.makedirs(out, exist_ok=True)
    name = os.path.splitext(os.path.basename(sys.argv[0]))[0]
    langs = [a for a in args[1:] if a in LANGS] or list(LANGS)
    total = sum(n for n, _ in scenes)
    try:
        for lg in langs:
            _LANG[0] = lg
            if 'stills' in args[1:]:
                d = os.path.join(out, name + '-stills')
                os.makedirs(d, exist_ok=True)
                paths = []
                for nm, fr in stills:
                    paths.append(os.path.join(d, f'{lg}-{nm}.png'))
                    still(scenes, fr, paths[-1])
                if paths:
                    sheet(paths, os.path.join(d, f'sheet-{lg}.png'))
                print(f'{lg}: {len(paths)} stills in {d}; the episode is {total} frames = {total / FPS:.1f} s')
                continue
            mp4 = os.path.join(out, f'{name}-{lg}.mp4')
            n = render(scenes, mp4, events() if callable(events) else events)
            if poster is not None:
                png = mp4[:-4] + '-poster.png'
                still(scenes, poster, png)
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', png, '-vf', 'scale=540:-2', '-q:v', '3',
                                mp4[:-4] + '.jpg'], check=True)
                os.remove(png)
            print(f'{lg}: rendered {n} frames = {n / FPS:.1f} s → {mp4}')
    finally:
        _LANG[0] = 'ru'
