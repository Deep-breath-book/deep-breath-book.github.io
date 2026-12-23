# -*- coding: utf-8 -*-
"""یک بار: خوانندهٔ سایت را برای کتاب‌های «نفس دوم» (#s1 تا #s6) آماده می‌کند. ده جلد همان شماره و نشانی را دارند.
شمارهٔ درونی کتاب‌های نفس دوم ۱۰ تا ۱۵ است. usage: python3 tools/second/patch_page.py"""
import re
P={"tools/app2/index.html":"fa","docs/index.html":"fa","docs/app/index.html":"fa","docs/en/index.html":"en"}
for path,lg in P.items():
    h=open(path,encoding="utf-8").read(); en=lg=="en"; PL="tools/app2/player.js"; tm=path.startswith("tools")
    if tm: h=h.replace("__PLAYER__","\x01"+open(PL,encoding="utf-8").read()+"\x02")
    if "const HV=" in h: print("already",path); continue
    def rep(a,b,n=1):
        global h
        assert h.count(a)==n,(path,h.count(a),a[:90]); h=h.replace(a,b)
    def rx(a,b,n=None):
        global h
        h,k=re.subn(a,b,h); assert k and (n is None or k==n),(path,k,a)
    # نام‌ها از پایین صفحه به کنار V می‌آیند
    m=re.search(r"const S2=(\[.*?\]),s2D=",h); titles=m[1]; h=h.replace(m[0],"const s2D=")
    m=re.search(r"const ACC=\[.*?\];",h)
    h=h.replace(m[0],m[0]+f"""
/* «نفس دوم»: کتاب‌های جدا؛ شمارهٔ درونی ۱۰ تا ۱۵، نشانی #s1 تا #s6. آنچه در toc2.json است خواندنی است */
const S2={titles},S2VER='0';S2.forEach((t,i)=>{{V[10+i]=[t,'',0,'',0];ORD[10+i]=ORD[i];ACC[10+i]=['#1b2f61','#5e3a14','#5a1a29','#4d4822','#1c5257','#1f4d3b'][i]}});
const HV=i=>i>9?'s'+(i-9):'v'+(i+1),J2=f=>fetch('{'/en' if en else ''}/data/book2/'+f+'.json?v='+S2VER).then(r=>r.ok?r.json():{{}}).catch(()=>({{}}));""" if not en else m[0]+f"""
const S2={titles},S2VER='0';S2.forEach((t,i)=>{{V[10+i]=[t,'',0,'',0];ORD[10+i]=ORD[i];ACC[10+i]=['#1b2f61','#5e3a14','#5a1a29','#4d4822','#1c5257','#1f4d3b'][i]}});
const HV=i=>i>9?'s'+(i-9):'v'+(i+1),J2=f=>fetch('/en/data/book2/'+f+'.json?v='+S2VER).then(r=>r.ok?r.json():{{}}).catch(()=>({{}}));""")
    rx(r"'#v'\+\(([\w.]+)\+1\)",r"'#'+HV(\1)"); rx(r"'v'\+\((i|curV|v|AP\.v)\+1\)(?!:)",r"HV(\1)")
    rep("'#v'+v+'-r'+ch","'#'+HV(v-1)+'-r'+ch")
    rx(r"\bV\.forEach","V.slice(0,10).forEach",3)
    rx(r"function coverSVG\(i\)\{const t=V\[i\]\[0\];return ",lambda m:m[0].replace("return ","if(i>9)return `<div class=\"cvimg\" role=\"img\" aria-label=\"${t}\"><img src=\"/app/img/second-${i-9}-"+lg+".webp\" alt=\"\"></div>`;return "),1)
    rx(r"(fetch\('[^']*toc\.json\?v=\w+'\)\.then\(r=>r\.json\(\)\))\.then\(j=>TOC=j\)",r"Promise.all([\1,J2('toc2')]).then(([j,s])=>{for(const k in s){const i=+k+9;j[i]=s[k].toc;V[i][1]=s[k].sub;V[i][3]=s[k].time}return TOC=j})",1)
    rx(r"fetch\(('[^']*/data/book2/)v'\+String\(n\)\.padStart\(2,'0'\)\+'\.json\?v=(\w+)'\)",r"fetch(\1'+(n>10?'s'+String(n-10).padStart(2,'0')+'.json?v='+S2VER:'v'+String(n).padStart(2,'0')+'.json?v=\2'))",1)
    rx(r"(  if\(\(m=h\.match\(/\^v\(\\d\+\)\$/\)\))",lambda m:"  if((m=h.match(/^s([1-6])-r(\\d+)(?:-b(\\d+))?$/))){openReader(+m[1]+9,+m[2],m[3]!=null?+m[3]:null);return}\n  if((m=h.match(/^s([1-6])$/))){openBook(+m[1]+9);return}\n"+m[0],1)
    rep("getToc().then(T=>{const t=T[i];tp.innerHTML='';","document.getElementById('lsBk').hidden=i>9;getToc().then(T=>{const t=T[i];if(!t){location.hash='shelf';return}tp.innerHTML='';")
    if en: rx(r"add\('p','tk',('Deep Breath · Volume '.*?)\);add\('h2'",r"add('p','tk',i>9?'Second Wind · Book '+ORD[i]:\1);add('h2'",1)
    else: rx(r"add\('p','tk',('نفس عمیق · جلد '.*?)\);add\('h2'",r"add('p','tk',i>9?'نفس دوم · کتاب '+ORD[i]:\1);add('h2'",1)
    rx(r"function openReader\(i,k,jb\)\{curV=i;",lambda m:m[0]+"sayB.hidden=i>9;",1)
    rep("if(TOC&&ch>0&&ch<vol.length-1)setTable(i,ch)","if(i<10&&TOC&&ch>0&&ch<vol.length-1)setTable(i,ch)")
    rx(r"sayB\.onclick=\(\)=>\{if\(!VOL\)return",lambda m:"sayB.onclick=()=>{if(!VOL||curV>9)return",1)
    if en: rx(r"const p='The book “Deep Breath,” Volume '\+ORD\[curV\]\+' \(“'\+V\[curV\]\[0\]\+'”\), “'",r"const p=(curV>9?'From “Second Wind,” the companion series of the book “Deep Breath”: “'+V[curV][0]+'”, “':'The book “Deep Breath,” Volume '+ORD[curV]+' (“'+V[curV][0]+'”), “')+'",1) if False else rep("const p='The book “Deep Breath,” Volume '+ORD[curV]+' (“'+V[curV][0]+'”), “'+","const p=(curV>9?'From “Second Wind,” the companion series of “Deep Breath”: “'+V[curV][0]+'”, “':'The book “Deep Breath,” Volume '+ORD[curV]+' (“'+V[curV][0]+'”), “')+")
    else: rep("const p='کتاب «نفس عمیق»، جلد '+ORD[curV]+' «'+V[curV][0]+'»، فصل «'+","const p=(curV>9?'از «نفس دوم»، کتاب‌های جدای «نفس عمیق»: «'+V[curV][0]+'»، فصل «':'کتاب «نفس عمیق»، جلد '+ORD[curV]+' «'+V[curV][0]+'»، فصل «')+")
    rx(r"(fetch\('[^']*search\.json\?v=\w+'\)\.then\(r=>r\.json\(\)\))\.then\(j=>IDX=j\.map",r"Promise.all([\1,J2('search2')]).then(([j,s])=>IDX=j.concat(Array.isArray(s)?s:[]).map",1)
    rx(r"(fetch\('[^']*sources\.json\?v=\w+'\)\.then\(r=>r\.json\(\)\))\.then\(j=>SRC=j\)",r"Promise.all([\1,J2('sources2')]).then(([j,s])=>SRC=Object.assign(j,s))",1)
    rep("'null');if(p){v=p.v;","'null');if(p&&p.v<10){v=p.v;")
    rx(r"const last=LS\.get\('(\w+)-last',null\)",r"const last=(x=>x&&TOC[x.v]&&TOC[x.v][x.c]?x:null)(LS.get('\1-last',null))",1)
    rep("b.classList.remove('pull');s2D.querySelector('img')","b.classList.remove('pull');if(TOC&&TOC[10+i]){location.hash='s'+(i+1);return}s2D.querySelector('img')")
    if tm:
        a,b=h.index("\x01"),h.index("\x02"); open(PL,"w",encoding="utf-8").write(h[a+1:b]); h=h[:a]+"__PLAYER__"+h[b+1:]
    rep("i>9?'s'+(i-9):HV(i),J2","i>9?'s'+(i-9):'v'+(i+1),J2")
    open(path,"w",encoding="utf-8").write(h); print("ok",path)
