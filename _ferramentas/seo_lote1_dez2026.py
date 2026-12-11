#!/usr/bin/env python3
"""Lote 1 de SEO (aprovado pelo dono em 10/12/2026, base: auditoria de 10/12/2026). Idempotente.
  python3 _ferramentas/seo_lote1_dez2026.py [--dry]

Só mexe em cabeçalho e marcação — não muda preço, URL, H1 de produto nem texto visível além do pedido (H1 da home).
Este script é chamado no fim de seo_paginas.py (que o conversao_paginas.py já chama), de seo_pacote_dez2026.py e de miniaturas.py,
para que nenhum gerador desfaça o que ele fez. No fim dele roda o seo_lote2_dez2026.py (lote 2).

  1. Títulos de /p/ (só páginas indexáveis): <title> e og:title dos produtos com mais de 65 letras ou cortados no meio
     ("frasco c/ Newprov") são refeitos a partir do H1 no formato "Produto + medida/embalagem + marca | SULLAB", com no
     máximo 65 letras, sem cortar palavra, sem "c/" solto e sem repetir título de outra página indexável (se repetir, o
     candidato seguinte da escada é usado). Tubos Vacuette ganham "de coleta a vácuo", meios de cultura Biolog/Newprov
     ganham "Meio de cultura" quando cabem. A lista MANUAL traz os poucos títulos escritos à mão (equipamentos).
     Página que já está bem (<= 65 e sem corte) não é tocada: rodar de novo não muda nada.
  2. Palavra-chave e região nas páginas mais vistas (TEXTOS2): home (title, description e H1 id="provaH1"), categorias
     testes-rapidos, tubos-a-vacuo, meios-de-cultura, marcas Newprov e Vacuette e os produtos sangue de carneiro, plasma de
     coelho e ágar sangue de carneiro. Nos produtos a descrição mantém "nome: R$ X" (o robô de preços Biolog acha o "R$ X"):
     o preço é lido da descrição atual, nunca digitado aqui.
  3. Foto principal do produto: o <div class="ph" id="ph" style="background-image:..."> vira o mesmo div com um <img> de
     verdade dentro (alt = nome do produto, width/height reais, fetchpriority="high", sem lazy), no mesmo tamanho e com
     object-fit:contain. O CSS do <img> vai inline na página (junto da regra .ph). O zoom da foto (pm.js) e as miniaturas
     das 8 páginas com galeria passam a trocar o src do <img>.
  4. Dados estruturados: Offer sem preço sai do Product (não se inventa preço; a página mostra "sob consulta"); produto sem
     Offer e sem preço visível fica sem Offer; og:image e Product.image em SVG embutido ou em ebram.com viram a foto local
     do produto (se existir no catálogo) ou a og padrão do site.
"""
import collections
import glob
import html
import json
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SITE = 'https://lojasullabrj.com.br'
OG_PADRAO = SITE + '/og-sullab.png'
SUF = ' | SULLAB'
MAX_TITULO = 65
MAX_BASE = MAX_TITULO - len(SUF)
DRY = '--dry' in sys.argv
PM_JS_V = 10   # versão do pm.js (zoom lê o <img>); sobe o ?v= das páginas para o Cloudflare/navegador pegarem o novo

# ---------------------------------------------------------------------------------------------------- textos à mão
HOME_TITLE = 'Insumos para laboratório no RJ: testes rápidos e tubos | SULLAB'
HOME_DESC = ('Insumos para laboratórios clínicos e veterinários: testes rápidos, tubos a vácuo e meios de cultura. '
             'Despacho de Barra Mansa, RJ, com NF-e para todo o Brasil.')
HOME_H1 = 'Insumos para laboratório: testes rápidos, tubos a vácuo e meios de cultura'
HOME_H1_ANTIGO = '40 anos abastecendo laboratórios e hospitais'
HOME_SUB = ('<p class="provaSub" style="margin:0 0 8px;font-size:13px;line-height:1.35;color:#33445a">'
            '40 anos abastecendo laboratórios e hospitais, de Barra Mansa (RJ) para todo o Brasil.</p>')

