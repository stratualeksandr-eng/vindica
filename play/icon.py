#!/usr/bin/env python3
"""Иконка версии для Google Play: чёрный мрамор с золотыми прожилками (узор личной красной иконки, перекрашенный),
то же золотое кольцо и V. Пишет play/res (иконки всех размеров, монохромную, экраны запуска) и play/store/icon-512.png.
Запуск из корня репозитория: python3 play/icon.py  (нужны Pillow, numpy, scipy)."""
import os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, 'android/app/src/main/res') + '/'
OUT = os.path.join(ROOT, 'play/res') + '/'
STORE = os.path.join(ROOT, 'play/store')
FONT = R + 'font/forum.ttf'

# ---- ground: the red marble's own veins, black stone, gold veins
src = np.asarray(Image.open(R + 'mipmap-xxxhdpi/ic_launcher_background.png').convert('L')).astype(np.float32)
F = np.fft.fftshift(np.fft.fft2(src - src.mean())); A = np.abs(F); h, w = A.shape
yy, xx = np.mgrid[:h, :w]; r = np.hypot(yy - h // 2, xx - w // 2)
for lo in range(40, 310, 6):                      # the fine periodic grid of the source texture
    m = (r >= lo) & (r < lo + 6)
    if m.any():
        med = np.median(A[m]); bad = m & (A > 5 * med); F[bad] *= med / A[bad]
L = np.real(np.fft.ifft2(np.fft.ifftshift(F))) + src.mean()
L = ndimage.gaussian_filter(ndimage.median_filter(L, size=5, mode='wrap'), 1.0, mode='wrap') / 255   # its woven pattern and dithering
lo, hi = np.percentile(L, 2), np.percentile(L, 99.7); t = np.clip((L - lo) / (hi - lo), 0, 1)
a = (t ** 2.5 * 0.78)[..., None]
img = np.array([0.072, 0.066, 0.060]) * (1 - a) + np.array([0.80, 0.67, 0.45]) * a
d = np.hypot(yy - 215.5, xx - 215.5) / 216
img *= (1.10 - 0.22 * np.clip(d, 0, 1.4))[..., None]
img += np.random.default_rng(11).normal(0, 1.1 / 255, img.shape[:2])[..., None]
bg = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
fg = Image.open(R + 'mipmap-xxxhdpi/ic_launcher_foreground.png').convert('RGBA')
comp = bg.copy(); comp.alpha_composite(fg)
def crop(c, size):
    o = (432 - c) / 2
    return comp.crop((round(o), round(o), round(o + c), round(o + c))).resize((size, size), Image.LANCZOS)

# ---- themed icon (Android 13+): a solid coin with the V cut out, not the outline ring of the personal version
mono = np.asarray(Image.open(R + 'mipmap-xxxhdpi/ic_launcher_monochrome.png').convert('RGBA')).astype(np.float32)[..., 3] / 255
dd = np.hypot(yy - 215.5, xx - 215.5)
ys, xs = np.nonzero(mono > 0.5); ro = np.percentile(np.hypot(ys - 215.5, xs - 215.5), 99.5)
vmask = np.where(dd < ro - 14, mono, 0)
S = 4; big = Image.new('L', (432 * S,) * 2, 0)
ImageDraw.Draw(big).ellipse(((215.5 - ro) * S, (215.5 - ro) * S, (215.5 + ro) * S, (215.5 + ro) * S), fill=255)
disc = np.asarray(big.resize((432, 432), Image.LANCZOS)).astype(np.float32) / 255
monoim = Image.new('RGBA', (432, 432), (255, 255, 255, 0))
monoim.putalpha(Image.fromarray((np.clip(disc * (1 - vmask), 0, 1) * 255).astype(np.uint8)))

for dn, s in {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}.items():
    os.makedirs(OUT + 'mipmap-' + dn, exist_ok=True); n = round(108 * s)
    bg.convert('RGB').resize((n, n), Image.LANCZOS).save(OUT + f'mipmap-{dn}/ic_launcher_background.png', optimize=True)
    monoim.resize((n, n), Image.LANCZOS).save(OUT + f'mipmap-{dn}/ic_launcher_monochrome.png', optimize=True)
    for f in ('ic_launcher.png', 'ic_launcher_round.png'):           # before Android 8: whole icons
        old = Image.open(R + f'mipmap-{dn}/{f}').convert('RGBA')
        im = crop(300.5, old.size[0]); im.putalpha(old.getchannel('A')); im.save(OUT + f'mipmap-{dn}/{f}', optimize=True)

# ---- launch screens: the round icon in place of the red one
rnd = crop(300.5, 384); m = Image.new('L', (384 * 4,) * 2, 0)
ImageDraw.Draw(m).ellipse((0, 0, 384 * 4 - 1, 384 * 4 - 1), fill=255); rnd.putalpha(m.resize((384, 384), Image.LANCZOS))
for f in sorted(glob.glob(R + 'drawable*/splash.png')):
    im = Image.open(f).convert('RGB'); arr = np.asarray(im).astype(int); g = arr[2, 2]
    ys, xs = np.nonzero(np.abs(arr - g).sum(-1) > 40)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); wv = max(x1 - x0 + 1, y1 - y0 + 1); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    new = im.convert('RGBA')
    ImageDraw.Draw(new).ellipse((cx - wv / 2 - 2, cy - wv / 2 - 2, cx + wv / 2 + 2, cy + wv / 2 + 2), fill=tuple(int(v) for v in g) + (255,))
    new.alpha_composite(rnd.resize((wv, wv), Image.LANCZOS), (round(cx - wv / 2), round(cy - wv / 2)))
    rel = f.replace(R, ''); os.makedirs(OUT + os.path.dirname(rel), exist_ok=True); new.convert('RGB').save(OUT + rel, optimize=True)

