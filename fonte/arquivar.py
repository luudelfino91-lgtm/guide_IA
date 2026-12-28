#!/usr/bin/env python3
"""Arquivo fiel dos guias: gera as fichas (HTML) a partir de data/raw_<id>.json.

Uso:  python3 -I arquivar.py --importar avora-coleta-AAAA-MM-DD.json
          -> grava data/raw_<id>.json, atualiza registry.json / landing_pages.json / temas.json,
             escreve ../fichas/<id>.html, atualiza ../paginas-de-apresentacao.md e regera ../index.html
      python3 -I arquivar.py <id> [<id> ...]      -> regera só as fichas indicadas (a partir do raw já salvo)
      python3 -I arquivar.py --ultimo             -> mostra o maior ID já arquivado (de onde a próxima coleta parte)
      python3 -I arquivar.py --codigos coleta.json -> grava o texto exato dos prompts nos raw já arquivados (coleta com window.__SO_CODIGOS)
      python3 -I arquivar.py --todas              -> regera TODAS as fichas a partir dos raw (use depois de mudar o modelo da ficha)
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

CODIGOS = []   # preenchido por ficha() antes de chamar corpo()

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
                mk = re.fullmatch(r'\x00CODIGO(\d+)\x00', L[i + 2].strip())
                if mk: corpo_cod, prox = CODIGOS[int(mk.group(1))].strip(), i + 3     # prompt exato; o que vier depois segue como texto normal
                else: corpo_cod, prox = '\n'.join(L[i + 2:]), len(L)
                out.append('%s\n<div class="codewrap"><button type="button" class="cp">Copiar</button><div class="code">%s</div></div>' % (rot, E(corpo_cod))); i = prox
            else:
                buf.append(L[i]); i += 1
        flush()
    return '\n'.join(out)

def marcar_codigos(d):
    """Troca o texto de cada prompt (que pode ter linhas em branco) por uma marca de uma linha só; o texto exato vem de d['codigos']."""
    t = d['texto'].strip(); cods = d.get('codigos') or []
    if not cods: return t
    out, pos = [], 0
    for k, c in enumerate(cods):
        c = c.strip()
        m, tam = t.find('Copiar\n' + c, pos), len(c)
        if m < 0:    # alguns blocos perdem a indentação no texto da tela: compara sem os espaços do início de cada linha
            rx = re.compile('Copiar\n' + r'\s+'.join(re.escape(w) for w in c.split()))
            mm = rx.search(t, pos); m, tam = (mm.start(), mm.end() - mm.start() - len('Copiar\n')) if mm else (-1, 0)
        if m < 0: return d['texto'].strip()          # não achou: usa o método antigo para este guia
        ini = m + len('Copiar\n')
        out += [t[pos:ini], '\x00CODIGO%d\x00' % k]; pos = ini + tam
    out.append(t[pos:])
    return ''.join(out)

def sem_repeticao(d):
    """Tira do texto o que a ficha já mostra de outro jeito: o rótulo 'Guia exclusivo', o título repetido e o bloco 'Links…' (vira a lista de links)."""
    ps = re.split(r'\n\n+', marcar_codigos(d))
    n = lambda t: re.sub(r'\s+', ' ', t).strip()
    if ps and n(ps[0]) == 'Guia exclusivo': ps = ps[1:]
    if ps and n(ps[0]) == n(d['titulo']): ps = ps[1:]
    ps = [q for q in ps if not (re.match(r'Links\b', q.split('\n')[0]) and len(q.split('\n')[0]) <= 40 and len(q.split('\n')) >= 3)]
    return '\n\n'.join(ps)

SCRIPT_COPIAR = ("<script>document.addEventListener('click',function(e){var b=e.target.closest('.cp');if(!b)return;"
    "var t=b.parentNode.querySelector('.code').textContent;"
    "function ok(){b.textContent='Copiado \u2713';setTimeout(function(){b.textContent='Copiar'},1500)}"
    "function fb(){var a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();try{document.execCommand('copy');ok()}catch(x){}a.remove()}"
    "if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,fb)}else{fb()}});</script>")

def host(url):
    from urllib.parse import urlparse
    try: return urlparse(url).netloc.replace('www.', '')
    except ValueError: return re.sub(r'^https?://(www\.)?', '', url).split('/')[0]

def ficha(d):
    n, orig = d['id'], 'https://guias.avoraai.io/%s/obrigado' % d['id']
    vistos, itens = set(), []
    pares = list(d.get('links', []))
    if d.get('ig'): pares.append(['Carrossel original (@gut1n)', 'https://www.instagram.com/%s' % d['ig']])
    for lab, url in pares:
        url = url if url.startswith('http') else 'https://' + url
        chave = url.rstrip('/')
        if chave in vistos: continue
        vistos.add(chave)
        itens.append('<li><a href="%s">%s</a><span>%s</span></li>' % (esc(url, quote=True), esc(lab), esc(host(url))))
    links = '<h2>Links</h2><ul class="links">%s</ul>' % ''.join(itens) if itens else ''
    CODIGOS[:] = d.get('codigos') or []
    return ('<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>%s · %s</title><link rel="stylesheet" href="../assets/theme.css"></head><body><div class="wrap">'
        '<header class="top"><span><b>Biblioteca de IA</b></span><a class="badge" href="../index.html" target="_top">\u2190 Biblioteca</a></header>'
        '<h1>%s</h1><p class="meta-line"><span class="id">%s</span> \u00b7 Avora AI / @gut1n \u00b7 <a href="%s">ver original</a></p>'
        '<div class="raw">%s</div>%s'
        '<footer>Avora AI / @gut1n \u00b7 arquivo pessoal para consulta offline</footer></div>%s</body></html>'
        % (n, esc(d['titulo']), esc(d['titulo']), n, orig, corpo(sem_repeticao(d)), links, SCRIPT_COPIAR))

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
    """Grava o maior ID arquivado em coletar.js, ATUALIZAR.md e README.md: a próxima coleta parte dele, sem refazer nada."""
    ult = maior_id(reg); data = datetime.date.today().strftime('%d/%m/%Y')
    p = os.path.join(AQUI, 'coletar.js'); t = open(p).read()
    t = re.sub(r"(const ULTIMO_ARQUIVADO = (?:window\.__DESDE \|\| )?)'[a-z]\d+'", lambda m: m.group(1) + "'%s'" % ult, t)
    t = re.sub(r"\(hoje: [a-z]\d+\)", "(hoje: %s)" % ult, t); open(p, 'w').write(t)
    p = os.path.join(RAIZ, 'ATUALIZAR.md')
    if os.path.exists(p):
        t = open(p).read()
        t = re.sub(r"<!--ESTADO-->[\s\S]*?<!--/ESTADO-->", "<!--ESTADO-->\n> **Estado em %s:** o arquivo tem **%d guias; o maior ID é `%s`**. A próxima coleta parte de `%s` (já gravado em `coletar.js`).\n<!--/ESTADO-->" % (data, len(reg), ult, ult), t)
        t = re.sub(r"\(hoje `[a-z]\d+`\)", "(hoje `%s`)" % ult, t); open(p, 'w').write(t)
    p = os.path.join(RAIZ, 'README.md')
    if os.path.exists(p):
        t = open(p).read()
        t = re.sub(r"<!--ULTIMO-->.*?<!--/ULTIMO-->", "<!--ULTIMO-->`%s`<!--/ULTIMO-->" % ult, t)
        t = re.sub(r"<!--TOTAL-->.*?<!--/TOTAL-->", "<!--TOTAL-->%s<!--/TOTAL-->" % format(len(reg), ',').replace(',', '.'), t); open(p, 'w').write(t)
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
        raw = {'id': i, 'titulo': g['titulo'], 'texto': g['texto'], 'codigos': g.get('codigos', []), 'ig': g.get('ig', ''), 'utm': g.get('utm', ''), 'links': g.get('links', []), 'arquivado': hoje}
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
    elif a[:1] == ['--codigos']:
        col = json.load(open(a[1])); ok = difer = sem = 0
        for g in col['guias']:
            p = os.path.join(DADOS, 'raw_%s.json' % g['id'])
            if not os.path.exists(p): sem += 1; continue      # guias só-resumo (sem raw) ficam como estão
            raw = json.load(open(p))
            cand = dict(raw, codigos=g.get('codigos', []))
            if cand['codigos'] and '\x00CODIGO' not in marcar_codigos(cand) and len(re.findall(r'(?m)^Copiar$', raw['texto'])): difer += 1; print('prompts não batem com o texto arquivado, mantido:', g['id']); continue
            raw['codigos'] = cand['codigos']; json.dump(raw, open(p, 'w'), ensure_ascii=False); ok += 1
        print('com códigos gravados:', ok, '| texto diferente:', difer, '| sem raw (ignorados):', sem)
        print('Agora: python3 -I arquivar.py --todas && python3 -I gerar_indice.py')
    elif a == ['--todas']:
        n = 0
        for f in sorted(os.listdir(DADOS)):
            if f.startswith('raw_') and f.endswith('.json'):
                d = json.load(open(os.path.join(DADOS, f))); open(os.path.join(RAIZ, 'fichas', d['id'] + '.html'), 'w').write(ficha(d)); n += 1
        print('fichas regeradas:', n)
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
