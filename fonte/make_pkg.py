import json,os,shutil,html
r=json.load(open('registry.json'))
P='pkg'
shutil.rmtree(P,ignore_errors=True);os.makedirs(P+'/fichas');os.makedirs(P+'/fonte/data')
ids=sorted([k for k in r if os.path.exists(f'out/{k}.html')],key=lambda k:(k[0],int(k[1:])))
for k in ids: shutil.copy(f'out/{k}.html',f'{P}/fichas/{k}.html')
for f in os.listdir('data'):
    if f.endswith('.json'): shutil.copy('data/'+f,P+'/fonte/data/'+f)
shutil.copy('data/landing_pages.md',P+'/paginas-de-apresentacao.md')
for f in ['registry.json','build.py','make_pkg.py']: shutil.copy(f,P+'/fonte/'+f)
rows=''.join(f'<tr><td>{k}</td><td><a href="fichas/{k}.html">{html.escape(r[k][0])}</a></td><td><a href="https://guias.avoraai.io/{k}/obrigado">original</a></td></tr>' for k in ids)
open(P+'/index.html','w').write(f'''<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Arquivo Avora AI · guias</title>
<style>body{{background:#0d1117;color:#e6edf3;font:15px system-ui;max-width:900px;margin:auto;padding:24px}}a{{color:#4cc2a8}}input{{width:100%;padding:10px;background:#161b22;color:inherit;border:1px solid #30363d;border-radius:8px;margin:12px 0}}td{{padding:6px 8px;border-bottom:1px solid #21262d}}table{{width:100%;border-collapse:collapse}}</style>
<h1>Arquivo Avora AI · guias</h1><p>{len(ids)} guias documentados (resumos para a10–a57 e e10–e99; arquivo do texto completo das demais páginas; créditos Avora AI / @gut1n; links de download documentados, nada baixado).</p>
<input id=q placeholder="Buscar..." oninput="for(const t of document.querySelectorAll('tbody tr'))t.hidden=!t.textContent.toLowerCase().includes(this.value.toLowerCase())">
<table><tbody>{rows}</tbody></table>''')
open(P+'/LEIA-ME.txt','w').write('''Arquivo offline dos guias Avora AI: resumos (a10-a57, e10-e99) e arquivo de texto completo (demais). Créditos: Avora AI / @gut1n. Arquivos PDF não foram baixados; só os links estão documentados.
- index.html: índice com busca; abre no navegador sem internet.
- fichas/: uma página HTML autocontida por guia (qualquer servidor estático, ex.: GitHub Pages).
- assets/: design system (theme.css) e fontes Poppins locais. Ver DESIGN-SYSTEM.md.
- paginas-de-apresentacao.md: texto das páginas públicas /<id> de cada guia (promessa, o que tem no guia).
- fonte/: dados JSON, registry.json, build.py e make_pkg.py para regerar.
Não inclui PDFs originais nem arquivos de download.
''')
print(len(ids))
import subprocess
shutil.copytree('assets',P+'/assets')
subprocess.run(['python3','-I','portfolio.py'],check=True)
shutil.copy('data/temas.json',P+'/fonte/data/temas.json')
for f in ['portfolio.py','portfolio_tpl.html']: shutil.copy(f,P+'/fonte/'+f)
shutil.copy('DESIGN-SYSTEM.md',P+'/DESIGN-SYSTEM.md')
subprocess.run(['python3','-I','rebrand.py'],check=True)
shutil.copy('rebrand.py',P+'/fonte/rebrand.py')
