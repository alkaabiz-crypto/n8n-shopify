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
    'dv19-main': ('21674a0654/a25294d9-bd38-4974-8985-06237c98404b_673x673.jpeg.format.jpg', True),
    'dv19-life1': ('21674a0654/2bcdb2bf-8f9f-414f-8f67-808b0cfe2d9c_632x632.jpeg.format.jpg', False),
    'dv19-life2': ('21674a0654/c0d251ca-bad4-4fe9-b6ad-5f94b0037483_634x634.jpeg.format.jpg', False),
    'dv19-life3': ('21674a0654/f0e06fc9-9f00-46b5-9cba-248710fc8a55_633x633.jpeg.format.jpg', False),
    'dv11-main': ('21674a0654/53597df6-60dc-410c-a2c9-8b3fb1c68f30_623x623.jpeg.format.jpg', True),
    'dv11-front': ('21674a0654/8c775351-2cf5-49e3-b3d8-83119a0328ef_756x756.jpeg.format.jpg', True),
    'dv11-life1': ('21674a0654/814e97ef-5add-490a-9461-31cb0a6d7c34_1024x1024.jpeg.format.jpg', False),
    'kids-blue': ('21f06629e0/feda8a74-e86f-41ea-ae80-93725002e187_800x800.jpeg.format.jpg', True),
    'kids-pink': ('21f06629e0/74a5daf5-718a-4be8-adc1-c4e529b6a446_800x800.jpeg.format.jpg', True),
    'kids-life1': ('21f06629e0/74bd782b-3225-4e24-8167-78a70e1f75d6_800x800.jpeg.format.jpg', False),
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


for name, (path, cut) in JOBS.items():
    src = f'/tmp/{name}.jpg'
    req = urllib.request.Request(B + path, headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.temu.com/'})
    with urllib.request.urlopen(req) as r, open(src, 'wb') as f:
        f.write(r.read())
    img = Image.open(src).convert('RGB')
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
