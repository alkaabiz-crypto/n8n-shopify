# 10 inch mirror dash cam: one clean white-bg supplier photo, cropped into parts.
import sys
sys.argv = [sys.argv[0], sys.argv[1]]
exec(open(__file__.replace('render_mr.py', 'render.py')).read().split("main('dv19-main'")[0])
from PIL import Image, ImageDraw
full = Image.open(f'{C}/mr-full.jpg').convert('RGBA').crop((0, 60, 2000, 2000))
mirror = full.crop((60, 270, 1955, 1305)); rear = full.crop((170, 1360, 745, 1800))
def cards(d, y, items):
    w = (S - 340 - 40 * (len(items) - 1)) // len(items)
    for i, (t, s) in enumerate(items):
        x = 170 + i * (w + 40); d.rounded_rectangle((x, y, x + w, y + 240), 36, fill=CARD)
        d.text((x + 40, y + 45), t, font=f(IB, 60), fill=INK); d.text((x + 40, y + 140), s, font=f(IR, 38), fill=SUB)
c = canvas(); im = fit(full, 1840, 1840); c.alpha_composite(im, ((S - im.width) // 2, (S - im.height) // 2)); save(c, 'mr-1')
c = canvas(); d = ImageDraw.Draw(c); header(d, '10 Inch Touch Screen Mirror', 'مرآة بشاشة لمس 10 إنش', 'Fits over your rear view mirror and records the drive')
m = fit(mirror, 1700, 900); c.alpha_composite(m, ((S - m.width) // 2, 560))
cards(d, 1580, [('1080P', 'Full HD front camera'), ('170°', 'Wide angle view'), ('Night', 'Night vision')]); save(c, 'mr-2')
c = canvas(); d = ImageDraw.Draw(c); header(d, 'Rear Camera Included', 'كاميرا خلفية مرفقة', 'See behind you when reversing. 10 metre cable')
r = fit(rear, 1100, 820); c.alpha_composite(r, ((S - r.width) // 2, 600))
cards(d, 1580, [('Loop', 'Loop recording'), ('Live', 'Streaming mirror view'), ('Parking', 'Reversing assistance')]); save(c, 'mr-3')
