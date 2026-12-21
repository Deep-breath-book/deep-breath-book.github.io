# -*- coding: utf-8 -*-
"""Build the English site (deep-breath-book.netlify.app) for all 10 volumes.
usage: python3 build_en.py <en-original> <persian build out> <out_en>
Book text, data and catalog stay on the Persian site; _redirects proxies them."""
import os, sys, json, shutil, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from en_titles import VOLS, CH
EN, FAOUT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FA = "https://nafas-amigh.netlify.app"; ENB = "https://deep-breath-book.netlify.app"
if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(EN, OUT)
shutil.copyfile(f"{FAOUT}/app/app.css", f"{OUT}/app/app.css")
shutil.copyfile(f"{FAOUT}/app/common.js", f"{OUT}/app/common.js")
shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app_en", "home_en.js"), f"{OUT}/home_en.js")

old = json.load(open(f"{EN}/en.json", encoding="utf-8"))
v1 = dict(v=1, name="Inhale", name_fa="دَم", topic="foundations: self-knowledge, outlook, feeling and reason, knowing, words, argument", units=old["units"])
vols = [v1]
for v in range(2, 11):
    fa = json.load(open(f"{FAOUT}/data/v{v:02d}/index.json", encoding="utf-8"))
    chs = [u for u in fa["units"] if u["key"].startswith("c")]
    assert len(chs) == len(CH[v]), (v, len(chs), len(CH[v]))
    units = []
    for u in fa["units"]:
        if u["key"] == "start": t, q = "Opening", "Before we start: one deep breath."
        elif u["key"] == "end": t, q = "Closing", "This volume's tools, all in one place."
        else: t, q = CH[v][u["num"] - 1]
        units.append(dict(key=u["key"], num=u["num"] if u["key"] != "end" else 99, title=t, title_fa=u["title"], teaser=q,
                          n=u["n"], min=u["min"], hue=u["hue"], first=f"{FA}/text/v{v:02d}/{u['key']}/p01.md"))
    vols.append(dict(v=v, name=VOLS[v][0], name_fa=fa["name"], topic=VOLS[v][1], units=units))
en = dict(old); en["volumes"] = vols
json.dump(en, open(f"{OUT}/en.json", "w", encoding="utf-8"), ensure_ascii=False)

# index.html
s = open(f"{OUT}/index.html", encoding="utf-8").read()
def rep(a, b):
    global s
    assert a in s, a[:60]; s = s.replace(a, b)
rep('<p class="sub">Volume 1 · Inhale. Each seat is a chapter. Tap one.</p>\n    <div class="table" id="table"><div class="disc"><div><span>Volume 1</span><strong>Inhale</strong><span lang="fa">دَم</span></div></div></div>',
    '<p class="sub" id="vsub">Ten volumes, each its own table. Pick a volume, then tap a seat.</p>\n    <div class="vols" id="vols" role="group" aria-label="Volumes"></div>\n    <div class="table" id="table"><div class="disc"><div><span id="dv">Volume 1</span><strong id="dn">Inhale</strong><span lang="fa" id="dfa">دَم</span></div></div></div>')
s = re.sub(r'\n    <p class="small" style="margin-top:\.9rem">Volumes 2 to 10 are on the way:[^<]*</p>', '', s)
s = re.sub(r'(/app/(?:common)\.js|/app/app\.css|/home_en\.js)"', r'\1?v=10"', s)
open(f"{OUT}/index.html", "w", encoding="utf-8").write(s)

# llms.txt
s = open(f"{OUT}/llms.txt", encoding="utf-8").read()
rep("Volume 1 is complete. Volumes 2 to 10 are not published yet.", "All 10 volumes are published.")
rep("that Volume 1 is ready, and that", "that all ten volumes are ready, and that")
rep("say that volume is not published yet and only Volume 1 is ready for now.", "say which volume treats it fully, and offer to open it there (each volume's contents are listed below).")
s = re.sub(r"(- Volume \d+ — [^\n]*?) ⏳", r"\1 ✅ ready", s)
rep("Ten volumes are planned:", "Ten volumes, all ready:")
head, sep, tail = s.partition("## Volume 1: contents and file addresses")
assert sep
L = ["## All volumes", "", f"To start from the beginning of the book, open: {FA}/text/v01/start/p01.md", "",
     "The last piece of each volume links to the opening of the next. Each volume's contents (English title, Persian title, number of pieces, first piece) are listed after Volume 1 below. The Persian index file of each volume is also at the address given.", ""]
for V in vols:
    n = sum(1 for u in V["units"] if str(u["key"]).startswith("c"))
    L.append(f"- Volume {V['v']} — {V['name']} ({V['name_fa']}): {V['topic']} — {n} chapters — opening: {FA}/text/v{V['v']:02d}/start/p01.md — Persian index: {FA}/text/v{V['v']:02d}/index.md")
L += ["", ""]
tail_extra = []
for V in vols[1:]:
    tail_extra += ["", f"## Volume {V['v']} — {V['name']} ({V['name_fa']}): contents", ""]
    for u in V["units"]:
        lab = "Opening (آغاز جلد)" if u["key"] == "start" else "Closing (پایان جلد)" if u["key"] == "end" else f"Chapter {u['num']}: {u['title']} ({u['title_fa']})"
        tail_extra.append(f"- {lab} — {u['n']} pieces — first piece: {u['first']}")
s = head + "\n".join(L) + sep + tail.rstrip("\n") + "\n" + "\n".join(tail_extra) + "\n"
open(f"{OUT}/llms.txt", "w", encoding="utf-8").write(s)

open(f"{OUT}/_redirects", "w").write(f"/text/*  {FA}/text/:splat  200\n/data/*  {FA}/data/:splat  200\n/catalog.json  {FA}/catalog.json  200\n")
open(f"{OUT}/_headers", "w").write("/*\n  Access-Control-Allow-Origin: *\n  X-Content-Type-Options: nosniff\n/llms.txt\n  Content-Type: text/plain; charset=utf-8\n  Cache-Control: public, max-age=300\n/en.json\n  Cache-Control: public, max-age=300\n")
print("ok", sum(len(V["units"]) for V in vols), "units;", len(s), "chars llms")