# arquivo -> (title, description). Nos produtos a descrição é um molde: {pre} = "nome: R$ X." lido da descrição atual.
TEXTOS2 = {
    'categoria/testes-rapidos.html': (
        'Teste rápido HIV, dengue, COVID-19 e hepatite B | SULLAB',
        'Testes rápidos para laboratório: HIV, dengue, COVID-19, sífilis, hepatite B e VSR, com preço no site. '
        'Enviamos de Barra Mansa, RJ, para todo o Brasil, com NF-e.'),
    'categoria/tubos-a-vacuo.html': (
        'Tubo de coleta a vácuo e agulhas Vacuette | SULLAB',
        'Tubos de coleta a vácuo Vacuette (EDTA, soro com gel, citrato, glicose, heparina) e agulhas para coleta de sangue. '
        'Enviamos do RJ para todo o Brasil, com NF-e.'),
    'categoria/meios-de-cultura.html': (
        'Meios de cultura em placas, tubos e pó para laboratório | SULLAB',
        'Meios de cultura prontos (placas e tubos) e em pó, Newprov e Biolog, para microbiologia clínica. '
        'Enviamos de Barra Mansa, RJ, para todo o Brasil, com NF-e.'),
    'marca/newprov.html': (
        'Newprov: meios de cultura prontos e microbiologia | SULLAB',
        'Meios de cultura Newprov em placas e tubos, sangue de carneiro, corantes e insumos de microbiologia. '
        'Enviamos do RJ para todo o Brasil, com NF-e.'),
    'marca/vacuette.html': (
        'Vacuette: tubos de coleta a vácuo e agulhas | SULLAB',
        'Tubos de coleta a vácuo e agulhas Vacuette para laboratório, com preço no site. '
        'Enviamos de Barra Mansa, RJ, para todo o Brasil, com NF-e.'),
    'p/sangue-de-carneiro-desfibrinado-frasco-c-50-ml-pa158.html': (
        'Sangue de carneiro desfibrinado 50 mL Newprov | SULLAB',
        ('{pre} Para preparo de meios de cultura com sangue. Despacho do RJ com NF-e para todo o Brasil.',
         '{pre} Para meios de cultura com sangue. Despacho do RJ com NF-e para todo o Brasil.',
         '{pre} Do RJ para todo o Brasil, com NF-e.')),
    'p/plasma-de-coelho-liofilizado-frasco-c-3-ml-apos-reconstituicao-pa231.html': (
        'Plasma de coelho liofilizado 3 mL Newprov | SULLAB',
        ('{pre} Para a prova de coagulase. Despacho do RJ com NF-e para todo o Brasil.',
         '{pre} Para a prova de coagulase. Do RJ para todo o Brasil, com NF-e.',
         '{pre} Do RJ para todo o Brasil, com NF-e.')),
}
AGAR_SANGUE = ('pa27', 'pa28', 'pa29', 'pa30', 'pa31', 'pa32')   # ágar sangue de carneiro em placas (título já tem a palavra-chave)
FIM_AGAR = ('Despacho do RJ com NF-e para todo o Brasil.', 'Do RJ para todo o Brasil, com NF-e.')

