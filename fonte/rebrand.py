import os,re
P='pkg/fichas'
for f in os.listdir(P):
    p=f'{P}/{f}';h=open(p).read()
    h=re.sub(r'<header class="top"><span><b>Biblioteca de guias</b> · ([^<]*)</span><span class="badge warn">Estilo provisório</span></header>',
      r'<header class="top"><span><b>Lucas Delfino</b> · Biblioteca de IA · \1</span><a class="badge" href="../index.html" target="_top" style="text-decoration:none">← Portfólio</a></header>',h)
    h=h.replace('<p>Guia exclusivo</p>\n','')
    h=re.sub(r'<footer>Guia Avora AI · autor @gut1n · arquivado em ([^ ]+) para consulta offline\. Utm da origem: [^<]*\.</footer>',
      r'<footer>Arquivo pessoal de Lucas Delfino · conteúdo original: Avora AI / @gut1n · arquivado em \1 para consulta offline.</footer>',h)
    h=h.replace(' Estilo visual provisório.','').replace('Resumo reescrito para uso interno como referência de documentação; não é cópia do texto original.','Resumo reescrito para consulta pessoal; o texto original é de Avora AI / @gut1n.')
    h=re.sub(r' \(utm_source: [^)]*\)','',h)
    open(p,'w').write(h)
