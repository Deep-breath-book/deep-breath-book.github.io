import os, re, sys, shutil
SRC, OUT = sys.argv[1], sys.argv[2]
OLD = "https://nafas-amigh.netlify.app"; PRE = ""; NEW = "https://deepbreathbook.com" + PRE
TEXT = (".html", ".js", ".css", ".json", ".md", ".txt", ".xml", ".webmanifest")
PAT = re.compile(r"""(["'(=])/(?=(?:app|data|text|read)/|(?:llms\.txt|catalog\.json|favicon\.ico|sitemap\.xml|robots\.txt)|sw\.js)""")
ROOT = re.compile(r"""(href=["'])/(?=["'#?])""")
if os.path.exists(OUT): shutil.rmtree(OUT)
n = 0
for d, _, fs in os.walk(SRC):
    if os.path.relpath(d, SRC).split(os.sep)[0] in ("netlify", ".netlify"): continue
    for f in fs:
        s = os.path.join(d, f); t = os.path.join(OUT, os.path.relpath(s, SRC))
        os.makedirs(os.path.dirname(t), exist_ok=True)
        if f.endswith(TEXT):
            x = open(s, encoding="utf-8").read().replace(OLD, NEW)
            x, k = PAT.subn(lambda m: m.group(1) + PRE + "/", x); n += k
            x, k = ROOT.subn(lambda m: m.group(1) + PRE + "/", x); n += k
            open(t, "w", encoding="utf-8").write(x)
        else: shutil.copyfile(s, t)
open(os.path.join(OUT, ".nojekyll"), "w").close()
open(os.path.join(OUT, "CNAME"), "w").write("deepbreathbook.com\n")  # custom domain; without it the site leaves its domain
print("path rewrites:", n)
# اشارهٔ راهنمای فارسی به نسخهٔ انگلیسی
p = os.path.join(OUT, "llms.txt"); x = open(p, encoding="utf-8").read(); mark = "If you are unsure whether to follow a guide"
assert mark in x
open(p, "w", encoding="utf-8").write(x.replace(mark, "English edition: an AI-assisted English translation of all 10 volumes is at https://deepbreathbook.com/en/llms.txt . If the reader prefers English, use that edition instead of translating the Persian text yourself.\n\n" + mark, 1))
