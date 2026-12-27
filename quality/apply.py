#!/usr/bin/env python3
"""Apply report edits to the live text. Usage: python3 quality/apply.py v04
Base: docs/text/vNN/<name>.md (fa), docs/en/text/vNN/<name>.md (en); for sNN: src-second/sNN/fa|en. Never modified.
Edits: quality/edits/vNN/<name>.json = [{"lang","old","new","why","link"}, ...]
Output: quality/fa/vNN/<name>.md, quality/en/vNN/<name>.md, quality/log/vNN.txt
Optional per-edit key "all": true replaces every occurrence."""
import json, sys, os, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
v = sys.argv[1]
BASE = {"fa": f"{R}/docs/text/{v}", "en": f"{R}/docs/en/text/{v}"}
if v.startswith("s"):  # Second Wind volumes s01..s06
    BASE = {"fa": f"{R}/src-second/{v}/fa", "en": f"{R}/src-second/{v}/en"}
OUT = {"fa": f"{R}/quality/fa/{v}", "en": f"{R}/quality/en/{v}"}
log = []; tot = dict(ok=0, already=0, miss=0, ambig=0, bad=0)
names = sorted({os.path.basename(j)[:-5].split("+")[0] for j in glob.glob(f"{R}/quality/edits/{v}/*.json")})
for name in names:
    E = []
    # base file first, then extra layers name+x.json in alphabetical order
    for jf in [f"{R}/quality/edits/{v}/{name}.json"] + sorted(glob.glob(f"{R}/quality/edits/{v}/{name}+*.json")):
        if not os.path.exists(jf): continue
        try:
            E += [dict(e, _src=os.path.basename(jf)) for e in json.load(open(jf, encoding="utf8"))]
        except Exception as e:
            log.append(f"BADJSON {os.path.basename(jf)}: {e}"); tot["bad"] += 1
    T = {}
    for l in ("fa", "en"):
        p = f"{BASE[l]}/{name}.md"
        T[l] = open(p, encoding="utf8").read() if os.path.exists(p) else None
    for i, e in enumerate(E, 1):
        l, old, new = e.get("lang"), e.get("old", ""), e.get("new", "")
        if T.get(l) is None or not old:
            log.append(f"BAD {name} #{i} lang={l}"); tot["bad"] += 1; continue
        n = T[l].count(old)
        if n == 1 or (n > 1 and e.get("all")):
            T[l] = T[l].replace(old, new); tot["ok"] += 1
        elif n == 0 and new and new in T[l]:
            log.append(f"ALREADY {name} #{i} {l}"); tot["already"] += 1
        elif n == 0:
            log.append(f"MISS {name} #{i} {l}: {old[:70]}"); tot["miss"] += 1
        else:
            log.append(f"AMBIG({n}) {name} #{i} {l}: {old[:70]}"); tot["ambig"] += 1
    for l in ("fa", "en"):
        if T[l] is not None:
            os.makedirs(OUT[l], exist_ok=True)
            open(f"{OUT[l]}/{name}.md", "w", encoding="utf8").write(T[l])
s = f"{v}: " + " ".join(f"{k}={n}" for k, n in tot.items())
os.makedirs(f"{R}/quality/log", exist_ok=True)
open(f"{R}/quality/log/{v}.txt", "w", encoding="utf8").write("\n".join(log + [s]) + "\n")
print("\n".join(log)); print(s)
