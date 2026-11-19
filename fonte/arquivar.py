#!/usr/bin/env python3
"""Arquivo fiel dos guias: gera as fichas (HTML) a partir de data/raw_<id>.json.

Uso:  python3 -I arquivar.py --importar avora-coleta-AAAA-MM-DD.json
          -> grava data/raw_<id>.json, atualiza registry.json / landing_pages.json / temas.json,
             escreve ../fichas/<id>.html, atualiza ../paginas-de-apresentacao.md e regera ../index.html
      python3 -I arquivar.py <id> [<id> ...]      -> regera só as fichas indicadas (a partir do raw já salvo)
      python3 -I arquivar.py --ultimo             -> mostra o maior ID já arquivado (de onde a próxima coleta parte)
      python3 -I arquivar.py --teste              -> regera todas as fichas e compara com as existentes (deve dar 0 diferentes)
O arquivo .json vem do coletar.js (rodado no Chrome). Ver ATUALIZAR.md.
"""
import html, json, os, re, sys
esc = html.escape
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
DADOS = os.path.join(AQUI, 'data')
import datetime
LEGADO = '12/11/2026'   # data de arquivo dos guias antigos (raw sem o campo 'arquivado')

def corpo(texto):
    out = []
    E = lambda t: esc(t)
    for par in re.split(r'\n\n+', texto.strip()):
        L = par.split('\n'); buf = []; i = 0
        def flush():
            if buf: out.append('<p>%s</p>' % E('\n'.join(buf))); buf.clear()
        while i < len(L):
            if re.fullmatch(r'\d\d', L[i]) and i + 1 < len(L):
                flush(); out.append('<h2>%s · %s</h2>' % (L[i], E(L[i + 1]))); i += 2
            elif i + 2 < len(L) and L[i + 1] == 'Copiar':
                flush(); rot = ('<div class="lbl2">%s</div>' if len(E(L[i])) <= 89 else '<p>%s</p>') % E(L[i])  # rótulo longo vira parágrafo
                out.append('%s\n<div class="code">%s</div>' % (rot, E('\n'.join(L[i + 2:])))); i = len(L)
            else:
                buf.append(L[i]); i += 1
        flush()
    return '\n'.join(out)

def ficha(d):
    n, base = d['id'], 'https://guias.avoraai.io/%s/' % d['id']
    L = lambda u: '<a href="%s">%s</a>' % (esc(u if u.startswith('http') else 'https://' + u, quote=True), esc(u if u.startswith('http') else 'https://' + u))
    linhas = ['<tr><td>Guia %s</td><td>%s</td></tr>' % (n, L(base + 'obrigado'))]
    for lab, url in d.get('links', []):
        linhas.append('<tr><td>%s</td><td>%s</td></tr>' % (esc(lab), L(url)))
    if d.get('ig'):
        ig = d['ig']
        linhas.append('<tr><td>Carrossel original (@gut1n)</td><td><a href="https://www.instagram.com/%s/">instagram.com/%s</a></td></tr>' % (ig, ig))
    return ('<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>%s · %s — Arquivo</title><link rel="stylesheet" href="../assets/theme.css"></head><body><div class="wrap">'
        '<header class="top"><span><b>Lucas Delfino</b> · Biblioteca de IA · arquivo fiel (texto integral)</span><a class="badge" href="../index.html" target="_top">← Portfólio</a></header>'
        '<h1>%s</h1><p class="lead">Guia %s · conteúdo arquivado da página original. Crédito: Avora AI / @gut1n.</p><div class="raw">%s</div>'
        '<h2>Downloads e links</h2><p class="dl">Links de download</p><div class="tblwrap"><table><tbody><tr><td>PDF do guia</td><td>%s</td>'
        '<td>Caminho padrão /%s/guia.pdf (não baixado)</td></tr></tbody></table></div><p class="lbl">Todos os links da página</p>'
        '<div class="tblwrap"><table><thead><tr><th>Item</th><th>Endereço</th></tr></thead><tbody>%s</tbody></table></div>'
        '<footer>Guia Avora AI · autor @gut1n · arquivado em %s para consulta offline. Utm da origem: %s.</footer></div></body></html>'
        % (n, esc(d['titulo']), esc(d['titulo']), n, corpo(d['texto']), L(base + 'guia.pdf'), n, ''.join(linhas), d.get('arquivado', LEGADO), esc(d.get('utm') or '', quote=False)))

