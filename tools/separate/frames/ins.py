import re
css=open('/home/claude/fr/wood.css',encoding='utf-8').read()
for f in('tools/app2/index.html','docs/index.html','docs/app/index.html','docs/en/index.html'):
    h=open(f,encoding='utf-8').read()
    c=css if 'en/' not in f else re.sub(r'/\*.*?\*/\n?','',css,flags=re.S)
    h=re.sub(r'<style id="wood">.*?</style>\n','',h,flags=re.S)
    assert h.count('<dialog id="glD">')==1
    h=h.replace('<dialog id="glD">',c+'<dialog id="glD">',1);open(f,'w',encoding='utf-8').write(h)
