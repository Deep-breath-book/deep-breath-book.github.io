import os, re, sys, urllib.request, urllib.error, urllib.parse
from collections import deque
HOST="nafas-amigh.netlify.app"; BASE="https://"+HOST; OUT=sys.argv[1]; MAX=3000
seeds=["/","/llms.txt","/catalog.json","/robots.txt","/sitemap.xml","/404.html","/app/","/app/r","/manifest.json","/manifest.webmanifest","/site.webmanifest","/sw.js","/service-worker.js","/favicon.ico","/icon.png","/icon.svg","/apple-touch-icon.png","/style.css","/data/v01/index.json","/text/v01/extras.md","/text/v01/memories.md","/extras.md","/memories.md"]
ids=["start"]+["c%02d"%i for i in range(1,11)]+["end","about"]
for i in ids:
    seeds+=["/data/v01/%s.json"%i,"/text/v01/%s.md"%i,"/read/v01/%s"%i]
    for n in range(1,26): seeds.append("/text/v01/%s/p%02d.md"%(i,n))
QUOTED=re.compile(r"""["'`(=\s]((?:https?://%s)?(?:\.{0,2}/)?[A-Za-z0-9_\-./%%]+(?:\.[A-Za-z0-9]{1,12}|/)?)(?=["'`)\s>#?])"""%re.escape(HOST))
FULL=re.compile(r"https?://%s(/[^\s\"'`<>)\]]*)?"%re.escape(HOST))
BARE=re.compile(r"(?<![A-Za-z0-9:/])(/(?:text|data|read|app)/[A-Za-z0-9_\-./]+)")
def norm(url,cur):
    u=urllib.parse.urljoin(BASE+cur,url); p=urllib.parse.urlsplit(u)
    if p.netloc!=HOST: return None
    path=p.path or "/"
    if ".." in path or len(path)>200: return None
    return path
def fetch(path):
    req=urllib.request.Request(BASE+urllib.parse.quote(path,safe="/%"),headers={"User-Agent":"nafas-amigh-mirror"})
    try:
        with urllib.request.urlopen(req,timeout=30) as r:
            return r.status,r.headers.get("Content-Type",""),r.read(),urllib.parse.urlsplit(r.geturl()).path
    except urllib.error.HTTPError as e: return e.code,"",b"",path
    except Exception as e: return 0,str(e),b"",path
def target(path,ctype):
    if path.endswith("/"): return path+"index.html"
    name=path.rsplit("/",1)[-1]
    if "." not in name and "html" in ctype: return path+".html"
    return path
seen=set(seeds); q=deque(seeds); rep=[]; count=0; errs=[]
while q and count<MAX:
    path=q.popleft(); count+=1
    st,ct,body,final=fetch(path)
    if st!=200:
        if st not in (404,): errs.append((path,st,ct))
        continue
    if final!=path: seen.add(final); path=final
    dest=target(path,ct); full=os.path.join(OUT,dest.lstrip("/"))
    if os.path.isdir(full): continue
    os.makedirs(os.path.dirname(full),exist_ok=True)
    open(full,"wb").write(body); rep.append("%s\t%s\t%d\t%s"%(path,dest,len(body),ct))
    try: text=body.decode("utf-8")
    except UnicodeDecodeError: continue
    c=set(m.group(1) for m in QUOTED.finditer(" "+text+" "))|set(m.group(0) for m in FULL.finditer(text))|set(m.group(1) for m in BARE.finditer(text))
    for x in c:
        x=x.rstrip(".,;:")
        if not x: continue
        n=norm(x,path)
        if n and n not in seen: seen.add(n); q.append(n)
rep.sort(); open("report.tsv","w").write("\n".join(rep)+"\n")
print("saved",len(rep),"tried",count,"errs",errs[:10])
