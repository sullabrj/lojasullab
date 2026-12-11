#!/usr/bin/env python3
"""Lote 2 de SEO (auditoria de 10/12/2026, itens A a E). Idempotente.
  python3 -I _ferramentas/seo_lote2_dez2026.py [--dry]

Só mexe em marcação, feed e texto de apresentação — não muda preço, URL de produto, H1 de produto nem o "R$ X" da descrição.
Roda sozinho no fim do seo_lote1_dez2026.py (que por sua vez roda no fim de seo_paginas.py, seo_pacote_dez2026.py e
miniaturas.py), então nenhum gerador desfaz o que está aqui. Depois de rodar adiciona_*.py, rode um desses.

  A. feed-google.xml · produtos indexáveis com preço que ainda não estavam no feed entram (item montado a partir da própria
       página: H1, marca, código, preço do Offer, foto local); item cujo link é de página noindex (URL antiga cortada) passa a
       apontar para a página indexável do mesmo código (ou sai, se não houver). Produto sem preço (equipamento em comodato,
       "sob consulta") fica FORA de propósito: o Merchant Center exige preço. GTIN só vem do dicionário GTIN do
       seo_pacote_dez2026.py (fonte já existente no repo), nunca por dedução. O resto do feed não é tocado.
  B. categorias no modelo novo (grade em cima, "Sobre X" embaixo) · o texto de apresentação dizia "Veja abaixo os itens de X disponíveis..."
       mas os itens agora estão acima: a frase vira "Os itens de X desta página podem ser pedidos pelo site ou orçados pelo
       WhatsApp, com NF-e." (os dois geradores que ainda têm a frase antiga, adiciona_cral_vidraria.py e adiciona_seringas.py,
       foram corrigidos; "os guias abaixo" e "Reagentes por analito" ficam, porque esses blocos estão mesmo embaixo).
  C. duplicatas indexáveis (GitHub Pages não tem 301): catalogo/index.html, devolucao.html e categoria/reagentes-bioquimica.html
       viram páginas de aviso no padrão de categoria/seringas.html: canonical para a principal + noindex,follow + meta refresh +
       location.replace + link "Ir para a página atual" (nada de conteúdo copiado). Nenhum link interno apontava para elas
       (conferido em todo o repo); os adiciona_*.py deixaram de mexer em catalogo/index.html. 404.html ganha título e
       conteúdo de 404 (início, catálogo, busca, WhatsApp) mantendo todo o JS de redirecionamento de links antigos.
"""
import collections
import glob
import html
import importlib.util
import json
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SITE = 'https://lojasullabrj.com.br'
DRY = '--dry' in sys.argv
AQUI = os.path.dirname(os.path.abspath(__file__))


def carrega(nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(AQUI, nome + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def le(f):
    return open(R + f, encoding='utf-8').read()


def grava(f, t, o):
    if t != o and not DRY:
        open(R + f, 'w', encoding='utf-8').write(t)
    return t != o


def esc(s):
    return html.escape(s, quote=True)


def limpo(s):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s))).strip()


# ---------------------------------------------------------------------------------------------------- páginas de produto
class Prod:
    """Dados de uma página /p/ lidos do próprio HTML."""
    __slots__ = ('f', 't', 'indexavel', 'pj', 'h1', 'marca', 'codigo', 'crumb', 'cat', 'preco')


_PAGS = None


