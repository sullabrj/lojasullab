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
  D. produtos (/p/) · o FAQ de 2 perguntas igual em todas as páginas vira FAQ do tipo (tubos a vácuo, testes rápidos, meios prontos,
       meios desidratados, bioquímica, hematologia, sorologia, controles, reagentes P.A., vidraria, descartáveis, agulhas/seringas,
       equipamentos, microbiologia), 4 perguntas curtas e válidas para o tipo inteiro; FAQ escrito à mão (4 perguntas próprias, ex.:
       "Qual a validade das biplacas prontas?") é mantido. O FAQPage do JSON-LD é refeito a partir do HTML (seo_paginas.faq_ld).
       "Produtos relacionados": 4 a 6 cartões leves (miniatura img/t/ que já existe, lazy, 160x160) escolhidos por afinidade
       (marca, categoria, tipo e palavras do nome), de forma determinística, com a regra de que todo produto indexável recebe
       pelo menos 3 links de outras páginas de produto. Substitui o bloco que já existia (8 itens soltos da categoria) e
       cria o bloco nas 80 páginas que não tinham.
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


# ---------------------------------------------------------------------------------------------------- D. FAQ por tipo e relacionados
# Tipo do produto (usa a categoria do JSON-LD, a marca e o nome). Cada tipo tem 4 perguntas curtas e válidas para o tipo inteiro.
GUIA_TUBO = SITE + '/guia/qual-tubo-usar-para-cada-exame.html'
GUIA_TESTE = SITE + '/guia/como-ler-teste-rapido-linha-c-e-t.html'
ENVIO = ('A SULLAB envia de Barra Mansa (RJ) para todo o Brasil. O frete e o prazo dependem do seu CEP e são confirmados no '
         'orçamento pelo WhatsApp (24) 99959-3100. Todo pedido sai com NF-e.')
PEDIDO = ('Sim. O preço do site é único para empresa (CNPJ) e pessoa física (CPF), sem cadastro. Coloque o item no carrinho e '
          'peça o orçamento pelo WhatsApp: a equipe confirma frete, prazo e forma de pagamento. Pix somente na chave CNPJ '
          '32.198.434/0001-34 — nunca pedimos pagamento em outra conta.')
PEDIDO_EQUIP = ('Os preços exibidos no site são únicos para empresa (CNPJ) e pessoa física (CPF). Para equipamentos, use o botão da '
                'página (Pedir orçamento ou Solicitar proposta) ou chame a SULLAB no WhatsApp (24) 99959-3100: a equipe confirma '
                'condições, frete, prazo e forma de pagamento. Pix somente na chave CNPJ 32.198.434/0001-34 — nunca pedimos '
                'pagamento em outra conta.')
ARMAZ = ('A temperatura, a validade e o cuidado depois de aberto variam de produto para produto e vêm no rótulo e na bula ou ficha '
         'do fabricante: siga essas instruções, confira a data de validade ao receber e não use produto vencido.')

