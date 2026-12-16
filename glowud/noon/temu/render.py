from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys
C = sys.argv[1] if len(sys.argv) > 1 else "cut"  # cut dir
OUT = '/tmp/tr/out/'; os.makedirs(OUT, exist_ok=True)
S = 2000; BG = (255, 255, 255); INK = (38, 38, 40); SUB = (120, 116, 110); CARD = (246, 243, 239)
IB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; IR = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
AB = '/tmp/dr/Tajawal-Bold.ttf'
f = lambda p, s: ImageFont.truetype(p, s)
ar = lambda p, s: ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)

def canvas(): return Image.new('RGBA', (S, S), BG + (255,))
def ctext(d, y, t, font, fill):
    w = d.textlength(t, font=font); d.text(((S - w) / 2, y), t, font=font, fill=fill)
def ctext_ar(d, y, t, font, fill):
    bb = d.textbbox((0, 0), t, font=font, direction='rtl', language='ar'); w = bb[2] - bb[0]
    d.text(((S - w) / 2, y), t, font=font, fill=fill, direction='rtl', language='ar')
def header(d, en, a, sub=None, y=130):
    ctext(d, y, en, f(IB, 92), INK); ctext_ar(d, y + 130, a, ar(AB, 76), SUB)
    if sub: ctext(d, y + 250, sub, f(IR, 46), SUB)
def fit(im, w, h):
    im = im.copy(); r = min(w / im.width, h / im.height); return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
def shadow_paste(base, im, xy, blur=40, off=30, alpha=60):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: alpha if v > 10 else 0))
    pad = blur * 3; big = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    big.paste(sh, (pad, pad), sh); big = big.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(big, (xy[0] - pad, xy[1] - pad + off)); base.alpha_composite(im, xy)
def cut(n): return Image.open(f'{C}/{n}.webp').convert('RGBA')
def save(c, n): c.convert('RGB').save(OUT + n + '.jpg', quality=93); print(n)

def main(n, out, box=1500):
    c = canvas(); im = fit(cut(n), box, box)
    shadow_paste(c, im, ((S - im.width) // 2, (S - im.height) // 2 - 20)); save(c, out)
def hero(n, out, en, a, sub):
    c = canvas(); d = ImageDraw.Draw(c); header(d, en, a, sub)
    im = fit(cut(n), 1350, 1300); shadow_paste(c, im, ((S - im.width) // 2, 560 + (1320 - im.height) // 2)); save(c, out)
def life(n, out, en, a, sub):
    c = canvas(); d = ImageDraw.Draw(c); header(d, en, a, sub)
    ph = Image.open(f'{C}/{n}.jpg').convert('RGB'); side = 1360
    g = ph.convert('L').point(lambda v: 255 if v < 245 else 0); bb = g.getbbox()
    if bb: ph = ph.crop(bb)
    m0 = min(ph.size); ph = ph.crop(((ph.width - m0) // 2, (ph.height - m0) // 2, (ph.width + m0) // 2, (ph.height + m0) // 2))
    ph = ph.resize((side, side), Image.LANCZOS)
    m = Image.new('L', (side, side), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, side, side), 48, fill=255)
    ph = ph.convert('RGBA'); ph.putalpha(m); shadow_paste(c, ph, ((S - side) // 2, 570), alpha=45); save(c, out)
def specs(n, out, en, a, items):
    c = canvas(); d = ImageDraw.Draw(c); header(d, en, a)
    im = fit(cut(n), 900, 1050); shadow_paste(c, im, (170 + (900 - im.width) // 2, 520 + (1150 - im.height) // 2))
    y = 560
    for t, s in items:
        d.rounded_rectangle((1120, y, 1850, y + 250), 36, fill=CARD)
        d.text((1170, y + 50), t, font=f(IB, 64), fill=INK); d.text((1170, y + 140), s, font=f(IR, 42), fill=SUB); y += 290
    save(c, out)

if __name__ == '__main__':
    main('dv19-main', 'dv19-1')
    hero('dv19-main', 'dv19-2', '180° Rotating Lens', 'عدسة تدور 180 درجة', 'Film yourself or the view in 4K')
    life('dv19-life1', 'dv19-3', 'Film Every Moment', 'صوّر كل لحظة', 'Built-in screen and WiFi to your phone')
    life('dv19-life2', 'dv19-4', 'Fits in Your Pocket', 'تدخل في جيبك', 'Light, handheld, ready in seconds')
    life('dv19-life3', 'dv19-5', 'A Gift They Will Use', 'هدية بيستخدمها كل يوم', 'For creators, travellers and students')
    specs('dv19-main', 'dv19-6', 'Pocket Vlog Camera', 'كاميرا جيب للفلوق', [('4K', 'Video resolution'), ('2 inch', 'Built-in screen'), ('1200 mAh', 'Rechargeable battery'), ('WiFi', 'Send clips to your phone')])
    main('dv11-main', 'dv11-1')
    hero('dv11-front', 'dv11-2', 'Turn the Lens, Not You', 'دوّر العدسة بدل الكاميرا', 'Rotating lens with a built-in screen')
    life('dv11-life1', 'dv11-3', 'Vlog Anywhere', 'صوّر في أي مكان', 'Small enough for one hand')
    specs('dv11-main', 'dv11-4', 'Mini Pocket Camera', 'كاميرا جيب صغيرة', [('1080P', 'Full HD video'), ('2 inch', 'Built-in screen'), ('1000 mAh', 'Rechargeable battery'), ('WiFi', 'Send clips to your phone')])
