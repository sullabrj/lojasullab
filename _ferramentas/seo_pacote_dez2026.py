#!/usr/bin/env python3
"""Pacote de SEO de dezembro/2026 (auditoria de 05/12/2026). Idempotente.
  python3 _ferramentas/seo_pacote_dez2026.py [--dry]

Só mexe em cabeçalho, marcação e sitemap/feed — não muda preço, URL, texto visível nem regra de negócio.
  /p/        · título: tira o código CAS dos títulos que passavam de 60 letras; título curto ganha o tipo do produto;
               os 9 testes rápidos ganham título e descrição escritos à mão (TESTES);
             · descrição: mantém "nome: embalagem por R$ X" (o robô de preços Biolog continua achando o "R$ X") e troca
               "· Orçamento pelo WhatsApp · NF-e." por para que serve o produto + NF-e e entrega;
             · og:title / og:description iguais ao título e à descrição; Offer sem availability ganha InStock só se tem preço.
  home       · título com 57 letras (o de 68 era cortado no Google).
  categorias · descrição com menos de 110 letras ganha o complemento de compra.
  blog       · os 2 posts sem JSON-LD Article ganham a marcação.
  sitemaps   · sitemap-paginas.xml sem /catalogo (duplicata de /catalogo.html); sitemap-produtos.xml com a foto de cada produto.
  feed       · título do feed do Google sem a marca repetida no fim.
  GTIN       · código de barras (GTIN) no Product e no feed, só para os códigos em GTIN: vieram do cEAN das notas fiscais
               emitidas pela SULLAB (levantamento de 05/12/2026), código do produto idêntico ao do site e dígito verificador
               conferido. Para incluir mais, acrescente em GTIN e rode de novo. Nunca preencher por dedução.
"""
import collections, html, json, os, re, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SITE = 'https://lojasullabrj.com.br'
DRY = '--dry' in sys.argv
SUF = ' | SULLAB'
FIM_ANTIGO = ' · Orçamento pelo WhatsApp · NF-e.'
FIM = 'NF-e e entrega para todo o Brasil.'

# tipo do produto por categoria: (rótulo curto para título, frase "para que serve" da descrição)
TIPO = {
    'Meios de cultura': ('meio de cultura', 'Meio de cultura para isolamento e cultivo em microbiologia'),
    'Microbiologia': ('', 'Insumo para microbiologia clínica'),
    'Reagentes de bioquímica': ('bioquímica', 'Linha de bioquímica para laboratório clínico'),
    'Reagentes de hematologia e coagulação': ('', 'Linha de hematologia e coagulação para laboratório clínico'),
    'Reagentes de sorologia e imunologia': ('sorologia', 'Linha de sorologia e imunologia para laboratório clínico'),
    'Reagentes químicos P.A.': ('reagente químico', 'Reagente químico para laboratório'),
    'Tubos a vácuo': ('tubo de coleta', 'Tubo para coleta de sangue a vácuo'),
    'Vidraria de laboratório': ('vidraria', 'Vidraria para laboratório'),
    'Pipetas e ponteiras': ('', 'Para pipetagem e transferência de líquidos em laboratório'),
    'Cubetas': ('cubeta', 'Cubeta para analisador de laboratório'),
    'Coletores de amostra': ('coletor', 'Coletor de amostra biológica'),
    'Lâminas e bisturis': ('', 'Material para microscopia'),
    'Centrífugas': ('centrífuga', 'Centrífuga para laboratório'),
    'Microscópios': ('microscópio', 'Microscópio para laboratório'),
}
PADRAO = ('', 'Produto para laboratório e diagnóstico')   # categorias genéricas (descartáveis, plásticos): sem tipo no título
MEIO = re.compile(r'^(agar|ágar|caldo|meio)\b', re.I)


def tipo(cat, nome):
    if cat == 'Meios de cultura' and not MEIO.match(nome):
        return ('', 'Insumo para microbiologia e preparo de meios de cultura')
    return TIPO.get(cat, PADRAO)

