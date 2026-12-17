"""Premium dark 'hook' photo set for the Yellow Vibes vlog camera (noon).

Usage: python render_yv3.py <cutdir>
Only true specs: Temu lists 2160p (4K), 180/90 head turn, handheld stabilizer, front screen,
one-click photo button, TF card slot, USB-C, bottom tripod thread, portrait focus.
"""
import random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import render as R

C = sys.argv[1]
S = 2000
BLUE = (88, 170, 255)
WHITE = (245, 247, 252)
MUTE = (170, 182, 210)
f, ar = R.f, R.ar
IB, IR, AB = R.IB, R.IR, R.AB
IX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'


def bg(seed=1):
    """Night-sky gradient with stars and two mountain ridges."""
    random.seed(seed)
    im = Image.new('RGB', (S, S))
    d = ImageDraw.Draw(im)
    for y in range(S):
        t = y / S
        d.line([(0, y), (S, y)], fill=(int(8 + 18 * t), int(14 + 26 * t), int(38 + 52 * t)))
    for _ in range(900):
        x, y = random.randrange(S), random.randrange(int(S * 0.75))
        v = random.randint(120, 255); r = random.choice([1, 1, 1, 2, 2, 3])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(v, v, min(255, v + 20)))
    glow = Image.new('RGB', (S // 4, S // 4), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse((150, 70, 470, 330), fill=(40, 70, 150))
    im = Image.blend(im, Image.eval(glow.filter(ImageFilter.GaussianBlur(40)).resize((S, S)), lambda v: v), 0.0)
    im.paste((0, 0, 0), mask=None) if False else None
    for base, col, amp in ((1500, (22, 32, 62), 260), (1650, (12, 18, 38), 200)):
        pts = [(0, S)]
        x = 0
        while x <= S:
            pts.append((x, base - random.randint(0, amp))); x += random.randint(120, 260)
        pts += [(S, base), (S, S)]
        d.polygon(pts, fill=col)
    return im.convert('RGBA')


def head(d, big, accent, sub, a, y=110, x=110):
    fb = f(IX, 128)
    d.text((x, y), big, font=fb, fill=WHITE)
    if accent:
        w = d.textlength(big, font=fb)
        d.text((x + w + 30, y), accent, font=fb, fill=BLUE)
    d.text((x, y + 175), sub, font=f(IR, 52), fill=MUTE)
    d.text((x, y + 250), a, font=ar(AB, 60), fill=WHITE, direction='rtl', language='ar',
           anchor='la')


def rcard(base, im, box, r=40, outline=True):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sc = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    im = im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    im = im.convert('RGBA'); im.putalpha(m)
    base.alpha_composite(im, (x0, y0))
    if outline:
        ImageDraw.Draw(base).rounded_rectangle(box, r, outline=(90, 120, 190), width=4)


def label(d, cx, y, t):
    fo = f(IB, 44); w = d.textlength(t, font=fo); d.text((cx - w / 2, y), t, font=fo, fill=WHITE)


def icons(base, items, y, x0=110, x1=S - 110, h=200):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x0, y, x1, y + h), 36, fill=(14, 22, 48, 235), outline=(70, 95, 160), width=3)
    n = len(items); cw = (x1 - x0) / n
    for i, (tok, t1) in enumerate(items):
        cx = x0 + cw * i + cw / 2
        fo = f(IX, 60); w = d.textlength(tok, font=fo)
        d.rounded_rectangle((cx - w / 2 - 22, y + 26, cx + w / 2 + 22, y + 112), 18, outline=BLUE, width=4)
        d.text((cx - w / 2, y + 33), tok, font=fo, fill=WHITE)
        fo2 = f(IR, 36); w2 = d.textlength(t1, font=fo2); d.text((cx - w2 / 2, y + 132), t1, font=fo2, fill=MUTE)
        if i:
            d.line([(x0 + cw * i, y + 40), (x0 + cw * i, y + h - 40)], fill=(60, 80, 140), width=2)


def cam(n='yv-cam'):
    return Image.open(f'{C}/{n}.webp').convert('RGBA')


def ph(n, box):
    return Image.open(f'{C}/{n}.jpg').convert('RGB').crop(box)


def save(c, n):
    R.save(c, n)


# Supplier scene crops (2000 px upscales), text-free areas only.
SKATE = ('yv-g3', (870, 500, 1800, 1140))       # skater card
FAMILY = ('yv-g4', (1000, 950, 1550, 1350))      # family + cam in hand
MOUNT = ('yv-g6', (350, 470, 760, 1250))         # mountain beside the screen
SCREEN = ('yv-g6', (360, 620, 1640, 1900))
HAND = ('yv-g3', (0, 520, 860, 2000))
TURN = ('yv-g4', (580, 524, 960, 904))
BATT = ('yv-g5', (120, 920, 1160, 1960))
MOUNTP = ('yv-g7', (480, 740, 1740, 2000))


