# 4-channel dash cam: one supplier photo on white, so crop parts from the upscaled full image.
import sys
sys.argv = [sys.argv[0], sys.argv[1]]
exec(open(__file__.replace('render_dc.py', 'render.py')).read().split("main('dv19-main'")[0])
from PIL import Image, ImageDraw
full = Image.open(f'{C}/dc-full.jpg').convert('RGBA')
unit = full.crop((815, 385, 1940, 855)); rear = full.crop((1585, 875, 1905, 1190))
c = canvas(); u = fit(unit, 1700, 1000); c.alpha_composite(u, ((S - u.width) // 2, 380))
r = fit(rear, 560, 560); c.alpha_composite(r, ((S - r.width) // 2, 1260)); save(c, 'dc-1')
c = canvas(); d = ImageDraw.Draw(c); header(d, '4 Cameras Record at Once', '٤ كاميرات تسجل في وقت واحد', 'Front, left cabin, right cabin and rear')
u = fit(unit, 1500, 640); c.alpha_composite(u, ((S - u.width) // 2, 540)); r = fit(rear, 380, 380)
c.alpha_composite(r, ((S - r.width) // 2, 1200))
for i, (t, s) in enumerate([('Front', '1080P Full HD'), ('Sides', 'Rotating cabin lenses'), ('Rear', 'Rear window camera')]):
    x = 170 + i * 570; d.rounded_rectangle((x, 1600, x + 520, 1840), 36, fill=CARD)
    d.text((x + 40, 1640), t, font=f(IB, 60), fill=INK); d.text((x + 40, 1730), s, font=f(IR, 38), fill=SUB)
save(c, 'dc-2')
c = canvas(); d = ImageDraw.Draw(c); header(d, 'Watch It on Your Phone', 'شاهد التسجيل على جوالك', 'Built-in WiFi. Save and share clips from the app')
ph = full.crop((95, 255, 780, 1030)); p = fit(ph, 800, 980); c.alpha_composite(p, (170, 600))
y = 600
for t, s in [('WiFi', 'Phone app connection'), ('1080P', 'Full HD front camera'), ('4 lenses', 'Front, 2 sides, rear'), ('Screen', 'Live 4-way view')]:
    d.rounded_rectangle((1080, y, 1830, y + 230), 36, fill=CARD)
    d.text((1130, y + 45), t, font=f(IB, 62), fill=INK); d.text((1130, y + 135), s, font=f(IR, 40), fill=SUB); y += 265
save(c, 'dc-3')
