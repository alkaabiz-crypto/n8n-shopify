"""Minimal Glowud product images: one clean, upscaled product on a soft neutral background.

Usage:
  python minimal.py cut <photos_dir>   # cut out and upscale every carousel photo (skips done ones)
  python minimal.py compose            # build slides, store squares and contact sheets
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, features

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "content"))
import carousels  # noqa: E402

FONTS = os.path.join(ROOT, "fonts")
CUT = os.path.join(HERE, "cut")
OUT = os.path.join(HERE, "out")
W, H = 1080, 1350

# Soft warm neutrals. Text is grey-brown, never pure black on white.
BG_TOP, BG_BOT = (246, 243, 238), (234, 229, 221)
INK = (58, 54, 50)
SOFT = (128, 121, 113)
FAINT = (170, 163, 154)

# Per product: which photos to use (index into imgs) and an optional crop box
# (fractions x0, y0, x1, y1) applied before the cutout, to drop people or text.
PICK = {
    "hot-air-styler": [(0, (0.0, 0.3, 0.42, 1.0))],
    "curling-wand": [(1, None), (0, (0.0, 0.0, 0.55, 1.0))],
    "charging-station": [(1, None), (0, None)],
    "fm-transmitter": [(1, None), (0, (0.0, 0.25, 1.0, 1.0))],
    "hepu-holder": [(0, None), (1, (0.0, 0.3, 1.0, 1.0))],
    "led-matrix": [(0, (0.0, 0.25, 0.6, 0.75))],
    "door-light": [(1, None), (2, None)],
    "fireplace-heater": [(0, (0.2, 0.2, 0.8, 1.0)), (2, (0.3, 0.3, 0.75, 0.75))],
    "fitness-band": [(0, None), (2, None)],
    "magnetic-holder": [(0, None), (2, (0.0, 0.3, 1.0, 1.0))],
    "cable-240w": [(0, None), (1, (0.0, 0.25, 1.0, 1.0))],
    "auto-eject": [(2, (0.0, 0.0, 1.0, 0.62)), (1, (0.1, 0.25, 0.9, 0.85))],
    "drone-h31": [(0, None), (1, None)],
    "earbuds": [(2, None), (0, None)],
    "roof-star-light": [(2, None)],
    "power-bank": [(0, None), (1, None)],
    "car-fridge": [(2, None), (0, None)],
    "sunshade": [(0, None), (2, None)],
    "retractable-charger": [(0, None), (1, (0.0, 0.25, 1.0, 1.0))],
    "car-kettle": [(2, (0.25, 0.0, 1.0, 1.0)), (0, None)],
    "car-bed": [(0, None)],
    "scratch-remover": [(0, (0.0, 0.0, 1.0, 0.5))],
    "seat-organizer": [(2, None), (1, None)],
    "heli-perfume": [(2, None), (0, None)],
    "starry-sky-car-diffuser": [(0, None)],
}

if not features.check("raqm"):
    sys.exit("Pillow has no raqm support: Arabic text would render broken")


def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size, layout_engine=ImageFont.Layout.RAQM)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except OSError:
            pass
    return f


def cut_name(key, i, crop):
    return os.path.join(CUT, f"{key}-{i}{'-c' if crop else ''}.webp")


# ---------- stage 1: cutout + upscale ----------

def cut_all(photos):
    import numpy as np
    import torch
    from rembg import new_session, remove
    from spandrel import ModelLoader

    torch.set_num_threads(os.cpu_count() or 4)
    session = new_session("isnet-general-use")
    model = ModelLoader().load_from_file(os.environ.get("ESRGAN", "/tmp/RealESRGAN_x2plus.pth")).eval()
    os.makedirs(CUT, exist_ok=True)

    def upscale(rgb):
        t = torch.from_numpy(np.asarray(rgb, dtype=np.float32) / 255.0).permute(2, 0, 1)[None]
        with torch.no_grad():
            o = model(t)[0].clamp(0, 1).permute(1, 2, 0).numpy()
        return Image.fromarray((o * 255.0 + 0.5).astype("uint8"))

    jobs = set()
    for key, spec in carousels.CAROUSELS.items():
        for i, crop in PICK.get(key, []):
            jobs.add((key, i, crop))
        for i in range(len(spec["imgs"])):  # every photo uncropped too, for the review sheet
            jobs.add((key, i, None))
    for key, i, crop in sorted(jobs, key=str):
        dst = cut_name(key, i, crop)
        if os.path.exists(dst):
            continue
        img = Image.open(os.path.join(photos, carousels.CAROUSELS[key]["imgs"][i])).convert("RGB")
        if crop:
            w, h = img.size
            img = img.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
        rgba = remove(img, session=session, post_process_mask=True)
        a = rgba.getchannel("A").point(lambda v: 0 if v < 12 else v)
        box = a.getbbox()
        if not box:
            print("empty cutout", dst)
            continue
        pad = 8
        box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, img.width), min(box[3] + pad, img.height))
        rgb, a = img.crop(box), a.crop(box)
        s = min(1.0, 760 / max(rgb.size))
        if s < 1:
            rgb = rgb.resize((round(rgb.width * s), round(rgb.height * s)), Image.LANCZOS)
            a = a.resize(rgb.size, Image.LANCZOS)
        big = upscale(rgb)
        big.putalpha(a.resize(big.size, Image.LANCZOS))
        big.save(dst, "WEBP", quality=92, method=6)
        print("cut", dst, big.size, flush=True)


# ---------- stage 2: compose ----------

def background(w, h):
    bg = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(bg)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(round(BG_TOP[k] + (BG_BOT[k] - BG_TOP[k]) * t) for k in range(3)))
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse((w * 0.1, h * 0.12, w * 0.9, h * 0.7), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(w // 6))
    return Image.composite(Image.new("RGB", (w, h), (250, 248, 245)), bg, glow.point(lambda v: v * 0.55))


def place(canvas, cut, cx, cy, maxw, maxh):
    s = min(maxw / cut.width, maxh / cut.height)
    p = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS)
    x, y = round(cx - p.width / 2), round(cy - p.height / 2)
    a = p.getchannel("A")
    # Soft contact shadow under the product, plus a faint drop shadow of its shape.
    sh = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(sh).ellipse((x + p.width * 0.12, y + p.height - 22, x + p.width * 0.88, y + p.height + 22), fill=70)
    drop = Image.new("L", canvas.size, 0)
    drop.paste(a.point(lambda v: v * 0.16), (x, y + 18))
    total = ImageChops.lighter(sh.filter(ImageFilter.GaussianBlur(26)), drop.filter(ImageFilter.GaussianBlur(22)))
    canvas.paste(Image.new("RGB", canvas.size, (120, 108, 96)), (0, 0), total)
    canvas.paste(p, (x, y), p)
    return (x, y, x + p.width, y + p.height)


def tracked(d, xy, text, f, fill, spacing):
    x, y = xy
    total = sum(d.textlength(c, font=f) for c in text) + spacing * (len(text) - 1)
    x -= total / 2
    for c in text:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + spacing


def center(d, y, text, f, fill, rtl=False):
    kw = {"direction": "rtl", "language": "ar"} if rtl else {}
    w = d.textlength(text, font=f, **kw)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, **kw)


def brand(d):
    tracked(d, (W / 2, 70), "GLOWUD", font("Jost[wght].ttf", 24, 500), SOFT, 9)


def price_line(d, y, spec):
    f = font("Jost[wght].ttf", 30, 500)
    fw = font("Jost[wght].ttf", 26, 400)
    a, b = f"AED {spec['price']}", f"{spec['was']}"
    wa, wb = d.textlength(a, font=f), d.textlength(b, font=fw)
    x = (W - wa - 18 - wb) / 2
    d.text((x, y), a, font=f, fill=INK)
    bx = x + wa + 18
    d.text((bx, y + 3), b, font=fw, fill=FAINT)
    d.line([(bx - 2, y + 20), (bx + wb + 2, y + 20)], fill=FAINT, width=2)


def load_cut(key, i, crop):
    p = cut_name(key, i, crop)
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None


def slides(key, spec):
    cuts = [c for c in (load_cut(key, i, crop) for i, crop in PICK.get(key, [])) if c]
    if not cuts:
        return []
    serif = font("Cormorant[wght].ttf", 56, 600)
    ar = font("Tajawal-Medium.ttf", 36)
    small_en = font("Jost[wght].ttf", 27, 400)
    small_ar = font("Tajawal-Medium.ttf", 28)
    out = []

    s = background(W, H)
    d = ImageDraw.Draw(s)
    place(s, cuts[0], W / 2, 560, 760, 700)
    brand(d)
    center(d, 1000, spec["en"], serif, INK)
    center(d, 1082, spec["ar"], ar, SOFT, rtl=True)
    price_line(d, 1160, spec)
    out.append(s)

    s = background(W, H)
    d = ImageDraw.Draw(s)
    place(s, cuts[1] if len(cuts) > 1 else cuts[0].transpose(Image.FLIP_LEFT_RIGHT), W / 2, 580, 820, 760)
    brand(d)
    center(d, 1060, spec["hook"][0], font("Cormorant[wght].ttf", 50, 600), INK)
    center(d, 1136, spec["hook"][1], ar, SOFT, rtl=True)
    out.append(s)

    s = background(W, H)
    d = ImageDraw.Draw(s)
    place(s, cuts[0], W / 2, 380, 460, 420)
    brand(d)
    y = 720
    for en, a in spec["lines"]:
        center(d, y, en, small_en, INK)
        center(d, y + 46, a, small_ar, SOFT, rtl=True)
        y += 140
    d.line([(W / 2 - 40, y + 10), (W / 2 + 40, y + 10)], fill=FAINT, width=2)
    center(d, y + 50, "Delivered in 1-3 days across the UAE. Cash on delivery.", font("Jost[wght].ttf", 24, 400), SOFT)
    center(d, y + 92, "توصيل خلال 1-3 أيام لكل الإمارات. الدفع عند الاستلام.", font("Tajawal-Medium.ttf", 25), SOFT, rtl=True)
    price_line(d, y + 160, spec)
    out.append(s)
    return out


def store_square(cut, size=2048):
    s = background(size, size)
    place(s, cut, size / 2, size * 0.48, size * 0.74, size * 0.7)
    return s


def sheet(items, path, cols=6, tw=300):
    th = int(tw * 1.25) + 30
    rows = (len(items) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255))
    d = ImageDraw.Draw(sh)
    f = font("Jost[wght].ttf", 18, 500)
    for n, (label, im) in enumerate(items):
        x, y = (n % cols) * tw, (n // cols) * th
        t = im.copy()
        t.thumbnail((tw - 6, th - 36))
        sh.paste(t, (x + 3, y + 3))
        d.text((x + 6, y + th - 28), label, font=f, fill=(0, 0, 0))
    sh.save(path, quality=85)


def compose():
    os.makedirs(OUT, exist_ok=True)
    review, firsts = [], []
    for key, spec in carousels.CAROUSELS.items():
        for i in range(len(spec["imgs"])):
            c = load_cut(key, i, None)
            if c:
                review.append((f"{key} {i}", store_square(c, 600)))
        ss = slides(key, spec)
        if not ss:
            continue
        d = os.path.join(OUT, "carousels", key)
        os.makedirs(d, exist_ok=True)
        for n, s in enumerate(ss, 1):
            s.save(os.path.join(d, f"{n}.jpg"), quality=93)
        firsts += [(f"{key} {n}", s) for n, s in enumerate(ss, 1)]
        sq = os.path.join(OUT, "store")
        os.makedirs(sq, exist_ok=True)
        store_square(load_cut(key, *PICK[key][0])).save(os.path.join(sq, f"{key}.jpg"), quality=92)
    sheet(review, os.path.join(OUT, "cutouts.jpg"))
    sheet(firsts, os.path.join(OUT, "slides.jpg"), cols=6)


if __name__ == "__main__":
    if sys.argv[1] == "cut":
        cut_all(sys.argv[2])
    else:
        compose()