def produtos():
    """{arquivo: Prod} de todas as páginas /p/ completas (fora as de redirecionamento)."""
    global _PAGS
    if _PAGS is not None:
        return _PAGS
    _PAGS = {}
    for p in sorted(glob.glob(R + 'p/*.html')):
        f = os.path.relpath(p, R)
        t = open(p, encoding='utf-8').read()
        if len(t) < 2000 or 'http-equiv="refresh"' in t:
            continue
        o = Prod()
        o.f, o.t = f, t
        can = re.search(r'<link rel="canonical" href="([^"]*)"', t)
        o.indexavel = bool(re.search(r'<meta name="robots" content="index', t)) and bool(can) and can.group(1) == SITE + '/' + f
        o.pj = None
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
            try:
                j = json.loads(m.group(1))
            except ValueError:
                continue
            if isinstance(j, dict) and j.get('@type') == 'Product':
                o.pj = j
        h = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        o.h1 = limpo(h.group(1)) if h else ''
        m = re.search(r'<b>Marca:</b>\s*([^<·]+?)\s*(?:·|<)', t)
        o.marca = html.unescape(m.group(1)).strip() if m else ''
        m = re.search(r'<b>C[óo]digo:</b>\s*([^<·]+?)\s*(?:·|<)', t)
        o.codigo = html.unescape(m.group(1)).strip() if m else ''
        m = re.search(r'class="crumb">.*?href="[^"]*/categoria/([^"]+)\.html"', t, re.S)
        o.crumb = m.group(1) if m else ''
        o.cat = (o.pj or {}).get('category', '')
        of = (o.pj or {}).get('offers')
        try:
            o.preco = float(of['price']) if isinstance(of, dict) and of.get('price') else 0.0
        except (TypeError, ValueError):
            o.preco = 0.0
        _PAGS[f] = o
    return _PAGS


# ---------------------------------------------------------------------------------------------------- A. feed
CAT_FEED = {   # categoria da página -> (product_type, google_product_category) para itens novos do feed
    'Meios de cultura': ('Meios de cultura', 'Business &amp; Industrial &gt; Science &amp; Laboratory &gt; Laboratory Chemicals'),
    'Reagentes químicos P.A.': ('Reagentes químicos P.A.', 'Business &amp; Industrial &gt; Science &amp; Laboratory &gt; Laboratory Chemicals'),
    'Reagentes de bioquímica': ('Reagentes de bioquímica', 'Business &amp; Industrial &gt; Science &amp; Laboratory &gt; Laboratory Chemicals'),
}
GCAT_PADRAO = 'Business &amp; Industrial &gt; Science &amp; Laboratory &gt; Laboratory Supplies'
OBRIGATORIOS = ('id', 'title', 'description', 'link', 'image_link', 'price', 'availability', 'brand', 'condition')


def gtins():
    return carrega('seo_pacote_dez2026').GTIN


def foto_do_produto(o):
    """URL da foto local do produto (a do JSON-LD; senão a da <img> principal) se o arquivo existir."""
    cand = []
    img = (o.pj or {}).get('image')
    cand.append(img[0] if isinstance(img, list) and img else img)
    m = re.search(r'<div class="ph" id="ph">.*?<img src="([^"]+)"', o.t, re.S)
    cand.append(m.group(1) if m else None)
    for u in cand:
        if u and u.startswith(SITE + '/') and os.path.exists(R + u[len(SITE) + 1:].split('?')[0]):
            return u
    return None


def item_novo(o, gt):
    marca = o.marca or (o.pj.get('brand') or {}).get('name', '')
    nome = o.h1
    titulo = nome if (marca and nome.endswith(marca)) else f'{nome} — {marca}'
    desc = (f'{nome}. Marca {marca}. Código {o.codigo}. Produto para laboratório de análises clínicas e uso hospitalar. '
            'Venda para empresas (CNPJ) com NF-e e entrega para todo o Brasil.')
    tipo, gcat = CAT_FEED.get(o.cat, (o.cat or 'Produtos para laboratório', GCAT_PADRAO))
    cod = o.codigo
    x = ['<item>', f'<g:id>{esc(cod)}</g:id>', f'<g:title>{esc(titulo)}</g:title>', f'<g:description>{esc(desc)}</g:description>',
         f'<g:link>{SITE}/{o.f}</g:link>', f'<g:image_link>{esc(foto_do_produto(o))}</g:image_link>',
         '<g:condition>new</g:condition>', '<g:availability>in_stock</g:availability>', f'<g:price>{o.preco:.2f} BRL</g:price>',
         f'<g:brand>{esc(marca)}</g:brand>']
    g = gt.get(cod) or gt.get(cod.upper())
    if g:
        x.append(f'<g:gtin>{g}</g:gtin>')
    x += [f'<g:mpn>{esc(cod)}</g:mpn>', f'<g:identifier_exists>{"yes" if g else "no"}</g:identifier_exists>',
          f'<g:google_product_category>{gcat}</g:google_product_category>', f'<g:product_type>{esc(tipo)}</g:product_type>', '</item>']
    return '\n'.join(x) + '\n'


