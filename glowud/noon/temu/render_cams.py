"""Render noon photos for the handheld camera test listings (hc, yv, mt).

Usage: python render_cams.py <cutdir> <key> [<key> ...]
No resolution words in any image text (store rule).
"""
import sys
from PIL import Image, ImageDraw
import render as R

C = sys.argv[1]


def life_crop(n, out, en, a, sub, box):
    """Like R.life, but crops a supplier photo to `box` first to drop its text."""
    c = R.canvas(); d = ImageDraw.Draw(c); R.header(d, en, a, sub)
    side = 1360
    ph = Image.open(f'{C}/{n}.jpg').convert('RGB').crop(box).resize((side, side), Image.LANCZOS)
    m = Image.new('L', (side, side), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, side, side), 48, fill=255)
    ph = ph.convert('RGBA'); ph.putalpha(m); R.shadow_paste(c, ph, ((R.S - side) // 2, 570), alpha=45); R.save(c, out)


def hc():
    R.main('hc-cam', 'hc-1')
    R.hero('hc-cam', 'hc-2', 'Rotating Camera Head', 'رأس كاميرا يدور', 'Turn the lens to film you or the view')
    life_crop('hc-4-up', 'hc-3', 'Smooth While You Move', 'تصوير ثابت وأنت تتحرك', 'Built-in anti-shake for action shots',
              (205, 585, 1495, 1875))
    R.specs('hc-cam', 'hc-4', 'Handheld Action Camera', 'كاميرا يدوية للمغامرات',
            [('Screen', 'Built-in display'), ('Fill light', 'Soft front light'), ('Anti-shake', 'Steady handheld video'),
             ('USB-C', 'Rechargeable battery')])


def yv():
    R.main('yv-cam', 'yv-1')
    R.hero('yv-cam', 'yv-2', 'Rotating Camera Head', 'رأس كاميرا يدور', 'Film yourself or the view in one turn')
    R.life('yv-2-up', 'yv-3', 'Vlog Anywhere', 'صوّر في أي مكان', 'Small enough for one hand')
    R.specs('yv-cam', 'yv-4', 'Handheld Vlog Camera', 'كاميرا يدوية للفلوق',
            [('Screen', 'Built-in display'), ('Anti-shake', 'Steady handheld video'), ('WiFi', 'Send clips to your phone'),
             ('USB-C', 'Rechargeable battery')])


def mt():
    R.main('mt-main', 'mt-1')
    R.hero('mt-main', 'mt-2', 'Follows Your Face', 'تتبع وجهك تلقائيا', '330° auto tracking, hands free')
    life_crop('mt-3-up', 'mt-3', 'Made to Carry', 'سهلة الحمل معك', 'Light enough for any bag',
              (720, 760, 1880, 1920))
    R.specs('mt-main', 'mt-4', 'Auto Tracking Camera', 'كاميرا بتتبع تلقائي',
            [('330°', 'Auto face tracking'), ('Screen', 'Built-in display'), ('WiFi', 'Send clips to your phone'),
             ('160 g', 'Light, handheld body')])


for k in sys.argv[2:]:
    globals()[k]()
