"""Jacket catalogue photos: download each supplier photo, cut out the garment,
upscale it with Real-ESRGAN and save a transparent WEBP for the PDF catalogue.

Usage: python cut.py   (reads photos.json next to this file, skips done ones)
"""
import json
import os
import urllib.request

import numpy as np
import torch
from PIL import Image
from rembg import new_session, remove
from spandrel import ModelLoader

HERE = os.path.dirname(os.path.abspath(__file__))
CUT = os.path.join(HERE, "cut")
RAW = os.path.join(HERE, "raw")


def main():
    photos = json.load(open(os.path.join(HERE, "photos.json")))
    os.makedirs(CUT, exist_ok=True)
    os.makedirs(RAW, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)
    session = new_session("isnet-general-use")
    model = ModelLoader().load_from_file(os.environ.get("ESRGAN", "/tmp/RealESRGAN_x2plus.pth")).eval()

    def upscale(rgb):
        t = torch.from_numpy(np.asarray(rgb, dtype=np.float32) / 255.0).permute(2, 0, 1)[None]
        with torch.no_grad():
            o = model(t)[0].clamp(0, 1).permute(1, 2, 0).numpy()
        return Image.fromarray((o * 255.0 + 0.5).astype("uint8"))

    for key, urls in photos.items():
        for i, url in enumerate(urls):
            dst = os.path.join(CUT, f"{key}-{i}.webp")
            raw = os.path.join(RAW, f"{key}-{i}.jpg")
            if os.path.exists(dst):
                continue
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = r.read()
            except Exception as e:  # keep going: one bad link must not stop the rest
                print("download failed", key, i, e, flush=True)
                continue
            with open(raw, "wb") as f:
                f.write(data)
            img = Image.open(raw).convert("RGB")
            # Keep a small plain copy too, so the catalogue can fall back to it.
            plain = img.copy()
            plain.thumbnail((900, 900))
            plain.save(raw, "JPEG", quality=88)
            rgba = remove(img, session=session, post_process_mask=True)
            a = rgba.getchannel("A").point(lambda v: 0 if v < 12 else v)
            box = a.getbbox()
            if not box:
                print("empty cutout", dst, flush=True)
                continue
            pad = 8
            box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, img.width), min(box[3] + pad, img.height))
            rgb, a = img.crop(box), a.crop(box)
            s = min(1.0, 700 / max(rgb.size))
            if s < 1:
                rgb = rgb.resize((round(rgb.width * s), round(rgb.height * s)), Image.LANCZOS)
                a = a.resize(rgb.size, Image.LANCZOS)
            big = upscale(rgb)
            big.putalpha(a.resize(big.size, Image.LANCZOS))
            big.save(dst, "WEBP", quality=90, method=6)
            print("cut", dst, big.size, flush=True)


if __name__ == "__main__":
    main()