def feed(rel):
    f = 'feed-google.xml'
    o = t = le(f)
    pags = produtos()
    gt = gtins()
    itens = re.findall(r'<item>.*?</item>\n?', t, re.S)
    por_link = {}
    por_codigo = collections.defaultdict(list)   # código (minúsculo) -> páginas indexáveis
    for o_ in pags.values():
        if o_.indexavel and o_.codigo:
            por_codigo[o_.codigo.lower()].append(o_)
    n_link = n_sai = 0
    resultado = []
    for it in itens:
        link = re.search(r'<g:link>(.*?)</g:link>', it).group(1)
        f_ = link[len(SITE) + 1:]
        pg = pags.get(f_)
        if pg is None or not pg.indexavel:   # link de página noindex/inexistente: troca pela indexável do mesmo código
            mpn = re.search(r'<g:mpn>(.*?)</g:mpn>', it)
            alvo = por_codigo.get((html.unescape(mpn.group(1)) if mpn else '').lower(), [])
            if len(alvo) == 1:
                novo = SITE + '/' + alvo[0].f
                if novo in por_link:   # a página indexável já tem item: este era repetido
                    n_sai += 1
                    continue
                it = it.replace(f'<g:link>{link}</g:link>', f'<g:link>{novo}</g:link>', 1)
                link = novo
                n_link += 1
            else:
                n_sai += 1
                continue
        por_link[link] = it
        resultado.append(it)
    # produtos indexáveis com preço que faltam
    novos = []
    sem_preco = []
    for f_, o_ in sorted(pags.items()):
        if not o_.indexavel or SITE + '/' + f_ in por_link:
            continue
        if o_.preco <= 0 or not o_.codigo or not o_.pj or not foto_do_produto(o_):
            sem_preco.append(f_)
            continue
        novos.append(item_novo(o_, gt))
    corpo = ''.join(resultado + novos)
    ini = t.index('<item>')
    fim = t.rindex('</item>') + len('</item>')
    # o fim de linha depois do último </item> fica como estava
    t = t[:ini] + corpo.rstrip('\n') + t[fim:]
    rel['feed: itens com link trocado'] = n_link
    rel['feed: itens removidos (página noindex sem substituta)'] = n_sai
    rel['feed: itens novos'] = len(novos)
    rel['feed: indexáveis fora do feed (sem preço/foto, de propósito)'] = len(sem_preco)
    return grava(f, t, o)


# ---------------------------------------------------------------------------------------------------- B. "abaixo" nas categorias
RX_ABAIXO = [
    (re.compile(r'Veja abaixo os itens de (<b>[^<]*</b>) disponíveis(?: para orçamento pelo WhatsApp, com NF-e)?\.'),
     r'Os itens de \1 desta página podem ser pedidos pelo site ou orçados pelo WhatsApp, com NF-e.'),
    (re.compile(r'Veja abaixo as (<b>[^<]*</b>) disponíveis\.'),
     r'As \1 desta página podem ser pedidas pelo site ou orçadas pelo WhatsApp, com NF-e.'),
]


def categorias_abaixo(rel):
    n = 0
    for p in sorted(glob.glob(R + 'categoria/*.html')):
        f = os.path.relpath(p, R)
        o = t = le(f)
        for rx, novo in RX_ABAIXO:
            t = rx.sub(novo, t)
        n += grava(f, t, o)
    rel['categorias: frases "Veja abaixo" reescritas'] = n
    return n


