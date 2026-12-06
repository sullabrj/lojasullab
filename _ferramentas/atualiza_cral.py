#!/usr/bin/env python3
"""Atualiza os preços CRAL do site pelo custo do portal B2B da CRAL (06/12/2026, pedido do Eduardo:
"o mesmo que fazemos pela PTAX da Biolog, para os itens da CRAL").

Fonte do custo: exportação do portal (cral.clictecnologia.com.br, login DIAGSUL) em CSV
  codigo;descricao;preco_custo_rs;estoque   (ex.: ~/Claude/Base_Fornecedores/CRAL_catalogo_portal_AAAA-MM-DD.csv)
  O preço do portal vale para a maior embalagem da descrição (CX/...); FATOR converte para a unidade vendida no site.

Regra (a mesma da planilha Preço Único de 20/10/2026, "demais produtos"):
  piso  = custo ÷ (1 − Simples 10,4% − cartão 1x 4,98% − lucro líquido mínimo 25%)   (≈ custo × 1,677)
  preço = MAIOR entre o piso e o preço atual  → só sobe, e só onde a margem ficou abaixo do mínimo.
  Arredondamento: centavos (como os demais preços CRAL do site).
Fora da regra: PRECO_FIXO (decisão do Eduardo item a item, ex.: centrífugas) e itens sem custo no portal.
Gatilho: só muda preço que variar 1% ou mais (evita trocar centavos).
Saída: data/precos.json, páginas, feed e catálogo (mesma troca do atualiza_biolog.py) + data/cral_custos.json.
Uso: python3 _ferramentas/atualiza_cral.py CSV_DO_PORTAL [--dry] [--csv saida.csv]
"""
import csv
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dados_site as ds  # noqa: E402
from atualiza_biolog import trocar  # noqa: E402  (mesma troca de preço em páginas/feed/precos.json)

SIMPLES, CARTAO, MARGEM_MIN = 0.104, 0.0498, 0.25
DIVISOR = 1 - SIMPLES - CARTAO - MARGEM_MIN
LIMITE = 0.01
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'

# unidades vendidas no site por unidade de preço do portal (só onde a embalagem difere)
FATOR = {
    '18286-10': 10, '18288-10': 10,      # portal PT/10, site pacote c/ 100
    'CLT50SM': 0.1,                      # portal CX/1000, site pacote c/ 100
    'CLT80SNM': 0.2, 'CLT80ES-RGM': 0.2, 'CITO3': 0.2,   # portal CX/500 (PT/500), site c/ 100
    'CLT24H2LT': 1 / 40,                 # portal CX/40, site unidade
    '18248A': 1 / 20, '18142E': 1 / 20,  # portal CX/200, site pacote c/ 10
    '181401': 1 / 40,                    # portal CX/200, site pacote c/ 5
}
# preço decidido pelo Eduardo, fora da regra (preencher com o OK dele)
# centrífugas: proposta de 06/12/2026 (50% sobre o custo do portal de 03/12), aguardando o OK do Eduardo
PRECO_FIXO = {'CT-10000': 1390.00, 'CT-6000': 1089.00, 'CT-4000Y': 2429.00, 'CT-4000Y12': 2490.00,
              'CT-12000': 6439.00, 'CT-12000-220V': 6439.00}


def num(s):
    return float(s.replace('R$', '').strip().replace('.', '').replace(',', '.') or 0)


def main():
    arq = sys.argv[1]
    dry = '--dry' in sys.argv
    custo = {}
    for r in csv.DictReader(open(arq, encoding='utf-8-sig'), delimiter=';'):
        custo[r['codigo'].strip()] = (num(r['preco_custo_rs']), r['estoque'], r['descricao'])
    cat = {x['c']: x for x in ds.ler_catalogo() if 'cral' in x.get('m', '').lower()}
    PRE = ds.ler_precos()
    linhas, OLD, NEW, base = [], {}, {}, {}
    for c, x in cat.items():
        atual = PRE.get(c, [None])[0]
        if not atual:
            continue
        if c in PRECO_FIXO:
            novo, obs = PRECO_FIXO[c], 'preço decidido pelo Eduardo (centrífuga)'
            cu = round(custo[c][0], 4) if c in custo and custo[c][0] > 0 else None
        elif c not in custo or custo[c][0] <= 0:
            linhas.append([c, x['n'], '', atual, atual, '', 'sem custo no portal: mantido'])
            continue
        else:
            cu = round(custo[c][0] * FATOR.get(c, 1), 4)
            piso = round(cu / DIVISOR, 2)
            novo = max(piso, atual)
            obs = 'sobe ao piso' if novo > atual else 'mantido (margem ok)'
            base[c] = {'custo_portal': custo[c][0], 'fator': FATOR.get(c, 1), 'custo_unid': cu}
        if abs(novo / atual - 1) < LIMITE:
            novo = atual
            obs = 'mantido (margem ok)' if 'piso' in obs else obs
        if novo != atual:
            OLD[c], NEW[c] = atual, round(novo, 2)
        ml = (1 - SIMPLES - CARTAO - cu / novo) if cu else None
        linhas.append([c, x['n'], cu, atual, round(novo, 2), ml, obs])
    if '--csv' in sys.argv:
        with open(sys.argv[sys.argv.index('--csv') + 1], 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh, delimiter=';')
            w.writerow(['codigo', 'produto', 'custo_unid_site', 'preco_atual', 'preco_novo', 'margem_liq_cartao', 'obs'])
            w.writerows(linhas)
    print(f'{len(NEW)} preço(s) CRAL mudam')
    if dry:
        return
    if NEW:
        trocar(OLD, NEW)
    json.dump({'atualizado_em': dt.datetime.now().strftime('%Y-%m-%d %H:%M'), 'fonte': os.path.basename(arq),
               'regra': 'max(preço atual, custo/%.4f)' % DIVISOR, 'custos': base},
              open(R + 'data/cral_custos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
