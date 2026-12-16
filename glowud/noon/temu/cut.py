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
    # Star-seller handheld camera (Temu 606538567676052), product on a light background.
    'hc-cam': ('https://img.kwcdn.com/product/fancy/2c70cf13-65a2-44c4-a835-519200cf5412.jpg', True, None),
    'hc-2-up': ('https://img.kwcdn.com/product/fancy/494bdffa-1784-4467-b063-96a1e84a2b18.jpg', False, None),
    'hc-3-up': ('https://img.kwcdn.com/product/fancy/e69abead-cd8c-48fc-9ed8-1017e1419d16.jpg', False, None),
    'hc-4-up': ('https://img.kwcdn.com/product/fancy/b0e5ec57-339a-496d-810a-816048f115ea.jpg', False, None),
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
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(src, 'wb') as f:
            f.write(r.read())
    except Exception as e:
        print('skip', name, e, flush=True)
        continue
    img = Image.open(src).convert('RGB')
    if box0:
        img = img.crop(box0)
    # Keep the x4 upscale fast on CPU runners.
    img.thumbnail((640, 640), Image.LANCZOS)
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
