import sys
sys.path.insert(0, "/home/claude/mw/glowud/minimal")
import minimal as m
from minimal import px, W, H, INK, SOFT, FAINT, font, center, brand, price_line, background
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
SRC = "/home/claude/n8n-shopify/glowud/oneoff/src/"
spec = dict(en="LED Matrix Panel", ar="لوحة LED للسيارة", price=199, was=279)

def crop(n, box):
    im = Image.open(f"{SRC}led-{n}.jpg").convert("RGB")
    w, h = im.size
    return im.crop((round(box[0]*w), round(box[1]*h), round(box[2]*w), round(box[3]*h)))

def card(canvas, im, cx, cy, maxw, maxh, r=28):
    s = min(maxw / im.width, maxh / im.height)
    p = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    p = p.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    x, y = round(cx - p.width/2), round(cy - p.height/2)
    mask = Image.new("L", p.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, p.width-1, p.height-1), radius=px(r), fill=255)
    sh = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((x+px(6), y+px(20), x+p.width-px(6), y+p.height+px(16)), radius=px(r), fill=90)
    canvas.paste(Image.new("RGB", canvas.size, (120, 108, 96)), (0, 0), sh.filter(ImageFilter.GaussianBlur(px(28))))
    canvas.paste(p, (x, y), mask)
    return (x, y, x+p.width, y+p.height)

serif = font("Cormorant[wght].ttf", px(56), 600)
serif2 = font("Cormorant[wght].ttf", px(48), 600)
ar = font("Tajawal-Medium.ttf", px(36))
en_s = font("Jost[wght].ttf", px(31), 400)
ar_s = font("Tajawal-Medium.ttf", px(31))
out = []

# 1: the panel in use on a rear window
s = background(W, H); d = ImageDraw.Draw(s); brand(d)
b = card(s, crop(1, (0.16, 0.03, 0.79, 0.49)), W/2, px(500), px(940), px(720))
y = b[3] + px(80)
center(d, y, spec["en"], serif, INK)
center(d, y+px(82), spec["ar"], ar, SOFT, rtl=True)
price_line(d, y+px(160), spec)
out.append(s)

# 2: the app
s = background(W, H); d = ImageDraw.Draw(s); brand(d)
b = card(s, crop(3, (0.36, 0.0, 0.99, 0.63)), W/2, px(560), px(860), px(800))
y = b[3] + px(70)
center(d, y, "Your message, from your phone", serif2, INK)
center(d, y+px(74), "رسالتك من جوالك", ar, SOFT, rtl=True)
center(d, y+px(140), "Text, emoji, clock and music modes in the app", en_s, SOFT)
out.append(s)

# 3: size and setup
s = background(W, H); d = ImageDraw.Draw(s); brand(d)
b = card(s, crop(5, (0.0, 0.0, 1.0, 0.545)), W/2, px(430), px(960), px(560))
y = b[3] + px(70)
for e, a in [("Flexible 37 × 9 cm panel, bright day and night", "لوحة مرنة 37 × 9 سم، واضحة ليلاً ونهاراً"),
             ("USB powered, the 4.4 m cable hides in the trim", "تعمل بمنفذ USB، والسلك يختفي داخل الحواف")]:
    center(d, y, e, en_s, INK); center(d, y+px(50), a, ar_s, SOFT, rtl=True); y += px(135)
d.line([(W/2-px(40), y+px(5)), (W/2+px(40), y+px(5))], fill=FAINT, width=px(2))
center(d, y+px(40), "Delivered in 1-3 days across the UAE. Cash on delivery.", font("Jost[wght].ttf", px(27), 400), SOFT)
center(d, y+px(82), "توصيل خلال 1-3 أيام لكل الإمارات. الدفع عند الاستلام.", font("Tajawal-Medium.ttf", px(28)), SOFT, rtl=True)
price_line(d, y+px(150), spec)
out.append(s)

import os
o = "/home/claude/n8n-shopify/glowud/social-assets/posts/led-matrix-v2"; os.makedirs(o, exist_ok=True)
for i, im in enumerate(out, 1):
    sm = im.resize((1080, 1350), Image.LANCZOS)
    sm.save(f"{o}/{i}.jpg", quality=93)
    top, bot = sm.getpixel((540, 2)), sm.getpixel((540, 1347))
    p = Image.new("RGB", (1080, 1777), bot); p.paste(Image.new("RGB", (1080, 213), top), (0, 0)); p.paste(sm, (0, 213))
    p.save(f"{o}/p{i}.jpg", quality=93)
# store square
sq = background(2048, 2048)
card(sq, crop(1, (0.16, 0.03, 0.79, 0.49)), 1024, 1024, 1800, 1640)
sq.save("/home/claude/n8n-shopify/glowud/social-assets/store/led-matrix.jpg", quality=92)
sheet = Image.new("RGB", (1620, 675), "white")
for i, im in enumerate(out): sheet.paste(im.resize((540, 675)), (540*i, 0))
sheet.save("/tmp/led/sheet.png")
