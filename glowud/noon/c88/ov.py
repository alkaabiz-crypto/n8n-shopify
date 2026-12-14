from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
IB='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; AB='/tmp/dr/Tajawal-Bold.ttf'
fe=ImageFont.truetype(IB,64); fa=ImageFont.truetype(AB,58,layout_engine=ImageFont.Layout.RAQM)
hooks=[('One button. It takes off.','زر واحد ويطير'),('Two cameras on board','كاميرتين في درون واحد'),('See the sky on the remote screen','شوف السما على شاشة الريموت'),('Your beach day, from above','يومك على البحر من فوق'),('Lands softly. One button.','يهبط بهدوء بزر واحد')]
for i,(e,a) in enumerate(hooks):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for dx,dy,col in ((3,3,(0,0,0,150)),(0,0,(255,255,255,255))):
        w=d.textlength(e,font=fe); d.text(((W-w)/2+dx,1560+dy),e,font=fe,fill=col)
        b=d.textbbox((0,0),a,font=fa,direction='rtl',language='ar'); d.text(((W-(b[2]-b[0]))/2+dx,1650+dy),a,font=fa,fill=col,direction='rtl',language='ar')
    im.save('ov%d.png'%i)
# end card
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
dr=Image.open('/home/claude/n8n-shopify/glowud/noon/temu/cut/c88-full.webp').convert('RGBA'); r=900/dr.width; dr=dr.resize((900,int(dr.height*r)),Image.LANCZOS)
im.paste(dr,((W-900)//2,470),dr)
def c(y,t,fo,fi,ar=False):
    if ar:
        b=d.textbbox((0,0),t,font=fo,direction='rtl',language='ar'); d.text(((W-(b[2]-b[0]))/2,y),t,font=fo,fill=fi,direction='rtl',language='ar')
    else: d.text(((W-d.textlength(t,font=fo))/2,y),t,font=fo,fill=fi)
c(200,'Screen Remote Drone',ImageFont.truetype(IB,76),(38,38,40))
c(310,'درون بريموت فيه شاشة',ImageFont.truetype(AB,64,layout_engine=ImageFont.Layout.RAQM),(120,116,110),True)
c(1420,'AED 189',ImageFont.truetype(IB,96),(52,120,226))
c(1560,'Now on noon',ImageFont.truetype(IB,54),(120,116,110))
im.save('end.png')