# código do site -> GTIN (fonte: cEAN das NF-e de saída da SULLAB; ver Site_lojasullab/gtin_2026-12-05 no Mac)
GTIN = {
    '454087': '19120049208385', '454071': '19120049208378', '454327': '19120049208408', '454092': '19120049209382',
    '450072': '19120017570001', 'GRL36': '7898599570966', '25001': '7898599578962',
    # fonte: campo EAN do cadastro da VTEX (vtex_produtos_desc.json), mesma referência e mesma embalagem do site
    'PA188': '7898649470154', 'PA231': '7898649471250', 'GD095FRNR': '7899935302982', '18288-10': '7898599579990',
    '3001': '7898415240684', '13046': '7898415240790', '13002': '7898415240837', '13049': '7898415241025',
    '13050': '7898415241032', '3029': '7898415240592', '13003': '7898415240844', '3010': '7898415240578',
    '902': '7898415240219', '13037': '7898415240868', '22805': '7898415241018', '1001': '7898415240233',
    '901': '7898415240202', '907': '7898415240226', '25492': '7908269003196',
    # fonte: cEAN das notas de entrada (compra) no Omie, lidas em 05/12/2026; só códigos sem conflito,
    # com produto e embalagem da nota iguais aos do site
    '20': '0630941078518', '100': '7898415240035', '101': '7898415240042', '103': '7898415240066',
    '104': '7898415240073', '105': '7898415240080', '410': '0630941078136', '411': '0630941078143',
    '412': '0630941078150', '778': '0630941078044', '13000': '7898415241100', '18010': '7898599572151',
    '18151': '7899935314831', '18153': '7898599574780', '18266': '7898599576548', '181401': '7898599576432',
    '187082': '7898599570720', '188082': '7898599570751', '450071': '19120017570186', '450539': '19120049205155',
    '454235': '19120049209474', '454482': '19120049208415', '454921': '19120049208699', '455071': '19120049208439',
    '456071': '19120049208484', '456080': '19120049208507', '456211': '19120049208521', '18142E': '7898599571680',
    '181727E': '7899935315234', '18260NM': '7898599571727', '18433-NAC': '7898599571499', '19001NM': '7899935320740',
    '358NAC': '7899935308724', 'A01010': '0630941672907', 'A01015': '0630941672945', 'A01016': '0630941672952',
    'A01017': '0630941672969', 'A01020': '0630941672983', 'A01023': '0630941673010', 'A01024': '0630941673027',
    'A01026': '0630941673034', 'A01027': '0630941673041', 'A01028': '0630941673058', 'A01029': '0630941673065',
    'A01030': '0630941673072', 'A01031': '0630941673089', 'A01032': '0630941673096', 'A01033': '0630941673102',
    'A01034': '0630941673119', 'A01035': '0630941673126', 'A01036': '0630941673133', 'A01040': '0630941673164',
    'A01041': '0630941673171', 'A01049': '0630941673249', 'A01056': '0630941673294', 'A01058': '0630941673317',
    'A01061': '0630941673348', 'A01063': '0630941673355', 'A01067': '0630941673393', 'A01073': '0630941673430',
    'A01074': '0630941673447', 'A01075': '0630941673454', 'A01077': '0630941673478', 'A01078': '0630941673485',
    'A02006': '0630941673614', 'BEFB100': '7899935305938', 'BEFB1000': '7899935305921', 'BEFB150': '7899935305952',
    'BEFB250': '7899935305976', 'BEFB50': '7899935306034', 'BEFB600': '7899935306058', 'BFC100': '7899935313506',
    'BFC250': '7899935313520', 'C1010': '7898599570256', 'CLT80ES-RGM': '7898599570485', 'CLT80SNM': '7898599570508',
    'ERLBE1000': '7899935306096', 'ERLBE250': '7899935306126', 'ERLBE500': '7899935306140', 'P10ML': '7898599571529',
    'P1275': '7898599572182', 'P15100': '7898599572199', 'P15100B': '7899935311267', 'P1ML': '7898599571536',
    'P25ML': '7898599576333', 'P5ML': '7898599571550', 'P7X40': '7898599578085', 'PA09': '7898649470284',
    'PA10': '7898649470291', 'PA11': '7898649470307', 'PA121': '7898649470710', 'PA128': '7898649472769',
    'PA132': '7898649472806', 'PA134': '7898649472820', 'PA15': '7898649470505', 'PA162': '7898649470802',
    'PA163': '7898649470048', 'PA164': '7898649470055', 'PA165': '17898649470205', 'PA166': '7898649470215',
    'PA17': '7898649470529', 'PA170': '7898649470109', 'PA172': '7898649470024', 'PA18': '7898649470826',
    'PA180': '7898649470833', 'PA182': '7898649470857', 'PA185': '7898649470161', 'PA186': '7898649470888',
    'PA189': '7898649470901', 'PA19': '7898649470918', 'PA194': '7898649470932', 'PA197': '7898649472479',
    'PA200': '7898649472486', 'PA201': '7898649470987', 'PA203': '7898649471007', 'PA205': '7898649470031',
    'PA206': '7898649472493', 'PA207': '7898649472509', 'PA208': '7898649472516', 'PA212': '7898649471052',
    'PA214': '7898649471076', 'PA219': '7898649471120', 'PA221': '7898649471144', 'PA224': '7898649471168',
    'PA225': '7898649471175', 'PA227': '7898649471199', 'PA230': '7898649471229', 'PA233': '7898649471267',
    'PA234': '7898649471274', 'PA239': '7898649471311', 'PA26': '7898649471533', 'PA27': '7898649470369',
    'PA271': '7898649471656', 'PA285': '7898649470079', 'PA288': '7898649470116', 'PA308': '7898649473117',
    'PA31': '7898649470406', 'PA322': '7898649473261', 'PA33': '7898649470420', 'PA334': '7898649473360',
    'PA352': '7898649473759', 'PA362': '7898649473520', 'PA390': '7898649473056', 'PA395': '7898649473551',
    'PA41': '7898649472677', 'PA43': '7898649471878', 'PA50': '7898649471922', 'PA52': '7898649471946',
    'PA57': '7898649471991', 'PA63': '7898649472059', 'PA68': '7898649472707', 'PA73': '7898649472141',
    'PA83': '7898649472240', 'PA89': '7898649470178', 'PROBPH10': '7899935307147', 'PROBPH100': '7899935307376',
    'PROBPH1000': '7899935307123', 'PROBPH2000': '7899935307154', 'PROBPH50': '7899935307185', 'PROBPH500': '7899935307178',
    'PV10015': '7898599571628',
    # fonte: notas de entrada do Omie com mais de um código; ficou o código que o próprio fabricante usou na maioria
    # das notas, com descrição e embalagem iguais às do site (o outro código era de outro produto)
    'PA173': '7898649470017', 'A01047': '0630941673225', '102': '7898415240059', '106': '7898415240097',
    'VHS-P': '7898599571505', 'CLT24H2LT': '7898599570386', '454036': '19120049208354', '454030': '19120049208682',
    '455092': '19120049208842', '454091': '19120017574993', '454085': '19120017570704', 'EV21': '7898599570553',
    '18150': '7898599574797', 'P22X22': '7898599571062', 'PEGUE1000F': '7898599571192', 'PEGUE10F': '7898599571215',
    'PEGUE20F': '7898599571239', '18432': '7898599571482', '18248A': '7898599576357', '23007': '7898599571956',
    # fonte: lojas de concorrentes que publicam o código (Pardis, Welmed, Centerlab), mesmo fabricante (prefixo GS1),
    # mesma referência e embalagem; os quatro da CRAL também aparecem nas notas de compra do Omie
    '23010P': '7898599571970', '17022': '7898599578276', '17004': '7898599578283', '7105-1': '7898599571031', 'PA169': '7898649470093',
}

