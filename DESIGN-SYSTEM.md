# Design System — Lucas Delfino (Dark Editorial Modern)

Arquivo central: `assets/theme.css` (tokens + componentes). Todas as fichas e o portfólio usam esse único CSS.

## Identidade
| Token | HEX | Uso |
|---|---|---|
| --color-background | #0F0F1A | fundo |
| --color-primary | #7C3AED | destaque principal, botões, passos |
| --color-secondary | #A78BFA | links, títulos de apoio |
| --color-primary-dark | #5B21B6 | hover do botão primário |
| --color-accent | #22D3EE | ciano: detalhes, indicadores, códigos de guia |
| --color-text-primary | #FFFFFF | títulos |
| --color-light | #F8F8FB | texto corrido |
| --color-text-secondary | #94A3B8 | texto secundário |

Funcionais (derivadas, não são identidade): superfície #171725, superfície elevada #202033, borda #2C2C45, aviso #E5B567 (semântico: avisos e downloads).
O verde provisório #4CC2A8 foi removido; não existia verde semântico.

## Tipografia
Poppins 400/500/600/700, local em `assets/fonts/` (licença SIL OFL 1.1, `OFL-Poppins.txt`), via `@font-face`, com fallback de sistema. Nenhuma dependência externa.

## Contraste (WCAG)
Texto secundário/fundo 7,4:1 · branco/botão roxo 5,7:1 · lilás/fundo 7,0:1 · ciano/superfície 9,8:1 · âmbar/superfície 9,4:1 (todos ≥ AA).

## Estados
Foco visível (contorno ciano), hover discreto, área de toque ≥ 44 px nos controles do visualizador, `prefers-reduced-motion` respeitado, tabelas com rolagem horizontal no celular.

## Regerar
As fichas novas já saem com o `theme.css` (`fonte/arquivar.py`) e o `index.html` vem de `fonte/gerar_indice.py`. Ver `ATUALIZAR.md`. (`make_pkg.py`, `rebrand.py` e `portfolio.py` são do fluxo antigo.)
