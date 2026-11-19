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
D = []
for k in ids:
    b = plain(open(os.path.join(RAIZ, 'fichas', k + '.html')).read())
    l = re.sub(r'Receba o guia agora.*?receber o guia\.', '', land.get(k, {}).get('texto', ''))
    D.append([k, reg[k][0], l, b[:6000], tem.get(k, ['Outros'])])
tpl = open(os.path.join(AQUI, 'portfolio_tpl.html')).read()
saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'index.html')
open(saida, 'w').write(tpl.replace('/*DATA*/[]', json.dumps(D, ensure_ascii=False)))
print(len(D), 'guias ->', saida, os.path.getsize(saida) // 1024, 'KB')