# testes rápidos: título e miolo da descrição escritos à mão (o preço vem da descrição atual da página)
TESTES = {
    'TR 008-1 DT': ('Teste rápido Dengue NS1 caixa c/ 50: preço', 'Teste rápido de dengue NS1 DeepBlue, para a fase inicial da doença'),
    'TR 009-1 DT': ('Teste rápido Dengue IgG/IgM caixa c/ 50: preço', 'Teste rápido de dengue IgG/IgM DeepBlue, para a fase tardia da doença'),
    'TR 007 IST': ('Teste rápido HIV 1/2 caixa c/ 50: preço', 'Teste rápido HIV 1/2 DeepBlue em cassete, para triagem'),
    'TR 008-1 IST': ('Teste rápido Sífilis caixa c/ 25: preço', 'Teste rápido de sífilis DeepBlue em cassete, para triagem'),
    'TR 009 IST': ('Teste rápido Hepatite B (HBsAg) cassete c/ 50', 'Teste rápido HBsAg para hepatite B, DeepBlue, em cassete'),
    'TR 010 DT': ('Teste rápido Dengue NS1 + IgG/IgM (combo) c/ 50', 'Teste combinado de dengue NS1 + IgG/IgM DeepBlue no mesmo cassete'),
    'TR 017-1 RP': ('Teste rápido COVID-19 antígeno caixa c/ 25: preço', 'Teste rápido de antígeno COVID-19 DeepBlue em cassete'),
    'TR 016-1 RP': ('Teste rápido VSR (vírus sincicial) caixa c/ 25', 'Teste rápido de VSR (vírus sincicial respiratório) DeepBlue'),
    'TR 009-1 IST': ('Teste rápido Hepatite B (HBsAg) tira c/ 50', 'Teste rápido HBsAg para hepatite B, DeepBlue, em tira'),
}