# ---- the store icon, 512 x 512: ring and V drawn anew (Forum's V), so they stay sharp
k = 4; C = 432 * k; c = C / 2
ring = Image.new('L', (C, C), 0); dr = ImageDraw.Draw(ring)
dr.ellipse((c - 112.6 * k, c - 112.6 * k, c + 112.6 * k, c + 112.6 * k), fill=255)
dr.ellipse((c - 107.7 * k, c - 107.7 * k, c + 107.7 * k, c + 107.7 * k), fill=0)
f0 = ImageFont.truetype(FONT, 1000); tt = Image.new('L', (1400, 1400), 0); ImageDraw.Draw(tt).text((200, 0), 'V', font=f0, fill=255)
gy, gx = np.nonzero(np.asarray(tt) > 127); bx0, bx1, by0, by1 = gx.min(), gx.max() + 1, gy.min(), gy.max() + 1
fs = int(round(1000 * 113 * k / (by1 - by0))); sc = fs / 1000; f2 = ImageFont.truetype(FONT, fs)
V = Image.new('L', (C, C), 0)
ImageDraw.Draw(V).text((215 * k - ((bx0 + bx1) / 2 - 200) * sc, 219 * k - ((by0 + by1) / 2) * sc), 'V', font=f2, fill=255)
ra = np.asarray(ring).astype(np.float32) / 255; va = np.asarray(V).astype(np.float32) / 255
sh = np.asarray(Image.fromarray((np.maximum(ra, va) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0 * k))).astype(np.float32) / 255
sh = np.roll(sh, int(round(2.2 * k)), axis=0) * 0.3
al = sh; rgb = np.zeros((C, C, 3))
for col, ca in ((np.array([230, 199, 146]) / 255, ra), (np.array([255, 246, 239]) / 255, va)):
    rgb = col * ca[..., None] + rgb * (1 - ca[..., None]); al = ca + al * (1 - ca)
fgs = Image.fromarray((np.clip(np.dstack([np.where(al[..., None] > 1e-6, rgb / np.maximum(al, 1e-6)[..., None], 0), al]), 0, 1) * 255).astype(np.uint8), 'RGBA')
big = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)).resize((C, C), Image.BICUBIC).convert('RGBA')
big.alpha_composite(fgs)
o = (C - 330 * k) // 2
st = np.asarray(big.crop((o, o, o + 330 * k, o + 330 * k)).resize((512, 512), Image.LANCZOS).convert('RGB')).astype(np.float32)
st += np.random.default_rng(7).normal(0, 1.3, st.shape[:2])[..., None]
os.makedirs(STORE, exist_ok=True)
Image.fromarray(np.clip(st, 0, 255).astype(np.uint8)).save(os.path.join(STORE, 'icon-512.png'), optimize=True)
print('готово:', OUT, STORE)
