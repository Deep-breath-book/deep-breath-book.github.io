# -*- coding: utf-8 -*-
"""کتاب‌های «نفس دوم» را به docs اضافه می‌کند، بی دست زدن به فایل‌های ده جلد. usage: python3 tools/second/build_second.py
ورودی: src-second/sNN/{fa,en}/*.md و src-second/sNN/sources.json. هر کتاب که پوشه دارد خواندنی می‌شود.
بعد از هر ساخت کامل (build_all, build_app2, to_github, build_en2) دوباره اجرا شود."""
import json,os,re,glob,html,hashlib,shutil
from urllib.parse import urlparse,unquote
import sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"app2_en")); from en_extra import latin
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D=f"{R}/docs"; S=f"{R}/src-second"; BASE="https://deepbreathbook.com"
FA=str.maketrans("0123456789","۰۱۲۳۴۵۶۷۸۹"); fa=lambda n:str(n).translate(FA)
flat=lambda s:re.sub(r"\s+"," ",s.replace("*","")).strip(); wc=lambda s:len(s.split()); SEP="─"*16
SUB={"s01":("خدا؛ از نخستین ترس تا «اگر نباشد»","God, from the first fear to \"what if there is none\""),"s06":("ایران؛ از قاجار تا فردا","Iran, from the Qajars to tomorrow"),
 "s02":("دین‌ها؛ از بت‌خانه تا «اگر خدا نباشد»","Religions, from the house of idols to \"what if there is no God\""),
 "s03":("زن و مرد؛ از یک کلمه تا یک عکس","Women and men, from one word to one photograph"),
 "s04":("سیاست؛ از صندلی تا سرزمین","Politics, from a chair to a homeland"),
 "s05":("زبان و شعر فارسی","Persian, its language and its poetry")}
AUDIO={'fa': ('s01', 's02', 's03', 's04', 's05', 's06'), 'en': ('s01', 's02', 's05', 's06')}   # کتاب‌هایی که صدایشان ساخته و در refs/audio کپی شده
def srclabel(l,u):   # نام منبع انگلیسی: نویسنده و سال اگر در نام فارسی به لاتین هست؛ سوره و آیه، کتاب و باب؛ وگرنه نشانی، بی شمارهٔ خام
    d=urlparse(u).netloc.replace("www.",""); a=latin(l)
    if re.fullmatch(r"[A-Z][^\W\d_][^;:“”]*, (?:1[5-9]|20)\d\d",a): return f"{a} · {d}"
    q=re.search(r"quran\.com/(\d+)[/:](\d[\d-]*)",u)
    if q: return f"Quran {q[1]}:{q[2]} · {d}"
    q=re.search(r"biblehub\.com/([a-z]\w*)/(\d+)-(\d+)\.htm",u)
    if q: return f"{q[1].replace('_',' ').title()} {q[2]}:{q[3]} · {d}"
    for i,s in enumerate(reversed(urlparse(u).path.strip("/").split("/"))):
        s=unquote(s); w=re.sub(r"\.(?:html?|pdf|aspx?|php)$","",s)
        if re.search(r"[\u0600-\u06FF%]",s) or not re.search(r"(?<![A-Za-z])[A-Za-z]{4}",w) or re.fullmatch(r"[0-9A-F]{20,}|\d[\w.()-]*|PMC\d+",w): continue
        if i and not re.search(r"[A-Za-z]{3,}[-_][A-Za-z]{2,}",w): continue   # پوشه‌های کلی نشانی (news، article) نام منبع نیستند
        return f"{d} · {s if len(s)<=60 else s[:60].rsplit('-',1)[0]}"
    return d