def le(f):
    return open(R + f, encoding='utf-8').read()


def grava(f, t, o):
    if t != o and not DRY:
        open(R + f, 'w', encoding='utf-8').write(t)
    return t != o


def produto(t):
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try:
            j = json.loads(m.group(1))
        except ValueError:
            continue
        if j.get('@type') == 'Product':
            return j, m
    return None, None


def novo_titulo(base, cat, sku):
    """base = título sem ' | SULLAB'."""
    if sku in TESTES:
        return TESTES[sku][0] + SUF
    b = base
    if len(b + SUF) > 60:
        b2 = re.sub(r'\s*[-–]?\s*CAS\s*\[[^\]]*\]', '', b)
        b2 = re.sub(r'\s{2,}', ' ', b2).strip()
        if b2 and b2 != b:
            b = b2
    rot = tipo(cat, b)[0]
    if rot and 'látex' not in b.lower() and len(b + SUF) < 40 and rot.split()[0].lower() not in b.lower():
        c = f'{b}: {rot}'
        if len(c + SUF) <= 60:
            b = c
    return b + SUF


def nova_desc(d, cat, sku, pres):
    if not d.endswith(FIM_ANTIGO):
        return d
    lead = d[:-len(FIM_ANTIGO)]
    if pres and pres.lower() not in lead.lower() and ': R$' in lead:   # embalagem do H1 (ex.: 500 g) que faltava
        a, b = lead.split(': R$', 1)
        lead = f'{a} {pres}: R$' + b
    if sku in TESTES:
        m = re.search(r':\s*(.*)$', lead)
        return f'{TESTES[sku][1]}: {m.group(1)}. {FIM}'
    frase = tipo(cat, lead)[1]
    for c in (f'{lead}. {frase}, com NF-e e entrega para todo o Brasil.', f'{lead}. {frase}. NF-e.', f'{lead}. {FIM}'):
        if len(c) <= 158:
            return c
    return d


