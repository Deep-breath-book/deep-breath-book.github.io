from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=['دم','سه ذره‌بین','جعبهٔ سیاه','نهایت درون','خط قرمز','بازدم','کندوی آدم‌ها','شطرنج قدرت','داد و ستد','ذره‌ای در کهکشان']
O=['یکم','دوم','سوم','چهارم','پنجم','ششم','هفتم','هشتم','نهم','دهم']
F='/home/claude/fnt/nq700.ttf'
def put(im,text,cx,cy,maxw,maxh,size):
    W,H=im.size
    while True:
        f=ImageFont.truetype(F,size,layout_engine=ImageFont.Layout.RAQM)
        bb=f.getbbox(text,direction='rtl',language='fa')
        tw,th=bb[2]-bb[0],bb[3]-bb[1]
        if (tw<=maxw*W and th<=maxh*H) or size<12: break
        size-=1
    x=cx*W-tw/2-bb[0]; y=cy*H-th/2-bb[1]
    mask=Image.new('L',im.size,0);ImageDraw.Draw(mask).text((x,y),text,font=f,fill=255,direction='rtl',language='fa')
    sh=mask.filter(ImageFilter.GaussianBlur(2.5))
    im.paste(Image.new('RGB',im.size,(20,10,0)),(2,3),sh.point(lambda v:int(v*.85)))
    g=Image.new('RGB',im.size);gd=ImageDraw.Draw(g);y0,y1=int(y+bb[1]),int(y+bb[3])
    for yy in range(max(0,y0-2),min(H,y1+3)):
        t=min(1,max(0,(yy-y0)/max(1,y1-y0)));gd.line([(0,yy),(W,yy)],fill=(int(251-46*t),int(231-73*t),int(173-101*t)))
    im.paste(g,(0,0),mask);return size
for i in range(10):
    im=Image.open(f'tools/app2/img/cover-{i+1:02d}.webp').convert('RGB')
    a=put(im,T[i],.5,.123,.31,.1,50); b=put(im,'جلد '+O[i],.5,.837,.19,.075,28)
    print(T[i],a,b)
    im.save(f'tools/app2/img/cvt-{i+1:02d}.webp','WEBP',quality=84,method=6)
o=Image.new('RGB',(5*300,2*180))
for i in range(10):
    im=Image.open(f'tools/app2/img/cvt-{i+1:02d}.webp');w,h=im.size
    o.paste(im.crop((int(w*.25),int(h*.05),int(w*.75),int(h*.19))).resize((300,90)),((i%5)*300,(i//5)*180))
    o.paste(im.crop((int(w*.3),int(h*.79),int(w*.7),int(h*.88))).resize((300,90)),((i%5)*300,(i//5)*180+90))
o.save('/home/claude/cvt_z.jpg')
