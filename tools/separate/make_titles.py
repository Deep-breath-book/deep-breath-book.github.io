import sys
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/home/claude/repo/tools/';D='/home/claude/cov/'
for s,d in((R+'app2/img/nq700.woff2','nq700'),(R+'app2_en/img/cormorant.woff2','corm')):
    f=TTFont(s);f.flavor=None;f.save(f'/home/claude/fnt/{d}.ttf')
    print(d,f['name'].getDebugName(4),[(a.axisTag,a.maxValue) for a in f['fvar'].axes] if 'fvar' in f else '')
U='/mnt/user-data/uploads/'
B=[('s01','e32e55ab',['خدا انسان را آفرید،','یا انسان خدا را؟'],'خدا',['Did God Create Humans,','or Did Humans Create God?'],'God'),
('s02','9fba6fb4',['از آسمان آمد،','یا از زمین؟'],'دین‌ها',['Did It Come from Heaven,','or from Earth?'],'Religions'),
('s03','afd39e4b',['حق با زن است،','یا با مرد؟'],'زن و مرد',['Is She Right,','or Is He?'],'Women & Men'),
('s04','614318da',['قدرت مال مردم است،','یا مردم مال قدرت؟'],'قدرت',['Do the People Own Power,','or Does Power Own the People?'],'Power'),
('s05','abc2ddd9',['ما زبان را نگه داشتیم،','یا زبان ما را؟'],'زبان',['Did We Keep Our Language,','or Did It Keep Us?'],'Language'),
('s06','d46b90ce',['راه را گم کردیم،','یا راه را بستند؟'],'ایران',['Did We Lose the Road,','or Was It Blocked?'],'Iran')]
SH=dict(fa=['خالق کیست؟','آسمان یا زمین؟','زن یا مرد؟','صاحب قدرت؟','خون یا زبان؟','کدام راه؟'],en=['Who Is the Creator?','Heaven or Earth?','Woman or Man?','Who Owns Power?','Blood or Language?','Which Road?'])
INK=(62,34,8)
def font(l,s):
    f=ImageFont.truetype('/home/claude/fnt/'+('nq700' if l=='fa' else 'corm')+'.ttf',s,layout_engine=ImageFont.Layout.RAQM)
    if l=='en':
        try:f.set_variation_by_axes([700])
        except Exception:pass
    return f
def put(im,lines,l,cx,cy,mw,mh,size,lead):
    kw=dict(direction='rtl',language='fa') if l=='fa' else {}
    while size>12:
        f=font(l,size);m=Image.new('L',(1400,900),0);y=300
        for t in lines:
            q=Image.new('L',m.size,0);ImageDraw.Draw(q).text((700,y),t,font=f,fill=255,anchor='ms',**kw)
            x0,_,x1,_=q.getbbox();m.paste(255,(700-(x0+x1)//2,0),q);y+=size*lead
        m=m.point(lambda v:v);bb=m.getbbox()
        if bb[2]-bb[0]<=mw and bb[3]-bb[1]<=mh:break
        size-=1
    c=m.crop(bb);m=Image.new('L',im.size,0);m.paste(c,(round(cx-c.width/2),round(cy-c.height/2)))
    im.paste((255,240,205),(1,2),m.filter(ImageFilter.GaussianBlur(1)).point(lambda v:int(v*.55)))
    im.paste(INK,(0,0),m);return size
SF=dict(fa='6c210a9b',en='a691df82')
SY=[683,826,980,1121,1267,1402]
for l in('fa','en'):
    sh=Image.open(U+SF[l]+'-image.png').convert('RGB');o=Image.new('RGB',(3*430,2*573))
    for i,(k,p,ft,fs,et,es) in enumerate(B):
        im=Image.open(U+p+'-image.png').convert('RGB')
        T,t=(ft,fs) if l=='fa' else(et,es)
        a=put(im,T,l,543,188 if k=='s04' else 194,520,150 if l=='fa' else 125,64,1.5 if l=='fa' else 1.05)
        b=put(im,[t],l,543,1226,250,78,52,1)
        im.save(D+f'{k}-{l}.png');im.resize((760,1013),Image.LANCZOS).save(D+f'{k}-{l}.webp',quality=86,method=6)
        o.paste(im.resize((430,573),Image.LANCZOS),((i%3)*430,(i//3)*573))
        c=put(sh,[SH[l][i]],l,545,SY[i],280,62,46 if l=='fa' else 38,1)
        print(k,l,a,b,c)
    o.save(D+f'sheet-{l}.jpg',quality=88);sh.save(D+f'shelf-{l}.png');sh.save(D+f'shelf-{l}.webp',quality=86,method=6)

a=Image.open(D+'sheet-fa.jpg').resize((900,800));c=Image.new('RGB',(1800,800));c.paste(a,(0,0))
for j,l in enumerate(('fa','en')):c.paste(Image.open(D+f'shelf-{l}.png').resize((450,800)),(900+450*j,0))
c.save(D+'chk.jpg')
