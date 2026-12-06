import json,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
B='/tmp/rw/bin/';S='/tmp/rw/stock/';C='/tmp/rw/cut/';O='/tmp/rw/out/'
os.makedirs(O,exist_ok=True)
W,H=1080,1920
CARD=(245,240,233,232);AR=(52,45,38);EN=(105,96,86)
def F(n,s):return ImageFont.truetype(B+n,s)
def jost(s,w=400):
    f=F('Jost[wght].ttf',s)
    try:f.set_variation_by_axes([w])
    except Exception:pass
    return f
def tw(d,t,f,**k):
    b=d.textbbox((0,0),t,font=f,**k);return b[2]-b[0],b
def card(lines,y,path,pad=44,gap=14,minw=0):
    # lines: list of (text,font,color,is_ar)
    tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    ms=[];tot=0;mw=0
    for t,f,c,ar in lines:
        k={'direction':'rtl','language':'ar'} if ar else {}
        w,b=tw(tmp,t,f,**k);h=f.size*1.25
        ms.append((w,h,k));mw=max(mw,w);tot+=h
    tot+=gap*(len(lines)-1)
    cw=max(minw,mw+2*pad);ch=tot+2*pad*0.8
    assert cw<=1020,('card too wide',cw,lines[0][0])
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    x0=(W-cw)/2
    sh=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(sh).rounded_rectangle([x0,y+8,x0+cw,y+ch+8],40,fill=(0,0,0,60))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d=ImageDraw.Draw(im);d.rounded_rectangle([x0,y,x0+cw,y+ch],40,fill=CARD)
    cy=y+pad*0.8
    for (t,f,c,ar),(w,h,k) in zip(lines,ms):
        d.text((W/2,cy+h/2),t,font=f,fill=c,anchor='mm',**k);cy+=h+gap
    im.save(path);return ch
def logo(path,y=150):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    pw,ph=460,140;x0=(W-pw)/2;d.rounded_rectangle([x0,y,x0+pw,y+ph],38,fill=CARD)
    lg=Image.open(B+'glowud-logo.png');lg=lg.resize((int(lg.width*64/lg.height*1.0*1.0),64),Image.LANCZOS)
    lg=lg.resize((340,85),Image.LANCZOS);im.alpha_composite(lg,(int((W-340)/2),int(y+(ph-85)/2)));im.save(path)
