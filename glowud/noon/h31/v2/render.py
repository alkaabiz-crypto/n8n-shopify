"""noon H31 drone images v2, 2000x2000, same style as the DV11 set."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math
D='/tmp/h31v2/'; OUT=D+'out/'; os.makedirs(OUT,exist_ok=True)
S=2000; BG=(255,255,255); INK=(38,38,40); SUB=(120,116,110); ACC=(52,120,226); CARD=(246,243,239)
IB='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; IR='/usr/share/fonts/opentype/inter/Inter-Regular.otf'
AB='/tmp/dr/Tajawal-Bold.ttf'; AM='/tmp/dr/Tajawal-Medium.ttf'
f=lambda p,s: ImageFont.truetype(p,s)
ar=lambda p,s: ImageFont.truetype(p,s,layout_engine=ImageFont.Layout.RAQM)
BIG=lambda s: f(IB,s)
fr=lambda t: Image.open(D+'fr/h%s.jpg'%t).convert('RGB')
def canvas(): return Image.new('RGBA',(S,S),BG+(255,))
def fit(im,w,h): r=min(w/im.width,h/im.height); return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
def shadow(base,im,xy,blur=40,off=30,alpha=50):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.split()[3].point(lambda v: alpha if v>10 else 0))
    p=blur*3; big=Image.new('RGBA',(im.width+2*p,im.height+2*p),(0,0,0,0)); big.paste(sh,(p,p),sh)
    base.alpha_composite(big.filter(ImageFilter.GaussianBlur(blur)),(xy[0]-p,xy[1]-p+off)); base.alpha_composite(im,xy)
def rounded(im,r=56):
    im=im.convert('RGBA'); m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width,im.height),r,fill=255); im.putalpha(m); return im
def ct(d,y,t,fo,fi): d.text(((S-d.textlength(t,font=fo))/2,y),t,font=fo,fill=fi)
def cta(d,y,t,fo,fi):
    b=d.textbbox((0,0),t,font=fo,direction='rtl',language='ar'); d.text(((S-(b[2]-b[0]))/2,y),t,font=fo,fill=fi,direction='rtl',language='ar')
def header(d,en,a,sub=None,y=140):
    fo=f(IB,92)
    while d.textlength(en,font=fo)>1820: fo=f(IB,fo.size-4)
    ct(d,y,en,fo,INK); cta(d,y+130,a,ar(AB,76),SUB)
    if sub: ct(d,y+250,sub,f(IR,46),SUB)
def save(im,n): im.convert('RGB').save(OUT+n,quality=94)
def photo(im,src,w,h,x=None,y=680,box=None):
    if box: src=src.crop(box)
    p=rounded(fit(src,w,h)); x=(S-p.width)//2 if x is None else x; shadow(im,p,(x,y+(1250-p.height)//2)); return p,x

# 2 one-key take-off
im=canvas(); d=ImageDraw.Draw(im); header(d,'One button. It takes off.','زر واحد ويطير','One-key take-off and landing.')
photo(im,fr(1.3),760,1250,x=200)
cx,cy=1440,1250
d.ellipse((cx-230,cy-230,cx+230,cy+230),fill=CARD); d.ellipse((cx-150,cy-150,cx+150,cy+150),fill=ACC)
d.polygon([(cx,cy-95),(cx-80,cy+10),(cx-30,cy+10),(cx-30,cy+90),(cx+30,cy+90),(cx+30,cy+10),(cx+80,cy+10)],fill=(255,255,255))
for lab,yy,fo,col in (('1 key',cy+280,BIG(90),INK),):
    w=d.textlength(lab,font=fo); d.text((cx-w/2,yy),lab,font=fo,fill=col)
save(im,'h31-2-takeoff.jpg')
# 3 screen remote (landscape crop)
im=canvas(); d=ImageDraw.Draw(im); header(d,'Live view on the remote. No phone.','التصوير مباشر على شاشة الريموت بدون جوال','The remote has its own LCD screen.')
photo(im,fr(4),1640,1250,box=(0,330,1088,1500))
save(im,'h31-3-screen.jpg')
# 4 stable hover
im=canvas(); d=ImageDraw.Draw(im); header(d,'Holds steady in the air','ثابت في الجو','Optical-flow positioning for a stable hover.')
photo(im,fr(6.4),1640,1250,box=(0,250,1088,1270))
save(im,'h31-4-hover.jpg')
# 5 gesture photo
im=canvas(); d=ImageDraw.Draw(im); header(d,'Wave your hand. It takes the photo.','لوّح بيدك ويصوّر','Gesture photos: no buttons, no phone.')
photo(im,fr(9.2),760,1250,x=200)
cx,cy=1440,1200
d.rounded_rectangle((cx-260,cy-180,cx+260,cy+180),70,fill=CARD)
d.rounded_rectangle((cx-170,cy-90,cx+170,cy+130),40,fill=ACC); d.rounded_rectangle((cx-70,cy-140,cx+70,cy-80),20,fill=ACC)
d.ellipse((cx-80,cy-50,cx+80,cy+110),fill=(255,255,255)); d.ellipse((cx-45,cy-15,cx+45,cy+75),fill=ACC)
for lab,fo in (('Wave = photo',BIG(80)),):
    w=d.textlength(lab,font=fo); d.text((cx-w/2,cy+230),lab,font=fo,fill=INK)
save(im,'h31-5-gesture.jpg')
# 6 speeds + flips
im=canvas(); d=ImageDraw.Draw(im); header(d,'3 speeds. 360° flips.','3 سرعات وحركات 360 درجة','Headless mode makes first flights easy.')
photo(im,fr(11.5),760,1250,x=200)
cx,y0=1440,880
for i in range(3):
    h=90+i*90; x=cx-210+i*160; d.rounded_rectangle((x,y0+290-h,x+110,y0+290),24,fill=ACC if i<3 else CARD)
w=d.textlength('3 speeds',font=BIG(70)); d.text((cx-w/2,y0+330),'3 speeds',font=BIG(70),fill=INK)
cy=1560; r=150
d.arc((cx-r,cy-r,cx+r,cy+r),30,330,fill=ACC,width=24)
ax=cx+r*math.cos(math.radians(30)); ay=cy+r*math.sin(math.radians(30))
d.polygon([(ax+40,ay-10),(ax-30,ay-20),(ax+10,ay+50)],fill=ACC)
w=d.textlength('360°',font=BIG(96)); d.text((cx-w/2,cy-60),'360°',font=BIG(96),fill=INK)
save(im,'h31-6-flips.jpg')
# 7 case
im=canvas(); d=ImageDraw.Draw(im); header(d,'Folds into its own case','ينطوي في شنطته','Fold the arms, zip it, take it anywhere.')
photo(im,fr(14),1640,1250,box=(0,500,1088,1500))
save(im,'h31-7-case.jpg')
import shutil; shutil.copy('/tmp/h31/h31-1-main.jpg',OUT+'h31-1-main.jpg')
print(sorted(os.listdir(OUT)))
