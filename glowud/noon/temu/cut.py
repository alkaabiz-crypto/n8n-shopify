"""Cut out and upscale Temu supplier photos for the noon camera listings."""
import os, urllib.request
import numpy as np, torch
from PIL import Image
from rembg import new_session, remove
from spandrel import ModelLoader

B = 'https://img-eu.kwcdn.com/local-image/s122/'
OUT = os.path.join(os.path.dirname(__file__), 'cut')
# name: (path, cut out?)
JOBS = {
    # 10 inch mirror dash cam (Temu UAE local). Clean white-bg supplier photo.
    # Batch 1 order-on-demand toys (Temu UAE local).
    'e88-full': ('a263b387/d9b9c4f0-2375-4702-b354-e7a29728908f.jpeg', False, None),
    'kb-full': ('21f0663a20/e39ce321-a305-45d0-ba71-903351b01bac_1254x1254.png', False, None),
    'rb-full': ('https://img.kwcdn.com/product/fancy/cc8c4e05-9573-49d2-892c-2cd8d59dc15f.jpg', False, None),
    'rb-full2': ('https://img.kwcdn.com/product/fancy/5dda0d13-f7f9-498b-9d1c-037d3b7ad433.jpg', False, None),
}
os.makedirs(OUT, exist_ok=True)
torch.set_num_threads(os.cpu_count() or 4)
session = new_session('isnet-general-use')
model = ModelLoader().load_from_file('/tmp/RealESRGAN_x4plus.pth').eval()


def upscale(rgb):
    t = torch.from_numpy(np.asarray(rgb, dtype=np.float32) / 255.0).permute(2, 0, 1)[None]
    with torch.no_grad():
        o = model(t)[0].clamp(0, 1).permute(1, 2, 0).numpy()
    return Image.fromarray((o * 255.0 + 0.5).astype('uint8'))


for name, (path, cut, box0) in JOBS.items():
    src = f'/tmp/{name}.jpg'
    req = urllib.request.Request(path if path.startswith('http') else B + path, headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.temu.com/'})
    with urllib.request.urlopen(req) as r, open(src, 'wb') as f:
        f.write(r.read())
    img = Image.open(src).convert('RGB')
    if box0:
        img = img.crop(box0)
    if not cut:
        big = upscale(img)
        big.thumbnail((2000, 2000), Image.LANCZOS)
        big.save(f'{OUT}/{name}.jpg', quality=92)
        print('up', name, big.size, flush=True)
        continue
    rgba = remove(img, session=session, post_process_mask=True)
    a = rgba.getchannel('A').point(lambda v: 0 if v < 12 else v)
    box = a.getbbox()
    rgb, a = img.crop(box), a.crop(box)
    big = upscale(rgb)
    big.putalpha(a.resize(big.size, Image.LANCZOS))
    big.save(f'{OUT}/{name}.webp', 'WEBP', quality=92, method=6)
    print('cut', name, big.size, flush=True)
