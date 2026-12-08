"""Pontuação de relevância dos guias (0-100) = dinheiro (0-45) + aplicabilidade (0-35) + novidade (0-20).
Heurística por palavras-chave e estrutura da ficha; ajuste os pesos aqui."""
import math, re, unicodedata

def norm(s):
    return unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()

# (regex, peso): sinais de que o guia leva a dinheiro de verdade (vender, cobrar, cliente, recorrência)
DINHEIRO = [
    (r'ganhar dinheiro|ganhe dinheiro|renda extra|faturar|faturamento|monetiz|lucro|lucrar|us\$|r\$ ?\d', 3),
    (r'vender|vendas?\b|cobrar|cobre\b|clientes?\b|leads?\b|freelanc|afiliad|infoproduto|produto digital|saas\b|mensalidade|recorrente|agencia|consultoria|prestador', 2),
    (r'servico|orcamento|proposta|trafego pago|anuncios?|ads\b|e-commerce|loja|imobiliaria|negocio|empresa|assinatura|nicho|seo\b|marketing', 1),
]
APLICAR = [r'passo a passo|em \d+ minutos|copie e cole|cole no|cole o|template|modelo pronto|checklist|do zero|monte |crie |automatize']

def pontuar(titulo, plain, n_codigos, n_secoes, n_links):
    t, b = norm(titulo), norm(plain[:7000])
    din = 0.0
    for rx, w in DINHEIRO:
        din += w * 3 * min(len(re.findall(rx, t)), 2)                       # título pesa mais
        for m in set(re.findall(rx, b)):                                     # cada termo distinto conta; repetir não infla
            din += w * min(len(re.findall(re.escape(m) if isinstance(m, str) and m else rx, b)), 3) * 0.5
    din = min(45.0, din * 1.4)
    apl = min(20, 4 * n_codigos) + min(5, n_secoes) + min(5, n_links) + (5 if any(re.search(r, t + ' ' + b[:1500]) for r in APLICAR) else 0)
    return round(din, 1), min(35, apl)

def novidade(dias):
    return round(20 * 0.5 ** (max(dias, 0) / 10.0), 1)     # metade a cada 10 dias