# títulos escritos à mão onde a escada automática não resolve bem (equipamentos, kits, itens com H1 longo ou torto);
# arquivo -> título sem " | SULLAB" (até 56 letras). Se um título daqui deixar de caber ou repetir, o script avisa.
MANUAL = {
    'p/analisador-automatico-de-bioquimica-ehc-120-equip-bio-ehc120.html': 'Analisador de bioquímica EHC-120 130 testes/h Equip Bio',
    'p/analisador-automatico-de-bioquimica-exc-200-zybio-exc200.html': 'Analisador de bioquímica EXC 200 240 testes/h Zybio',
    'p/analisador-automatico-de-bioquimica-exc-400-zybio-exc400.html': 'Analisador de bioquímica EXC 400 400 testes/h Zybio',
    'p/analisador-de-hematologia-veterinario-z4-vet-4-diff-zybio-z4vet.html': 'Analisador de hematologia veterinário Z4 VET Zybio',
    'p/analisador-eletrolitico-xi-921-equip-ion-xi921.html': 'Analisador eletrolítico XI-921 Equip Ion',
    'p/analisador-hematologico-exz-6000-carregador-automatico-zybio-exz6000.html': 'Analisador hematológico EXZ 6000 Zybio',
    'p/analisador-hematologico-z50-5-partes-zybio-z50.html': 'Analisador hematológico Z50 5 partes Zybio',
    'p/centrifuga-de-bancada-ct-4000-4000-rpm-24-tubos-de-10-a-15-ml-220-v-ct-4000-220v.html': 'Centrífuga de bancada CT-4000 24 tubos 220 V CRAL',
    'p/centrifuga-de-bancada-ct-4000y-4000-rpm-8-tubos-de-10-a-15-ml-bivolt-ct-4000y.html': 'Centrífuga de bancada CT-4000Y 8 tubos bivolt CRAL',
    'p/centrifuga-de-bancada-ct-4000y12-4000-rpm-12-tubos-de-10-a-15-ml-bivolt-ct-4000y12.html': 'Centrífuga de bancada CT-4000Y12 12 tubos CRAL',
    'p/centrifuga-para-microhematocrito-ct-12000-12000-rpm-24-capilares-110-v-ct-12000.html': 'Centrífuga microhematócrito CT-12000 110 V CRAL',
    'p/centrifuga-para-microhematocrito-ct-12000-12000-rpm-24-capilares-220-v-ct-12000-220v.html': 'Centrífuga microhematócrito CT-12000 220 V CRAL',
    'p/microcentrifuga-ct-10000-10000-rpm-microtubos-de-02-a-20-ml-bivolt-ct-10000.html': 'Microcentrífuga CT-10000 10.000 rpm bivolt CRAL',
    'p/microcentrifuga-ct-6000-6000-rpm-microtubos-de-02-a-20-ml-bivolt-ct-6000.html': 'Microcentrífuga CT-6000 6.000 rpm bivolt CRAL',
    'p/microcentrifuga-digital-ct-16000-ate-13200-rpm-18-tubos-de-15-a-22-ml-110-v-ct-16000.html': 'Microcentrífuga digital CT-16000 110 V CRAL',
    'p/microcentrifuga-digital-ct-16000-ate-13200-rpm-18-tubos-de-15-a-22-ml-220-v-ct-16000-220v.html': 'Microcentrífuga digital CT-16000 220 V CRAL',
    'p/microscopio-biologico-binocular-acromatico-optica-finita-led-bivolt-micb-10.html': 'Microscópio biológico binocular acromático LED CRAL',
    'p/microscopio-biologico-binocular-planacromatico-com-contraste-de-fase-optica-finita-bivolt-micb-20.html': 'Microscópio planacromático com contraste de fase CRAL',
    'p/microscopio-biologico-binocular-planacromatico-optica-infinita-campo-22-mm-led-bivolt-micb200-inf.html': 'Microscópio binocular planacromático infinito 22 mm CRAL',
    'p/microscopio-biologico-binocular-planacromatico-optica-infinita-led-bivolt-micb100-inf.html': 'Microscópio binocular planacromático infinito LED CRAL',
    'p/microscopio-biologico-trinocular-planacromatico-optica-finita-led-bivolt-micbtri10.html': 'Microscópio trinocular planacromático óptica finita CRAL',
    'p/microscopio-biologico-trinocular-planacromatico-optica-infinita-led-bivolt-micbtri100-inf.html': 'Microscópio trinocular planacromático infinito CRAL',
    'p/microscopio-estereoscopio-binocular-lupa-20x-a-80x-led-bivolt-mibest.html': 'Microscópio estereoscópio binocular lupa 20X a 80X CRAL',
    'p/compressa-de-gaze-nao-esteril-7-5x7-5cm-11-fios-clean-economic-cln-742.html': 'Compressa de gaze não estéril 11 fios Clean Economic',
    'p/compressa-de-gaze-nao-esteril-7-5x7-5cm-11-fios-clean-master-cln-17.html': 'Compressa de gaze não estéril 11 fios Clean Master',
    'p/compressa-de-gaze-nao-esteril-7-5x7-5cm-13-fios-clean-economic-743.html': 'Compressa de gaze não estéril 13 fios Clean Economic',
    'p/compressa-de-gaze-nao-esteril-7-5x7-5cm-13-fios-clean-master-18.html': 'Compressa de gaze não estéril 13 fios Clean Master',
    'p/compressa-de-gaze-nao-esteril-7-5x7-5cm-9-fios-clean-economic-cln-741.html': 'Compressa de gaze não estéril 9 fios Clean Economic',
    'p/compressa-de-gaze-nao-esteril-7-5x7-5cm-9-fios-clean-master-16.html': 'Compressa de gaze não estéril 9 fios Clean Master',
    'p/garrote-descartavel-para-flebotomia-tiras-com-comprimento-de-36-cm-caixa-com-25-tiras-destacaveis-grl36.html': 'Garrote descartável flebotomia 36 cm c/ 25 tiras CRAL',
    'p/hdl-colesterol-ultra-sensivel-r1-610-ml-r2-210-ml-pad-11-ml-3026.html': 'HDL colesterol ultra-sensível 6×10 mL + 2×10 mL Ebram',
    'p/seringa-para-gasometria-2-5-ml-heparina-de-litio-luer-lock-sem-agulha-neolab-sg25sa-1.html': 'Seringa gasometria 2,5 mL heparina de lítio Neolab',
    'p/suplemento-crescimento-legionella-bcye-ii-agar-cye-10-frascos-200287.html': 'Suplemento Crescimento Legionella BCYE II 10 un Biolog',
    'p/suplemento-enriquecimento-listeria-aloa-05-frascos-205000.html': 'Suplemento Enriquecimento Listeria ALOA 5 un Biolog',
    'p/suplemento-enriquecimento-listeria-aloa-10-frascos-205010.html': 'Suplemento Enriquecimento Listeria ALOA 10 un Biolog',
    'p/tubo-heparina-de-litio-com-gel-separador-3-5-ml-1375-rack-c-50-un-454083.html': 'Tubo a vácuo heparina de lítio com gel 3,5 mL Vacuette',
    'p/tubo-soro-com-gel-separador-3-5-ml-1375-rack-c-50-un-454071.html': 'Tubo a vácuo soro com gel separador 3,5 mL Vacuette',
    'p/ea-36-frasco-c-500-ml-conjunto-de-coloracao-papanicolau-pa195.html': 'Ea 36 coloração papanicolau 500 mL Newprov',
    'p/orange-g6-frasco-c-500-ml-conjunto-de-coloracao-papanicolau-pa222.html': 'Orange G6 coloração papanicolau 500 mL Newprov',
    'p/meio-amies-ver-meio-transporte-amies-com-e-sem-carvao-500grs-200292.html': 'Meio de transporte Amies com e sem carvão 500 g Biolog',
    'p/caldo-enriquecimento-listeria-tamponado-base-leb-500grs-200362.html': 'Caldo Listeria Tamponado Base (LEB) 500 g Biolog',
    'p/tubo-heparina-sodica-para-analise-de-tracos-6-ml-13100-rack-c-50-un-456080.html': 'Tubo a vácuo heparina sódica traços 6 mL Vacuette',
}

