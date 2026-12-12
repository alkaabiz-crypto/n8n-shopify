"""Minimal store images for products that still show supplier photos.

Reads the public storefront catalogue, finds products whose first image is not a
minimal render, cuts out every photo of those products (rembg + Real-ESRGAN x4)
and places each cutout on the soft Glowud background. Also writes contact sheets
so a person can pick the cleanest render and spot busy gallery photos.

Usage: python store_fix.py <out_dir>
"""
import io
import json
import os
import sys
import urllib.request

from PIL import Image, ImageChops, ImageDraw, ImageFilter

try:
    import pillow_avif  # noqa: F401  (reads supplier .avif photos)
except ImportError:
    pass

BG_TOP, BG_BOT = (246, 243, 238), (234, 229, 221)
STORE = "https://glowud.myshopify.com/products.json?limit=250"
UA = {"User-Agent": "Mozilla/5.0"}
# First images that are already minimal renders carry the product key as file name.
MINIMAL_PREFIXES = ("Gemini_", "imgi_")


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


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
    k = canvas.width / 2048
    sh = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(sh).ellipse((x + p.width * 0.12, y + p.height - 40 * k, x + p.width * 0.88, y + p.height + 40 * k), fill=70)
    drop = Image.new("L", canvas.size, 0)
    drop.paste(a.point(lambda v: v * 0.16), (x, round(y + 34 * k)))
    total = ImageChops.lighter(sh.filter(ImageFilter.GaussianBlur(48 * k)), drop.filter(ImageFilter.GaussianBlur(40 * k)))
    canvas.paste(Image.new("RGB", canvas.size, (120, 108, 96)), (0, 0), total)
    canvas.paste(p, (x, y), p)


def store_square(cut, size=2048):
    s = background(size, size)
    place(s, cut, size / 2, size * 0.48, size * 0.74, size * 0.7)
    return s


def sheet(items, path, cols=6, tw=260):
    th = tw + 26
    rows = max(1, (len(items) + cols - 1) // cols)
    sh = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255))
    d = ImageDraw.Draw(sh)
    for n, (label, im) in enumerate(items):
        x, y = (n % cols) * tw, (n // cols) * th
        t = im.convert("RGB").copy()
        t.thumbnail((tw - 6, tw - 6))
        sh.paste(t, (x + 3, y + 3))
        d.text((x + 6, y + th - 20), label, fill=(200, 0, 0))
    sh.save(path, quality=82)


def main(out):
    import numpy as np
    import torch
    from rembg import new_session, remove
    from spandrel import ModelLoader

    torch.set_num_threads(os.cpu_count() or 4)
    session = new_session("isnet-general-use")
    model = ModelLoader().load_from_file(os.environ.get("ESRGAN", "/tmp/RealESRGAN_x4plus.pth")).eval()

    def upscale(rgb):
        t = torch.from_numpy(np.asarray(rgb, dtype=np.float32) / 255.0).permute(2, 0, 1)[None]
        with torch.no_grad():
            o = model(t)[0].clamp(0, 1).permute(1, 2, 0).numpy()
        return Image.fromarray((o * 255.0 + 0.5).astype("uint8"))

    os.makedirs(os.path.join(out, "store"), exist_ok=True)
    audit, renders, todo = [], [], {}
    # URLS: {"handle": [image urls]} renders supplier photos before the product exists.
    todo.update(json.loads(os.environ.get("URLS", "{}")))
    products = [] if todo else json.loads(get(STORE))["products"]
    for p in products:
        imgs = [i["src"].split("?")[0] for i in p["images"]]
        for n, u in enumerate(imgs):
            try:
                audit.append((f"{p['handle'][:24]} {n}", Image.open(io.BytesIO(get(u + "?width=400")))))
            except Exception as e:  # noqa: BLE001
                print("audit fail", u, e)
        only = os.environ.get("HANDLES", "").split()
        if only and p["handle"] not in only:
            continue
        if imgs and os.path.basename(imgs[0]).startswith(MINIMAL_PREFIXES):
            todo[p["handle"]] = imgs
    print("needs minimal first image:", list(todo))
    for handle, imgs in todo.items():
        for n, u in enumerate(imgs):
            img = Image.open(io.BytesIO(get(u))).convert("RGB")
            crop = json.loads(os.environ.get("CROPS", "{}")).get(f"{handle}-{n}")
            if crop:  # fractions x0, y0, x1, y1: drop people around the product
                w, h = img.size
                img = img.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
            rgba = remove(img, session=session, post_process_mask=True)
            a = rgba.getchannel("A").point(lambda v: 0 if v < 12 else v)
            box = a.getbbox()
            if not box:
                continue
            pad = 8
            box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, img.width), min(box[3] + pad, img.height))
            rgb, a = img.crop(box), a.crop(box)
            s = min(1.0, 600 / max(rgb.size))
            if s < 1:
                rgb = rgb.resize((round(rgb.width * s), round(rgb.height * s)), Image.LANCZOS)
                a = a.resize(rgb.size, Image.LANCZOS)
            big = upscale(rgb)
            big.putalpha(a.resize(big.size, Image.LANCZOS))
            sq = store_square(big)
            sq.save(os.path.join(out, "store", f"{handle}-{n}.jpg"), quality=92)
            renders.append((f"{handle[:24]} {n}", sq))
            print("rendered", handle, n, flush=True)
    sheet(audit, os.path.join(out, "audit.jpg"), cols=8, tw=200)
    sheet(renders, os.path.join(out, "renders.jpg"))


if __name__ == "__main__":
    main(sys.argv[1])
