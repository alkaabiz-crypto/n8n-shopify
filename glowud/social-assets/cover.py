import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G = sys.argv[1]; out = sys.argv[2]
F = os.path.join(G, "fonts"); C = os.path.join(G, "minimal", "cut4")
W, H = 2460, 936
BG_TOP, BG_BOT = (246, 243, 238), (234, 229, 221)
INK, SOFT = (58, 54, 50), (128, 121, 113)
bg = Image.new("RGB", (W, H))
d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)))
def f(n, s, w=None):
    x = ImageFont.truetype(os.path.join(F, n), s, layout_engine=ImageFont.Layout.RAQM)
    if w:
        try: x.set_variation_by_axes([w])
        except OSError: pass
    return x
def place(name, cx, base, h):
    im = Image.open(os.path.join(C, name)).convert("RGBA")
    s = h / im.height; im = im.resize((round(im.width * s), round(h)), Image.LANCZOS)
    x, y = round(cx - im.width / 2), round(base - im.height)
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).ellipse((x + im.width*0.1, base - 18, x + im.width*0.9, base + 22), fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    bg.paste((150, 140, 128), (0, 0), sh)
    bg.alpha_composite if False else None
    bg.paste(im, (x, y), im)
place("drone-h31-0.webp", 260, 770, 330)
place("heli-perfume-2.webp", 600, 770, 360)
place("car-fridge-2.webp", 1870, 770, 360)
place("power-bank-0.webp", 2205, 770, 320)
d = ImageDraw.Draw(bg)
def center(y, txt, font, fill, rtl=False, track=0):
    if track:
        widths = [d.textlength(c, font=font) for c in txt]; tw = sum(widths) + track * (len(txt) - 1)
        x = W / 2 - tw / 2
        for c, w in zip(txt, widths):
            d.text((x, y), c, font=font, fill=fill, anchor="ls"); x += w + track
        return
    d.text((W / 2, y), txt, font=font, fill=fill, anchor="ms", direction="rtl" if rtl else None, language="ar" if rtl else None)
center(330, "GLOWUD", f("Jost[wght].ttf", 120, 500), INK, track=34)
center(440, "Smart finds for home & car", f("Cormorant[wght].ttf", 76, 600), INK)
center(530, "اختيارات ذكية للبيت والسيارة", f("Tajawal-Medium.ttf", 58), INK, rtl=True)
center(640, "1-3 day UAE delivery  ·  Cash on delivery", f("Jost[wght].ttf", 40, 400), SOFT)
center(705, "توصيل خلال 1-3 أيام  ·  الدفع عند الاستلام", f("Tajawal-Medium.ttf", 40), SOFT, rtl=True)
bg.save(out, quality=95)