def carregar(i):
    return json.load(open(os.path.join(DADOS, 'raw_%s.json' % i)))

# ---- temas (heurística por palavras-chave; ajuste à mão em data/temas.json se quiser) ----
REGRAS = [
    ('Claude Code & skills', r'claude code|skill|plugin|mcp|subagente|agente do claude code|hooks?\b|github|repositório|repos\b|terminal|comandos?'),
    ('Instagram & conteúdo', r'instagram|carross|stories|reels?\b|conteúdo|roteiro|post(s|ar)?\b|perfil|linkedin|youtube|tiktok|canal dark|hashtag'),
    ('Vídeo & Reels', r'v[ií]deo|reels?\b|edit(e|ar|or)|motion|anima|filme|legenda|remotion|higgsfield|capcut|narra'),
    ('Sites & vibe coding', r'site|landing|app\b|apps\b|programar|código|vibe|vercel|supabase|frontend|3d\b|jogo'),
    ('Agentes & automação', r'agente|automa|n8n|jarvis|whatsapp|robô|workflow|hermes|openclaw|piloto'),
    ('Marca, design & imagem', r'marca|design|logo|identidade|imagem|foto|canva|figma|visual|carrossel'),
    ('Negócios, vendas & dinheiro', r'neg[óo]cio|vend|dinheiro|cliente|ag[êe]ncia|imobili|loja|ads\b|marketing|seo\b|consultor|renda|lucr|empresa|us\$|d[óo]lar'),
    ('Estudo, carreira & pesquisa', r'estud|carreira|curr[íi]culo|entrevista|certifica|aprender|pesquisa|exerc[íi]cio|prova|trabalho'),
    ('Segurança & privacidade', r'seguran|privacidade|blindar|proteg|tirar seus dados|dados pessoais|ataque'),
    ('Prompts', r'prompt'),
    ('Produtividade', r'produtiv|tokens?|limite|rotina|tempo|organiz|2º c[ée]rebro|agenda'),
]
def classificar(titulo, texto=''):
    t = (titulo + ' ' + titulo + ' ' + texto[:1200]).lower()
    pts = []
    for tema, rx in REGRAS:
        n = len(re.findall(rx, t))
        if n: pts.append((n + 3 * len(re.findall(rx, titulo.lower())), tema))
    pts.sort(key=lambda x: -x[0])
    out = [tema for _, tema in pts[:2]] or ['Outros']
    return out

def ler(nome, padrao):
    p = os.path.join(DADOS, nome) if nome != 'registry.json' else os.path.join(AQUI, nome)
    return json.load(open(p)) if os.path.exists(p) else padrao

def gravar(nome, obj):
    p = os.path.join(DADOS, nome) if nome != 'registry.json' else os.path.join(AQUI, nome)
    json.dump(obj, open(p, 'w'), ensure_ascii=False, **({'separators': (', ', ': ')} if nome == 'registry.json' else {'indent': 1} if nome == 'landing_pages.json' else {}))

def maior_id(reg):
    return max(reg, key=lambda k: (k[0], int(k[1:])))

def atualizar_ponteiros(reg):
    """Grava o maior ID arquivado em coletar.js e ATUALIZAR.md: a próxima coleta parte dele, sem refazer nada."""
    ult = maior_id(reg); data = datetime.date.today().strftime('%d/%m/%Y')
    p = os.path.join(AQUI, 'coletar.js'); t = open(p).read()
    t = re.sub(r"(const ULTIMO_ARQUIVADO = (?:window\.__DESDE \|\| )?)'[a-z]\d+'", lambda m: m.group(1) + "'%s'" % ult, t)
    t = re.sub(r"\(hoje: [a-z]\d+\)", "(hoje: %s)" % ult, t); open(p, 'w').write(t)
    p = os.path.join(RAIZ, 'ATUALIZAR.md')
    if os.path.exists(p):
        t = open(p).read()
        t = re.sub(r"<!--ESTADO-->[\s\S]*?<!--/ESTADO-->", "<!--ESTADO-->\n> **Estado em %s:** o arquivo tem **%d guias; o maior ID é `%s`**. A próxima coleta parte de `%s` (já gravado em `coletar.js`).\n<!--/ESTADO-->" % (data, len(reg), ult, ult), t)
        t = re.sub(r"\(hoje `[a-z]\d+`\)", "(hoje `%s`)" % ult, t); open(p, 'w').write(t)
    return ult