# tipo -> (como aparece nas perguntas 3 e 4, pergunta 1, resposta 1, pergunta 2, resposta 2)
TIPOS = {
    'tubo': ('tubos a vácuo',
             'Qual tubo a vácuo devo usar em cada exame?',
             'Depende do exame: a cor da tampa indica o aditivo (por exemplo, EDTA para hemograma, citrato para coagulação, '
             'soro com gel separador para bioquímica). A página de cada tubo traz tampa, aditivo, volume e indicação. '
             f'Veja também o guia <a href="{GUIA_TUBO}">Qual tubo usar para cada exame</a>.',
             'Como guardar os tubos e até quando posso usar?',
             'Guarde na embalagem original, longe de calor excessivo e de luz direta, e use dentro da validade impressa na '
             'embalagem. Depois de vencido, o vácuo e o aditivo deixam de ser garantidos. Confirme as condições no rótulo do fabricante.'),
    'teste': ('testes rápidos',
              'Para que serve este teste rápido e como leio o resultado?',
              'Testes rápidos imunocromatográficos são de uso profissional e servem para triagem qualitativa in vitro. A leitura '
              'é feita pelas linhas C (controle) e T (teste), sempre dentro do tempo indicado na bula. Veja o guia '
              f'<a href="{GUIA_TESTE}">Como ler um teste rápido (linha C e T)</a>.',
              'Como armazenar o teste e qual é a validade?',
              'Siga o rótulo e a bula do fabricante: temperatura de armazenamento, validade e condições de uso (como deixar o '
              'teste atingir a temperatura indicada antes de abrir a embalagem). Confira a data de validade ao receber e não use '
              'teste vencido ou com embalagem violada.'),
    'meio_pronto': ('meios de cultura prontos',
                    'Para que servem os meios de cultura prontos?',
                    'São meios já preparados, em placas ou tubos, prontos para inocular: dispensam pesar, dissolver e esterilizar. '
                    'O meio, a base e a finalidade estão no nome e na ficha técnica de cada produto.',
                    'Como conservar o meio pronto e qual é a validade?',
                    'A temperatura e a validade constam no rótulo e na ficha técnica da página; meios prontos costumam ser mantidos '
                    'refrigerados e ao abrigo da luz. Como têm validade menor que a dos meios em pó, combine quantidade e prazo com '
                    'a equipe. Não use placa ou tubo vencido, ressecado ou com sinais de contaminação.'),
    'meio_po': ('meios de cultura desidratados',
                'Como preparar o meio de cultura desidratado?',
                'O meio em pó é dissolvido em água destilada ou deionizada, esterilizado e distribuído em placas ou tubos, '
                'conforme as instruções do rótulo do fabricante. A quantidade por litro, o pH final e as condições de '
                'esterilização variam de um meio para outro.',
                'Como guardar o meio em pó e qual é a validade?',
                'Mantenha o frasco bem fechado, em local seco e ao abrigo da luz, na temperatura indicada no rótulo. Pó que '
                'empedrou ou mudou de cor deve ser descartado. A validade do frasco fechado está impressa na embalagem.'),
    'bioquimica': ('reagentes de bioquímica',
                   'Como saber se o reagente é compatível com o meu analisador?',
                   'A compatibilidade depende do método e do equipamento. A ficha técnica da página traz a apresentação e, quando '
                   'informado, o método; se tiver dúvida, envie o modelo do seu analisador pelo WhatsApp antes de comprar.',
                   'Como armazenar o reagente e qual é a validade?', ARMAZ),
    'hemato': ('reagentes e controles de hematologia e coagulação',
               'Como escolher o reagente ou o controle certo para o meu equipamento?',
               'Diluentes, lisantes, controles e reagentes de coagulação são específicos do método e do equipamento. Veja na '
               'página a apresentação e a ficha técnica e, se tiver dúvida sobre compatibilidade, envie o modelo do seu '
               'analisador pelo WhatsApp antes de comprar.',
               'Como armazenar e qual é a validade?', ARMAZ),
    'sorologia': ('reagentes de sorologia e imunologia',
                  'Este reagente é de uso profissional?',
                  'Sim. Reagentes de sorologia e imunologia são produtos para diagnóstico in vitro, de uso profissional em '
                  'laboratório, específicos para cada exame e método. Siga sempre a bula do fabricante.',
                  'Como armazenar e qual é a validade?', ARMAZ),
    'controle': ('controles e calibradores',
                 'Para que servem controles e calibradores?',
                 'Controles verificam se o método e o equipamento estão dando resultados dentro do esperado, no controle de '
                 'qualidade do laboratório; calibradores servem para ajustar a calibração do método. Use conforme a bula do fabricante.',
                 'Como armazenar e qual é a validade?', ARMAZ),
    'reagente_pa': ('reagentes químicos P.A.',
                    'O que significa P.A. em um reagente químico?',
                    'P.A. quer dizer "para análise": reagente com grau de pureza adequado a análises de laboratório. Quando o '
                    'fabricante informa, o número CAS e o grau de pureza aparecem no nome e na ficha técnica de cada produto.',
                    'Como armazenar e manusear o reagente com segurança?',
                    'As condições variam por substância: siga o rótulo e a FISPQ (ficha de segurança) do fabricante, use EPI '
                    '(luvas, óculos e jaleco), mantenha o frasco bem fechado e respeite a validade quando houver. Produtos '
                    'sujeitos a controle (Polícia Federal ou Exército) só são vendidos com a documentação exigida.'),
    'vidraria': ('vidraria de laboratório',
                 'Como escolher a vidraria certa?',
                 'Veja na página o material, a capacidade e a classe, quando informados, e confira o uso: vidraria volumétrica '
                 '(balão, pipeta, bureta, proveta) serve para medir e não deve ser aquecida; béquer e Erlenmeyer servem para '
                 'preparar, misturar e aquecer.',
                 'Como cuidar e limpar a vidraria?',
                 'Inspecione trincas e lascas antes de cada uso, evite choques térmicos bruscos e lave conforme o procedimento do '
                 'seu laboratório. Vidraria danificada deve ser descartada. Se o item chegar com avaria, fale com a SULLAB pelo '
                 f'WhatsApp; veja a <a href="{SITE}/trocas-e-devolucoes.html">política de trocas e devoluções</a>.'),
    'descartavel': ('descartáveis e materiais de consumo',
                    'O produto é estéril e de uso único?',
                    'Depende do item: se é estéril ou não estéril, e se é de uso único, vem indicado no nome, na ficha técnica e na '
                    'embalagem de cada produto. Descarte os materiais usados conforme o plano de gerenciamento de resíduos do seu serviço.',
                    'Como armazenar e conferir a validade?',
                    'Guarde na embalagem original, em local limpo e seco, longe de calor e umidade, e confira a validade quando '
                    'houver. Item estéril com embalagem aberta ou violada não deve ser usado.'),
    'agulha': ('agulhas, seringas e lancetas',
               'Como escolher o calibre e o comprimento da agulha?',
               'O calibre (G) e o comprimento (mm) estão no nome e na ficha técnica. Quanto maior o número do calibre, mais fina '
               'é a agulha. A escolha depende do procedimento e do protocolo do seu serviço.',
               'Agulhas, seringas e lancetas são descartáveis?',
               'Sim, são itens de uso único: a esterilização e a validade estão indicadas na embalagem e na ficha técnica. '
               'Descarte em coletor para perfurocortantes, sem reencapar a agulha.'),
    'equipamento': ('equipamentos',
                    'O equipamento é vendido ou fornecido em comodato?',
                    'A página de cada equipamento informa o preço, quando há venda, ou se ele é fornecido em comodato ou aluguel, '
                    'mediante contrato. Consulte as condições pelo WhatsApp.',
                    'Qual é a voltagem e como funciona a instalação e a assistência?',
                    'A voltagem (110 V, 220 V ou bivolt) e as características constam na ficha técnica de cada modelo. Para '
                    'instalação, uso e assistência técnica, fale com a equipe pelo WhatsApp antes de comprar.'),
    'microbiologia': ('insumos de microbiologia',
                      'Para que serve este produto de microbiologia?',
                      'Insumos de microbiologia (suplementos e derivados de sangue para meios, corantes, discos de antibiograma, soluções '
                      'e reagentes) apoiam o preparo de meios, o isolamento, a identificação e o teste de sensibilidade. O uso e a '
                      'apresentação estão no nome e na ficha técnica; siga o rótulo e a bula do fabricante.',
                      'Como armazenar e qual é a validade?', ARMAZ),
    'geral': ('produtos',
              'Para que serve este produto?',
              'O uso, a apresentação e as características estão no nome e na ficha técnica da página. Em caso de dúvida sobre a '
              'indicação para o seu laboratório, fale com a equipe pelo WhatsApp antes de comprar.',
              'Como armazenar e qual é a validade?', ARMAZ),
}