# ---------------------------------------------------------------------------------------------------- utilitários


def le(f):
    return open(R + f, encoding='utf-8').read()


def grava(f, t, o):
    if t != o and not DRY:
        open(R + f, 'w', encoding='utf-8').write(t)
    return t != o


def esc(s):
    return html.escape(s, quote=True)


def meta_set(t, attr, nome, valor):
    return re.sub(r'(<meta ' + attr + '="' + re.escape(nome) + r'" content=")[^"]*(")', lambda m: m.group(1) + esc(valor) + m.group(2), t, count=1)


def meta_get(t, attr, nome):
    m = re.search(r'<meta ' + attr + '="' + re.escape(nome) + r'" content="([^"]*)"', t)
    return html.unescape(m.group(1)) if m else None


def titulo_de(t):
    m = re.search(r'<title>(.*?)</title>', t, re.S)
    return html.unescape(m.group(1).strip()) if m else ''


def h1_de(t):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
    return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else ''


def indexavel(t):
    return bool(re.search(r'<meta name="robots" content="index', t))


def canonico(t):
    m = re.search(r'<link rel="canonical" href="([^"]*)"', t)
    return m.group(1) if m else None


def ld_produto(t):
    """(json, match do bloco) do Product; json None se não houver."""
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try:
            j = json.loads(m.group(1))
        except ValueError:
            continue
        if isinstance(j, dict) and j.get('@type') == 'Product':
            return j, m
    return None, None


def dump_ld(j, original):
    """Grava o JSON no mesmo estilo do bloco original (com espaço depois de , e : ou compacto)."""
    if '", "' in original or '": ' in original:
        return json.dumps(j, ensure_ascii=False)
    return json.dumps(j, ensure_ascii=False, separators=(',', ':'))


def poe_titulo(t, titulo):
    t = re.sub(r'<title>.*?</title>', lambda m: '<title>' + html.escape(titulo, quote=False) + '</title>', t, count=1, flags=re.S)
    return meta_set(t, 'property', 'og:title', titulo)


def poe_desc(t, desc):
    t = meta_set(t, 'name', 'description', desc)
    if meta_get(t, 'property', 'og:description') is not None:
        t = meta_set(t, 'property', 'og:description', desc)
    return t


# ---------------------------------------------------------------------------------------------------- 1. títulos
PARADA = {'c/', 'com', 'de', 'da', 'do', 'das', 'dos', 'e', 'para', 'p/', 'em', 'a', 'o', 'x', '+', '-', '–', '—', 'por', 'tipo',
          'sem', 'ou', 'até', 'no', 'na', 'ao', 'à', 'ø', 'nº', '&', '/'}
UNIDADE = re.compile(r'^(?:mL|ml|L|l|g|kg|mg|µL|µl|grs?|un|unids?\.?|unidades|rpm|mm|cm|m|mcg|%|discos?|placas?|biplacas|triplacas|'
                     r'tubos?|testes?|testes/h|frascos?|suportes?|tiras?|swabs?|fios|dúzia|peça|V|W|G|rolos?|diff)$', re.I)
NUMERO = re.compile(r'^\d[\d.,]*(?:[x×]\d[\d.,]*)*(?: ?(?:mL|ml|L|g|kg|mg|µL|mm|cm|m|mcg|grs|G|V|%|rpm|testes/h))?$')
EMBAL = {'caixa', 'pacote', 'pct', 'frasco', 'frascos', 'rack', 'rolo', 'kit', 'sachê', 'dúzia', 'c/', 'com', 'peça', 'cartela',
         'embalagem'}
COLA = [r'de esgotamento total', r'borossilicato 3\.3', r'classe A', r'\d+ fios', r'boca (?:estreita|larga)', r'forma (?:alta|baixa)', r'fundo (?:redondo|chato)',
        r'haste (?:curta|longa)', r'saída \w+', r'gargalo \w+', r'tampa de rosca', r'GL \d+', r'Ø ?\d[\d.,]* ?mm', r'\d[\d.,]* ?(?:mL|µL|rpm|testes/h|mm|cm)\b',
        r'\([^)]*\)']
# encurtamentos que não perdem informação, aplicados em ordem (cada degrau mantém os anteriores) só até o título caber
ESCADA = [
    [(r' ?\([^)]*\)', '')],
    [(r'^Disco de antibiograma ', 'Disco antibiograma '), (r'\b[a-z]{2,4}-(\d+)mcg\b', r'\1 mcg'), (r'\bcom (\d)', r'c/ \1'), (r'\bfrasco c/ (\d)', r'c/ \1'),
     (r'borossilicato 3\.3', 'borossilicato')],
    [(r'\b(?:graduado|incolor)\b ?', ''), (r' ?\bcom (?:rolha|tampa|base|garra|orla|saída)\b[^0-9]*?(?=\d|borossilicato|$)', ' ')],
    [(r' de vidro(?= )', ''), (r'borossilicato ?', '')],
]
# "Meio de cultura" na frente do nome (palavra que o laboratório busca) só em categorias de meio
MEIO = re.compile(r'^(agar|ágar|caldo|meio)\b', re.I)


