"""Main photo for the Yellow Vibes vlog camera (noon): white background,
4K badge, feature icon grid, two camera angles and the real box contents
(hanging rope, USB-C cable, mini tripod base).

Usage: python render_yv_main.py <cutdir>
"""
import math, sys
from PIL import Image, ImageDraw
import render as R

C = sys.argv[1]
S = 2000
INK = (22, 24, 30)
GOLD = (236, 190, 92)
GREY = (110, 112, 120)
f = R.f
IX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
IB = R.IB


def cut(n):
    return Image.open(f'{C}/{n}.webp').convert('RGBA')


def badge(d, x, y):
    d.rounded_rectangle((x, y, x + 400, y + 260), 34, fill=INK)
    fo = f(IX, 170); w = d.textlength('4K', font=fo)
    d.text((x + (400 - w) / 2, y + 8), '4K', font=fo, fill=GOLD)
    fo2 = f(IB, 46); w2 = d.textlength('VIDEO', font=fo2)
    d.text((x + (400 - w2) / 2, y + 196), 'VIDEO', font=fo2, fill=(255, 255, 255))


def icon(d, kind, cx, cy):
    w = (255, 255, 255); lw = 9
    if kind == 'turn':
        d.arc((cx - 46, cy - 46, cx + 46, cy + 46), 200, 520, fill=w, width=lw)
        d.polygon([(cx + 40, cy - 34), (cx + 62, cy - 4), (cx + 22, cy - 6)], fill=w)
        fo = f(IX, 30); t = '180°'; tw = d.textlength(t, font=fo); d.text((cx - tw / 2, cy - 18), t, font=fo, fill=w)
    elif kind == 'steady':
        for i, dy in enumerate((-26, 0, 26)):
            pts = [(cx - 52 + k * 8, cy + dy + 8 * math.sin(k / 2.0)) for k in range(14)]
            d.line(pts, fill=w, width=lw - 2)
    elif kind == 'screen':
        d.rounded_rectangle((cx - 34, cy - 50, cx + 34, cy + 50), 10, outline=w, width=lw)
        d.rectangle((cx - 20, cy - 34, cx + 20, cy + 22), fill=w)
    elif kind == 'charge':
        d.rounded_rectangle((cx - 50, cy - 30, cx + 42, cy + 30), 10, outline=w, width=lw)
        d.rectangle((cx + 44, cy - 12, cx + 54, cy + 12), fill=w)
        d.polygon([(cx + 2, cy - 24), (cx - 20, cy + 4), (cx - 2, cy + 4), (cx - 8, cy + 24), (cx + 16, cy - 6), (cx - 2, cy - 6)], fill=w)
    elif kind == 'tripod':
        d.rounded_rectangle((cx - 16, cy - 50, cx + 16, cy - 10), 6, fill=w)
        for ex in (-46, 0, 46):
            d.line([(cx, cy - 12), (cx + ex, cy + 48)], fill=w, width=lw)
    elif kind == 'card':
        d.polygon([(cx - 34, cy - 48), (cx + 16, cy - 48), (cx + 34, cy - 30), (cx + 34, cy + 48), (cx - 34, cy + 48)], outline=w, width=lw)
        for k in range(3):
            d.line([(cx - 16 + k * 16, cy - 34), (cx - 16 + k * 16, cy - 14)], fill=w, width=6)


def grid(d, x, y):
    items = [('turn', '180° Turn'), ('steady', 'Anti-shake'), ('screen', 'Front screen'),
             ('charge', 'USB-C charge'), ('tripod', 'Tripod mount'), ('card', 'TF card')]
    for i, (k, t) in enumerate(items):
        cx0 = x + (i % 3) * 140; cy0 = y + (i // 3) * 170
        d.rounded_rectangle((cx0, cy0, cx0 + 124, cy0 + 124), 22, fill=INK)
        icon(d, k, cx0 + 62, cy0 + 62)
        fo = f(IB, 24); tw = d.textlength(t, font=fo); d.text((cx0 + 62 - tw / 2, cy0 + 132), t, font=fo, fill=GREY)


def acc(c, d, n, box, label):
    x0, y0, x1, y1 = box
    im = R.fit(cut(n), x1 - x0, y1 - y0 - 60)
    R.shadow_paste(c, im, (x0 + (x1 - x0 - im.width) // 2, y0 + (y1 - y0 - 60 - im.height) // 2), blur=24, off=14, alpha=50)
    fo = f(IB, 38); tw = d.textlength(label, font=fo); d.text(((x0 + x1) / 2 - tw / 2, y1 - 44), label, font=fo, fill=GREY)


c = R.canvas(); d = ImageDraw.Draw(c)
badge(d, 90, 90)
grid(d, 90, 400)
side = R.fit(cut('yv-side-clean'), 520, 1500)
R.shadow_paste(c, side, (900 + (520 - side.width) // 2, 230), alpha=70)
front = R.fit(cut('yv-cam'), 760, 1640)
R.shadow_paste(c, front, (1220 + (760 - front.width) // 2, 250), alpha=80)
d = ImageDraw.Draw(c)
acc(c, d, 'yv-rope', (70, 790, 330, 1500), 'Hanging rope')
acc(c, d, 'yv-cable', (330, 790, 620, 1500), 'USB-C cable')
acc(c, d, 'yv-base', (90, 1500, 600, 1950), 'Mini tripod')
R.save(c, 'yv5-1')
