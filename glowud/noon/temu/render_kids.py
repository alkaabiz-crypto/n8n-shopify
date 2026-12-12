# Kids print camera: supplier photos already have white bg, so paste them without a cutout.
import sys
sys.argv = [sys.argv[0], sys.argv[1]]
exec(open(__file__.replace('render_kids.py', 'render.py')).read().split("main('dv19-main'")[0])
from PIL import Image, ImageDraw
def full(n): return Image.open(f'{C}/{n}.jpg').convert('RGBA')
c = canvas(); im = fit(full('kids-blue-full'), 1840, 1840); c.alpha_composite(im, ((S - im.width) // 2, (S - im.height) // 2)); save(c, 'kids-1')
c = canvas(); d = ImageDraw.Draw(c); header(d, 'Prints Photos Instantly', 'تطبع الصور فوراً', 'No ink needed. 3 paper rolls included')
im = fit(full('kids-pink-full'), 1380, 1380); c.alpha_composite(im, ((S - im.width) // 2, 560)); save(c, 'kids-2')
c = canvas(); d = ImageDraw.Draw(c); header(d, 'Kids Print Camera', 'كاميرا طباعة للأطفال')
body = full('kids-blue-full').crop((1290, 1310, 1960, 1860)); im = fit(body, 900, 900)
c.alpha_composite(im, (170 + (900 - im.width) // 2, 560 + (1150 - im.height) // 2))
y = 560
for t, s in [('2.4 inch', 'Colour screen'), ('1080P', 'Photos and video'), ('1300 mAh', 'Rechargeable battery'), ('No ink', 'Thermal printing')]:
    d.rounded_rectangle((1120, y, 1850, y + 250), 36, fill=CARD)
    d.text((1170, y + 50), t, font=f(IB, 64), fill=INK); d.text((1170, y + 140), s, font=f(IR, 42), fill=SUB); y += 290
save(c, 'kids-3')