def tokens(s):
    for p in COLA:
        s = re.sub(p, lambda m: m.group(0).replace(' ', '\x00'), s)
    return [x.replace('\x00', ' ') for x in s.split()]


def eh_medida(tk):
    return tk.lower() in EMBAL or bool(NUMERO.match(tk)) or bool(UNIDADE.match(tk)) or bool(re.match(r'^\(\d+ ?un\)$', tk)) \



def separa_medida(tk):
    """Últimos tokens que formam a medida/embalagem (ex.: '250 mL', 'caixa c/ 10 placas 90x15 mm')."""
    i = len(tk)
    while i > 1 and len(tk) - i < 7 and eh_medida(tk[i - 1]):
        x = tk[i - 1]
        if re.match(r'^\d+$', x) and not ((i < len(tk) and UNIDADE.match(tk[i])) or (i >= 2 and tk[i - 2].lower() in ('c/', 'com'))):
            break   # número solto (código do produto, ex.: "newp 0048") não é medida
        i -= 1
    med = tk[i:]
    if not med or not (any(re.search(r'\d', x) for x in med) or med[-1].lower() in ('peça', 'dúzia')):
        return tk, []
    while med and med[0].lower() in ('com',) and len(med) > 1 and False:
        med = med[1:]
    return tk[:i], med


def limpa_fim(tk):
    while tk and (tk[-1].lower().strip(',;:') in PARADA or tk[-1] in (',', ';', ':')):
        tk = tk[:-1]
    if tk:
        tk[-1] = tk[-1].rstrip(',;:')
    return tk


def partes(nome, marca):
    """(cabeça em tokens, [fins]): cada fim é ' medida marca'; do mais completo (com embalagem) ao só medida e ao só marca."""
    tk = tokens(nome)
    cab, med = separa_medida(tk)
    variantes = [med]
    sem = list(med)
    while sem and sem[0].lower() in EMBAL:
        sem = sem[1:]
    if sem != med and sem:
        variantes.append(sem)
    so_med = [x for x in med if NUMERO.match(x) and ('x' in x or '×' in x or re.search(r'[a-zµ]', x))]   # 3,5 mL / 13×75 / 90x15 mm
    if so_med and so_med != sem:
        variantes.append(so_med)
    variantes.append([])
    fins = []
    for v in variantes:
        f = ((' ' + ' '.join(v)) if v else '') + ((' ' + marca) if marca else '')
        if f not in fins and len(' '.join(v)) <= 30:
            fins.append(f)
    return cab, fins


RX_DISCO = re.compile(r'^Disco de antibiograma (.+?)\s+(?:-\s*)?[a-z]{2,4}\s*-\s*(\d+)\s*mcg\b.*?(?:(\d+) discos)?$')


def candidatos_disco(h1, marca):
    """Disco de antibiograma: 'Disco antibiograma Ampicilina 10 mcg c/ 50 discos Cecon' (o nome do antibiótico nunca sai)."""
    m = RX_DISCO.match(h1)
    if not m:
        return []
    qtd = re.search(r'(\d+) discos', h1)
    q = f' c/ {qtd.group(1)} discos' if qtd else ''
    d, n = m.group(1), m.group(2)
    return [x for x in (f'Disco de antibiograma {d} {n} mcg{q} {marca}', f'Disco antibiograma {d} {n} mcg{q} {marca}',
                        f'Disco antibiograma {d} {n} mcg {marca}', f'Antibiograma {d} {n} mcg {marca}') if len(x) <= MAX_BASE]


