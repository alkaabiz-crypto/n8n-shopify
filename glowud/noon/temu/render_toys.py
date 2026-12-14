# Batch 1 toys: one clean supplier photo each, shown on the shared white design.
import sys
sys.argv = [sys.argv[0], sys.argv[1]]
exec(open(__file__.replace('render_toys.py', 'render.py')).read().split("main('dv19-main'")[0])
from PIL import Image, ImageDraw
def cards(d, y, items):
    w = (S - 340 - 40 * (len(items) - 1)) // len(items)
    for i, (t, s) in enumerate(items):
        x = 170 + i * (w + 40); d.rounded_rectangle((x, y, x + w, y + 240), 36, fill=CARD)
        d.text((x + 40, y + 45), t, font=f(IB, 60), fill=INK); d.text((x + 40, y + 140), s, font=f(IR, 38), fill=SUB)
ITEMS = {
    'amph': ('Drives on Land and Water', 'تسير على البر والماء', 'Double sided stunt car that flips and keeps going',
             [('4WD', 'All terrain grip'), ('360°', 'Flips and spins'), ('2.4G', 'Remote control')]),
    'gest': ('Drive It With Your Hand', 'تحكم بها بحركة يدك', 'Gesture watch plus remote, double sided stunt car',
             [('Gesture', 'Hand sensor watch'), ('4WD', 'Double sided'), ('LED', 'Light effects')]),
    'climb': ('Climbs Rocks and Hills', 'تتسلق الصخور والمرتفعات', 'Off-road stunt car with big grippy wheels',
              [('4WD', 'Off-road climbing'), ('2.4G', 'Remote control'), ('USB', 'Rechargeable')]),
    'cas': ('Retro Look, Modern Sound', 'تصميم كلاسيكي وصوت حديث', 'Cassette style Bluetooth speaker and MP3 player',
            [('BT', 'Wireless audio'), ('TF', 'Memory card play'), ('Mini', 'Fits in a pocket')]),
    'e88': ('Foldable Drone With Two Cameras', 'درون قابل للطي بكاميرتين', 'Live view on your phone. Fold it and take it anywhere',
            [('Dual', 'Front and down cameras'), ('WiFi', 'Phone live view'), ('Hold', 'Altitude hold')]),
    'kb': ('Play, Learn and Light Up', 'العب وتعلّم مع الأضواء', 'Kids keyboard with 25 demo songs and light effects',
           [('25', 'Demo songs'), ('Lights', 'Fun light effects'), ('3+', 'Ages 3 and up')]),
    'rb': ('The Dancing Robot', 'الروبوت الراقص', 'Spins, dances and plays music with lights',
           [('Dance', 'Spinning moves'), ('Music', 'Sound effects'), ('Lights', 'Colourful LEDs')]),
    'thumb': ('4K Camera That Clips Anywhere', 'كاميرا 4K تُثبَّت في أي مكان', 'Tiny action camera with clip, lanyard and waterproof case',
              [('4K', 'Ultra HD video'), ('Clip', 'Hands-free POV'), ('Case', 'Waterproof shell')]),
    'kw': ('Video Calls From Their Wrist', 'مكالمات فيديو من معصم طفلك', 'Kids smart watch with SIM card, camera and GPS location',
           [('Video', 'Two-way calls'), ('GPS', 'Location check'), ('SIM', 'Nano SIM card')]),
    'gps': ('GPS Drone That Avoids Obstacles', 'درون GPS يتفادى العوائق', 'Brushless motors, dual camera and auto return home',
            [('GPS', 'Return to home'), ('Brushless', 'Strong, quiet motors'), ('Avoid', 'Obstacle sensing')]),
    'c88': ('See the Sky on the Remote Screen', 'شاهد التصوير على شاشة جهاز التحكم', 'Foldable dual camera drone, no phone needed to fly',
            [('Screen', 'Live view remote'), ('Dual', 'Two cameras'), ('Fold', 'Pocket size')]),
}
import os
for k, (en, a, sub, cs) in ITEMS.items():
    p = f'{C}/{k}-full.jpg'
    if not os.path.exists(p): p = p[:-4] + '.webp'
    if not os.path.exists(p): print('missing', k); continue
    full = Image.open(p).convert('RGBA')
    c = canvas(); im = fit(full, 1840, 1840); c.alpha_composite(im, ((S - im.width) // 2, (S - im.height) // 2)); save(c, f'{k}-1')
    c = canvas(); d = ImageDraw.Draw(c); header(d, en, a, sub)
    m = fit(full, 1300, 1000); c.alpha_composite(m, ((S - m.width) // 2, 540))
    cards(d, 1600, cs); save(c, f'{k}-2')
