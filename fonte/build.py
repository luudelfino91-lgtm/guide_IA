import html, json, os, sys
esc = html.escape
CSS = """
:root{--bg:#0f1115;--surface:#171a21;--surface-2:#1e222b;--line:#2a2f3a;--text:#e8eaf0;--muted:#9aa3b2;--accent:#4cc2a8;--warn:#e5b567;--radius:12px;--font:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font-family:var(--font);line-height:1.6}
.wrap{max-width:860px;margin:0 auto;padding:24px 18px 64px}
header.top{display:flex;justify-content:space-between;align-items:center;gap:12px;color:var(--muted);font-size:13px;border-bottom:1px solid var(--line);padding-bottom:14px}
header.top b{color:var(--text)}
.badge{display:inline-block;border:1px solid var(--line);background:var(--surface);color:var(--muted);border-radius:999px;padding:2px 10px;font-size:12px}
.badge.warn{color:var(--warn);border-color:#5a4a2a}
h1{font-size:clamp(26px,5vw,38px);line-height:1.15;margin:28px 0 8px}
h2{font-size:20px;margin:40px 0 12px;padding-top:8px;border-top:1px solid var(--line)}
h3{font-size:15px;margin:0 0 6px;color:var(--accent)}
p{margin:8px 0}.lead{color:var(--muted);font-size:17px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:16px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:14px 16px;margin:0}
.card dt{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}.card dd{margin:2px 0 0;font-size:15px}
ol.steps{list-style:none;padding:0;margin:0;counter-reset:s}
ol.steps li{counter-increment:s;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:14px 16px 14px 56px;margin:10px 0;position:relative}
ol.steps li::before{content:counter(s);position:absolute;left:16px;top:14px;width:28px;height:28px;border-radius:50%;background:var(--surface-2);border:1px solid var(--accent);color:var(--accent);display:grid;place-items:center;font-weight:700;font-size:13px}
ol.steps li strong{display:block;margin-bottom:2px}
table{width:100%;border-collapse:collapse;font-size:14px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden}
th,td{padding:10px 12px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line);word-break:break-word}
th{background:var(--surface-2);color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.06em}tr:last-child td{border-bottom:0}
ul{padding-left:20px}li{margin:4px 0}a{color:var(--accent)}
pre{background:var(--surface-2);border:1px solid var(--line);border-radius:var(--radius);padding:12px 14px;overflow-x:auto;font-size:13px;margin:6px 0 14px;white-space:pre-wrap;word-break:break-all}
code{background:var(--surface-2);padding:1px 6px;border-radius:6px;font-size:13px}
.lbl{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin-top:12px}
.note{border-left:3px solid var(--warn);background:var(--surface);padding:10px 14px;border-radius:0 var(--radius) var(--radius) 0;color:var(--muted);margin:10px 0}
.dl{color:var(--warn);font-weight:600}
footer{margin-top:48px;border-top:1px solid var(--line);padding-top:16px;color:var(--muted);font-size:13px}
"""
def L(url):
    return url if url.startswith('http') else 'https://' + url
def link(url, label=None):
    u = L(url)
    return '<a href="%s">%s</a>' % (esc(u, quote=True), esc(label or url.replace('https://','')))
