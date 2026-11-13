import os,re
P='pkg/fichas'
for f in os.listdir(P):
    p=f'{P}/{f}';h=open(p).read()
    h=re.sub(r'<header class="top"><span><b>Biblioteca de guias</b> · ([^<]*)</span><span class="badge warn">Estilo provisório</span></header>',
      r'<header class="top"><span><b>Lucas Delfino</b> · Biblioteca de IA · \1</span><a class="badge" href="../index.html" target="_top" style="text-decoration:none">← Portfólio</a></header>',h)
    open(p,'w').write(h)
