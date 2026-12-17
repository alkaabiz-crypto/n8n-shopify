"""Render the 9-photo noon set for the Yellow Vibes handheld vlog camera.

Usage: python render_yv2.py <cutdir>
Temu lists 2160p video, so 4K is a true claim. No other resolution words.
"""
import sys
from PIL import Image, ImageDraw
import render as R

C = sys.argv[1]


def card(n, out, en, a, sub, box):
    """Crop a supplier photo (2000 px upscale) to a box with no text and show it as a rounded card."""
    c = R.canvas(); d = ImageDraw.Draw(c); R.header(d, en, a, sub)
    ph = R.fit(Image.open(f'{C}/{n}.jpg').convert('RGB').crop(box), 1360, 1360)
    w, h = ph.size
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), 48, fill=255)
    ph = ph.convert('RGBA'); ph.putalpha(m); R.shadow_paste(c, ph, ((R.S - w) // 2, 570), alpha=45); R.save(c, out)


def clean_side():
    """Paint over the thin blue diagram lines that the supplier drew on the side view."""
    im = Image.open(f'{C}/yv-side.webp').convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a > 0 and b > r + 25 and b > 70:
                px[x, y] = (30, 30, 32, a)
    im.save(f'{C}/yv-side-clean.webp', 'WEBP', quality=92)


R.main('yv-cam', 'yv2-1')
card('yv-g3', 'yv2-2', 'Shoot in Real 4K', 'صوّر بدقة 4K حقيقية', 'Sharp, smooth video for TikTok and travel',
     (0, 520, 860, 2000))
card('yv-g4', 'yv2-3', 'Flip the Lens 180°', 'اقلب العدسة 180 درجة', 'Film yourself or the view in one move',
     (580, 524, 960, 904))
card('yv-g6', 'yv2-4', 'See Every Shot Live', 'شاهد لقطتك مباشرة', 'Built-in colour screen, no guessing',
     (360, 620, 1640, 1900))
clean_side()
R.hero('yv-side-clean', 'yv2-5', 'Slim Enough for Any Pocket', 'نحيفة وتدخل أي جيب', 'Palm-size body with easy side buttons')
card('yv-g4', 'yv2-6', 'Keeps Faces Sharp', 'يحافظ على وضوح الوجوه', 'Portrait focus for family days and sport',
     (1080, 950, 1480, 1350))
card('yv-g5', 'yv2-7', 'Big 1800 mAh Battery', 'بطارية كبيرة 1800 ملي أمبير', 'Up to about 2 hours of recording',
     (120, 920, 1160, 1960))
card('yv-g7', 'yv2-8', 'Mount It Anywhere', 'ركّبها على أي حامل', 'Standard tripod thread and USB-C charging',
     (480, 740, 1740, 2000))
R.specs('yv-cam', 'yv2-9', 'Pocket Vlog Camera', 'كاميرا فلوق للجيب',
        [('4K', 'Video recording'), ('180°', 'Rotating lens'), ('1800 mAh', 'Rechargeable battery'),
         ('Screen', 'Built-in display')])
