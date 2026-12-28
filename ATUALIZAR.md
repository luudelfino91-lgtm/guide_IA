# Como atualizar o arquivo com guias novos

> Visão geral do projeto e atualização automática diária: ver [README.md](README.md).

Os guias novos da Avora AI saem em sequência (…, j99, **k10**, k11, …). O arquivo guarda cada guia em `fichas/<id>.html`
e o `index.html` é o portfólio com busca. Atualizar = coletar o que saiu depois do último ID e regerar. São 4 passos.

<!--ESTADO-->
> **Estado em 28/12/2026:** o arquivo tem **1977 guias; o maior ID é `v96`**. A próxima coleta parte de `v96` (já gravado em `coletar.js`).
<!--/ESTADO-->

## O que você precisa
- Chrome (qualquer perfil; **não precisa estar logado** em nada) e Python 3 (só biblioteca padrão).
- O repositório clonado.

## Passo 1 — descobrir até onde o site vai (opcional, 30 s)
O `coletar.js` já descobre sozinho o fim da série. Se quiser conferir à mão, abra `https://guias.avoraai.io/<id>/obrigado`
(ex.: `k74`): página que existe mostra o guia; ID inexistente dá 404. A página `https://guias.avoraai.io/<id>` (sem `/obrigado`)
é só a apresentação — o **conteúdo completo** do guia está em `/<id>/obrigado`.

## Passo 2 — coletar no navegador
1. Abra no Chrome qualquer guia, por exemplo `https://guias.avoraai.io/k44/obrigado` (precisa ser desse site).
2. Abra o Console (F12 → aba **Console**).
3. Abra `fonte/coletar.js` e copie **o arquivo inteiro**, cole no Console e aperte Enter. (Se o Chrome avisar sobre colar, digite `permitir colagem` e repita.)
4. Espere a mensagem `PRONTO: N guias (…)`. O Chrome baixa `avora-coleta-AAAA-MM-DD.json` (~1 MB). Leva cerca de 1 minuto.

**Você não precisa informar de onde partir:** o `ULTIMO_ARQUIVADO` do `coletar.js` é reescrito automaticamente pelo `arquivar.py --importar` com o maior ID arquivado (confira com `python3 -I arquivar.py --ultimo`). Para forçar outro ponto, defina `window.__DESDE = 'k50'` no Console antes de colar o script.

O script testa o ID seguinte ao último arquivado (o `ESTADO` acima mostra qual é), depois o próximo, e passa sozinho para a letra seguinte (`x99` → `y10`); para quando encontra 3 IDs seguidos inexistentes.
Ele extrai o texto exatamente como aparece na tela, com o CSS do site (foi validado contra o `raw_j13.json` existente: texto, links, `ig` e `utm` idênticos).

## Passo 3 — importar no repositório
```
cd fonte
python3 -I arquivar.py --importar ~/Downloads/avora-coleta-AAAA-MM-DD.json
```
Isso, em um comando:
- grava `fonte/data/raw_<id>.json` de cada guia novo (texto integral, links, `ig`, `utm`, data de arquivo);
- atualiza `fonte/registry.json`, `fonte/data/landing_pages.json` e `fonte/data/temas.json`;
- escreve `fichas/<id>.html` (arquivo fiel, no design system oficial: usa `assets/theme.css`);
- atualiza `paginas-de-apresentacao.md`;
- **regera o `index.html`** (portfólio com busca e filtros por tema).

Os **temas** dos guias novos são sugeridos por palavras-chave (`classificar()` em `arquivar.py`). Confira `fonte/data/temas.json`
e ajuste à mão o que ficar torto; depois rode `python3 -I gerar_indice.py` para refletir no índice.

## Passo 4 — conferir e publicar
```
python3 -I arquivar.py --teste        # tem que terminar com "diferentes: 0"
cd .. && git status                    # fichas/ novas, index.html, registry.json, temas.json, data/raw_*.json
git add -A && git commit -m "Adiciona novos guias" && git push
```
Abra `index.html` no navegador e busque por um guia novo (ex.: `GTA 6`, `k44`). Se o site estiver no GitHub Pages, a atualização aparece em 1–2 minutos.

## Arquivos de `fonte/`
| Arquivo | Para quê |
|---|---|
| `coletar.js` | Roda no Chrome; baixa o `.json` com os guias novos. |
| `arquivar.py` | `--importar` (passo 3), `--teste` (verificação) ou `<id>…` (regerar fichas). |
| `gerar_indice.py` | Regera `index.html` a partir de fichas + registry + temas + landing. |
| `portfolio_tpl.html` | Modelo do índice (busca, filtros, visualizador). |
| `registry.json` | `id → [título, link]` de todos os guias. |
| `data/raw_<id>.json` | Texto integral e links de cada guia (fonte da ficha). |
| `data/landing_pages.json`, `temas.json` | Texto da página de apresentação e temas, usados pela busca. |
| `build.py`, `make_pkg.py`, `portfolio.py`, `rebrand.py` | **Legado** da primeira geração (resumos a10–a57/e10–e99 e pacote). Mantidos por histórico; para guias novos use só o fluxo acima. |

## Armadilhas conhecidas (por que isto está documentado)
- **Não dá para coletar pelo servidor/terminal.** O ambiente do Claude e o `curl` não alcançam `guias.avoraai.io` (domínio fora da lista permitida),
  e a ferramenta de leitura web devolve só resumo/título, não o texto fiel. Por isso a coleta roda **no seu Chrome**.
- Cole o `coletar.js` **na aba de um guia do próprio site**; em outro domínio o navegador bloqueia as buscas (CORS).
- O Console do navegador devolve ao Claude só ~1,5 KB por chamada; por isso o arquivo é baixado inteiro e entregue como anexo, em vez de ser copiado por mensagens.
- URLs de e-mail/Instagram com `?mcp_token=` são pessoais: não são necessárias (o conteúdo sai sem token) e não devem ir para o repositório.
- A ficha usa `utm` e `ig` só como metadado de origem; nenhum rastreador é incluído nas fichas.

## Comandos extras (fichas e prompts)

- `python3 -I fonte/arquivar.py --todas` regera todas as fichas a partir de `fonte/data/raw_*.json` (as 137 antigas, sem raw, não são alteradas).
- `python3 -I fonte/arquivar.py --codigos <coleta.json>` grava em cada raw os prompts exatos (campo `codigos`), usados pelo botão **Copiar**. Para gerar esse JSON, rode `coletar.js` no navegador com `window.__SO_CODIGOS = true`.
- Guias novos já trazem `codigos` automaticamente (a coleta diária inclui).
- Depois de qualquer um deles: `python3 -I fonte/arquivar.py --teste && python3 -I fonte/gerar_indice.py`.

## Relevância e novidades

- `fonte/relevancia.py` dá a cada guia uma nota 0-100: **dinheiro** (0-45, palavras de venda/cliente/renda), **aplicabilidade** (0-35, prompts prontos, passos, links) e **novidade** (0-20, cai pela metade a cada 10 dias). Ajuste pesos e palavras nesse arquivo.
- `gerar_indice.py` aplica a nota no índice (ordem padrão "Mais relevantes", selos 💰 ⚡ 🆕, filtros e "Destaques da semana") e gera `NOVIDADES.md` com o top 10 de cada dia.
- É tudo automático: a coleta diária (06:17 e 18:17 de Brasília) importa os guias novos e regenera índice e `NOVIDADES.md`.
- A nota é uma heurística por palavras-chave, não uma análise do conteúdo: serve para priorizar a leitura.