def importar(caminho):
    col = json.load(open(caminho))
    guias = col['guias']
    if col.get('erros'): print('ATENÇÃO: guias com erro na coleta (ignorados):', [e['id'] for e in col['erros']])
    reg, land, tem = ler('registry.json', {}), ler('landing_pages.json', {}), ler('temas.json', {})
    hoje = datetime.date.today().strftime('%d/%m/%Y')
    novos = []
    for g in guias:
        i = g['id']
        if not g.get('texto') or not g.get('titulo'): print('pulado (sem texto/título):', i); continue
        existia = os.path.exists(os.path.join(DADOS, 'raw_%s.json' % i))
        raw = {'id': i, 'titulo': g['titulo'], 'texto': g['texto'], 'ig': g.get('ig', ''), 'utm': g.get('utm', ''), 'links': g.get('links', []), 'arquivado': hoje}
        json.dump(raw, open(os.path.join(DADOS, 'raw_%s.json' % i), 'w'), ensure_ascii=False)
        reg[i] = [g['titulo'], '']
        land[i] = g.get('landing') or {'titulo': g['titulo'], 'texto': ''}
        if i not in tem: tem[i] = classificar(g['titulo'], g['texto'])
        open(os.path.join(RAIZ, 'fichas', i + '.html'), 'w').write(ficha(raw))
        if not existia: novos.append(i)
    ordem = lambda k: (k[0], int(k[1:]))
    reg = {k: reg[k] for k in sorted(reg, key=ordem)}; land = {k: land[k] for k in sorted(land, key=ordem)}; tem = {k: tem[k] for k in sorted(tem, key=ordem)}
    gravar('registry.json', reg); gravar('landing_pages.json', land); gravar('temas.json', tem)
    # paginas-de-apresentacao.md
    md = ['# Páginas públicas de apresentação (/<id>) — arquivo', 'Crédito: Avora AI / @gut1n', '']
    for k in land: md += ['## %s — %s' % (k, land[k]['titulo']), land[k]['texto'], '']
    open(os.path.join(RAIZ, 'paginas-de-apresentacao.md'), 'w').write('\n'.join(md))
    ult = atualizar_ponteiros(reg)
    import subprocess
    subprocess.run([sys.executable, '-I', os.path.join(AQUI, 'gerar_indice.py')], check=True)
    print('guias novos:', len(novos), '(%s … %s)' % (novos[0], novos[-1]) if novos else '', '| atualizados:', len(guias) - len(novos), '| total no arquivo:', len(reg))
    print('Maior ID arquivado agora:', ult, '(a próxima coleta já parte dele)')
    print('Confira temas/índice e depois: git add -A && git commit')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--importar']:
        importar(a[1])
    elif a == ['--ultimo']:
        print(maior_id(ler('registry.json', {})))
    elif a == ['--teste']:
        ok = bad = 0
        for f in sorted(os.listdir(DADOS)):
            if not (f.startswith('raw_') and f.endswith('.json')): continue
            d = json.load(open(os.path.join(DADOS, f)))
            p = os.path.join(RAIZ, 'fichas', d['id'] + '.html')
            if os.path.exists(p) and open(p).read() == ficha(d): ok += 1
            else: bad += 1; print('difere:', d['id'])
        print('iguais:', ok, 'diferentes:', bad)
    else:
        for i in a:
            open(os.path.join(RAIZ, 'fichas', i + '.html'), 'w').write(ficha(carregar(i)))
            print('ok', i)
