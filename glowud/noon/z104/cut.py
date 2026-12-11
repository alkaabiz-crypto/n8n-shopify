"""Cut out and upscale Z104 GPS drone supplier photos for the noon listing."""
import os, urllib.request
import numpy as np, torch
from PIL import Image
from rembg import new_session, remove
from spandrel import ModelLoader

CDN = 'https://cdn.shopify.com/s/files/1/0777/4122/8329/files/smart-gps-camera-drone-c-'
OUT = os.path.join(os.path.dirname(__file__), 'cut')
# name: (photo id, crop box as fractions, cut out?)
JOBS = {
    'set': ('4261268', (0.0, 0.47, 1.0, 0.80), True),
    'hero': ('5594866', (0.0, 0.0, 1.0, 0.60), True),
    'fold': ('5014311', (0.0, 0.0, 1.0, 0.82), True),
    'top': ('4261268', (0.0, 0.0, 1.0, 0.50), True),
    'box': ('8983241', (0.0, 0.0, 1.0, 1.0), False),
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


for name, (pid, c, cut) in JOBS.items():
    src = f'/tmp/{pid}.png'
    if not os.path.exists(src):
        urllib.request.urlretrieve(CDN + pid + '.png', src)
    img = Image.open(src).convert('RGB')
    w, h = img.size
    img = img.crop((int(c[0] * w), int(c[1] * h), int(c[2] * w), int(c[3] * h)))
    if not cut:
        upscale(img).save(f'{OUT}/{name}.jpg', quality=93)
        continue
    rgba = remove(img, session=session, post_process_mask=True)
    a = rgba.getchannel('A').point(lambda v: 0 if v < 12 else v)
    box = a.getbbox()
    rgb, a = img.crop(box), a.crop(box)
    big = upscale(rgb)
    big.putalpha(a.resize(big.size, Image.LANCZOS))
    big.save(f'{OUT}/{name}.webp', 'WEBP', quality=92, method=6)
    print('cut', name, big.size, flush=True)
