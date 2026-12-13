"""noon DV11 pocket cam images, 2000x2000, same style as the H31 set."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import os
D='/tmp/dv11/'; OUT=D+'out/'; os.makedirs(OUT,exist_ok=True)
S=2000; BG=(255,255,255); INK=(38,38,40); SUB=(120,116,110); ACC=(52,120,226); CARD=(246,243,239)
IB='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; IR='/usr/share/fonts/opentype/inter/Inter-Regular.otf'
AB='/tmp/dr/Tajawal-Bold.ttf'; AM='/tmp/dr/Tajawal-Medium.ttf'
f=lambda p,s: ImageFont.truetype(p,s)
ar=lambda p,s: ImageFont.truetype(p,s,layout_engine=ImageFont.Layout.RAQM)
main=Image.open(D+'dv11-main.webp').convert('RGBA')
front=Image.open(D+'dv11-front.webp').convert('RGBA')
life=Image.open(D+'dv11-life1.jpg').convert('RGB').crop((0,256,2000,1742))
def canvas(): return Image.new('RGBA',(S,S),BG+(255,))
def fit(im,w,h): im=im.copy(); im.thumbnail((w,h),Image.LANCZOS) if im.width>w or im.height>h else None; r=min(w/im.width,h/im.height); return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
def shadow(base,im,xy,blur=40,off=30,alpha=70):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.split()[3].point(lambda v: alpha if v>10 else 0))
    p=blur*3; big=Image.new('RGBA',(im.width+2*p,im.height+2*p),(0,0,0,0)); big.paste(sh,(p,p),sh)
    base.alpha_composite(big.filter(ImageFilter.GaussianBlur(blur)),(xy[0]-p,xy[1]-p+off)); base.alpha_composite(im,xy)
def rounded(im,r=60):
    im=im.convert('RGBA'); m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width,im.height),r,fill=255); im.putalpha(m); return im
def ct(d,y,t,fo,fi): d.text(((S-d.textlength(t,font=fo))/2,y),t,font=fo,fill=fi)
def cta(d,y,t,fo,fi):
    b=d.textbbox((0,0),t,font=fo,direction='rtl',language='ar'); d.text(((S-(b[2]-b[0]))/2,y),t,font=fo,fill=fi,direction='rtl',language='ar')
def header(d,en,a,sub=None,y=140):
    ct(d,y,en,f(IB,92),INK); cta(d,y+130,a,ar(AB,76),SUB)
    if sub: ct(d,y+250,sub,f(IR,46),SUB)
def save(im,n): im.convert('RGB').save(OUT+n,quality=94)
def simple(n,cut,en,a,sub,w=1300,h=1200):
    im=canvas(); d=ImageDraw.Draw(im); header(d,en,a,sub); c=fit(cut,w,h)
    shadow(im,c,((S-c.width)//2,650+(1250-c.height)//2)); save(im,n)

# 1 main, no text
im=canvas(); c=fit(main,1500,1650); shadow(im,c,((S-c.width)//2,(S-c.height)//2-30)); save(im,'dv11-1-main.jpg')
# 2 rotating lens
simple('dv11-2-lens.jpg',front,'Turn the lens, not the camera','دوّر العدسة بدل الكاميرا','Rotating lens for selfie and world view.',h=1250)
# 3 vlog anywhere (life photo)
im=canvas(); d=ImageDraw.Draw(im); header(d,'Vlog anywhere','صوّر يومياتك في أي مكان','Small, light and always ready to film.')
p=rounded(fit(life,1400,1250)); shadow(im,p,((S-p.width)//2,650+(1250-p.height)//2),alpha=50); save(im,'dv11-3-vlog.jpg')
# 4 one hand: crop of hand holding camera
w,h=life.size; hand=life.crop((int(w*0.03),int(h*0.0),int(w*0.40),int(h*1.0)))
im=canvas(); d=ImageDraw.Draw(im); header(d,'Fits in one hand','تمسكها بيد واحدة','Pocket size. Take it everywhere.')
p=rounded(fit(hand,1300,1250)); shadow(im,p,((S-p.width)//2,650+(1250-p.height)//2),alpha=50); save(im,'dv11-4-hand.jpg')
# 5 screen close-up
mw,mh=main.size; scr=main.crop((0,int(mh*0.0),mw,int(mh*0.62)))
simple('dv11-5-screen.jpg',scr,'See yourself as you film','شوف نفسك وأنت تصوّر','Built-in 2 inch screen. No phone needed to frame.',w=1500)
# 6 WiFi to phone
im=canvas(); d=ImageDraw.Draw(im); header(d,'Send clips to your phone','انقل مقاطعك للجوال','Built-in WiFi. Share in seconds.')
cam=fit(main,560,1050); shadow(im,cam,(330,780))
px,py,pw,ph=1150,700,480,980
d.rounded_rectangle((px-18,py-18,px+pw+18,py+ph+18),80,fill=(30,30,32))
scrn=ImageOps.fit(life,(pw,ph),centering=(0.6,0.4)); im.paste(rounded(scrn,64),(px,py),rounded(scrn,64))
d.rounded_rectangle((px+pw//2-70,py+12,px+pw//2+70,py+44),16,fill=(30,30,32))
cx,cy=1000,1150
for r in (60,120,180):
    d.arc((cx-r,cy-r,cx+r,cy+r),-45,45,fill=ACC,width=22)
d.ellipse((cx-22,cy-22,cx+22,cy+22),fill=ACC)
save(im,'dv11-6-wifi.jpg')
# 7 features grid
im=canvas(); d=ImageDraw.Draw(im); header(d,'Everything in your pocket','كل اللي تحتاجه في جيبك')
c=fit(main,700,700); shadow(im,c,((S-c.width)//2,470))
feats=[('1080P Full HD video','فيديو بدقة 1080P'),('2 inch screen','شاشة 2 إنش'),('Rotating lens','عدسة قابلة للتدوير'),('Built-in WiFi','واي فاي مدمج'),('1000 mAh battery','بطارية 1000 مللي أمبير'),('Rechargeable','قابلة لإعادة الشحن')]
cw,ch,g=860,190,40
for i,(en,a) in enumerate(feats):
    x=(S-(cw*2+g))//2+(i%2)*(cw+g); y=1300+(i//2)*(ch+30)
    d.rounded_rectangle((x,y,x+cw,y+ch),36,fill=CARD); d.ellipse((x+40,y+ch/2-14,x+68,y+ch/2+14),fill=ACC)
    d.text((x+100,y+34),en,font=f(IB,54),fill=INK); d.text((x+cw-40,y+112),a,font=ar(AM,46),fill=SUB,anchor='ra',direction='rtl',language='ar')
save(im,'dv11-7-features.jpg')
# 8 made for
im=canvas(); d=ImageDraw.Draw(im); header(d,'Made for every moment','لكل لحظة تستاهل تتصوّر')
c=fit(front,620,900); shadow(im,c,((S-c.width)//2,620))
uses=[('Vlogs','يوميات'),('Travel','سفر'),('Family days','لحظات العائلة'),('Content creators','صناع المحتوى')]
cw,ch,g=860,190,40
for i,(en,a) in enumerate(uses):
    x=(S-(cw*2+g))//2+(i%2)*(cw+g); y=1560+(i//2)*(ch+30)
    d.rounded_rectangle((x,y,x+cw,y+ch),36,fill=CARD); d.ellipse((x+40,y+ch/2-14,x+68,y+ch/2+14),fill=ACC)
    d.text((x+100,y+34),en,font=f(IB,54),fill=INK); d.text((x+cw-40,y+112),a,font=ar(AM,46),fill=SUB,anchor='ra',direction='rtl',language='ar')
save(im,'dv11-8-uses.jpg')
# 9 gift
simple('dv11-9-gift.jpg',ImageOps.mirror(main),'A gift for every creator','هدية لكل صانع محتوى','Birthdays, Eid and travel lovers.',w=1100)
print(sorted(os.listdir(OUT)))