def candidatos(h1, marca, cat, codigo=''):
    """Escada de títulos (sem o sufixo), do mais completo ao mais curto. Todos têm marca e medida e no máximo MAX_BASE letras."""
    nome = re.sub(r'\s+[—–]\s+', ' ', h1)
    nome = re.sub(r'\s+-\s+(?=\d)', ' ', nome)
    nome = re.sub(r',\s*' + re.escape(marca) + r'$', '', nome) if marca else nome
    if marca and nome.endswith(' ' + marca):
        nome = nome[:-len(marca)].strip()

    def prefixo(c):
        if cat == 'Tubos a vácuo' and c and c[0] == 'Tubo' and 'coleta' not in ' '.join(c[:4]):
            return ['Tubo', 'de', 'coleta', 'a', 'vácuo'] + c[1:]
        return c
    etapas = [nome]
    for degrau in ESCADA:
        n = etapas[-1]
        for rx, rep in degrau:
            n = re.sub(rx, rep, n)
        etapas.append(re.sub(r'\s{2,}', ' ', n).strip())
    saida = []
    nivel = {}
    for x in candidatos_disco(h1, marca):
        saida.append(x)
        nivel[x] = 'completo'

    def add(x, n):
        if len(x) <= MAX_BASE and x not in saida:
            saida.append(x)
            nivel[x] = n
    for n in etapas:   # nome inteiro, cada vez mais enxuto
        cab, fins = partes(n, marca)
        for fim in (fins[:-1] or fins):
            for c in (prefixo(cab), cab):
                add(' '.join(limpa_fim(c)) + fim, 'completo' if fim == fins[0] else 'sem embalagem')
    if codigo:   # mesmo nome em páginas diferentes (cadastro repetido): o código desempata, como o seo_paginas.py já fazia
        for x in [c for c in saida if nivel[c] == 'completo'][:3]:
            add(f'{x} — cód. {codigo}', 'completo+código')
    for ultimo in (False, True):   # a segunda volta aceita título sem medida (último recurso)
      for n in etapas[::-1]:   # corte por palavra inteira, mantendo medidas do meio do nome, medida final e marca
        cab, fins = partes(n, marca)
        if not ultimo:
            fins = fins[:-1] or fins
        for c in (prefixo(cab), cab):
            specs = [x for x in c if re.search(r'\d', x) and not x.startswith('(') and x not in ('3.3',)][:3]
            for k in range(len(c) - 1, 0, -1):
                h = limpa_fim(c[:k])
                if h:
                    for fim in fins:
                        add(' '.join(h + [x for x in specs if x not in h]) + fim, 'corte')
    # "Meio de cultura" na frente, só quando o nome inteiro cabe
    if cat in ('Meios de cultura', 'Microbiologia') and MEIO.match(nome) and 'meio de cultura' not in nome.lower():
        pre = []
        for n in etapas:
            cab, fins = partes(n, marca)
            pre.append('Meio de cultura ' + ' '.join(limpa_fim(cab)) + fins[0])
        pre = [x for x in pre if len(x) <= MAX_BASE]
        for x in pre[:1]:
            nivel[x] = 'completo'
        saida = pre[:1] + saida
    return saida, nivel


def cortado(base, h1, marca):
    """Título (sem sufixo) terminando em palavra solta: 'frasco c/ Newprov', 'tiras com CRAL', 'com 50 Cecon'."""
    nb = base[:-len(marca)].strip() if marca and base.endswith(marca) else base
    if not nb:
        return False
    ult = nb.split()[-1].lower()
    ult_h1 = h1.split()[-1].lower() if h1 else ''
    if ult == ult_h1:
        return False
    if ult.strip(',;:') in PARADA:
        return True
    tk = nb.split()
    return len(tk) > 1 and bool(NUMERO.match(tk[-1])) and tk[-2].lower() in ('c/', 'com')


def titulos(paginas, mud, relat, nivel_de):
    """paginas: {arquivo: texto}. Devolve {arquivo: novo título completo} só para as que mudam."""
    info = {}
    usados = collections.Counter()
    for f, t in paginas.items():
        if not f.startswith('p/') or not indexavel(t) or canonico(t) != SITE + '/' + f:
            continue
        ti = titulo_de(t)
        m = re.search(r'<b>Marca:</b>\s*([^<·]+?)\s*(?:·|<)', t)
        marca = m.group(1).strip() if m else ''
        pj, _ = ld_produto(t)
        cat = (pj or {}).get('category', '')
        base = ti[:-len(SUF)] if ti.endswith(SUF) else ti
        h1 = h1_de(t)
        precisa = f in MANUAL or len(ti) > MAX_TITULO or (ti.endswith(SUF) and cortado(base, h1, marca))
        if f in TEXTOS2:
            precisa = False   # título escrito à mão em TEXTOS2 (parte 2)
        info[f] = (ti, base, h1, marca, cat, precisa)
        usados[ti] += 1
    novos = {}
    fixos = collections.Counter({v[0]: 1 for f, v in info.items() if not v[5]})
    for f in TEXTOS2:
        if f in paginas and f.startswith('p/'):
            fixos[TEXTOS2[f][0]] += 1
    for f in sorted(info):
        ti, base, h1, marca, cat, precisa = info[f]
        if not precisa:
            continue
        if f in MANUAL:
            cands, niv = [MANUAL[f]], {MANUAL[f]: 'manual'}
        else:
            m = re.search(r'<b>C[óo]digo:</b>\s*([^<·]+?)\s*(?:·|<)', paginas[f])
            cands, niv = candidatos(h1, marca, cat, html.unescape(m.group(1)).strip() if m else '')
        escolhido = None
        for c in cands:
            if len(c) <= MAX_BASE and (c + SUF) not in fixos:
                escolhido = c + SUF
                break
        if not escolhido:
            relat.append(f'SEM TÍTULO ÚNICO: {f} :: {h1} :: candidatos {cands[:3]}')
            continue
        fixos[escolhido] += 1
        novos[f] = escolhido
        nivel_de[f] = niv.get(escolhido[:-len(SUF)], '?')
    return novos


# ---------------------------------------------------------------------------------------------------- 3. foto principal
RX_PH = re.compile(r'<div class="ph" id="ph" style="([^"]*)"></div>')
CSS_PH = '.ph{background:#fff center/contain no-repeat;border:1px solid #e8eef7;border-radius:12px;min-height:250px}'
CSS_IMG = ('.ph picture{display:block}.ph img{display:block;width:100%;height:250px;object-fit:contain}'
           '@media(max-width:700px){.ph img{height:300px}}')
