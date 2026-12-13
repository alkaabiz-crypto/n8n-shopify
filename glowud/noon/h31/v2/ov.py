from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1088,1904
IN='/usr/share/fonts/opentype/inter/'
fe=ImageFont.truetype(IN+'Inter-SemiBold.otf',70)
fa=ImageFont.truetype('/tmp/dr/Tajawal-Bold.ttf',56)
hooks=[("One button. It takes off.","زر واحد ويطير"),
("Live view on the remote. No phone.","تشوف التصوير على شاشة الريموت بدون جوال"),
("Holds steady in the air","ثابت في الجو"),
("Wave your hand. It takes the photo.","لوّح بيدك ويصوّر"),
("3 speeds. Easy for first flights.","3 سرعات. سهل لأول طيران"),
("Folds into its own case","ينطوي في شنطته")]
def fit(d,t,f,maxw):
    while d.textlength(t,font=f, **({'direction':'rtl','language':'ar'} if any('؀'<=c<='ۿ' for c in t) else {}))>maxw:
        f=ImageFont.truetype(f.path,f.size-2)
    return f
for i,(en,ar) in enumerate(hooks,1):
    txt=Image.new('L',(W,H),0);d=ImageDraw.Draw(txt)
    e=fit(d,en,fe,W-110);a=fit(d,ar,fa,W-110)
    y=1440
    d.text((W/2,y),en,font=e,fill=255,anchor='mm')
    d.text((W/2,y+82),ar,font=a,fill=255,anchor='mm',direction='rtl',language='ar')
    sh=txt.filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(255,int(v*1.6)))
    o=Image.new('RGBA',(W,H),(0,0,0,0))
    o.paste((0,0,0,150),(0,0),sh)
    o.paste((255,255,255,255),(0,0),txt)
    o.save(f'/tmp/h31v2/ov/t{i}.png')
# end card
end=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(end)
d.text((W/2,330),"H31 Camera Drone",font=ImageFont.truetype(IN+'Inter-SemiBold.otf',76),fill=(30,30,30),anchor='mm')
d.text((W/2,425),"درون بكاميرا وريموت بشاشة",font=ImageFont.truetype('/tmp/dr/Tajawal-Bold.ttf',62),fill=(30,30,30),anchor='mm',direction='rtl',language='ar')
d.text((W/2,520),"Screen remote  ·  Gesture photos  ·  Carry case",font=ImageFont.truetype(IN+'Inter-Regular.otf',36),fill=(120,120,120),anchor='mm')
p=Image.open('/tmp/h31/drone-h31-0.webp').convert('RGBA');p.thumbnail((820,820))
x=(W-p.width)//2;y=600
shd=Image.new('L',(W,H),0);shd.paste(p.split()[3].point(lambda v:90 if v>20 else 0),(x+10,y+30))
shd=shd.filter(ImageFilter.GaussianBlur(30));end.paste((0,0,0),(0,0),shd)
end.paste(p,(x,y),p)
d.text((W/2,y+p.height+120),"AED 249",font=ImageFont.truetype(IN+'Inter-SemiBold.otf',96),fill=(52,120,226),anchor='mm')
d.text((W/2,y+p.height+215),"Available now on noon",font=ImageFont.truetype(IN+'Inter-Regular.otf',44),fill=(110,110,110),anchor='mm')
end.save('/tmp/h31v2/ov/end.png')
