import os,re
P='pkg/fichas'
for f in os.listdir(P):
    p=f'{P}/{f}';h=open(p).read()
    h=re.sub(r'<style>[\s\S]*?</style>','<link rel="stylesheet" href="../assets/theme.css">',h,count=1)
    h=re.sub(r'<header class="top"><span><b>Biblioteca de guias</b> · ([^<]*)</span><span class="badge warn">Estilo provisório</span></header>',
      r'<header class="top"><span><b>Lucas Delfino</b> · Biblioteca de IA · \1</span><a class="badge" href="../index.html" target="_top">← Portfólio</a></header>',h)
    h=re.sub(r'(<table>[\s\S]*?</table>)',r'<div class="tblwrap">\1</div>',h)
    h=h.replace(' Estilo visual provisório.','')
    open(p,'w').write(h)
