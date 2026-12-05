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
