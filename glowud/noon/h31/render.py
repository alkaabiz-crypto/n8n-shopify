"""Render extra noon images for the H31 drone (2000x2000, light minimal style)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

D = '/tmp/dr/'
OUT = '/tmp/dr/out/'
os.makedirs(OUT, exist_ok=True)
S = 2000
BG = (255, 255, 255)
INK = (38, 38, 40)
SUB = (120, 116, 110)
ACC = (226, 112, 52)  # drone's orange stripe
CARD = (246, 243, 239)

INTER_B = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
INTER_M = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
INTER_R = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
AR_B = D + 'Tajawal-Bold.ttf'
AR_M = D + 'Tajawal-Medium.ttf'

def f(p, s):
    return ImageFont.truetype(p, s)

def ar(p, s):
    return ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)

cut0 = Image.open(D + 'glowud_minimal_cut4_drone-h31-0.webp').convert('RGBA')  # front, LEAF
cut1 = Image.open(D + 'glowud_minimal_cut4_drone-h31-1.webp').convert('RGBA')  # top view


def fade(im, top=0, bottom=0):
    im = im.copy(); a = im.split()[3]; px = a.load(); w, h = im.size
    for y in range(h):
        k = 1.0
        if top and y < top: k = y / top
        if bottom and y > h - bottom: k = min(k, (h - y) / bottom)
        if k < 1:
            for x in range(w): px[x, y] = int(px[x, y] * k)
    im.putalpha(a); return im


def canvas():
    return Image.new('RGBA', (S, S), BG + (255,))


def shadow_paste(base, im, xy, blur=40, off=30, alpha=70):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: alpha if v > 10 else 0)
    sh.putalpha(a)
    pad = blur * 3
    big = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    big.paste(sh, (pad, pad), sh)
    big = big.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(big, (xy[0] - pad, xy[1] - pad + off))
    base.alpha_composite(im, xy)


def fit(im, w, h):
    im = im.copy()
    im.thumbnail((w, h), Image.LANCZOS)
    return im


def ctext(d, y, txt, font, fill, x=None):
    w = d.textlength(txt, font=font)
    d.text(((S - w) / 2 if x is None else x, y), txt, font=font, fill=fill)


def ctext_ar(d, y, txt, font, fill):
    bb = d.textbbox((0, 0), txt, font=font, direction='rtl', language='ar')
    w = bb[2] - bb[0]
    d.text(((S - w) / 2, y), txt, font=font, fill=fill, direction='rtl', language='ar')


def header(d, en, ar_txt, sub=None, y=140):
    ctext(d, y, en, f(INTER_B, 92), INK)
    ctext_ar(d, y + 130, ar_txt, ar(AR_B, 76), SUB)
    if sub:
        ctext(d, y + 250, sub, f(INTER_R, 46), SUB)


def save(im, name):
    im.convert('RGB').save(OUT + name, quality=94)


# 3: screen remote: no phone needed
im = canvas(); d = ImageDraw.Draw(im)
header(d, 'Watch live on the remote', 'شاهد البث مباشرة على شاشة الريموت',
       'Built-in screen. No phone or app needed.')
# crop the remote area from cut0 (lower part)
rem = fade(cut0.crop((int(cut0.width*0.19), int(cut0.height * 0.60), int(cut0.width*0.81), cut0.height)), top=90)
rem = fit(rem, 1500, 1150)
shadow_paste(im, rem, ((S - rem.width) // 2, 640))
save(im, 'h31-3-screen.jpg')

# 4: features grid
im = canvas(); d = ImageDraw.Draw(im)
header(d, 'Easy to fly from day one', 'سهلة الطيران من أول يوم')
feats = [
    ('One-key take-off', 'إقلاع وهبوط بزر واحد'),
    ('Headless mode', 'وضع بدون اتجاه للمبتدئين'),
    ('Stable hover', 'ثبات عالي في الجو'),
    ('90° camera tilt', 'إمالة الكاميرا 90 درجة'),
    ('Gesture photos', 'تصوير بإشارة اليد'),
    ('360° flips + 3 speeds', 'حركات 360 درجة و3 سرعات'),
]
dr = fit(cut1, 760, 760)
shadow_paste(im, dr, ((S - dr.width) // 2, 470))
cw, ch, gap = 860, 190, 40
y0 = 1300
for i, (en, a) in enumerate(feats):
    col, row = i % 2, i // 2
    x = (S - (cw * 2 + gap)) // 2 + col * (cw + gap)
    y = y0 + row * (ch + 30)
    d.rounded_rectangle((x, y, x + cw, y + ch), 36, fill=CARD)
    d.ellipse((x + 40, y + ch / 2 - 14, x + 68, y + ch / 2 + 14), fill=ACC)
    d.text((x + 100, y + 34), en, font=f(INTER_B, 54), fill=INK)
    d.text((x + cw - 40, y + 112), a, font=ar(AR_M, 46), fill=SUB, anchor='ra', direction='rtl', language='ar')
save(im, 'h31-4-features.jpg')

# 5: in the box
im = canvas(); d = ImageDraw.Draw(im)
header(d, 'Ready to fly, ready to gift', 'جاهزة للطيران وجاهزة كهدية',
       'One-key take-off. Live view on the remote.')
big = fit(cut0, 1300, 1250)
shadow_paste(im, big, ((S - big.width) // 2, 650))
save(im, 'h31-5-inbox.jpg')

# 7: gift / who it's for
im = canvas(); d = ImageDraw.Draw(im)
header(d, 'A gift they will actually use', 'هدية يستخدمونها فعلاً',
       'Beach days, desert trips, family outings, travel vlogs.')
dr = fit(cut1, 1250, 1150)
shadow_paste(im, dr, ((S - dr.width) // 2, 700))
ctext(d, 1880, 'Please fly safely and follow UAE drone rules.', f(INTER_R, 36), SUB)
save(im, 'h31-7-gift.jpg')


# 1: main, no text, same look
im = canvas()
big = fit(cut0, 1500, 1600)
shadow_paste(im, big, ((S - big.width) // 2, (S - big.height) // 2 - 30))
save(im, 'h31-1-main.jpg')

def simple(name, cut, en, a, sub, w=1400, h=1150, rot=0):
    im = canvas(); d = ImageDraw.Draw(im)
    header(d, en, a, sub)
    c = cut.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else cut
    c = fit(c, w, h)
    shadow_paste(im, c, ((S - c.width) // 2, 650 + (1250 - c.height) // 2))
    save(im, name)

simple('h31-2-top.jpg', cut1, 'Compact and travel-ready', 'صغيرة وسهلة الحمل في رحلاتك', 'Packs into its case for beach days and desert trips.')
simple('h31-8-flips.jpg', cut1, 'Smooth 360° flips', 'حركات 360 درجة بضغطة زر', 'One button for an instant flip in the air.', rot=-14, w=1300)
simple('h31-9-hover.jpg', cut0, 'Steady hover', 'ثبات عالي في الجو', 'Optical-flow sensor keeps it in place for calm shots.', w=1250)
simple('h31-10-speeds.jpg', cut1, '3 speeds for every pilot', '3 سرعات تناسب الجميع', 'Slow for filming, medium for fun, fast for racing.', rot=12, w=1300)
print(sorted(os.listdir(OUT)))
