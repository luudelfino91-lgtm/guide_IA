# Guide IA · guias da Avora AI

Arquivo offline e pesquisável dos guias gratuitos da **Avora AI** (autor: @gut1n), mantido por Lucas Delfino.
Cada guia fica salvo em texto integral, com os links originais, para consulta sem depender do site.

**Repositório:** https://github.com/luudelfino91-lgtm/guide_IA  
**Site (GitHub Pages):** https://luudelfino91-lgtm.github.io/guide_IA/

**Como usar:** baixe o repositório (*Code → Download ZIP*), descompacte e abra o `index.html` no navegador. Funciona sem internet, com busca e filtros por tema.
Com o repositório público, o GitHub Pages publica o site sozinho (Settings → Pages → branch `main`, pasta `/`).

Créditos: Avora AI / @gut1n. Arquivo pessoal para estudo; os PDFs originais não são incluídos.

## O que tem aqui

| Caminho | Conteúdo |
|---|---|
| `index.html` | Portfólio com busca, filtros por tema e visualizador das fichas. Abre direto no navegador. |
| `fichas/<id>.html` | Uma ficha por guia (texto integral, prompts, links). Hoje: de `a10` até <!--ULTIMO-->`w24`<!--/ULTIMO--> (<!--TOTAL-->1.995<!--/TOTAL--> guias). |
| `paginas-de-apresentacao.md` | Texto da página pública de cada guia (a "promessa" e o que ele contém). |
| `assets/` | Design system (`theme.css`) e fontes locais. Ver `DESIGN-SYSTEM.md`. |
| `fonte/` | Dados e scripts que geram tudo acima. |
| `ATUALIZAR.md` | Passo a passo da atualização manual. |

Os IDs seguem uma sequência: `a10 … a99, b10 … b99, …`. Cada letra vai de 10 a 99 e o próximo ID depois de `x99` é `y10`.

## Atualização automática (duas vezes por dia)

O fluxo `.github/workflows/atualizar.yml` é agendado para 06:17 e 18:17 (Brasília; o GitHub pode atrasar algumas horas), ou na hora em *Actions → Atualizar guias → Run workflow*:

1. Descobre o maior ID arquivado (`python3 fonte/arquivar.py --ultimo`).
2. Abre um Chrome sem tela, roda `fonte/coletar.js` e coleta **só os IDs seguintes**. Nada do que já existe é reprocessado. IDs que faltam no meio da sequência são testados de novo, caso tenham sido publicados depois.
3. Se houver guias novos: gera as fichas, atualiza o índice, os temas e as páginas de apresentação, roda a verificação e faz o commit.
4. Se não houver, termina sem alterar nada.

Se o site bloquear o navegador automático ou mudar de layout, o fluxo falha com mensagem clara e o GitHub avisa por e-mail. Nesse caso use a atualização manual.

## Atualização manual

Resumo (detalhes em [ATUALIZAR.md](ATUALIZAR.md)):

```bash
# 1. No Chrome, abra qualquer guia (https://guias.avoraai.io/<id>/obrigado),
#    cole o conteúdo de fonte/coletar.js no Console (F12) e aguarde o .json baixar.
# 2. Importe:
cd fonte
python3 -I arquivar.py --importar ~/Downloads/avora-coleta-AAAA-MM-DD.json
# 3. Verifique (deve terminar com "diferentes: 0") e publique:
python3 -I arquivar.py --teste
cd .. && git add -A && git commit -m "Adiciona novos guias" && git push
```

Comandos úteis em `fonte/`:

- `python3 -I arquivar.py --ultimo`: maior ID já arquivado (de onde a próxima coleta parte).
- `python3 -I arquivar.py --teste`: regera as fichas e compara com as existentes.
- `python3 -I gerar_indice.py`: regera só o `index.html` (use depois de ajustar `data/temas.json`).

## Como funciona

- `coletar.js` busca `https://guias.avoraai.io/<id>/obrigado` (guia completo) e `/<id>` (apresentação) a partir do ID seguinte ao último, e para após 3 IDs inexistentes.
- `arquivar.py --importar` grava `data/raw_<id>.json`, atualiza `registry.json`, `data/landing_pages.json` e `data/temas.json`, escreve as fichas e regera o índice.
- Os temas dos guias novos são sugeridos por palavras-chave (função `classificar` em `arquivar.py`); ajuste à mão em `fonte/data/temas.json` se quiser.
- `ci_coletar.js` roda o `coletar.js` no GitHub Actions usando Playwright.
- Os scripts `build.py`, `make_pkg.py`, `portfolio.py` e `rebrand.py` são do fluxo antigo e ficam só por histórico.

Requisitos: Python 3 (somente biblioteca padrão) para importar e gerar; Chrome para a coleta manual.

## Uso

Índice com busca, filtro por tema, ordenação e paginação (50 por vez). Nas fichas, cada prompt tem botão **Copiar** com o texto completo.

## O que priorizar

O índice abre por **Mais relevantes** (potencial de renda + facilidade de aplicar + novidade). Filtros: 💰 Gera renda, ⚡ Prompts prontos, 🆕 Última semana. O resumo diário fica em [NOVIDADES.md](NOVIDADES.md).

## Site (Netlify ou Cloudflare Pages)

Sem build: *Build command* vazio e *Publish directory* `/` (raiz). Alternativa ao GitHub Pages (por exemplo, para manter o repositório privado); a cada atualização automática o site publica sozinho. `robots.txt`, `_headers` e a meta `noindex` pedem aos buscadores que não indexem.