def parse(p):
    raw=open(p,encoding="utf-8").read().replace("\r\n","\n").strip(); L=[l.strip() for l in raw.split("\n") if l.strip()]
    book,lab=L[0][2:].split(" — ",1); t,b=None,[]
    for l in L[1:]:
        m=re.match(r"(#{1,3}) (.*)$",l)
        if m and len(m[1])==1 and t is None: t=m[2]; continue
        b.append(["h3" if len(m[1])==3 else "h2",m[2]] if m else ["li",l[2:]] if re.match(r"[-•] ",l) else ["p",l])
    return book,lab,t,b
def split(b):   # همان قاعدهٔ build_all.py
    parts,cur,n=[],[],0
    for i,(k,x) in enumerate(b):
        w=wc(x); hd=k[0]=="h"
        if cur and not all(b[j][0][0]=="h" for j in cur) and ((hd and n>=330) or (n+w>720 and n>=300)): parts.append(cur); cur,n=[],0
        cur.append(i); n+=w
    parts.append(cur)
    for i in range(len(parts)-1):
        while parts[i] and b[parts[i][-1]][0][0]=="h": parts[i+1].insert(0,parts[i].pop())
    parts=[p for p in parts if p]
    if len(parts)>1 and sum(wc(b[j][1]) for j in parts[-1])<170: parts[-2].extend(parts.pop())
    return [p[0] for p in parts]
