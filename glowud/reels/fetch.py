"""Download product photos and free (CC0 / public domain) problem photos for the reels.

Usage: python fetch.py
Writes glowud/reels/src/<name>.jpg and numbered contact sheets in glowud/reels/sheets/.
Skips files that already exist, so a re-run only adds new entries.
"""
import io
import json
import os
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
SHEETS = os.path.join(HERE, "sheets")
CDN = "https://cdn.shopify.com/s/files/1/0763/7300/0285/files/"
UA = {"User-Agent": "glowud-reels/1.0"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(name, data, maxside=1800):
    im = Image.open(io.BytesIO(data)).convert("RGB")
    if max(im.size) > maxside:
        im.thumbnail((maxside, maxside), Image.LANCZOS)
    im.save(os.path.join(SRC, name + ".jpg"), quality=92)
    return im


def sheet(title, items):
    """items: list of (label, path). 4 columns of 400px thumbnails."""
    if not items:
        return
    cols, t = 4, 400
    rows = (len(items) + cols - 1) // cols
    out = Image.new("RGB", (cols * t, rows * (t + 30) + 40), (255, 255, 255))
    d = ImageDraw.Draw(out)
    f = ImageFont.load_default(size=22)
    d.text((10, 8), title, fill=(0, 0, 0), font=f)
    for i, (label, path) in enumerate(items):
        im = Image.open(path).convert("RGB")
        im.thumbnail((t - 8, t - 8))
        x, y = (i % cols) * t, 40 + (i // cols) * (t + 30)
        out.paste(im, (x + 4, y + 4))
        d.text((x + 6, y + t), label, fill=(200, 0, 0), font=f)
    out.save(os.path.join(SHEETS, title + ".jpg"), quality=80)


def main():
    os.makedirs(SRC, exist_ok=True)
    os.makedirs(SHEETS, exist_ok=True)
    cfg = json.load(open(os.path.join(HERE, "sources.json")))
    credits = {}
    cpath = os.path.join(HERE, "src", "credits.json")
    if os.path.exists(cpath):
        credits = json.load(open(cpath))

    for key, files in cfg["products"].items():
        items = []
        for i, f in enumerate(files):
            name = f"{key}-p{i}"
            path = os.path.join(SRC, name + ".jpg")
            if not os.path.exists(path):
                try:
                    save(name, get(CDN + f))
                except Exception as e:  # keep going: one bad photo must not stop the run
                    print("fail", name, e)
                    continue
            items.append((name, path))
        sheet("product-" + key, items)

    for key, queries in cfg["problems"].items():
        items = []
        n = 0
        for q in queries:
            url = "https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
                {"q": q, "license": "cc0,pdm", "page_size": 12, "mature": "false"})
            try:
                res = json.loads(get(url))["results"]
            except Exception as e:
                print("search fail", q, e)
                continue
            for r in res:
                if (r.get("width") or 0) < 900:
                    continue
                name = f"{key}-o{n}"
                path = os.path.join(SRC, name + ".jpg")
                if not os.path.exists(path):
                    try:
                        save(name, get(r["url"]))
                    except Exception as e:
                        print("fail", name, e)
                        continue
                credits[name] = {"url": r.get("foreign_landing_url"), "license": r.get("license"),
                                 "creator": r.get("creator"), "q": q}
                items.append((name, path))
                n += 1
        sheet("problem-" + key, items)
    json.dump(credits, open(cpath, "w"), indent=1)


if __name__ == "__main__":
    main()
