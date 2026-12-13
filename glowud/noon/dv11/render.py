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
import math
BIG=lambda s: f(IB,s)
def badge(d,cx,cy,big,small,bs=220,ss=52,col=ACC):
    w=d.textlength(big,font=BIG(bs)); d.text((cx-w/2,cy),big,font=BIG(bs),fill=col)
    if small: w2=d.textlength(small,font=f(IR,ss)); d.text((cx-w2/2,cy+bs+20),small,font=f(IR,ss),fill=SUB)
FR='/tmp/dv11/fr2/'
fr=lambda t: Image.open(FR+'h%s.jpg'%t).convert('RGB')
ff=Image.open(D+'dv11-front-fix.png').convert('RGBA'); ff=ff.crop(ff.getchannel('A').point(lambda v:255 if v>40 else 0).getbbox()); fb=ff
def photo(im,t,w,h,x=None,y=680):
    p=rounded(fit(t,w,h),56); x=(S-p.width)//2 if x is None else x; shadow(im,p,(x,y+(1250-p.height)//2),alpha=50); return p,x
# 2 lens: hand turning the head
im=canvas(); d=ImageDraw.Draw(im); header(d,'180° rotating lens','عدسة تدور 180 درجة','Flip from selfie to the view in one turn.')
photo(im,fr(5),760,1250,x=200)
cx,cy,r=1440,1230,260
d.arc((cx-r,cy-r,cx+r,cy+r),180,360,fill=ACC,width=26)
for ang in (180,360):
    px=cx+r*math.cos(math.radians(ang)); py=cy+r*math.sin(math.radians(ang)); d.ellipse((px-34,py-34,px+34,py+34),fill=ACC)
tw=d.textlength('180°',font=BIG(190)); d.text((cx-tw/2,cy-190),'180°',font=BIG(190),fill=ACC)
for lab,px in (('Selfie',cx-r),('View',cx+r)):
    w=d.textlength(lab,font=f(IB,56)); d.text((px-w/2,cy+60),lab,font=f(IB,56),fill=INK)
for lab,px in (('سيلفي',cx-r),('المنظر',cx+r)):
    bb=d.textbbox((0,0),lab,font=ar(AM,50),direction='rtl',language='ar'); d.text((px-(bb[2]-bb[0])/2,cy+140),lab,font=ar(AM,50),fill=SUB,direction='rtl',language='ar')