CAT_TIPO = {
    'Tubos a vácuo': 'tubo', 'Testes rápidos': 'teste', 'Reagentes de bioquímica': 'bioquimica',
    'Reagentes de hematologia e coagulação': 'hemato', 'Reagentes de sorologia e imunologia': 'sorologia',
    'Controles e calibradores': 'controle', 'Reagentes químicos P.A.': 'reagente_pa', 'Vidraria de laboratório': 'vidraria',
    'Agulhas': 'agulha', 'Seringas e agulhas': 'agulha', 'Agulhas de coleta': 'agulha', 'Lancetas': 'agulha',
    'Centrífugas': 'equipamento', 'Microscópios': 'equipamento', 'Equipamentos e acessórios': 'equipamento',
    'Equipamentos de bioquímica': 'equipamento', 'Equipamentos de hematologia': 'equipamento',
    'Equipamentos veterinários': 'equipamento', 'Microbiologia': 'microbiologia',
    'Curativos': 'descartavel', 'Curativos, gaze e algodão': 'descartavel', 'Coletores de amostra': 'descartavel',
    'Pipetas e ponteiras': 'descartavel', 'Cubetas': 'descartavel', 'Lâminas e bisturis': 'descartavel',
}
MARCAS_DESCARTAVEL = ('CRAL', 'Clean', 'CRAL (Vacuplast)', 'SR', 'Neolab')
RX_PESO = re.compile(r'\b\d+[.,]?\d*\s?(?:grs?|g|kg)\b', re.I)


