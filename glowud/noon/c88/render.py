from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
D='/tmp/c88/'; OUT=D+'out/'
S=2000; BG=(255,255,255); INK=(38,38,40); SUB=(120,116,110); ACC=(52,120,226); CARD=(246,243,239)
IB='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; IR='/usr/share/fonts/opentype/inter/Inter-Regular.otf'
AB='/tmp/dr/Tajawal-Bold.ttf'
f=lambda p,s: ImageFont.truetype(p,s)
ar=lambda p,s: ImageFont.truetype(p,s,layout_engine=ImageFont.Layout.RAQM)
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
def badge(d,cx,cy,big,small):
    d.rounded_rectangle((cx-270,cy-230,cx+270,cy+230),70,fill=CARD)
    w=d.textlength(big,font=f(IB,150)); d.text((cx-w/2,cy-150),big,font=f(IB,150),fill=ACC)
    for i,l in enumerate(small.split('\n')):
        w=d.textlength(l,font=f(IB,62)); d.text((cx-w/2,cy+40+i*80),l,font=f(IB,62),fill=INK)
# frame crops: frames are 768x1344
P=lambda t,box=None: (fr(t) if not box else fr(t).crop(box))
slides=[
 ('c88-2-takeoff.jpg','One button. It takes off.','زر واحد ويطير','One-key take-off, right from the sand.',1.8,(0,0,768,1100),'left','1','key\ntake-off'),
 ('c88-3-screen.jpg','See the sky on the remote','شوف السما على شاشة الريموت','The remote has its own built-in screen.',8.0,(0,250,768,1344),'wide',None,None),
 ('c88-4-cameras.jpg','Two cameras on board','كاميرتين في درون واحد','A front camera plus a second camera underneath.',4.8,(0,250,768,1150),'left','2','cameras'),
 ('c88-5-hover.jpg','Let go of the stick. It stays put.','يثبت في مكانه في الجو','Altitude hold keeps it steady for easy first flights.',5.6,(0,200,768,1200),'left','Hold','altitude\nhold'),
 ('c88-6-beach.jpg','Your beach day, from above','يومك على البحر من فوق','Light and foldable: take it on every trip.',11.2,(0,0,768,1344),'wide',None,None),
 ('c88-7-landing.jpg','Lands softly. One button.','يهبط بهدوء بزر واحد','One-key landing brings it home.',14.0,(0,250,768,1344),'left','1','key\nlanding'),
]
for n,en,a,sub,t,box,mode,big,small in slides:
    im=canvas(); d=ImageDraw.Draw(im); header(d,en,a,sub)
    src=P(t,box)
    if mode=='wide':
        # landscape crop of the vertical frame to fill width
        w,h=src.size; ch=int(w*0.72); y0=max(0,(h-ch)//2) if t!=11.2 else 230; src=src.crop((0,y0,w,y0+ch))
        photo(im,src.resize((src.width*2,src.height*2),Image.LANCZOS),1640,1250)
    else:
        photo(im,src.resize((src.width*2,src.height*2),Image.LANCZOS),1100,1250,x=130)
        badge(d,1560,1300,big,small)
    save(im,n)
# 8 in the box
im=canvas(); d=ImageDraw.Draw(im); header(d,'Unbox it. Fly today.','افتحه وطيّره اليوم','In the box: the foldable drone and the screen remote.')
fu=fit(Image.open('/home/claude/n8n-shopify/glowud/noon/temu/cut/c88-full.webp').convert('RGBA'),1500,1250)
shadow(im,fu,((S-fu.width)//2,660))
save(im,'c88-8-box.jpg')
import shutil; shutil.copy('/home/claude/n8n-shopify/glowud/noon/temu/out/c88-1.jpg',OUT+'c88-1-main.jpg')
print(sorted(os.listdir(OUT)))