def paginas_produto():
    urls = re.findall(r'<loc>' + SITE + r'/(p/[^<]+)</loc>', le('sitemap-produtos.xml'))
    plano = {}
    for u in urls:
        t = le(u)
        pj, _ = produto(t)
        if not pj:
            continue
        ti = html.unescape(re.search(r'<title>(.*?)</title>', t, re.S).group(1))
        de = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
        h1 = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S).group(1))).strip()
        m = re.search(r' — (\d[\d.,]* ?(?:g|kg|mL|L|mg))$', h1)
        pres = m.group(1) if m else ''
        base = ti[:-len(SUF)] if ti.endswith(SUF) else ti
        plano[u] = [ti, novo_titulo(base, pj.get('category'), pj.get('sku')) if ti.endswith(SUF) else ti,
                    de, nova_desc(de, pj.get('category'), pj.get('sku'), pres), pj]
    # títulos têm de continuar únicos: quem colidir volta ao título de hoje
    cont = collections.Counter(v[1] for v in plano.values())
    for v in plano.values():
        if cont[v[1]] > 1:
            v[1] = v[0]
    cont = collections.Counter(v[3] for v in plano.values())
    for v in plano.values():
        if cont[v[3]] > 1:
            v[3] = v[2]
    mud = collections.Counter()
    fotos = {}
    for u, (ti, nt, de, nd, pj) in plano.items():
        t = o = le(u)
        e = lambda s: html.escape(s, quote=True)
        if nt != ti:
            t = re.sub(r'<title>.*?</title>', lambda m: f'<title>{e(nt)}</title>', t, count=1, flags=re.S)
            t = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + e(nt) + m.group(2), t, count=1)
            mud['título'] += 1
        if nd != de:
            t = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + e(nd) + m.group(2), t, count=1)
            t = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + e(nd) + m.group(2), t, count=1)
            mud['descrição'] += 1
        of = pj.get('offers')
        if isinstance(of, dict) and of.get('price') and not of.get('availability'):
            pj2, m = produto(t)
            pj2['offers']['availability'] = 'https://schema.org/InStock'
            t = t[:m.start(1)] + json.dumps(pj2, ensure_ascii=False) + t[m.end(1):]
            mud['availability'] += 1
        if pj.get('sku') in GTIN and pj.get('gtin') != GTIN[pj['sku']]:
            pj2, m = produto(t)
            pj2['gtin'] = GTIN[pj['sku']]
            t = t[:m.start(1)] + json.dumps(pj2, ensure_ascii=False) + t[m.end(1):]
            mud['gtin'] += 1
        img = pj.get('image')
        img = img[0] if isinstance(img, list) and img else img
        if isinstance(img, str) and img.startswith(SITE):
            fotos[u] = img
        if grava(u, t, o):
            mud['páginas'] += 1
    return plano, mud, fotos


def home():
    o = t = le('index.html')
    novo = 'SULLAB: testes rápidos, tubos e reagentes para laboratório'
    t = re.sub(r'<title>SULLAB · Materiais para laboratório e diagnóstico — atacado com NF-e</title>', f'<title>{novo}</title>', t, count=1)
    return grava('index.html', t, o)


def categorias():
    n = 0
    urls = re.findall(r'<loc>' + SITE + r'/((?:categoria|marca)/[^<]+)</loc>', le('sitemap-categorias.xml'))
    comp = ' Preço no site, NF-e e entrega para todo o Brasil.'
    for u in urls:
        o = t = le(u)
        m = re.search(r'<meta name="description" content="([^"]*)"', t)
        d = html.unescape(m.group(1))
        c = ' Preço no site e entrega para todo o Brasil.' if 'NF-e' in d else comp
        if len(d) < 110 and 'entrega para todo o Brasil' not in d and len(d + c) <= 160:
            nd = html.escape(d.rstrip() + c, quote=True)
            t = t.replace(m.group(0), f'<meta name="description" content="{nd}"', 1)
            t = re.sub(r'(<meta property="og:description" content=")' + re.escape(m.group(1)) + '"', lambda x: x.group(1) + nd + '"', t, count=1)
        n += grava(u, t, o)
    return n