def tipo_produto(o):
    cat, marca, nome = o.cat, o.marca, o.h1.lower()
    tp = None
    if cat in CAT_TIPO:
        tp = CAT_TIPO[cat]
    elif cat == 'Meios de cultura':
        po = bool(RX_PESO.search(nome)) or 'cult pack' in nome or 'qsp' in nome
        tp = 'meio_po' if (marca == 'Biolog' or po) else 'meio_pronto'
    elif cat in ('Descartáveis e plásticos', 'Plásticos e vidraria'):
        tp = 'sorologia' if nome.startswith('soro anti') else ('descartavel' if marca in MARCAS_DESCARTAVEL else 'microbiologia')
    else:
        return 'geral'
    # exceções por nome/marca: o tipo vale para o tipo inteiro, então o que não cabe nele vai para um tipo mais genérico
    if tp == 'teste' and 'urina' in nome:
        return 'geral'                        # tira de urina não é imunocromatográfico (linhas C e T)
    if tp == 'agulha' and marca in ('Newprov', 'Biolog'):
        return 'microbiologia'                # agulha de repique (platina, níquel-cromo) é ferramenta reutilizável
    if tp in ('hemato', 'bioquimica', 'sorologia', 'controle') and marca in MARCAS_DESCARTAVEL:
        return 'descartavel'                  # ex.: pipeta de VHS CRAL na categoria de hematologia
    if tp == 'equipamento' and marca == 'Ebram':
        return 'bioquimica'                   # solução de limpeza de analisador
    return tp


def faq_do_tipo(tp):
    nome, q1, a1, q2, a2 = TIPOS[tp]
    return [(q1, a1), (q2, a2),
            (f'Como a SULLAB envia {nome} e emite a nota fiscal?', ENVIO),
            (f'Compro {nome} com CNPJ ou CPF? Como peço o orçamento?', PEDIDO_EQUIP if tp == 'equipamento' else PEDIDO)]


MARCA_FAQ = '<!--seo1112:faq-->'
PAR_GENERICO = ('O preço é o mesmo para empresa e pessoa física?', 'Como pago e recebo a nota fiscal?')
PAR_EQUIP = ('Como peço o orçamento?', 'Todo pedido sai com nota fiscal?')


def html_faq(perguntas):
    d = ''.join(f'<details><summary>{html.escape(q, quote=False)}</summary><p>{a}</p></details>' for q, a in perguntas)
    return f'<h2>Perguntas frequentes</h2><div class="faq">{MARCA_FAQ}{d}</div>'


RX_FAQ = re.compile(r'<h2>Perguntas frequentes</h2><div class="faq">(.*?)</div>', re.S)
RX_REL = re.compile(r'<h2>(?:Produtos relacionados|Outros [^<]*)</h2><div class="rel(?: rcards)?">.*?</div>\n?', re.S)
RX_ULTIMO_BLOCO = re.compile(r'(<footer class="siteftr">)')


def faq_pagina(t, o, rel, sp, tipos_cont):
    """Troca o FAQ genérico (2 perguntas iguais em todo o site) pelo FAQ do tipo; FAQ escrito à mão (4 perguntas próprias) fica."""
    tp = tipo_produto(o)
    novo = html_faq(faq_do_tipo(tp))
    m = RX_FAQ.search(t)
    if m:
        qs = tuple(limpo(x) for x in re.findall(r'<summary>(.*?)</summary>', m.group(1), re.S))
        if MARCA_FAQ not in m.group(1) and qs not in (PAR_GENERICO, PAR_EQUIP):
            tipos_cont['faq próprio mantido'] += 1
            return t
        t = t[:m.start()] + novo + t[m.end():]
    else:
        # sem FAQ (equipamentos e itens novos): entra antes do bloco de relacionados (ou do rodapé)
        m = RX_REL.search(t) or RX_ULTIMO_BLOCO.search(t)
        g = t.find('<!--seo0812:guias-->')
        pos = g if 0 <= g < m.start() else m.start()
        t = t[:pos] + novo + '\n' + t[pos:]
    tipos_cont[tp] += 1
    return sp.faq_ld(t)   # FAQPage do JSON-LD sempre montado a partir do HTML visível