save(im,'dv11-2-lens.jpg')
# 3 screen close-up (straight-on, screen lit)
bb=Image.open(D+'dv11-front-fix.png').convert('RGBA'); scr=bb.crop((420,620,1680,2020)); _m=Image.new('L',scr.size,255); _d=ImageDraw.Draw(_m)
for _y in range(260): _v=int(255*_y/260); _d.line((0,_y,scr.width,_y),fill=_v); _d.line((0,scr.height-1-_y,scr.width,scr.height-1-_y),fill=_v)
from PIL import ImageChops; scr.putalpha(ImageChops.multiply(scr.getchannel('A'),_m))
im=canvas(); d=ImageDraw.Draw(im); header(d,'2-inch live screen','شاشة 2 إنش تعرض اللقطة مباشرة','Frame every shot yourself. No phone needed.')
c=fit(scr,1150,1100); shadow(im,c,(140,700+(1150-c.height)//2))
tw=d.textlength('2"',font=BIG(320)); d.text((1560-tw/2,920),'2"',font=BIG(320),fill=ACC); w=d.textlength('inch screen',font=f(IR,56)); d.text((1560-w/2,1270),'inch screen',font=f(IR,56),fill=SUB)
save(im,'dv11-3-screen.jpg')
# 4 1080P: back view filming the sunset
im=canvas(); d=ImageDraw.Draw(im); header(d,'1080P Full HD','فيديو وصور بدقة 1080P','Sharp, clear video and photos.')
p,x=photo(im,fr(13.5),1500,1250)
bw,bh=520,170; bx,by=x+p.width-bw-40,680+(1250-p.height)//2+40
d.rounded_rectangle((bx,by,bx+bw,by+bh),40,fill=(255,255,255)); t='1080P HD'; tw=d.textlength(t,font=BIG(100)); d.text((bx+(bw-tw)/2,by+28),t,font=BIG(100),fill=ACC)
save(im,'dv11-4-1080p.jpg')
# 5 fill light: lens facing the viewer
im=canvas(); d=ImageDraw.Draw(im); header(d,'Built-in fill light','إضاءة مدمجة للتصوير المسائي','Brighter faces in evening and indoor clips.')
photo(im,fr(6.5),760,1250,x=200)
cx,cy=1440,1300
for r,a_ in ((230,40),(170,80),(110,140)):
    gl=Image.new('RGBA',(2*r,2*r),(0,0,0,0)); ImageDraw.Draw(gl).ellipse((0,0,2*r,2*r),fill=(255,200,110,a_)); im.alpha_composite(gl,(cx-r,cy-r))
d=ImageDraw.Draw(im); d.ellipse((cx-60,cy-60,cx+60,cy+60),fill=(255,190,90))
for k in range(8):
    an=math.radians(k*45); d.line((cx+300*math.cos(an),cy+300*math.sin(an),cx+370*math.cos(an),cy+370*math.sin(an)),fill=(255,180,70),width=22)
save(im,'dv11-5-light.jpg')
# 6 WiFi: woman filming -> phone
im=canvas(); d=ImageDraw.Draw(im); header(d,'Built-in WiFi + phone app','واي فاي مدمج مع تطبيق للجوال','Preview, download and share clips on your phone.')
photo(im,fr(10.5),620,1100,x=230)
px,py,pw,ph=1220,760,460,980
d.rounded_rectangle((px-18,py-18,px+pw+18,py+ph+18),80,fill=(30,30,32))
scrn=ImageOps.fit(fr(10.5),(pw,ph),centering=(0.5,0.5)); im.paste(rounded(scrn,64),(px,py),rounded(scrn,64))
d.rounded_rectangle((px+pw//2-70,py+12,px+pw//2+70,py+44),16,fill=(30,30,32))
cx,cy=1010,1250
for r in (50,105,160): d.arc((cx-r,cy-r,cx+r,cy+r),-45,45,fill=ACC,width=20)
d.ellipse((cx-20,cy-20,cx+20,cy+20),fill=ACC)
save(im,'dv11-6-wifi.jpg')
# 7 battery: in the pocket
im=canvas(); d=ImageDraw.Draw(im); header(d,'1000 mAh battery','بطارية 1000 مللي أمبير','Rechargeable by USB. Slips into your pocket.')
photo(im,fr(0.8),760,1250,x=200)
bx,by,bw,bh=1130,1050,560,300
d.rounded_rectangle((bx,by,bx+bw,by+bh),50,outline=INK,width=22); d.rounded_rectangle((bx+bw+10,by+100,bx+bw+48,by+bh-100),14,fill=INK)
for i in range(4): d.rounded_rectangle((bx+38+i*125,by+38,bx+38+i*125+105,by+bh-38),20,fill=ACC)
tw=d.textlength('1000 mAh',font=BIG(120)); d.text((bx+bw/2-tw/2,by+bh+50),'1000 mAh',font=BIG(120),fill=INK)
save(im,'dv11-7-battery.jpg')
# 8 spec sheet with side-on in-hand photo
im=canvas(); d=ImageDraw.Draw(im); header(d,'Specs at a glance','المواصفات باختصار')
p=rounded(fit(fr(2.5).crop((0,0,768,900)),560,560),48); shadow(im,p,((S-p.width)//2,400),alpha=50)
rows=[('Video','1080P Full HD','فيديو'),('Photos','1080P','صور'),('Screen','2 inch live view','شاشة'),('Lens','Rotates 180°','عدسة'),('Light','Built-in fill light','إضاءة'),('Connect','WiFi + phone app','اتصال'),('Battery','1000 mAh, rechargeable','بطارية')]
y=1010; x0,x1=240,1760
for i,(k,v,a_) in enumerate(rows):
    if i%2==0: d.rounded_rectangle((x0,y,x1,y+120),30,fill=CARD)
    d.text((x0+50,y+30),k,font=f(IR,50),fill=SUB); d.text((x0+420,y+30),v,font=BIG(54),fill=INK)
    d.text((x1-50,y+28),a_,font=ar(AM,50),fill=SUB,anchor='ra',direction='rtl',language='ar'); y+=130
save(im,'dv11-8-specs.jpg')
# 9 in the box: straight-on body
im=canvas(); d=ImageDraw.Draw(im); header(d,"What's in the box",'محتويات العلبة','Ready to film out of the box.')
c=fit(fb,560,1150); shadow(im,c,(330,700))
items=[('Pocket vlog camera','كاميرا الجيب'),('USB charging cable','كيبل شحن USB'),('User manual','دليل الاستخدام')]
y=860
for i,(en,a_) in enumerate(items):
    x=1020; d.rounded_rectangle((x,y,x+780,y+230),40,fill=CARD)
    d.ellipse((x+40,y+65,x+140,y+165),fill=ACC); t=str(i+1); tw=d.textlength(t,font=BIG(60)); d.text((x+90-tw/2,y+78),t,font=BIG(60),fill=(255,255,255))
    d.text((x+180,y+45),en,font=BIG(56),fill=INK); d.text((x+740,y+135),a_,font=ar(AM,48),fill=SUB,anchor='ra',direction='rtl',language='ar'); y+=280
save(im,'dv11-9-box.jpg')
print(sorted(os.listdir(OUT)))
