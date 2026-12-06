"""Cut out one product photo and build its minimal slides and store square.

The script uses the renderer in glowud/minimal/minimal.py. The workflow copies
that file from the content branch before it runs this script.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "minimal"))
import minimal as m  # noqa: E402

KEY = "scratch-remover"
PHOTO = "Gemini_Generated_Image_jxm7pcjxm7pcjxm7-scaled.jpg"
# Keep only the tube on the right side of the supplier photo.
CROP = (0.645, 0.0, 0.995, 1.0)

photos = sys.argv[1]
src = os.path.join(HERE, "src")
os.makedirs(src, exist_ok=True)
Image.open(os.path.join(photos, PHOTO)).convert("RGB").save(os.path.join(src, "scratch-remover.jpg"), quality=95)
spec = m.carousels.CAROUSELS[KEY]
spec["imgs"] = spec["imgs"] + [PHOTO]
idx = len(spec["imgs"]) - 1
m.CUT = os.path.join(HERE, "cut")
os.makedirs(m.CUT, exist_ok=True)
m.PICK = {KEY: [(idx, CROP)]}
m.carousels.CAROUSELS = {KEY: spec}
m.cut_all(photos)

posts = os.path.join(ROOT, "social-assets", "posts", KEY)
os.makedirs(posts, exist_ok=True)
for i, s in enumerate(m.slides(KEY, spec), 1):
    s = s.convert("RGB").resize((1080, 1350), Image.LANCZOS)
    s.save(os.path.join(posts, f"{i}.jpg"), quality=92)
    top = (1777 - 1350) // 2
    p = Image.new("RGB", (1080, 1777), s.getpixel((540, 0)))
    p.paste(Image.new("RGB", (1080, 1777 - top - 1350), s.getpixel((540, 1349))), (0, top + 1350))
    p.paste(s, (0, top))
    p.save(os.path.join(posts, f"p{i}.jpg"), quality=92)

sq = m.store_square(m.load_cut(KEY, idx, CROP))
sq.convert("RGB").save(os.path.join(ROOT, "social-assets", "store", f"{KEY}.jpg"), quality=92)
print("done", KEY)