# ---- relacionados: 4 a 6 links por página, mesma categoria/marca/nome, todo produto indexável recebe pelo menos 3
STOP = {'de', 'da', 'do', 'das', 'dos', 'com', 'para', 'em', 'e', 'a', 'o', 'ou', 'caixa', 'pacote', 'frasco', 'frascos', 'rack', 'un',
        'unids', 'unidade', 'unidades', 'embalagem', 'kit', 'tipo', 'ml', 'mm', 'cm', 'grs', 'litro', 'bio', 'c', 'x', 'p', 'cx', 'pct',
        'linha', 'sem', 'por', 'no', 'na', 'ao'}
MAX_REL, MIN_REL, ENTRADA_MIN = 6, 4, 3


def tokens_nome(s):
    s = re.sub(r'[^\wÀ-ÿ]+', ' ', s.lower())
    return {w for w in s.split() if len(w) >= 3 and not w.isdigit() and w not in STOP and not re.fullmatch(r'\d+\w{0,3}', w)}


def escolhe_relacionados(prods):
    """prods: lista de Prod indexáveis. Devolve {arquivo: [arquivos relacionados]}, determinístico.
    1) cada página escolhe 4 por afinidade (mesma marca, categoria, tipo e palavras do nome), preferindo os que ainda recebem poucos links;
    2) quem ficou com menos de 3 links de entrada ganha links de páginas parecidas que ainda têm vaga (até 6 saídas);
    3) as vagas restantes são preenchidas com as mais parecidas, de novo preferindo quem recebe menos."""
    prods = sorted(prods, key=lambda o: o.f)
    tk = {o.f: tokens_nome(o.h1) for o in prods}
    tp = {o.f: tipo_produto(o) for o in prods}
    por_cat = collections.defaultdict(list)
    for o in prods:
        por_cat[o.cat].append(o)

    def afin(a, b):
        s = 0.0
        if a.marca and a.marca == b.marca:
            s += 3
        if a.cat == b.cat:
            s += 2
        if tp[a.f] == tp[b.f]:
            s += 1
        if a.crumb and a.crumb == b.crumb:
            s += 1
        u = tk[a.f] | tk[b.f]
        if u:
            s += 6 * len(tk[a.f] & tk[b.f]) / len(u)
        return s
    # candidatos por página: os 40 mais afins (a conta é feita só dentro de categoria, marca ou tipo; o resto vem da reparação)
    cand = {}
    for o in prods:
        pool = {q.f: q for q in por_cat[o.cat]}
        pool.update({q.f: q for q in prods if q.marca and q.marca == o.marca and tp[q.f] == tp[o.f]})
        pool.pop(o.f, None)
        if len(pool) < 12:
            pool.update({q.f: q for q in prods if tp[q.f] == tp[o.f] and q.f != o.f})
        if len(pool) < 12:
            pool.update({q.f: q for q in prods if q.crumb == o.crumb and q.f != o.f})
        cand[o.f] = sorted(pool.values(), key=lambda q: (-afin(o, q), q.f))[:40]
    saida = {o.f: [] for o in prods}
    entra = collections.Counter()
    ordem = {o.f: o for o in prods}

    def pega(o, k, teto):
        vistos = set(saida[o.f])
        pontos = []
        for i, q in enumerate(cand[o.f]):
            if q.f in vistos or entra[q.f] >= teto:
                continue
            pontos.append((afin(o, q) - 0.45 * entra[q.f] - 0.02 * i, q.f))
        pontos.sort(key=lambda x: (-x[0], x[1]))
        for _, f in pontos[:k]:
            saida[o.f].append(f)
            entra[f] += 1
    for o in prods:                      # 1) 4 por afinidade, sem estourar 12 links de entrada
        pega(o, MIN_REL, 12)
    # 2) reparação: quem tem menos de 3 links de entrada
    for q in sorted(prods, key=lambda x: (entra[x.f], x.f)):
        if entra[q.f] >= ENTRADA_MIN:
            continue
        fontes = [p for p in prods if p.f != q.f and q.f not in saida[p.f] and len(saida[p.f]) < MAX_REL]
        fontes.sort(key=lambda p: (-afin(p, q), len(saida[p.f]), p.f))
        for p in fontes[:ENTRADA_MIN - entra[q.f]]:
            saida[p.f].append(q.f)
            entra[q.f] += 1
    # 3) preenche até 6 saídas
    for o in prods:
        falta = MAX_REL - len(saida[o.f])
        if falta > 0:
            pega(o, falta, 14)
        if len(saida[o.f]) < MIN_REL:
            pega(o, MIN_REL - len(saida[o.f]), 10 ** 9)
    # 4) acaso ainda falte entrada (muito raro): repete a reparação sem teto de saída
    for q in prods:
        while entra[q.f] < ENTRADA_MIN:
            fontes = [p for p in prods if p.f != q.f and q.f not in saida[p.f]]
            p = sorted(fontes, key=lambda p: (len(saida[p.f]), -afin(p, q), p.f))[0]
            saida[p.f].append(q.f)
            entra[q.f] += 1
    return saida, entra