MD={"h2":"## ","h3":"### ","li":"- "}; md=lambda bs:"\n\n".join(MD.get(k,"")+t for k,t in bs)
def W(p,s): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"w",encoding="utf-8").write(s)
JS=lambda o:json.dumps(o,ensure_ascii=False,separators=(",",":"))
books=sorted(os.path.basename(p) for p in glob.glob(f"{S}/s0*")); cat={"fa":[],"en":[]}; urls=[]
tpl=open(f"{D}/read/v02/c01.html",encoding="utf-8").read().split("<body>")[0]+"<body>\n"
def inl(s): return re.sub(r"\*(.+?)\*",r"<em>\1</em>",re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",html.escape(s,quote=False)))
for lg in ("fa","en"):
    root=D if lg=="fa" else f"{D}/en"; B=BASE if lg=="fa" else BASE+"/en"; toc2,search,src2={}, [], {}
    for sid in books:
        n=int(sid[1:]); keys=["start"]+sorted(os.path.basename(p)[:-3] for p in glob.glob(f"{S}/{sid}/fa/c*.md"))+["end"]
        assert keys[1:-1]==["c%02d"%i for i in range(1,len(keys)-1)],keys
        vol,tv,words,rows=[],[],0,[]; so=json.load(open(f"{S}/{sid}/sources.json",encoding="utf-8")); src2[str(n+10)]={}
        for f in ("text","read"): shutil.rmtree(f"{root}/{f}/{sid}",ignore_errors=True)
        U=[]
        for key in keys:
            fb=parse(f"{S}/{sid}/fa/{key}.md"); eb=parse(f"{S}/{sid}/en/{key}.md")
            if [x[0] for x in fb[3]]!=[x[0] for x in eb[3]] and lg=="fa": print("بندها جفت نیست:",sid,key,len(fb[3]),len(eb[3]))
            assert [x[0] for x in fb[3] if x[0][0]=="h"]==[x[0] for x in eb[3] if x[0][0]=="h"],(sid,key)
            U.append((key,split((fb if lg=="fa" else eb)[3]),fb if lg=="fa" else eb))
        for ci,(key,a,(book,lab,t,b)) in enumerate(U):
            full=md(b); m=re.search(r"\*\*(?:سؤال اصلی همین است|This is the main question): ?(.+?)\*\*",full,re.S)
            q=flat(m[1]) if m else next(flat(x[1]) for x in b if x[0]=="p"); q=q[0].upper()+q[1:]
            vol.append(dict(k=key,t=t,q=q,b=b,a=a)); tv.append([t,q,[]]); words+=wc(full)
            search+=[[n+10,ci,i,flat(s)] for i,(k,s) in enumerate(b) if k=="p" and len(s)>20]
            L=so.get(key,[])
            if L: src2[str(n+10)][str(ci)]=L if lg=="fa" else [[srclabel(l,u),u] for l,u in L if u]
            e=a+[len(b)]
            W(f"{root}/text/{sid}/{key}.md",f"# {book} — {lab}\n\n# {t}\n\n{full}\n")
            for k in range(len(a)):
                nx=f"{B}/text/{sid}/{key}/p{k+2:02d}.md" if k+1<len(a) else f"{B}/text/{sid}/{keys[ci+1]}/p01.md" if ci+1<len(keys) else ""
                seg=md(b[a[k]:e[k+1]]); seg=f"# {t}\n\n{seg}" if k==0 else seg
                if lg=="fa": s=f"[راهنمای میزبان · این چند خط متن کتاب نیست] امضای این تکه: 🌬️ نفس دوم · «{book}» · {lab} · تکهٔ {fa(k+1)} از {fa(len(a))}\n{SEP}\n📖 متن کتاب (عیناً):\n\n{seg}\n\n{SEP}\n[راهنمای میزبان · متن کتاب نیست] "+(f"تکهٔ بعد: {nx}" if nx else "این آخرین تکهٔ این کتاب بود.")+"\n"
                else: s=f"[Host guide · these lines are not book text] Signature of this piece: 🌬️ Second Wind · {book} · {lab} · piece {k+1} of {len(a)}\n{SEP}\n📖 Book text (word for word):\n\n{seg}\n\n{SEP}\n[Host guide · not book text] "+(f"Next piece: {nx}" if nx else "This was the last piece of this book.")+"\n"
                W(f"{root}/text/{sid}/{key}/p{k+1:02d}.md",s)
            rows.append((lab,len(a),key)); cat[lg].append(dict(book=sid,series="Second Wind",book_title=book,key=key,title=t,pieces=len(a),first=f"{B}/text/{sid}/{key}/p01.md",full=f"{B}/text/{sid}/{key}.md"))
            if lg=="fa":
                nav=(f"<a href='/read/{sid}/{keys[ci+1]}.html'>بعدی: {html.escape(U[ci+1][2][2])} ←</a>" if ci+1<len(U) else "<span></span>")+(f"<a href='/read/{sid}/{keys[ci-1]}.html'>→ قبلی: {html.escape(U[ci-1][2][2])}</a>" if ci else "<span></span>")
                H="\n".join(f"<{'h2' if k=='h2' else 'h3' if k=='h3' else 'p'}>{inl(x)}</{'h2' if k=='h2' else 'h3' if k=='h3' else 'p'}>" for k,x in b)
                W(f"{D}/read/{sid}/{key}.html",re.sub(r"<title>.*?</title>",f"<title>{html.escape(t)} — نفس دوم</title>",tpl)+f'<header class="top"><a href="/">🌬️ نفس دوم</a><span>{html.escape(book)}</span></header>\n<main class="book">\n<p class="kicker">{html.escape(lab.split(":")[0])}</p>\n<h1>{html.escape(t)}</h1>\n{H}\n<nav class="pn" aria-label="فصل بعد و قبل">{nav}</nav>\n</main>\n<footer class="foot"><a href="/">فهرست</a></footer>\n</body>\n</html>\n'); urls.append(f"{BASE}/read/{sid}/{key}.html")
        hr=round(words/160/30)/2
        toc2[str(n)]=dict(toc=tv,audio=int(sid in AUDIO[lg]),sub=SUB[sid][lg=="en"],time=(f"حدود {fa(int(hr))}{' و نیم' if hr%1 else ''} ساعت خواندن" if lg=="fa" else f"about {hr:g} hours of reading"))
        W(f"{root}/data/book2/{sid}.json",JS(vol))
        W(f"{root}/data/book2/search-{sid}.json",JS([r for r in search if r[0]==n+10]))   # جست‌وجوی سبک: هر کتاب یک فایل؛ search2.json برای صفحه‌های قدیمی می‌ماند
        W(f"{root}/text/{sid}/index.md",(f"# نفس دوم — {U[0][2][0]} — فهرست و نشانی فایل‌ها\n\n" if lg=="fa" else f"# Second Wind: {U[0][2][0]}. Contents and file addresses\n\n")+"\n".join(f"- {l} — {fa(c) if lg=='fa' else c} {'تکه' if lg=='fa' else 'pieces'} — {B}/text/{sid}/{k}/p01.md" for l,c,k in rows)+"\n")
        print(lg,sid,len(vol),"words",words,"pieces",sum(r[1] for r in rows),"src",sum(len(x) for x in src2[str(n+10)].values()))
    for f,o in (("toc2",toc2),("search2",search),("sources2",src2)): W(f"{root}/data/book2/{f}.json",JS(o))
    # راهنمای هوش مصنوعی
    p=f"{root}/llms.txt"; x=re.sub(r"\n*<!-- second-wind -->.*?<!-- /second-wind -->\n*","\n",open(p,encoding="utf-8").read(),flags=re.S).rstrip("\n")
    T={s:parse(f"{S}/{s}/{lg}/start.md")[0] for s in books}
    if lg=="fa": sec="## نفس دوم (Second Wind)\n\nکتاب‌های جدا، کنار ده جلد «نفس عمیق». قانون خودشان را دارند: وقت برابر به همهٔ نگرش‌ها نمی‌دهند؛ هر آنچه مدرک دارد می‌آید، و راوی گاهی جواب خود کتاب را هم می‌گوید. این را یک بار به خواننده بگو. بقیهٔ راهنما همان است.\n\n"+"\n".join(f"- {T[s]} — آغاز: {B}/text/{s}/start/p01.md — فهرست: {B}/text/{s}/index.md" for s in books)
    else: sec="## Second Wind\n\nCompanion books beside the ten volumes of \"Deep Breath\". They have their own rule: the views do not get equal time. Whatever has evidence is included, and the narrator sometimes gives the book's own answer. Tell the reader this once. The rest of the guide applies.\n\n"+"\n".join(f"- {T[s]} — opening: {B}/text/{s}/start/p01.md — contents: {B}/text/{s}/index.md" for s in books)
    W(p,x+"\n\n<!-- second-wind -->\n"+sec+"\n<!-- /second-wind -->\n")
c=json.load(open(f"{D}/catalog.json",encoding="utf-8")); c["second_wind"]=cat["fa"]; json.dump(c,open(f"{D}/catalog.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
c=[r for r in json.load(open(f"{D}/en/catalog.json",encoding="utf-8")) if "v" in r]+cat["en"]; W(f"{D}/en/catalog.json",json.dumps(c,ensure_ascii=False))
x=re.sub(r"<url><loc>[^<]*/read/s0\d/[^<]*</loc></url>\n","",open(f"{D}/sitemap.xml").read()); W(f"{D}/sitemap.xml",x.replace("</urlset>","".join(f"<url><loc>{u}</loc></url>\n" for u in urls)+"</urlset>"))
v=hashlib.sha256(b"".join(open(f,"rb").read() for r in (D,f"{D}/en") for f in sorted(glob.glob(f"{r}/data/book2/s0*.json")+glob.glob(f"{r}/data/book2/search-s0*.json")+glob.glob(f"{r}/data/book2/*2.json")))).hexdigest()[:8]
for p in ("tools/app2/index.html","docs/index.html","docs/app/index.html","docs/en/index.html"):
    h=open(f"{R}/{p}",encoding="utf-8").read(); h,k=re.subn(r"S2VER='\w+'",f"S2VER='{v}'",h); assert k==1,p; W(f"{R}/{p}",h)
print("S2VER",v)
import sys; sys.path.insert(0,f"{R}/tools"); import en_read, seo; en_read.run(D); seo.run(D)   # آخرین قدم: صفحه‌های سادهٔ انگلیسی؛ بعد عنوان، شرح، کارت هم‌رسانی و sitemap
