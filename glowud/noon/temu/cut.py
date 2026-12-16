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
    # Yellow Vibes handheld camera (Temu 609632940602002).
    'yv-cam': ('21196c2a890/8887113b-d86e-41d9-abdb-e3f99f0f3d8f_1254x1254.png', True, (100, 0, 600, 1150)),
    'yv-2-up': ('21196c2a890/02f02460-a919-48a6-a5b7-591127f1d4ff_1254x1254.jpeg.format.jpg', False, None),
    # MUTOK 330 degree tracking camera (Temu 605681050596659).
    'mt-cam': ('https://img.kwcdn.com/product/fancy/b597055c-6ec1-434b-ab4f-7eaf2387def5.jpg', True, None),
    'mt-2-up': ('https://img.kwcdn.com/product/fancy/53f0b280-d7ba-4570-a9b3-ed84044553e8.jpg', False, None),
    'mt-3-up': ('https://img.kwcdn.com/product/fancy/1c007767-6f58-4321-99c1-6f0fb6c0a862.jpg', False, None),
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