_CAT = None


def dados_catalogo():
    global _CAT
    if _CAT is None:
        _CAT = {str(x['c']).lower(): x for x in json.load(open(R + 'data/catalogo.json', encoding='utf-8'))}
    return _CAT


def brl(v):
    return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def cartao(q):
    """Cartão leve (miniatura img/t/ já existente, lazy, 160x160) no mesmo molde dos 'Produtos relacionados' que já existiam."""
    cat = dados_catalogo()
    sku = str((q.pj or {}).get('sku', '')).lower()
    ks = [q.codigo.lower(), q.codigo.lower().replace('bio-', ''), sku, sku.replace('bio-', '')]
    x = next((cat[k] for k in ks if k and k in cat), None)
    nome = q.h1
    url = f'{SITE}/{q.f}'
    img = ''
    if x and x.get('t') and os.path.exists(R + x['t']):
        t = f'{SITE}/{x["t"]}'
        grande = x.get('img') or ''
        grande = grande if grande.startswith('http') else (f'{SITE}/{grande.lstrip("/")}' if grande else '')
        sr = f' srcset="{t} 320w, {grande} 1000w" sizes="(max-width:700px) 40vw, 170px"' if grande and grande != t else ''
        img = f'<img decoding="async" src="{t}"{sr} alt="{esc(nome)}" loading="lazy" width="160" height="160">'
    preco = f'<b class="rp">{brl(q.preco)}</b>' if q.preco > 0 else '<b class="rp sc">Sob consulta</b>'
    return (f'<a class="rc" href="{url}">{img}<span class="rn">{html.escape(nome, quote=False)}</span>{preco}'
            '<span class="rv">Ver produto</span></a>')


def bloco_relacionados(fs, pags):
    return ('<h2>Produtos relacionados</h2><div class="rel rcards">\n' + '\n'.join(cartao(pags[f]) for f in fs) + '\n</div>\n')


def faq_e_relacionados(rel):
    pags = produtos()
    sp = carrega('seo_paginas')
    idx = [o for o in pags.values() if o.indexavel]
    saida, entra = escolhe_relacionados(idx)
    cont = collections.Counter()
    n = 0
    for o in idx:
        t = o0 = o.t
        t = faq_pagina(t, o, rel, sp, cont)
        bl = bloco_relacionados(saida[o.f], pags)
        m = RX_REL.search(t)
        if m:
            t = t[:m.start()] + bl + t[m.end():]
        else:
            k = t.index('<footer class="siteftr">')
            t = t[:k] + bl + t[k:]
        n += grava(o.f, t, o0)
        o.t = t
    vals = [entra[o.f] for o in idx]
    rel['produtos: páginas com FAQ do tipo / FAQ próprio mantido'] = f'{sum(v for k, v in cont.items() if k != "faq próprio mantido")} / {cont["faq próprio mantido"]}'
    rel['produtos: FAQ por tipo'] = dict(sorted((k, v) for k, v in cont.items() if k != 'faq próprio mantido'))
    rel['relacionados: páginas indexáveis'] = len(idx)
    rel['relacionados: links de saída por página (mín/máx)'] = f'{min(len(v) for v in saida.values())}/{max(len(v) for v in saida.values())}'
    rel['relacionados: links de entrada por produto (mín/mediana/máx)'] = f'{min(vals)}/{sorted(vals)[len(vals) // 2]}/{max(vals)}'
    return n


# ---------------------------------------------------------------------------------------------------- principal
def main(quieto=False):
    rel = collections.OrderedDict()
    mud = {}
    mud['feed-google.xml'] = feed(rel)
    mud['categorias (abaixo)'] = categorias_abaixo(rel)
    mud['duplicatas'] = duplicatas(rel)
    mud['404'] = pagina_404(rel)
    mud['produtos (FAQ e relacionados)'] = faq_e_relacionados(rel)
    if not quieto:
        print('lote2:', {k: v for k, v in mud.items() if v})
        for k, v in rel.items():
            print('  ', k, v)
    return sum(mud.values())


if __name__ == '__main__':
    main()
