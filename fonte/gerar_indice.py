#!/usr/bin/env python3
"""Regera ../index.html (portfólio com busca) a partir das fichas, do registry.json,
de data/landing_pages.json e de data/temas.json.   Uso: python3 -I gerar_indice.py [saida.html]"""
import html, json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
reg = json.load(open(os.path.join(AQUI, 'registry.json')))
land = json.load(open(os.path.join(AQUI, 'data/landing_pages.json')))
tem = json.load(open(os.path.join(AQUI, 'data/temas.json')))
def plain(h):
    h = re.sub(r'<(style|script)[\s\S]*?</\1>', '', h); h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(h)).strip()
ids = sorted([k for k in reg if os.path.exists(os.path.join(RAIZ, 'fichas', k + '.html'))], key=lambda k: (k[0], int(k[1:])))
import datetime
sys.path.insert(0, AQUI); import relevancia as R
def data_de(k):
    p = os.path.join(AQUI, 'data', 'raw_%s.json' % k)
    s = json.load(open(p)).get('arquivado', '12/11/2026') if os.path.exists(p) else '12/11/2026'
    return datetime.datetime.strptime(s, '%d/%m/%Y').date()
datas = {k: data_de(k) for k in ids}; ref = max(datas.values())
D, REL = [], {}
for k in ids:
    h = open(os.path.join(RAIZ, 'fichas', k + '.html')).read(); b = plain(h)
    l = re.sub(r'Receba o guia agora.*?receber o guia\.', '', land.get(k, {}).get('texto', ''))
    nc = h.count('class="cp"'); dias = (ref - datas[k]).days
    din, apl = R.pontuar(reg[k][0], b, nc, h.count('<h2>'), h.count('<li><a'))
    sc = round(din + apl + R.novidade(dias))
    REL[k] = (sc, din, nc, dias)
    D.append([k, reg[k][0], l, b[:6000], tem.get(k, ['Outros']), sc, round(din), nc, dias])
# NOVIDADES.md: ranking dos guias dos últimos 14 dias, por dia de arquivo (mais relevantes primeiro)
linhas = ['# Novidades por dia', '', 'Gerado automaticamente. Nota = dinheiro (0-45) + aplicabilidade (0-35) + novidade (0-20). 💰 = tem potencial de renda · ⚡ = tem prompts prontos para copiar.', '']
for dia in sorted({d for d in datas.values() if (ref - d).days < 14}, reverse=True):
    dk = [k for k in ids if datas[k] == dia]
    linhas += ['## %s · %d guias novos' % (dia.strftime('%d/%m/%Y'), len(dk)), '', '| Nota | | Guia |', '|---:|---|---|']
    for k in sorted(dk, key=lambda k: -REL[k][0])[:10]:
        sc, din, nc, _ = REL[k]
        linhas.append('| %d | %s%s | [%s · %s](fichas/%s.html) |' % (sc, '💰' if din >= 18 else '', '⚡' if nc >= 3 else '', k, reg[k][0].replace('|', '/'), k))
    linhas.append('')
open(os.path.join(RAIZ, 'NOVIDADES.md'), 'w').write('\n'.join(linhas))
tpl = open(os.path.join(AQUI, 'portfolio_tpl.html')).read()
saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'index.html')
open(saida, 'w').write(tpl.replace('/*DATA*/[]', json.dumps(D, ensure_ascii=False)))
print(len(D), 'guias ->', saida, os.path.getsize(saida) // 1024, 'KB')