def blog():
    n = 0
    for u in ('blog/teste-dengue-ns1-igg-igm.html', 'blog/como-escolher-tubo-a-vacuo.html'):
        o = t = le(u)
        if '"@type": "Article"' in t or '"@type":"Article"' in t:
            continue
        h1 = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S).group(1))).strip()
        de = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
        art = {'@context': 'https://schema.org', '@type': 'Article', 'headline': h1, 'description': de,
               'inLanguage': 'pt-BR', 'mainEntityOfPage': f'{SITE}/{u}', 'image': SITE + '/og-sullab.png',
               'author': {'@type': 'Organization', 'name': 'SULLAB', 'url': SITE + '/'},
               'publisher': {'@type': 'Organization', 'name': 'SULLAB', 'logo': {'@type': 'ImageObject', 'url': SITE + '/img/logo-sullab.png'}}}
        t = t.replace('</head>', '<script type="application/ld+json">' + json.dumps(art, ensure_ascii=False) + '</script>\n</head>', 1)
        n += grava(u, t, o)
    return n


def sitemaps(fotos):
    n = 0
    o = t = le('sitemap-paginas.xml')
    t = re.sub(r'<url><loc>' + re.escape(SITE) + r'/catalogo</loc>.*?</url>\n?', '', t, flags=re.S)
    n += grava('sitemap-paginas.xml', t, o)
    o = t = le('sitemap-produtos.xml')
    if 'xmlns:image' not in t:
        t = t.replace('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"', 1)

        def poe(m):
            u = m.group(1)[len(SITE) + 1:]
            if u in fotos and os.path.exists(R + fotos[u][len(SITE) + 1:]):
                return m.group(0) + f'<image:image><image:loc>{html.escape(fotos[u])}</image:loc></image:image>'
            return m.group(0)
        t = re.sub(r'<loc>([^<]+)</loc>', poe, t)
    n += grava('sitemap-produtos.xml', t, o)
    return n


def feed():
    o = t = le('feed-google.xml')
    n = 0

    def item(m):
        nonlocal n
        s = m.group(0)
        b = re.search(r'<g:brand>(.*?)</g:brand>', s)
        ti = re.search(r'<g:title>(.*?)</g:title>', s, re.S)
        if b and ti and ti.group(1).endswith(' — ' + b.group(1)) and ti.group(1).count(b.group(1)) > 1:
            s = s.replace(ti.group(0), '<g:title>' + ti.group(1)[:-len(' — ' + b.group(1))] + '</g:title>', 1)
            n += 1
        mp = re.search(r'<g:mpn>(.*?)</g:mpn>', s)
        if mp and mp.group(1) in GTIN and '<g:gtin>' not in s:
            s = s.replace(mp.group(0), f'<g:gtin>{GTIN[mp.group(1)]}</g:gtin>\n' + mp.group(0), 1)
            s = s.replace('<g:identifier_exists>no</g:identifier_exists>', '<g:identifier_exists>yes</g:identifier_exists>', 1)
            n += 1
        return s
    t = re.sub(r'<item>.*?</item>', item, t, flags=re.S)
    grava('feed-google.xml', t, o)
    return n


if __name__ == '__main__':
    plano, mud, fotos = paginas_produto()
    print('produtos:', dict(mud))
    print('home:', home(), '· categorias:', categorias(), '· blog:', blog(), '· sitemaps:', sitemaps(fotos), '· feed (títulos):', feed())
    if DRY:
        json.dump({u: v[:4] for u, v in plano.items()}, open('/tmp/seo_plano.json', 'w'), ensure_ascii=False)
    # 10/12/2026: o lote 1 refaz títulos longos/cortados, textos-chave, <img> da foto e dados estruturados; roda por último
    # para que este pacote (que recalcula títulos e descrições) não desfaça nada.
    import importlib.util
    _sp = importlib.util.spec_from_file_location('seo_lote1_dez2026', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'seo_lote1_dez2026.py'))
    _m = importlib.util.module_from_spec(_sp)
    _sp.loader.exec_module(_m)
    _m.main(quieto=True)
