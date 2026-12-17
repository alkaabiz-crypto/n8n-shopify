"""Two alternative 3rd photos for the Yellow Vibes vlog camera (noon).

Usage: python render_yv3_alt.py <cutdir>
"""
from PIL import Image, ImageDraw
import render as R
import render_yv3 as Y

f, IX, IB, IR = Y.f, Y.IX, Y.IB, Y.IR
WHITE, BLUE, MUTE = Y.WHITE, Y.BLUE, Y.MUTE


def callout(d, tx, ty, px, py, text, right=True):
    """Label at (tx, ty) with a line and dot to the point (px, py)."""
    fo = f(IB, 46)
    w = d.textlength(text, font=fo)
    lx = tx if right else tx - w
    d.rounded_rectangle((lx - 24, ty - 14, lx + w + 24, ty + 66), 26, fill=(14, 22, 48), outline=BLUE, width=3)
    d.text((lx, ty), text, font=fo, fill=WHITE)
    sx = lx - 24 if right else lx + w + 24
    d.line([(sx, ty + 26), (px, py)], fill=BLUE, width=4)
    d.ellipse((px - 12, py - 12, px + 12, py + 12), fill=BLUE)


def alt_a():
    """Callout diagram: every control in one hand."""
    c = Y.bg(6); d = ImageDraw.Draw(c)
    Y.head(d, 'Simple', 'Controls', 'Everything you need is one click away.', 'كل شي بضغطة زر وحدة')
    im = R.fit(Y.cam(), 700, 1170)
    x0, y0 = (Y.S - im.width) // 2, 520
    R.shadow_paste(c, im, (x0, y0), alpha=130)
    d = ImageDraw.Draw(c)
    W, H = im.width, im.height
    pt = lambda fx, fy: (x0 + int(W * fx), y0 + int(H * fy))
    callout(d, 1460, 560, *pt(0.62, 0.11), '4K lens + lights')
    callout(d, 1460, 900, *pt(0.80, 0.25), '180° turning head')
    callout(d, 1460, 1230, *pt(0.75, 0.52), 'Live front screen')
    callout(d, 540, 1000, *pt(0.22, 0.60), 'Anti-shake grip', right=False)
    callout(d, 540, 1320, *pt(0.50, 0.88), 'Mode button', right=False)
    callout(d, 1460, 1560, *pt(0.83, 0.88), 'One-click photo')
    Y.icons(c, [('4K', 'Video'), ('180°', 'Head turn'), ('Steady', 'Anti-shake'), ('TF', 'Card slot')], 1745)
    Y.save(c, 'yv3-alt-a')


def alt_b():
    """Full-width action scene: shoot on the move."""
    c = Y.bg(7); d = ImageDraw.Draw(c)
    Y.head(d, 'Shoot on', 'the Move', 'Skate, ride, travel. Keep filming in 4K.', 'صوّر وانت تتحرك بدقة 4K')
    Y.rcard(c, Y.ph(*Y.SKATE), (110, 520, 1890, 1640), r=48)
    d = ImageDraw.Draw(c)
    im = R.fit(Y.cam(), 560, 1100)
    R.shadow_paste(c, im, (1890 - im.width - 60, 1640 - im.height + 40), alpha=160)
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((150, 1480, 690, 1590), 50, fill=(40, 110, 230))
    d.text((190, 1496), 'ANTI-SHAKE', font=f(IX, 64), fill=WHITE)
    Y.icons(c, [('4K', 'Video'), ('Steady', 'Anti-shake'), ('Live', 'Front screen'), ('Mount', 'Tripod thread')], 1745)
    Y.save(c, 'yv3-alt-b')


alt_a()
alt_b()


BIKE = ('yv-reel-bike', (0, 400, 1536, 1520))
RUN = ('yv-reel-run', (0, 500, 1536, 1700))
SELFIE = ('yv-reel-selfie', (0, 500, 1536, 1800))


def p1_new():
    """Photo 2 without the skater: couple riding by the beach."""
    c = Y.bg(1); d = ImageDraw.Draw(c)
    Y.head(d, 'Stunning', '4K Video', 'Sharp detail. True-to-life colour.', 'فيديو 4K مذهل بتفاصيل واضحة')
    Y.rcard(c, Y.ph(*BIKE), (110, 520, 1180, 1300))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((150, 560, 520, 650), 45, fill=(40, 110, 230))
    d.text((190, 572), '4K VIDEO', font=f(IX, 56), fill=WHITE)
    im = R.fit(Y.cam(), 820, 1250); R.shadow_paste(c, im, (1180 + (780 - im.width) // 2, 470), alpha=120)
    d = ImageDraw.Draw(c)
    for i, ((n, b), t) in enumerate(((RUN, 'Beach days'), (SELFIE, 'Selfies together'), (Y.MOUNT, 'Travel vlogs'))):
        x = 110 + i * 370
        Y.rcard(c, Y.ph(n, b), (x, 1340, x + 340, 1620), r=28)
        Y.label(d, x + 170, 1640, t)
    Y.icons(c, [('4K', 'Video'), ('180°', 'Turning head'), ('Steady', 'Anti-shake'), ('USB-C', 'Charging')], 1745, h=200)
    Y.save(c, 'yv3-2b')


def alt_b2():
    """Anti-shake photo without the skater: three tall reel scenes."""
    c = Y.bg(7); d = ImageDraw.Draw(c)
    Y.head(d, 'Smooth &', 'Steady', 'Ride, run, laugh. Anti-shake keeps every moment smooth.', 'تصوير ثابت وسلس في كل حركة')
    scenes = (('yv-reel-bike', (0, 0, 1536, 2688), 'Ride'), ('yv-reel-run', (0, 0, 1536, 2688), 'Run'),
              ('yv-reel-selfie', (0, 0, 1536, 2688), 'Laugh'))
    for i, (n, b, t) in enumerate(scenes):
        x = 110 + i * 603
        Y.rcard(c, Y.ph(n, b), (x, 520, x + 570, 1540), r=40)
        Y.label(d, x + 285, 1580, t)
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((150, 560, 650, 660), 50, fill=(40, 110, 230))
    d.text((186, 574), 'ANTI-SHAKE', font=f(IX, 58), fill=WHITE)
    Y.icons(c, [('Steady', 'Anti-shake'), ('4K', 'Video'), ('180°', 'Head turn'), ('Live', 'Front screen')], 1745)
    Y.save(c, 'yv3-alt-b2')


alt_b2()
