"""Render Glowud TikTok/Reels videos and Instagram images from product photos.

Usage: python render.py <images_dir> <out_dir> [codes...]
Each frame is drawn with Pillow (with libraqm for Arabic shaping) and piped to ffmpeg.
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, features

import specs
import carousels

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(ROOT, "fonts")
LOGO = os.path.join(ROOT, "brand", "glowud-logo-light.png")

W, H, FPS = 1080, 1920, 30
INK = (28, 26, 36)
GOLD = (200, 151, 62)
SAND = (244, 236, 225)
HOOK_S, BEAT_S, END_S, XF = 2.4, 2.1, 2.6, 0.3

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


F_EN = lambda s: font("Jost[wght].ttf", s, 600)
F_SERIF = lambda s: font("Cormorant[wght].ttf", s, 700)
F_AR = lambda s: font("Tajawal-Bold.ttf", s)


def wrap(draw, text, f, maxw, rtl=False):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        kw = {"direction": "rtl", "language": "ar"} if rtl else {}
        if draw.textlength(t, font=f, **kw) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(en, ar, y, en_size=68, ar_size=64, color=(255, 255, 255), box=True):
    """Return an RGBA layer with centred English and Arabic lines from y."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    maxw = W - 110
    rows = []
    if ar:
        ar = ar.replace("1-3", "1 إلى 3")
        fa = F_AR(ar_size)
        rows += [(l, fa, True) for l in wrap(d, ar, fa, maxw, True)]
    if en:
        fe = F_EN(en_size)
        rows += [(l, fe, False) for l in wrap(d, en, fe, maxw)]
    heights = []
    for line, f, rtl in rows:
        kw = {"direction": "rtl", "language": "ar"} if rtl else {}
        bb = d.textbbox((0, 0), line, font=f, **kw)
        heights.append((bb, kw))
    gap = 18
    total = sum(bb[3] - bb[1] for bb, _ in heights) + gap * (len(rows) - 1)
    if box and rows:
        widest = max(bb[2] - bb[0] for bb, _ in heights)
        pad = 34
        d.rounded_rectangle(
            [(W - widest) / 2 - pad, y - pad, (W + widest) / 2 + pad, y + total + pad],
            radius=36, fill=(20, 18, 26, 190))
    if not box and rows:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sy = y
        for (line, f, rtl), (bb, kw) in zip(rows, heights):
            sd.text(((W - (bb[2] - bb[0])) / 2 - bb[0], sy - bb[1] + 4), line, font=f, fill=(0, 0, 0, 200), **kw)
            sy += bb[3] - bb[1] + gap
        layer = Image.alpha_composite(layer, sh.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(layer)
    cy = y
    for (line, f, rtl), (bb, kw) in zip(rows, heights):
        w = bb[2] - bb[0]
        c = GOLD if rtl else color
        d.text(((W - w) / 2 - bb[0], cy - bb[1]), line, font=f, fill=c, **kw)
        cy += bb[3] - bb[1] + gap
    return layer, total


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    im = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def load(code, imgdir):
    p, i = code[0], int(code[1:])
    return Image.open(os.path.join(imgdir, specs.IMG[p][i])).convert("RGB")


CARD, CARD_Y, RADIUS = 920, 560, 52


def backdrop(img):
    """Brand gradient with a soft glow tinted by the photo's own colour."""
    tint = img.resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    top, bot = (24, 22, 32), (12, 11, 16)
    grad = Image.linear_gradient("L").resize((W, H))
    bg = Image.composite(Image.new("RGB", (W, H), bot), Image.new("RGB", (W, H), top), grad)
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gc = tuple(int(0.55 * a + 0.45 * b) for a, b in zip(tint, GOLD))
    ImageDraw.Draw(glow).ellipse([60, CARD_Y - 140, W - 60, CARD_Y + CARD + 140], fill=gc)
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    return Image.blend(bg, ImageChops.add(bg, glow), 0.55)


def grade(img):
    img = ImageEnhance.Contrast(img).enhance(1.06)
    img = ImageEnhance.Color(img).enhance(1.08)
    return ImageEnhance.Sharpness(img).enhance(1.15)


_MASK = None


def card_mask():
    global _MASK
    if _MASK is None:
        m = Image.new("L", (CARD * 2, CARD * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, CARD * 2 - 1, CARD * 2 - 1], radius=RADIUS * 2, fill=255)
        _MASK = m.resize((CARD, CARD), Image.LANCZOS)
    return _MASK


def shadow_layer():
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [(W - CARD) // 2, CARD_Y + 28, (W + CARD) // 2, CARD_Y + CARD + 40], radius=RADIUS, fill=(0, 0, 0, 170))
    return sh.filter(ImageFilter.GaussianBlur(38))


class Scene:
    """One photo on a rounded card with a slow push-in, over the brand backdrop."""

    def __init__(self, img, text_layer, dur, zoom_dir, chip=None):
        self.dur = dur
        img = grade(img)
        base = backdrop(img)
        sh = shadow_layer()
        base.paste(sh, (0, 0), sh)
        if chip is not None:
            base.paste(chip, (0, 0), chip)
        self.base = base
        side = int(CARD * 1.12)
        self.src = cover(img, side, side)
        self.text = text_layer
        self.zoom_dir = zoom_dir

    def frame(self, t):
        k = t / self.dur
        e = k * k * (3 - 2 * k)
        z = 1.12 - 0.12 * (1 - e if self.zoom_dir > 0 else e)
        side = int(CARD * z)
        fg = self.src.resize((side, side), Image.BILINEAR) if side != self.src.width else self.src
        o = (side - CARD) // 2
        fg = fg.crop((o, o, o + CARD, o + CARD))
        out = self.base.copy()
        out.paste(fg, ((W - CARD) // 2, CARD_Y), card_mask())
        if self.text:
            a = min(1.0, t / 0.4)
            ease = 1 - (1 - a) ** 3
            tl = self.text
            if a < 1:
                tl = self.text.copy()
                tl.putalpha(tl.getchannel("A").point(lambda v: int(v * ease)))
            out.paste(tl, (0, int(36 * (1 - ease))), tl)
        return out


def price_chip(spec):
    p = specs.PRODUCTS[spec["p"]]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fe, fa = F_EN(40), F_AR(40)
    en = f"AED {p['price']}"
    ar = "الدفع عند الاستلام"
    we = d.textlength(en, font=fe)
    wa = d.textlength(ar, font=fa, direction="rtl", language="ar")
    gap, pad = 34, 40
    total = we + wa + gap * 2 + 6 + pad * 2
    x0, y0 = (W - total) / 2, CARD_Y + CARD + 64
    d.rounded_rectangle([x0, y0, x0 + total, y0 + 84], radius=42, fill=(255, 255, 255, 22), outline=GOLD + (150,), width=2)
    d.text((x0 + pad, y0 + 42), en, font=fe, fill=GOLD, anchor="lm")
    d.ellipse([x0 + pad + we + gap - 3, y0 + 39, x0 + pad + we + gap + 3, y0 + 45], fill=SAND)
    d.text((x0 + total - pad, y0 + 44), ar, font=fa, fill=SAND, anchor="rm", direction="rtl", language="ar")
    return layer


def headline(en, ar, size=1.0):
    """Hook and beat text in the top safe zone, no box."""
    return text_block(en, ar, 190, int(66 * size), int(72 * size), SAND, box=False)[0]


def end_card(spec):
    p = specs.PRODUCTS[spec["p"]]
    img = Image.new("RGB", (W, H), INK)
    glow = Image.new("RGB", (W, H), INK)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([140, 420, 940, 1220], fill=(90, 66, 34))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(160)), 0.9)
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.crop(logo.getbbox())
    lw = 760
    logo = logo.resize((lw, int(lw * logo.height / logo.width)), Image.LANCZOS)
    img.paste(logo, ((W - lw) // 2, 520), logo)
    if spec.get("greeting"):
        layer, _ = text_block("glowud.ae", "عطر ونور لبيتك", 880, 56, 64, SAND, box=False)
        img.paste(layer, (0, 0), layer)
        return img
    layer, h1 = text_block(f"{p['en']} · AED {p['price']}", f"{p['ar']} · {p['price']} درهم", 820, 52, 58, SAND, box=False)
    img.paste(layer, (0, 0), layer)
    layer, _ = text_block("Delivered in 1-3 days · Pay cash on delivery", "توصيل 1-3 أيام · دفع عند الاستلام", 820 + h1 + 120, 44, 54)
    img.paste(layer, (0, 0), layer)
    layer, _ = text_block("Link in bio", "الرابط في البايو", 1500, 48, 52, SAND, box=False)
    img.paste(layer, (0, 0), layer)
    return img


def big_number(n):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = F_SERIF(420)
    bb = d.textbbox((0, 0), n, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 660 - bb[1]), n, font=f, fill=GOLD + (235,))
    return layer


def build_scenes(spec, imgdir):
    imgs = [load(c, imgdir) for c in spec["imgs"]]
    chip = None if spec.get("greeting") else price_chip(spec)
    scenes = []
    hook_layer = headline(spec["hook"][0], spec["hook"][1], 1.08)
    if spec.get("big"):
        nb = big_number(spec["big"])
        nb.paste(hook_layer, (0, 0), hook_layer)
        hook_layer = nb
    scenes.append(Scene(imgs[0], hook_layer, HOOK_S, 1, chip))
    for i, (en, ar) in enumerate(spec["beats"]):
        scenes.append(Scene(imgs[(i + 1) % len(imgs)], headline(en, ar), BEAT_S, -1 if i % 2 else 1, chip))
    return scenes


def music_args(dur, on):
    if not on:
        return ["-f", "lavfi", "-t", f"{dur}", "-i", "anullsrc=r=44100:cl=stereo"]
    # Warm major-key piano loop from music/gen.py (the old minor drone sounded eerie).
    wav = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music", "warm.wav")
    if not os.path.exists(wav):
        gen = os.path.join(os.path.dirname(wav), "gen.py")
        subprocess.run([sys.executable, gen, wav, "40"], check=True)
    return ["-t", f"{dur}", "-i", wav]


def render_video(code, imgdir, outdir):
    spec = specs.VIDEOS[code]
    scenes = build_scenes(spec, imgdir)
    end = end_card(spec)
    total = sum(s.dur for s in scenes) + END_S
    path = os.path.join(outdir, "videos", f"glowud-{code}.mp4")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    afade = f"volume=0.8,afade=t=in:d=0.5,afade=t=out:st={total - 1.5:.2f}:d=1.5"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + music_args(total, spec["music"]) + [
           "-af", afade, "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    timeline = []
    t0 = 0
    for s in scenes:
        timeline.append((t0, s))
        t0 += s.dur
    nframes = int(total * FPS)
    prev = None
    thumb = None
    for n in range(nframes):
        t = n / FPS
        if t >= t0:
            fr = end
            if t - t0 < XF and prev is not None:
                fr = Image.blend(prev, end, (t - t0) / XF)
        else:
            idx = max(i for i, (st, _) in enumerate(timeline) if st <= t)
            st, s = timeline[idx]
            fr = s.frame(t - st)
            if idx > 0 and t - st < XF:
                pst, ps = timeline[idx - 1]
                fr = Image.blend(ps.frame(t - pst), fr, (t - st) / XF)
            if t0 - t <= 1 / FPS * 1.5:
                prev = fr
        if n == int(1.2 * FPS):
            thumb = fr.copy()
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for {code}")
    cov = os.path.join(outdir, "covers", f"glowud-{code}.jpg")
    os.makedirs(os.path.dirname(cov), exist_ok=True)
    thumb.save(cov, quality=88)
    return path


def feed_image(p, imgdir, outdir):
    """1080x1350 Instagram feed post and 1080x1920 story for one product."""
    prod = specs.PRODUCTS[p]
    first = {"R": "Q1", "Q": "Q3", "Z": "Z1", "C": "S0", "P": "M0"}.get(p, f"{p}0")
    img = load(first, imgdir)
    os.makedirs(os.path.join(outdir, "images"), exist_ok=True)
    for kind, (w, h) in {"feed": (1080, 1350), "story": (1080, 1920)}.items():
        canvas = Image.new("RGB", (w, h), INK)
        photo = cover(img, w, w)
        canvas.paste(photo, (0, 0))
        fade = Image.new("L", (1, 256))
        for y in range(256):
            fade.putpixel((0, y), int(255 * max(0, (y - 90) / 166)))
        fade = fade.resize((w, int(w * 0.45)))
        canvas.paste(Image.new("RGB", fade.size, INK), (0, w - fade.size[1]), fade)
        d = ImageDraw.Draw(canvas)
        base = w + (40 if kind == "feed" else 120)
        global H
        oldH, H = H, h
        layer, th = text_block(prod["en"], prod["ar"], base - 200, 60, 64, SAND, box=False)
        canvas.paste(layer, (0, 0), layer)
        price = f"AED {prod['price']}   "
        fp = F_EN(58)
        fw = F_EN(42)
        pw = d.textlength(price, font=fp)
        ww = d.textlength(f"AED {prod['was']}", font=fw)
        x = (w - pw - ww) / 2
        py = base - 200 + th + 40
        d.text((x, py), price, font=fp, fill=GOLD)
        d.text((x + pw, py + 12), f"AED {prod['was']}", font=fw, fill=(170, 160, 150))
        d.line([x + pw, py + 40, x + pw + ww, py + 40], fill=(170, 160, 150), width=3)
        layer, _ = text_block("1-3 day delivery · Cash on delivery", "توصيل 1-3 أيام · الدفع عند الاستلام", py + 120, 40, 46)
        canvas.paste(layer, (0, 0), layer)
        H = oldH
        canvas.save(os.path.join(outdir, "images", f"glowud-{kind}-{prod['handle']}.jpg"), quality=90)


def carousel(key, imgdir, outdir):
    """Four 1080x1350 slides: hook, two features, price card."""
    global H
    spec = carousels.CAROUSELS[key]
    folder = os.path.join(outdir, "carousels", key)
    if os.path.exists(os.path.join(folder, "4.jpg")):
        return
    os.makedirs(folder, exist_ok=True)
    cw, ch, card, cy = 1080, 1350, 860, 330
    oldH, H = H, ch
    try:
        imgs = [grade(Image.open(os.path.join(imgdir, f)).convert("RGB")) for f in spec["imgs"]]

        def base(img):
            tint = img.resize((1, 1), Image.LANCZOS).getpixel((0, 0))
            grad = Image.linear_gradient("L").resize((cw, ch))
            bg = Image.composite(Image.new("RGB", (cw, ch), (12, 11, 16)), Image.new("RGB", (cw, ch), (26, 24, 34)), grad)
            glow = Image.new("RGB", (cw, ch), (0, 0, 0))
            gc = tuple(int(0.55 * a + 0.45 * b) for a, b in zip(tint, GOLD))
            ImageDraw.Draw(glow).ellipse([80, cy - 120, cw - 80, cy + card + 120], fill=gc)
            return Image.blend(bg, ImageChops.add(bg, glow.filter(ImageFilter.GaussianBlur(160))), 0.5)

        def photo_slide(img, en, ar):
            nonlocal card, cy
            layer, th = text_block(en, ar, 92, 50, 60, SAND, box=False)
            cy = max(330, 92 + th + 56)
            card = min(860, ch - cy - 150)
            out = base(img)
            sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            x0 = (cw - card) // 2
            ImageDraw.Draw(sh).rounded_rectangle([x0, cy + 26, x0 + card, cy + card + 36], radius=48, fill=(0, 0, 0, 170))
            sh = sh.filter(ImageFilter.GaussianBlur(34))
            out.paste(sh, (0, 0), sh)
            m = Image.new("L", (card * 2, card * 2), 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, card * 2 - 1, card * 2 - 1], radius=96, fill=255)
            out.paste(cover(img, card, card), (x0, cy), m.resize((card, card), Image.LANCZOS))
            out.paste(layer, (0, 0), layer)
            return out

        def chip(out, en, ar):
            d = ImageDraw.Draw(out, "RGBA")
            fe, fa = F_EN(36), F_AR(36)
            we = d.textlength(en, font=fe)
            wa = d.textlength(ar, font=fa, direction="rtl", language="ar")
            gap, pad = 30, 36
            total = we + wa + gap * 2 + 6 + pad * 2
            x0, y0 = (cw - total) / 2, cy + card + 44
            d.rounded_rectangle([x0, y0, x0 + total, y0 + 76], radius=38, fill=(255, 255, 255, 22), outline=GOLD + (150,), width=2)
            d.text((x0 + pad, y0 + 38), en, font=fe, fill=GOLD, anchor="lm")
            d.ellipse([x0 + pad + we + gap - 3, y0 + 35, x0 + pad + we + gap + 3, y0 + 41], fill=SAND)
            d.text((x0 + total - pad, y0 + 40), ar, font=fa, fill=SAND, anchor="rm", direction="rtl", language="ar")

        s1 = photo_slide(imgs[0], *spec["hook"])
        chip(s1, f"AED {spec['price']}", "الدفع عند الاستلام")
        s1.save(os.path.join(folder, "1.jpg"), quality=92)
        for n, (en, ar) in enumerate(spec["lines"]):
            s = photo_slide(imgs[(n + 1) % len(imgs)], en, ar)
            chip(s, "1-3 day delivery", "توصيل 1 إلى 3 أيام")
            s.save(os.path.join(folder, f"{n + 2}.jpg"), quality=92)
        end = base(imgs[0])
        logo = Image.open(LOGO).convert("RGBA")
        logo = logo.crop(logo.getbbox())
        lw = 560
        logo = logo.resize((lw, int(lw * logo.height / logo.width)), Image.LANCZOS)
        end.paste(logo, ((cw - lw) // 2, 250), logo)
        layer, h1 = text_block(spec["en"], spec["ar"], 520, 52, 58, SAND, box=False)
        end.paste(layer, (0, 0), layer)
        d = ImageDraw.Draw(end)
        fp, fw = F_EN(76), F_EN(44)
        price, was = f"AED {spec['price']}", f"AED {spec['was']}"
        pw, ww = d.textlength(price, font=fp), d.textlength(was, font=fw)
        x = (cw - pw - 30 - ww) / 2
        py = 520 + h1 + 70
        d.text((x, py), price, font=fp, fill=GOLD)
        d.text((x + pw + 30, py + 22), was, font=fw, fill=(160, 152, 144))
        d.line([x + pw + 30, py + 50, x + pw + 30 + ww, py + 50], fill=(160, 152, 144), width=3)
        layer, _ = text_block("Delivered in 1-3 days · Pay cash on delivery", "توصيل خلال 1-3 أيام · الدفع عند الاستلام", py + 170, 38, 46)
        end.paste(layer, (0, 0), layer)
        layer, _ = text_block("Link in bio", "الرابط في البايو", 1170, 40, 46, SAND, box=False)
        end.paste(layer, (0, 0), layer)
        end.save(os.path.join(folder, "4.jpg"), quality=92)
    finally:
        H = oldH


def carousel_sheet(imgdir, outdir):
    files = [(k, i, f) for k, c in carousels.CAROUSELS.items() for i, f in enumerate(c["imgs"])]
    tw, cols = 270, 6
    rows = math.ceil(len(files) / cols)
    sheet = Image.new("RGB", (tw * cols, (tw + 40) * rows), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, (k, i, f) in enumerate(files):
        im = Image.open(os.path.join(imgdir, f)).convert("RGB")
        im.thumbnail((tw, tw))
        x, y = (n % cols) * tw, (n // cols) * (tw + 40)
        sheet.paste(im, (x, y))
        d.text((x + 6, y + tw + 8), f"{k} {i}", fill=(0, 0, 0), font=F_EN(22))
    sheet.save(os.path.join(outdir, "carousel-photos.jpg"), quality=80)


def contact_sheet(imgdir, outdir):
    files = [(p, i, f) for p, fs in specs.IMG.items() for i, f in enumerate(fs)]
    tw = 270
    cols = 6
    rows = math.ceil(len(files) / cols)
    sheet = Image.new("RGB", (tw * cols, (tw + 40) * rows), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, (p, i, f) in enumerate(files):
        im = Image.open(os.path.join(imgdir, f)).convert("RGB")
        im.thumbnail((tw, tw))
        x, y = (n % cols) * tw, (n // cols) * (tw + 40)
        sheet.paste(im, (x, y))
        d.text((x + 6, y + tw + 6), f"{p}{i}", fill=(0, 0, 0), font=F_EN(26))
    sheet.save(os.path.join(outdir, "source-photos.jpg"), quality=80)


def posts(outdir):
    rows = []
    for date, t1, v1, t2, v2 in specs.CALENDAR:
        for platform, time, code in (("tiktok", t1, v1), ("tiktok", t2, v2), ("instagram", t2, v2)):
            if platform == "instagram":
                hh, mm = map(int, time.split(":"))
                mm += 30
                hh, mm = hh + mm // 60, mm % 60
                time = f"{hh:02d}:{mm:02d}"
            ar, en, tags = specs.CAPTIONS[code]
            if code == "G1E":
                cap = f"{ar}\n\n{en}\n\n{tags}"
            else:
                cap = f"{ar}\n{specs.CTA_AR}\n\n{en}\n{specs.CTA_EN}\n\n{tags} #Glowud"
            rows.append({"date": date, "time_uae": time, "platform": platform,
                         "video": f"videos/glowud-{code}.mp4", "cover": f"covers/glowud-{code}.jpg",
                         "code": code, "caption": cap})
    with open(os.path.join(outdir, "posts.json"), "w") as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(outdir, "captions.md"), "w") as fh:
        fh.write(f"# Glowud posting calendar, {specs.CALENDAR[0][0]} to {specs.CALENDAR[-1][0]} (UAE time)\n\n")
        for r in rows:
            fh.write(f"## {r['date']} {r['time_uae']} · {r['platform']} · {r['code']}\n\n")
            fh.write(f"File: `{r['video']}`\n\n{r['caption']}\n\n")


def main():
    imgdir, outdir = sys.argv[1], sys.argv[2]
    codes = sys.argv[3:] or list(specs.VIDEOS)
    os.makedirs(outdir, exist_ok=True)
    contact_sheet(imgdir, outdir)
    for p in specs.PRODUCTS:
        feed_image(p, imgdir, outdir)
    posts(outdir)
    carousel_sheet(imgdir, outdir)
    for k in carousels.CAROUSELS:
        carousel(k, imgdir, outdir)
    todo = [c for c in codes if not os.path.exists(os.path.join(outdir, "videos", f"glowud-{c}.mp4"))]
    # Videos already in out/ are kept; delete one to render it again.
    import multiprocessing
    music_args(1, True)  # make the shared wav once, before the workers start
    with multiprocessing.Pool(max(1, os.cpu_count() or 1)) as pool:
        pool.starmap(render_one, [(c, imgdir, outdir) for c in todo])


def render_one(code, imgdir, outdir):
    print("rendering", code, flush=True)
    render_video(code, imgdir, outdir)


if __name__ == "__main__":
    main()
