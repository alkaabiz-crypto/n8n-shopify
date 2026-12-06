import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G=sys.argv[1]; out=sys.argv[2]
F=os.path.join(G,"fonts"); C=os.path.join(G,"minimal","cut4")
W,H=1080,1777
T,B=(246,243,238),(234,229,221); INK,SOFT=(58,54,50),(128,121,113)
bg=Image.new("RGB",(W,H)); d=ImageDraw.Draw(bg)
for y in range(H):
    t=y/H; d.line([(0,y),(W,y)],fill=tuple(round(a+(b-a)*t) for a,b in zip(T,B)))
def f(n,s,w=None):
    x=ImageFont.truetype(os.path.join(F,n),s,layout_engine=ImageFont.Layout.RAQM)
    if w:
        try: x.set_variation_by_axes([w])
        except OSError: pass
    return x
def place(name,cx,base,h):
    im=Image.open(os.path.join(C,name)).convert("RGBA"); s=h/im.height
    im=im.resize((round(im.width*s),round(h)),Image.LANCZOS)
    if im.width>460: s2=460/im.width; im=im.resize((460,round(im.height*s2)),Image.LANCZOS)
    x,y=round(cx-im.width/2),round(base-im.height)
    sh=Image.new("L",(W,H),0); ImageDraw.Draw(sh).ellipse((x+im.width*0.12,base-12,x+im.width*0.88,base+18),fill=70)
    bg.paste((150,140,128),(0,0),sh.filter(ImageFilter.GaussianBlur(16))); bg.paste(im,(x,y),im)
place("drone-h31-0.webp",300,1080,300); place("heli-perfume-2.webp",780,1080,320)
place("car-fridge-2.webp",300,1460,330); place("power-bank-0.webp",780,1460,290)
d=ImageDraw.Draw(bg)
def c(y,t,font,fill,rtl=False,track=0):
    if track:
        ws=[d.textlength(ch,font=font) for ch in t]; x=W/2-(sum(ws)+track*(len(t)-1))/2
        for ch,w in zip(t,ws): d.text((x,y),ch,font=font,fill=fill,anchor="ls"); x+=w+track
        return
    d.text((W/2,y),t,font=font,fill=fill,anchor="ms",direction="rtl" if rtl else None,language="ar" if rtl else None)
c(330,"GLOWUD",f("Jost[wght].ttf",96,500),INK,track=28)
c(440,"Smart finds for home & car",f("Cormorant[wght].ttf",62,600),INK)
c(520,"اختيارات ذكية للبيت والسيارة",f("Tajawal-Medium.ttf",50),INK,rtl=True)
c(610,"1-3 day UAE delivery  ·  Cash on delivery",f("Jost[wght].ttf",34,400),SOFT)
c(665,"توصيل خلال 1-3 أيام  ·  الدفع عند الاستلام",f("Tajawal-Medium.ttf",34),SOFT,rtl=True)
c(1590,"Link in bio",f("Jost[wght].ttf",32,400),SOFT)
c(1640,"الرابط في البايو",f("Tajawal-Medium.ttf",32),SOFT,rtl=True)
bg.save(out,quality=95)
