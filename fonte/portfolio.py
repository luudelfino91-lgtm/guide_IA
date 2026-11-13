import json,re,html,os
r=json.load(open('registry.json')); land=json.load(open('data/landing_pages.json'))
ids=sorted([k for k in r if os.path.exists(f'out/{k}.html')],key=lambda k:(k[0],int(k[1:])))
def plain(h):
    h=re.sub(r'<(style|script)[\s\S]*?</\1>','',h); h=re.sub(r'<[^>]+>',' ',h); return re.sub(r'\s+',' ',html.unescape(h)).strip()
TG=json.load(open('data/temas.json'));D=[]
for k in ids:
    b=plain(open(f'out/{k}.html').read())
    l=land.get(k,{}).get('texto','')
    l=re.sub(r'Receba o guia agora.*?receber o guia\.','',l)
    D.append([k,r[k][0],l,b[:6000],TG.get(k,['Outros'])])
tpl=open('portfolio_tpl.html').read()
open('pkg/index.html','w').write(tpl.replace('/*DATA*/[]',json.dumps(D,ensure_ascii=False)))
print(len(D),os.path.getsize('pkg/index.html')//1024,'KB')