def p1():
    c = bg(1); d = ImageDraw.Draw(c)
    head(d, 'Stunning', '4K Video', 'Sharp detail. True-to-life colour.', 'فيديو 4K مذهل بتفاصيل واضحة')
    rcard(c, ph(*SCREEN), (110, 520, 1180, 1300))
    d.rounded_rectangle((150, 560, 520, 650), 45, fill=(40, 110, 230))
    d.text((190, 572), '4K VIDEO', font=f(IX, 56), fill=WHITE)
    im = R.fit(cam(), 820, 1250); R.shadow_paste(c, im, (1180 + (780 - im.width) // 2, 470), alpha=120)
    for i, ((n, b), t) in enumerate(((SKATE, 'Sports & action'), (FAMILY, 'Family days'), (MOUNT, 'Travel vlogs'))):
        x = 110 + i * 370
        rcard(c, ph(n, b), (x, 1340, x + 340, 1620), r=28)
        label(d, x + 170, 1640, t)
    icons(c, [('4K', 'Video'), ('180°', 'Turning head'), ('Steady', 'Anti-shake'), ('USB-C', 'Charging')], 1745, h=200)
    save(c, 'yv3-2')


def p2():
    c = bg(2); d = ImageDraw.Draw(c)
    head(d, 'Flip It', '180°', 'Film the view, then turn it to film yourself.', 'رأس يدور 180° للفلوق والسيلفي')
    rcard(c, ph(*TURN), (110, 520, 930, 1340))
    rcard(c, ph(*HAND), (970, 520, 1890, 1340))
    for i, ((n, b), t) in enumerate(((SKATE, 'Point at the action'), (FAMILY, 'Keeps faces sharp'), (MOUNT, 'Frame on the screen'))):
        x = 110 + i * 600
        rcard(c, ph(n, b), (x, 1380, x + 570, 1640), r=28)
        label(d, x + 285, 1660, t)
    icons(c, [('180°', 'Head turn'), ('90°', 'Tilt'), ('Face', 'Portrait focus'), ('Live', 'Front screen')], 1745)
    save(c, 'yv3-3')


def p3():
    c = bg(3); d = ImageDraw.Draw(c)
    head(d, 'Smooth &', 'Steady', 'Anti-shake handheld design for steadier video on the move.', 'تصوير ثابت وسلس وانت تتحرك')
    rcard(c, ph(*SKATE), (110, 520, 1000, 1640))
    rcard(c, ph(*MOUNTP), (1040, 520, 1890, 1060))
    rcard(c, ph(*SCREEN), (1040, 1100, 1890, 1640))
    d.text((1080, 1000), 'Tripod screw + USB-C', font=f(IB, 44), fill=WHITE)
    icons(c, [('Steady', 'Anti-shake'), ('~2 h', 'Recording'), ('USB-C', 'Charging'), ('Mount', 'Tripod thread')], 1745)
    save(c, 'yv3-4')


def p4():
    c = bg(4); d = ImageDraw.Draw(c)
    head(d, 'Fits in', 'Your Palm', 'Pocket size. One-click photos. Ready in seconds.', 'صغيرة تدخل جيبك وجاهزة بثواني')
    rcard(c, ph(*HAND), (110, 520, 960, 1640))
    im = R.fit(cam('yv-side-clean'), 420, 1100); R.shadow_paste(c, im, (1000 + (420 - im.width) // 2, 540), alpha=120)
    im = R.fit(cam(), 470, 1100); R.shadow_paste(c, im, (1420 + (470 - im.width) // 2, 540), alpha=120)
    icons(c, [('1-Click', 'Photo button'), ('TF', 'Card slot'), ('Light', 'Front fill lamps'), ('Gift', 'For creators')], 1745)
    save(c, 'yv3-5')


def p5():
    c = bg(5); d = ImageDraw.Draw(c)
    head(d, 'Made for', 'Creators', 'Everything you need to vlog, in one small camera.', 'كل اللي تحتاجه للفلوق في كاميرا صغيرة')
    im = R.fit(cam(), 640, 1180); R.shadow_paste(c, im, (110 + (640 - im.width) // 2, 520), alpha=120)
    items = [('4K', 'Video recording'), ('180°', 'Turning camera head'), ('Steady', 'Anti-shake handheld'),
             ('Live', 'Built-in front screen'), ('Face', 'Portrait focus'), ('Mount', 'Tripod thread + USB-C')]
    for i, (tok, t) in enumerate(items):
        x = 820 + (i % 2) * 545; y = 520 + (i // 2) * 400
        d.rounded_rectangle((x, y, x + 515, y + 370), 36, fill=(14, 22, 48, 235), outline=(70, 95, 160), width=3)
        fo = f(IX, 96); w = d.textlength(tok, font=fo)
        d.text((x + (515 - w) / 2, y + 70), tok, font=fo, fill=BLUE)
        fo2 = f(IB, 40); w2 = d.textlength(t, font=fo2); d.text((x + (515 - w2) / 2, y + 230), t, font=fo2, fill=WHITE)
    for i, ((n, b), t) in enumerate(((SKATE, 'Sports'), (FAMILY, 'Family'), (MOUNT, 'Travel'))):
        x = 110 + i * 600
        rcard(c, ph(n, b), (x, 1740, x + 570, 1900), r=24)
    save(c, 'yv3-6')


if __name__ == '__main__':
    for fn in (p1, p2, p3, p4, p5):
        fn()
