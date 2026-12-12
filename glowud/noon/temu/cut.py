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
    # 4-channel dash cam (Temu UAE local). One supplier photo, cropped into parts.
    'dc-full': ('40b0aa90/ecf88a9f-cb99-440b-93f9-4fa1b37974d3.jpeg', False, None),
    'dc-unit': ('40b0aa90/ecf88a9f-cb99-440b-93f9-4fa1b37974d3.jpeg', True, (262, 125, 636, 283)),
    'dc-rear': ('40b0aa90/ecf88a9f-cb99-440b-93f9-4fa1b37974d3.jpeg', True, (520, 280, 644, 390)),
    'dc-phone': ('40b0aa90/ecf88a9f-cb99-440b-93f9-4fa1b37974d3.jpeg', True, (28, 80, 260, 630)),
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
    req = urllib.request.Request(B + path, headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.temu.com/'})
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