_dim = {}


def dimensoes(url):
    """(largura, altura) do arquivo local de uma URL do site; None se for externo ou não existir."""
    if not url.startswith(SITE + '/'):
        return None
    p = R + url[len(SITE) + 1:].split('?')[0]
    if p in _dim:
        return _dim[p]
    d = None
    if os.path.exists(p):
        try:
            from PIL import Image
            with Image.open(p) as im:
                d = im.size
        except Exception:
            d = None
    _dim[p] = d
    return d


def foto_img(t, mud):
    m = RX_PH.search(t)
    if not m:
        return t
    urls = re.findall(r"url\('([^']*)'\)", m.group(1))
    if not urls:
        return t
    jpg = urls[0]
    webp = next((u for u in urls if u.split('?')[0].endswith('.webp')), None)
    d = dimensoes(webp or jpg) or dimensoes(jpg)
    wh = f' width="{d[0]}" height="{d[1]}"' if d else ''
    alt = esc(h1_de(t))
    img = f'<img src="{esc(jpg)}" alt="{alt}"{wh} fetchpriority="high">'
    if webp:
        img = f'<picture><source type="image/webp" srcset="{esc(webp)}">{img}</picture>'
    t = t[:m.start()] + '<div class="ph" id="ph">' + img + '</div>' + t[m.end():]
    if '.ph img{' not in t and CSS_PH in t:
        t = t.replace(CSS_PH, CSS_PH + CSS_IMG, 1)
    mud['foto'] += 1
    return t


RX_THUMB = re.compile(r"var p=document\.getElementById\('ph'\);p\.style\.backgroundImage=&quot;url\('([^']*)'\)&quot;;")


def miniaturas_galeria(t, mud):
    n = RX_THUMB.subn(lambda m: "var p=document.getElementById('ph');var s=p.querySelector('source');if(s)s.remove();"
                                "p.querySelector('img').src='" + m.group(1) + "';", t)
    if n[1]:
        mud['galeria'] += n[1]
    return n[0]


# ---------------------------------------------------------------------------------------------------- 4. dados estruturados
_cat = None


def foto_local(sku):
    """URL da foto local do produto no catálogo (jpg se existir ao lado do webp); None se não houver."""
    global _cat
    if _cat is None:
        _cat = {}
        try:
            for p in json.load(open(R + 'data/catalogo.json', encoding='utf-8')):
                _cat[str(p.get('c', '')).lower()] = p.get('img') or ''
        except Exception:
            pass
    img = _cat.get((sku or '').lower())
    if not img or img.startswith('http'):
        return None
    cands = [img[:-5] + '.jpg'] if img.endswith('.webp') else []
    for c in cands + [img]:
        if os.path.exists(R + c):
            return SITE + '/' + c
    return None


def ruim(u):
    return bool(u) and (u.startswith('data:') or (u.startswith('http') and not u.startswith(SITE)))


def estruturados(t, mud, f):
    pj, m = ld_produto(t)
    if not pj:
        return t
    original = m.group(1)
    mudou = False
    of = pj.get('offers')
    if isinstance(of, dict) and not of.get('price'):
        del pj['offers']
        mud['offer sem preço removido'] += 1
        mudou = True
    elif not of:
        mud['produto sem Offer (sem preço visível, mantido)'] += 1
    img = pj.get('image')
    img0 = img[0] if isinstance(img, list) and img else img
    og = meta_get(t, 'property', 'og:image')
    if ruim(img0) or ruim(og):
        novo = foto_local(pj.get('sku')) or OG_PADRAO
        if ruim(img0):
            pj['image'] = novo
            mudou = True
        if ruim(og):
            t = re.sub(r'(<meta property="og:image" content=")[^"]*(")', lambda x: x.group(1) + novo + x.group(2), t, count=1)
            mud['og:image trocada' + (' (foto local)' if novo != OG_PADRAO else ' (og padrão)')] += 1
        if ruim(img0):
            mud['Product.image trocada'] += 1
    if mudou:
        _, m = ld_produto(t)
        t = t[:m.start(1)] + dump_ld(pj, original) + t[m.end(1):]
    return t


# ---------------------------------------------------------------------------------------------------- 2. textos
def preco_desc(d):
    """'nome: R$ X.' da descrição atual (o robô de preços usa esse R$ X); None se não achar."""
    m = re.match(r'^(.*?R\$ ?[\d.]+,\d{2}(?: \(R\$ ?[\d.]+,\d{2} por [^)]*\))?)\.', d)
    return (m.group(1) + '.') if m else None