def still(cut,path):
    bg=Image.new('RGB',(W*2,H*2),(239,232,222));d=ImageDraw.Draw(bg)
    for i in range(H*2):
        t=i/(H*2);c=tuple(int(a*(1-t)+b*t) for a,b in zip((246,241,234),(228,218,205)));d.line([(0,i),(W*2,i)],fill=c)
    p=Image.open(C+cut+'.webp').convert('RGBA');p.thumbnail((int(W*2*0.78),int(H*2*0.48)),Image.LANCZOS)
    x=(W*2-p.width)//2;y=int(H*2*0.56-p.height/2)
    a=p.split()[3];sh=Image.new('RGBA',bg.size,(0,0,0,0));blk=Image.new('RGBA',p.size,(60,45,30,90));blk.putalpha(a.point(lambda v:v*90//255))
    sh.paste(blk,(x+10,y+60),blk);sh=sh.filter(ImageFilter.GaussianBlur(40))
    bg=bg.convert('RGBA');bg.alpha_composite(sh);bg.alpha_composite(p,(x,y));bg.convert('RGB').save(path,quality=95)
def run(key,R):
    d=O+key+'/';os.makedirs(d,exist_ok=True)
    arB=F('Tajawal-Bold.ttf',62);arM=F('Tajawal-Medium.ttf',46);en=jost(40);enS=jost(36)
    top=200
    card([(R['hook'][0],arB,AR,1),(R['hook'][1],en,EN,0)],top,d+'c1.png')
    card([(R['b1'][0],arB,AR,1),(R['b1'][1],en,EN,0)],top,d+'c2.png')
    card([(R['b2'][0],arB,AR,1),(R['b2'][1],en,EN,0)],top,d+'c3.png')
    end=[(R['name'][0],F('Tajawal-Bold.ttf',64),AR,1),(R['name'][1],jost(46),EN,0),('AED '+R['price'],jost(74,500),AR,0),
         ('توصيل خلال 1-3 أيام · الدفع عند الاستلام',arM,EN,1),('1-3 day UAE delivery · Cash on delivery',enS,EN,0),
         ('الرابط في البايو',arM,EN,1),('Link in bio',enS,EN,0)]
    ch=card(end,0,d+'tmp.png',gap=8,minw=940)
    card(end,H-ch-250,d+'c4.png',gap=8,minw=940);os.remove(d+'tmp.png')
    logo(d+'logo.png');still(R['cut'],d+'still.jpg')
    def vin(src,ss,cx,dur):
        p=S+src
        return ['-ss',str(ss),'-t',str(dur),'-i',p],cx
    T1,T2,T3=3.8,3.3,5.5  # xfade 0.3 at 3.5 and 6.5 -> total 12.0
    pin,pcx=vin(*R['p'][:1],R['p'][1],R['p'][2],T1) if False else (['-ss',str(R['p'][1]),'-t',str(T1),'-i',S+R['p'][0]],R['p'][2])
    sin,scx=(['-ss',str(R['s'][1]),'-t',str(T3+0.5),'-i',S+R['s'][0]],R['s'][2])
    def crop(i,cx,label,dur):
        return (f"[{i}:v]scale=-2:1920:flags=lanczos,crop=1080:1920:'max(0,min(iw-1080,iw*{cx}-540))':0,setsar=1,fps=30,"
                f"unsharp=5:5:0.4,eq=saturation=0.92:contrast=0.97:brightness=0.015,trim=duration={dur},setpts=PTS-STARTPTS,format=yuv420p[{label}]")
    fc=[crop(0,pcx,'v1',T1),
        f"[1:v]scale=w='2160*(1+0.06*t/{T2})':h=-2:eval=frame:flags=bicubic,crop=2160:3840,scale=1080:1920:flags=lanczos,fps=30,setsar=1,trim=duration={T2},setpts=PTS-STARTPTS,format=yuv420p[v2]",
        crop(2,scx,'v3',T3),
        "[v1][v2]xfade=transition=fade:duration=0.3:offset=3.5[x1]",
        "[x1][v3]xfade=transition=fade:duration=0.3:offset=6.5[base]"]
    ov=[('c1.png',0.12,3.45),('c2.png',3.7,6.45),('c3.png',6.75,9.45),('c4.png',9.6,12.0),('logo.png',9.6,12.0)]
    ins=[]
    last='base'
    for n,(f,a,b) in enumerate(ov):
        idx=4+n;ins+=['-loop','1','-t','12','-i',d+f]
        fo=f",fade=t=out:st={b-0.25}:d=0.25:alpha=1" if b<12 else ''
        fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={a}:d=0.25:alpha=1{fo}[o{n}]")
        fc.append(f"[{last}][o{n}]overlay=0:0:enable='between(t,{a},{b})'[b{n}]");last=f'b{n}'
    fc.append(f"[{last}]format=yuv420p[vout]")
    fc.append(f"[3:a]atrim=0:12,asetpts=PTS-STARTPTS,afade=t=in:d=0.6,afade=t=out:st=10.8:d=1.2,volume=0.85[aout]")
    music=R.get('music','m_first.raw');mss=R.get('mss',8)
    cmd=['ffmpeg','-v','error','-y']+pin+['-loop','1','-t',str(T2),'-i',d+'still.jpg']+sin+['-ss',str(mss),'-t','12','-i',S+music]+ins+\
        ['-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]','-t','12','-c:v','libx264','-preset','slow','-crf','19','-profile:v','high','-pix_fmt','yuv420p','-r','30',
         '-c:a','aac','-b:a','192k','-movflags','+faststart',O+f'glowud-reel-{key}.mp4']
    subprocess.run(cmd,check=True)
R=json.load(open(B+'reels.json'))
for k in (sys.argv[1:] or R):run(k,R[k]);print('done',k)