# ---------------------------------------------------------------------------------------------------- C. duplicatas e 404
# arquivo duplicado -> (página principal, nome da página principal)
DUPLICATAS = {
    'catalogo/index.html': ('catalogo.html', 'Catálogo SULLAB 2026'),
    'devolucao.html': ('trocas-e-devolucoes.html', 'Trocas e devoluções'),
    'categoria/reagentes-bioquimica.html': ('categoria/reagentes-de-bioquimica.html', 'Reagentes de bioquímica'),
}
MOLDE_AVISO = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<!--seo1112:duplicata-->
<meta charset="utf-8">
<title>{titulo}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="canonical" href="{destino}">
<meta name="robots" content="noindex,follow">
<meta http-equiv="refresh" content="0; url={destino}">
<script>location.replace('{destino}')</script>
</head>
<body>
<p>Esta página mudou de endereço. <a href="{destino}">Ir para {nome}</a></p>
</body>
</html>
"""

TITULO_404 = 'Página não encontrada | SULLAB'
CSS_404 = (
    '.l404{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:0 0 4px}'
    '.l404 a{display:inline-block;background:#fff;color:#1f3c73;border:1px solid #cdd8e6;text-decoration:none;font-weight:700;'
    'padding:11px 14px;border-radius:10px;font-size:14px}'
    '.l404 a.wa{background:#2f9e63;border-color:#2f9e63;color:#fff}'
)
# o link com id="goLink" é preenchido pelo JS de redirecionamento (endereço de busca do termo do link antigo): não tirar o id
CAIXA_404 = (
    '<div class="box"><!--seo1112:404-->\n'
    '<img src="https://lojasullabrj.com.br/og-sullab.png" alt="SULLAB" width="88" height="46">\n'
    '<h1>Página não encontrada</h1>\n'
    '<p>Não achamos este endereço. Se era um link antigo da loja, já estamos procurando o produto certo para você; '
    'se não, use um dos caminhos abaixo.</p>\n'
    '<div class="spin"></div>\n'
    '<div class="l404"><a href="https://lojasullabrj.com.br/">Início</a>'
    '<a href="https://lojasullabrj.com.br/catalogo.html">Catálogo</a>'
    '<a id="goLink" href="https://lojasullabrj.com.br/">Buscar na loja</a>'
    '<a class="wa" href="https://wa.me/5524999593100" target="_blank" rel="noopener">WhatsApp (24) 99959-3100</a></div>\n'
    '<div class="small">SULLAB · Insumos para laboratório · Barra Mansa, RJ · NF-e · envio para todo o Brasil</div>\n'
    '</div>'
)


def duplicatas(rel):
    n = 0
    for f, (dest, nome) in DUPLICATAS.items():
        novo = MOLDE_AVISO.format(titulo=f'Página movida: {nome} | SULLAB', destino=f'{SITE}/{dest}', nome=nome)
        o = le(f) if os.path.exists(R + f) else ''
        n += grava(f, novo, o)
    rel['duplicatas: páginas de aviso gravadas (noindex + canonical)'] = n
    return n


def pagina_404(rel):
    f = '404.html'
    o = t = le(f)
    t = re.sub(r'<title>.*?</title>', '<title>' + TITULO_404 + '</title>', t, count=1, flags=re.S)
    if CSS_404 not in t:
        t = t.replace('</style>', CSS_404 + '\n</style>', 1)
    i = t.index('<div class="box">')
    j = t.index('</div>\n\n<script>', i) + len('</div>')
    t = t[:i] + CAIXA_404 + t[j:]
    rel['404.html: título e conteúdo de 404'] = int(t != o)
    return grava(f, t, o)


# ---------------------------------------------------------------------------------------------------- principal
def main(quieto=False):
    rel = collections.OrderedDict()
    mud = {}
    mud['feed-google.xml'] = feed(rel)
    mud['categorias (abaixo)'] = categorias_abaixo(rel)
    mud['duplicatas'] = duplicatas(rel)
    mud['404'] = pagina_404(rel)
    if not quieto:
        print('lote2:', {k: v for k, v in mud.items() if v})
        for k, v in rel.items():
            print('  ', k, v)
    return sum(mud.values())


if __name__ == '__main__':
    main()
