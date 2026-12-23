from PIL import Image,ImageEnhance,ImageFilter,ImageChops
import base64,io
from playwright.sync_api import sync_playwright
D='/home/claude/repo/docs/app/img/'
p=Image.open(D+'plate-01.webp').convert('RGBA');W,H=p.size
al=p.getchannel('A')
# فقط خود پلاک، بی سایهٔ پخش
m=al.point(lambda v:255 if v>200 else 0);bb=m.getbbox();print(W,H,bb)
q=p.crop(bb);print(q.size)
wood=p.crop((int(W*.25),int(H*.25),int(W*.75),int(H*.62))).convert('RGB').resize((600,600))
def uri(im):
    b=io.BytesIO();im.save(b,'PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
wd=uri(ImageEnhance.Brightness(wood).enhance(.62)); 
def frame(size,r,sw,fill,ros,inner=True):
    s=size;o=sw
    def path(i):
        a=o+i;b=s-o-i;R=r+ (0 if i==0 else i*.35)
        return f'M{a+R} {a}H{b-R}A{R} {R} 0 0 0 {b} {a+R}V{b-R}A{R} {R} 0 0 0 {b-R} {b}H{a+R}A{R} {R} 0 0 0 {a} {b-R}V{a+R}A{R} {R} 0 0 0 {a+R} {a}Z'
    flower=''
    if ros:
        k=o+r*.36
        for x,y in((k,k),(s-k,k),(k,s-k),(s-k,s-k)):
            flower+=f'<g transform="translate({x} {y})">'+''.join(f'<ellipse rx="{ros*.27}" ry="{ros*.5}" cy="{-ros*.5}" transform="rotate({t})" fill="url(#g)" stroke="#5b3512" stroke-width=".8"/>' for t in range(0,360,60))+f'<circle r="{ros*.26}" fill="#ffe7a6" stroke="#6b4316" stroke-width=".8"/></g>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{s}" height="{s}" viewBox="0 0 {s} {s}"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3d083"/><stop offset=".45" stop-color="#b98238"/><stop offset="1" stop-color="#7c4f1f"/></linearGradient><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ecca7f"/><stop offset=".5" stop-color="#c79a4c"/><stop offset="1" stop-color="#a87632"/></linearGradient><radialGradient id="v"><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient><clipPath id="c"><path d="{path(0)}"/></clipPath></defs>
<g clip-path="url(#c)">{fill}</g><path d="{path(0)}" fill="none" stroke="#2a1606" stroke-width="{sw*1.9}"/><path d="{path(0)}" fill="none" stroke="url(#g)" stroke-width="{sw}"/>{f'<path d="{path(sw*2.1)}" fill="none" stroke="#d9ab5c" stroke-opacity=".55" stroke-width="{max(1,sw*.28)}"/>' if inner else ''}{flower}</svg>'''
im=lambda u,s,o=1:f'<image href="{u}" width="{s}" height="{s}" preserveAspectRatio="none" opacity="{o}"/>'
S={
 'fr-panel':frame(360,40,5,im(wd,360)+'<rect width="360" height="360" fill="#0a0810" opacity=".5"/><rect width="360" height="360" fill="url(#v)" opacity=".6"/>',17),
 'fr-wood':frame(180,20,4,im(wd,180)+'<rect width="180" height="180" fill="url(#v)" opacity=".5"/>',0),
 'fr-gold':frame(180,20,4,'<rect width="180" height="180" fill="url(#b)"/>'+im(wd,180,.1),0,True).replace('stroke="#d9ab5c" stroke-opacity=".55"','stroke="#6b4316" stroke-opacity=".6"'),
 'fr-field':frame(180,20,4,'<rect width="180" height="180" fill="#080c18"/>'+im(wd,180,.3),0),
}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page()
    for n,s in S.items():
        sz=360 if n=='fr-panel' else 180
        g.set_viewport_size(dict(width=sz,height=sz));g.set_content('<style>*{margin:0}body{background:transparent}svg{display:block}</style>'+s);g.wait_for_timeout(200)
        g.screenshot(path=f'/home/claude/fr/{n}.png',omit_background=True)
    b.close()
for n in S:Image.open(f'/home/claude/fr/{n}.png').save(D+n+'.webp',quality=90,method=6)
# پلاک گل‌دار برای دکمه‌های بزرگ
q=q.resize((int(q.width*180/q.height),180),Image.LANCZOS)
q.save(D+'pl-wood.webp',quality=90,method=6);w,h=q.size;print('pl',w,h)
# برنجی: میانهٔ چوبی روشن و طلایی می‌شود
import numpy as np
a=np.asarray(q).astype('float32');rgb=a[...,:3];l=rgb.mean(-1)
br=np.clip(l/60,0,1.6)
t=np.linspace(0,1,h)[:,None]
col=np.stack([232-60*t,196-72*t,122-66*t],-1)
gold=np.clip(col*(.86+.14*br[...,None]),0,255)
yy,xx=np.mgrid[0:h,0:w]
from collections import deque
from scipy import ndimage as nd
ok=nd.binary_opening(nd.gaussian_filter(l,1)<66,iterations=2)
lab,_=nd.label(ok);sel=lab==lab[h//2,w//2]
sel=nd.binary_fill_holes(nd.binary_dilation(sel,iterations=3))
mask=Image.fromarray((sel*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
k=(np.asarray(mask)/255.)[...,None]
out=a.copy();out[...,:3]=rgb*(1-k)+gold*k;out[...,3]=np.maximum(out[...,3],np.asarray(mask))
Image.fromarray(out.clip(0,255).astype('uint8')).save(D+'pl-gold.webp',quality=90,method=6)
o=Image.new('RGB',(900,900),(5,10,26));y=10
for n in('pl-wood','pl-gold'):
    i=Image.open(D+n+'.webp').convert('RGBA');o.paste(i,(10,y),i);y+=190
x=10
for n in S:
    i=Image.open(D+n+'.webp').convert('RGBA');o.paste(i,(x%700,y if x<700 else y+190),i);x+=i.width+10
o.save('/tmp/fr.png')