def textos2(f, t, mud, relat):
    if f in TEXTOS2:
        tit, desc = TEXTOS2[f]
        if isinstance(desc, tuple):
            atual = meta_get(t, 'name', 'description') or ''
            if 'RJ' in atual and 120 <= len(atual) <= 160:
                desc = atual   # já aplicado
            else:
                pre = preco_desc(atual)
                desc = next((d.replace('{pre}', pre) for d in desc if pre and 120 <= len(d.replace('{pre}', pre)) <= 160), None)
                if not desc:
                    relat.append(f'DESCRIÇÃO NÃO CABE (120-160) OU SEM R$: {f}')
                    return t
        if titulo_de(t) != tit:
            t = poe_titulo(t, tit)
            mud['título (parte 2)'] += 1
        if meta_get(t, 'name', 'description') != desc:
            t = poe_desc(t, desc)
            mud['descrição (parte 2)'] += 1
    elif f.startswith('p/') and any(f.endswith('-' + c + '.html') for c in AGAR_SANGUE):
        atual = meta_get(t, 'name', 'description') or ''
        if 'RJ' not in atual:
            pre = preco_desc(atual)
            desc = next((f'{pre} {x}' for x in FIM_AGAR if pre and 120 <= len(f'{pre} {x}') <= 160), None)
            if desc:
                t = poe_desc(t, desc)
                mud['descrição (parte 2)'] += 1
            else:
                relat.append(f'DESCRIÇÃO NÃO CABE (120-160) OU SEM R$: {f}')
    return t


def home(mud):
    f = 'index.html'
    o = t = le(f)
    if titulo_de(t) != HOME_TITLE:
        t = re.sub(r'<title>.*?</title>', '<title>' + html.escape(HOME_TITLE, quote=False) + '</title>', t, count=1, flags=re.S)
        t = meta_set(t, 'property', 'og:title', HOME_TITLE)
    t = poe_desc(t, HOME_DESC)
    if HOME_H1_ANTIGO in t:
        t = t.replace('<h1 id="provaH1">' + HOME_H1_ANTIGO + '</h1>', '<h1 id="provaH1">' + HOME_H1 + '</h1>' + HOME_SUB, 1)
    return grava(f, t, o)


# ---------------------------------------------------------------------------------------------------- principal
def zoom_pmjs():
    """pm.js: o zoom lê o <img> da foto (e continua aceitando o fundo CSS das páginas antigas em cache)."""
    f = 'pm.js'
    o = t = le(f)
    ant = "var m=(ph.style.backgroundImage||'').match(/url\\([\"']?([^\"')]+)[\"']?\\)/);if(!m)return;"
    novo = ("var im=ph.querySelector('img'),u=im?im.src:'';"
            "if(!u){var m=(ph.style.backgroundImage||'').match(/url\\([\"']?([^\"')]+)[\"']?\\)/);u=m?m[1]:'';}if(!u)return;")
    t = t.replace(ant, novo, 1)
    t = t.replace("o.querySelector('img').src=m[1];", "o.querySelector('img').src=u;", 1)
    return grava(f, t, o)


def lote2(quieto=False):
    """11/12/2026: o lote 2 (feed, categorias, duplicatas, FAQ/relacionados, textos) roda depois deste, pelo mesmo motivo:
    os geradores que chamam o lote 1 não podem desfazer o lote 2."""
    import importlib.util
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'seo_lote2_dez2026.py')
    if not os.path.exists(f):
        return
    spec = importlib.util.spec_from_file_location('seo_lote2_dez2026', f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.main(quieto=quieto)


def main(quieto=False):
    mud = collections.Counter()
    relat = []
    arqs = sorted(os.path.relpath(p, R) for p in glob.glob(R + 'p/*.html')) + \
        ['categoria/testes-rapidos.html', 'categoria/tubos-a-vacuo.html', 'categoria/meios-de-cultura.html',
         'marca/newprov.html', 'marca/vacuette.html']
    pags = {f: le(f) for f in arqs}
    nivel_de = {}
    novos = titulos(pags, mud, relat, nivel_de)
    ant_titulos = {}
    n = 0
    for f in arqs:
        o = t = pags[f]
        if f.startswith('p/') and len(t) > 2000 and 'http-equiv="refresh"' not in t:
            if f in novos and titulo_de(t) != novos[f]:
                ant_titulos[f] = titulo_de(t)
                t = poe_titulo(t, novos[f])
                mud['título'] += 1
            t = textos2(f, t, mud, relat)
            t = foto_img(t, mud)
            t = miniaturas_galeria(t, mud)
            if indexavel(t):
                t = estruturados(t, mud, f)
            t = re.sub(r'(/pm\.js\?v=)(\d+)', lambda x: x.group(1) + str(max(int(x.group(2)), PM_JS_V)), t, count=1)
        else:
            t = textos2(f, t, mud, relat)
        n += grava(f, t, o)
    h = home(mud)
    z = zoom_pmjs()
    if not quieto:
        print('lote1: páginas alteradas:', n, '· home:', h, '· pm.js:', z)
        for k, v in sorted(mud.items()):
            print('  ', k, v)
        for r in relat:
            print('  ATENÇÃO', r)
    lote2(quieto)
    if DRY:
        json.dump({f: [ant_titulos.get(f), novos[f], nivel_de.get(f)] for f in novos}, open('/tmp/seo_lote1_titulos.json', 'w'), ensure_ascii=False, indent=0)
    return n


if __name__ == '__main__':
    main()