def render(d):
    n = d['id']
    base = 'https://guias.avoraai.io/%s/' % n
    o = []
    o.append('<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>%s · %s — Ficha de documentação</title><style>%s</style></head><body><div class="wrap">' % (n, esc(d['titulo']), CSS))
    o.append('<header class="top"><span><b>Biblioteca de guias</b> · ficha de documentação</span><span class="badge warn">Estilo provisório</span></header>')
    o.append('<h1>%s</h1><p class="lead">%s</p>' % (esc(d['titulo']), esc(d['lead'])))
    o.append('<div class="grid">')
    for k, v in [('Guia', n), ('Tema', d['tema']), ('Dados da fonte conferidos em', d.get('conferido', '—')), ('Lido em', '12/11/2026')]:
        o.append('<dl class="card"><dt>%s</dt><dd>%s</dd></dl>' % (k, esc(v)))
    o.append('</div>')
    o.append('<h2>Resumo</h2>' + ''.join('<p>%s</p>' % esc(p) for p in d['resumo']))
    for a in d.get('avisos', []):
        o.append('<div class="note"><b>Atenção:</b> %s</div>' % esc(a))
    if d.get('requisitos'):
        o.append('<h2>Requisitos</h2><ul>' + ''.join('<li>%s</li>' % esc(r) for r in d['requisitos']) + '</ul>')
    if d.get('passos'):
        o.append('<h2>Passo a passo</h2><ol class="steps">' + ''.join('<li><strong>%s</strong>%s</li>' % (esc(t), esc(x)) for t, x in d['passos']) + '</ol>')
    if d.get('itens'):
        o.append('<h2>%s</h2><table><thead><tr><th>Item</th><th>O que é / para que serve</th></tr></thead><tbody>' % esc(d.get('itens_titulo', 'Itens do guia')) + ''.join('<tr><td>%s</td><td>%s</td></tr>' % (esc(a), esc(b)) for a, b in d['itens']) + '</tbody></table>')
    if d.get('comandos'):
        o.append('<h2>Comandos</h2>')
        for lab, code in d['comandos']:
            o.append('<div class="lbl">%s</div><pre>%s</pre>' % (esc(lab), esc(code)))
    if d.get('prompts'):
        o.append('<h2>Prompts do guia (o que cada um pede)</h2><table><thead><tr><th>Prompt</th><th>O que ele faz</th></tr></thead><tbody>' + ''.join('<tr><td>%s</td><td>%s</td></tr>' % (esc(a), esc(b)) for a, b in d['prompts']) + '</tbody></table>')
    for h, bl in d.get('extras', []):
        o.append('<h2>%s</h2><ul>' % esc(h) + ''.join('<li>%s</li>' % esc(b) for b in bl) + '</ul>')
    if d.get('dica'):
        o.append('<h2>Dica final do guia</h2><p>%s</p>' % esc(d['dica']))
    # links
    dls = [x for x in d.get('links', []) if x[2] == 'Download']
    o.append('<h2>Downloads e links</h2>')
    o.append('<p class="dl">Links de download</p><table><thead><tr><th>Item</th><th>Endereço</th><th>Observação</th></tr></thead><tbody>')
    o.append('<tr><td>PDF do guia</td><td>%s</td><td>Caminho padrão /%s/guia.pdf</td></tr>' % (link(base + 'guia.pdf'), n))
    for lab, url, tipo, obs in dls:
        o.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (esc(lab), link(url), esc(obs)))
    o.append('</tbody></table>')
    o.append('<p class="lbl">Todos os links</p><table><thead><tr><th>Tipo</th><th>Item</th><th>Endereço</th></tr></thead><tbody>')
    o.append('<tr><td>Página</td><td>Guia %s</td><td>%s</td></tr>' % (n, link(base + 'obrigado')))
    for lab, url, tipo, obs in d.get('links', []):
        o.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (esc(tipo), esc(lab), link(url)))
    if d.get('ig'):
        o.append('<tr><td>Origem</td><td>Carrossel original (Instagram)</td><td>%s</td></tr>' % link('https://www.instagram.com/%s/' % (d['ig'] if d['ig'].startswith(('reel/','p/')) else 'p/'+d['ig'])))
    if d.get('utm'):
        o.append('<tr><td>Curso</td><td>Aula Claude Academy</td><td>%s (utm_source: %s)</td></tr>' % (link('https://academy.avoraai.io/aula/'), esc(d['utm'])))
    o.append('</tbody></table>')
    o.append('<footer>Fonte: guia %s da Avora AI (@gut1n no Instagram), %s. Resumo reescrito para uso interno como referência de documentação; não é cópia do texto original. Verifique comandos e requisitos na fonte oficial antes de usar. Estilo visual provisório.</footer></div></body></html>' % (n, link(base + 'obrigado')))
    return ''.join(o)
if __name__ == '__main__':
    os.makedirs('/home/claude/out', exist_ok=True)
    for f in sys.argv[1:]:
        for d in json.load(open(f)):
            p = '/home/claude/out/%s.html' % d['id']
            open(p, 'w').write(render(d))
            print(p, len(render(d)))
