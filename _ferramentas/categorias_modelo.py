#!/usr/bin/env python3
"""Páginas de categoria no modelo aprovado pelo dono em 08/12/2026 (testes-rapidos.html e tubos-a-vacuo.html). Idempotente.
  python3 -I _ferramentas/categorias_modelo.py [--dry]

O que faz, em cada categoria/*.html que ainda está no desenho antigo (lista de texto):
  - faixa azul no topo (migalha, H1, frase curta e selos), grade de cartões pequenos (.it .ft .cb .tp .nm .ch .pk .pr .cpr),
    5 por linha no computador, 3 no tablet e 2 no celular; os textos que ficavam antes da lista (texto de apresentação, botão,
    tabela comparativa) e a lista de perguntas frequentes vão para baixo da grade, com a faixa "Sobre ..." como no modelo;
  - mantém TUDO que está no <head> (title, description, canonical, og:, JSON-LD) e o texto do H1: só entram o link da fonte Poppins
    e o <style id="mqcss"> (copiado do modelo, então ajuste o modelo e rode de novo para propagar);
  - a lista de produtos é a mesma da página de hoje (mesma ordem, mesmos links /p/ e o mesmo link do botão ?carrinho=...);
    o script confere isso antes de gravar;
  - cartão: foto (miniatura img/t/ 320 px WebP do data/catalogo.json; img/cat/<código>.jpg se existir), marca, nome curto,
    embalagem/medida em chips, código, preço e botão. O nome completo continua no HTML (nome curto + chips).
  - preço = data/precos.json[código][1] (o mesmo valor da página do produto, do carrinho e da home). Item sem preço no site fica
    "Preço sob consulta" + "Ver produto" (como já era); equipamentos em comodato ficam "Comodato / aluguel".
  - foto: NUNCA usa foto de outro produto. Sem foto própria (sem registro no catálogo, logo da SULLAB no lugar da foto, ou foto
    repartida com produto de outra linha) mostra "Foto em breve". Foto repartida entre tamanhos/voltagens do MESMO produto
    (mesmas 3 primeiras palavras do nome) é aceita.
  - as 8 primeiras imagens (1ª linha) carregam na hora; as demais têm loading="lazy". Todas têm width e height.
  - categorias com 100+ produtos recebem content-visibility:auto (a página renderiza só o que aparece).

Não mexe em: categoria/testes-rapidos.html e tubos-a-vacuo.html (os modelos), scalps-e-coleta.html e seringas.html (redirecionamentos),
reagentes-bioquimica.html (duplicata, canonical em reagentes-de-bioquimica).

Páginas já convertidas: o script só atualiza o <style id="mqcss"> (a partir do modelo) e o preço/botão de cada cartão a partir de
data/precos.json (o robô de preço Biolog só troca preço dentro de <a>, não enxerga o cartão: rode este script depois dele).

O grid usa class="grid gv cm": o conversao_paginas.py só refaz a grade de <div class="grid"> puro, então não desfaz este layout.
O lote de SEO (seo_lote1_dez2026.py) mexe só em title/description das categorias; não entra em conflito.
"""
import glob
import html
import json
import os
import re
import sys
import urllib.parse

from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SITE = 'https://lojasullabrj.com.br'
DRY = '--dry' in sys.argv
MODELOS = {'categoria/testes-rapidos.html', 'categoria/tubos-a-vacuo.html'}
NAO_MEXER = {'categoria/scalps-e-coleta.html', 'categoria/seringas.html', 'categoria/reagentes-bioquimica.html'}
GRANDE = 100          # a partir de quantos produtos a categoria ganha content-visibility:auto
EAGER = 8             # imagens da 1ª linha (sem lazy)
FOTO_COMPARTILHADA_OK = set()   # códigos que o dono autorizar a usar foto repartida com outra linha

PILLS = '<div class="pills"><span>Nota fiscal NF-e</span><span>Envio para todo o Brasil</span><span>Distribuidora há 40 anos</span></div>'
FONTE = ('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&display=swap" rel="stylesheet">')

# CSS só das categorias novas (escopo .cm); o resto vem do modelo
CSS_EXTRA = """
.mq .gv.cm .it{position:relative}
.mq .gv.cm .it .nm::after{content:"";position:absolute;inset:0;z-index:1}
.mq .gv.cm .it .cpr{position:relative;z-index:2}
.mq .gv.cm .it:hover .nm{text-decoration:underline}
.mq .gv.cm .it h3{-webkit-line-clamp:3}
.mq .gv.cm .it .ch span{white-space:normal;line-height:1.35;padding:1px 8px}
.mq .gv.cm .it .fb{display:flex;align-items:center;justify-content:center;aspect-ratio:640/449;background:#fff;color:#8793a3;font-size:12.5px;font-weight:600}
.mq .gv.cm.sq .it .ft img,.mq .gv.cm.sq .it .fb{aspect-ratio:1/1}
.mq .gv.cm .it .pr .sc{color:#556272;font-size:12.5px;font-weight:600;white-space:normal}
.mq .gv.cm .it .cpr.ver{background:#1f3a5f}.mq .gv.cm .it .cpr.ver:hover{background:#172c48}
.mq .gv.cm.big .it{content-visibility:auto;contain-intrinsic-size:auto 400px}
.mq .fxwrap{margin:0 0 16px}.mq .tipos{margin:0 0 16px!important;font-size:14px;line-height:1.7}.mq .tipos a{color:#1f3a5f;font-weight:600}
"""


def le(f):
    return open(R + f, encoding='utf-8').read()


def esc(s):
    return html.escape(s, quote=True)


def brl(v):
    return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


# ------------------------------------------------------------------------------------------------ dados
CAT = {x['c']: x for x in json.load(open(R + 'data/catalogo.json', encoding='utf-8'))}
PRE = json.load(open(R + 'data/precos.json', encoding='utf-8'))


def local(src):
    rel = re.sub(r'^https?://[^/]+/', '', src or '').split('?')[0].lstrip('/')
    return rel


def stem(nome):
    palavras = re.findall(r'[a-zà-ú]+', re.split(r'\s+[—–·]\s+', nome.lower())[0])
    return ' '.join(palavras[:3])


def _grupos():
    g = {}
    for x in CAT.values():
        g.setdefault(local(x['img']), []).append(x)
    return g


GRUPOS = _grupos()
_dim = {}


def dims(rel):
    if rel not in _dim:
        with Image.open(R + rel) as im:
            _dim[rel] = im.size
    return _dim[rel]


def foto(codigo):
    """(caminho relativo, largura, altura, motivo_sem_foto)"""
    x = CAT.get(codigo)
    if not x:
        return None, 0, 0, 'sem registro no catálogo'
    cat = f'img/cat/{codigo.replace(" ", "")}.jpg'
    if os.path.isfile(R + cat):
        return cat, 640, 449, None
    orig = local(x['img'])
    if 'logo-sullab' in orig or not orig:
        return None, 0, 0, 'só a logo da SULLAB'
    grupo = GRUPOS.get(orig, [x])
    if len(grupo) > 1 and codigo not in FOTO_COMPARTILHADA_OK and len({stem(g['n']) for g in grupo}) > 1:
        return None, 0, 0, 'foto repartida com outra linha de produto'
    t = x.get('t')
    rel = t if t and os.path.isfile(R + t) else (orig if os.path.isfile(R + orig) else None)
    if not rel:
        return None, 0, 0, 'arquivo da foto não existe'
    w, h = dims(rel)
    return rel, w, h, None


def preco(codigo):
    p = PRE.get(codigo)
    return p[1] if isinstance(p, list) and len(p) > 1 and p[1] else 0


# ------------------------------------------------------------------------------------------------ nome curto + chips
SEP = re.compile(r'\s+[—–]\s+|\s+·\s+')
RX_PACK = re.compile(r'\s((?:caixa|cx|pacote|pcte|pct|frasco|fr|rack|rolo|saco|kit)\s+c/\s*\d.*)$', re.I)


def parte(nome):
    segs = [s.strip() for s in SEP.split(nome) if s.strip()]
    core, extras = segs[0], segs[1:]
    if not extras:
        m = RX_PACK.search(core)
        if m and m.start() >= 6:
            core, extras = core[:m.start()].rstrip(' -,'), [m.group(1).strip()]
    return core, extras


def bloco_preco(kind, codigo, prc_txt=''):
    if kind == 'eq':
        return f'<div class="pr"><span class="sc">{esc(prc_txt or "Comodato / aluguel")}</span></div>'
    v = preco(codigo) if kind == 'cart' else 0
    if v:
        return f'<div class="pr"><b>{brl(v)}</b></div>'
    return '<div class="pr"><span class="sc">Preço sob consulta</span></div>'


# ------------------------------------------------------------------------------------------------ itens da página antiga
RX_IT = re.compile(r'<div class="it"><a class="nm" href="([^"]+)">(.*?)</a>(.*?)</div>$', re.S)
RX_EQ = re.compile(r'<a href="([^"]+)"><span class="nm">(.*?)</span><span class="prc">(.*?)</span><span class="cs">cód\. (.*?)</span></a>$', re.S)


def itens_antigos(grade):
    out = []
    for ln in grade.split('\n'):
        ln = ln.strip()
        if not ln:
            continue
        m = RX_IT.match(ln)
        if m:
            url, nome, resto = m.groups()
            nome = html.unescape(nome)
            cs = re.search(r'<span class="cs">cód\. (.*?)</span>', resto)
            cr = re.search(r'<a class="cpr" href="([^"]*carrinho=([^:&"]+):[^"]*)"', resto)
            if cr:
                out.append(dict(kind='cart', url=url, nome=nome, codigo=urllib.parse.unquote(cr.group(2)), href=cr.group(1)))
            else:
                out.append(dict(kind='vp', url=url, nome=nome, codigo=html.unescape(cs.group(1)) if cs else ''))
            continue
        m = RX_EQ.match(ln)
        if m:
            url, nome, prc, cod = m.groups()
            out.append(dict(kind='eq', url=url, nome=html.unescape(nome), codigo=html.unescape(cod), prc=html.unescape(re.sub(r'\s*→\s*$', '', prc))))
            continue
        raise ValueError('linha de produto não reconhecida: ' + ln[:120])
    return out


def cartao(i, pos, marca_padrao):
    core, extras = parte(i['nome'])
    codigo = i['codigo']
    rel, w, h, motivo = foto(codigo)
    if rel:
        lazy = '' if pos < EAGER else ' loading="lazy"'
        ft = f'<img src="/{rel}" alt="{esc(core)}" width="{w}" height="{h}"{lazy} decoding="async">'
    else:
        ft = '<span class="fb">Foto em breve</span>'
    marca = (CAT.get(codigo) or {}).get('m') or marca_padrao
    chips = f'<div class="ch">{"".join("<span>" + esc(e) + "</span>" for e in extras)}</div>' if extras else ''
    pk = f'<div class="pk">Cód. {esc(codigo)}</div>' if codigo else ''
    if i['kind'] == 'cart':
        btn = f'<a class="cpr" href="{i["href"]}" rel="nofollow">Pedir orçamento</a>'
    else:
        btn = f'<a class="cpr ver" href="{i["url"]}" aria-label="Ver produto: {esc(i["nome"])}">Ver produto</a>'
    h_ = (f'<div class="it" data-c="{esc(codigo)}" data-k="{i["kind"]}"><div class="ft">{ft}</div><div class="cb">'
          f'<span class="tp">{esc(marca)}</span><h3><a class="nm" href="{i["url"]}">{esc(core)}</a></h3>{chips}{pk}'
          f'{bloco_preco(i["kind"], codigo, i.get("prc", ""))}{btn}</div></div>')
    return h_, rel, motivo


# ------------------------------------------------------------------------------------------------ CSS do modelo
def css_modelo():
    m = le('categoria/testes-rapidos.html')
    mq = re.search(r'<style id="mqcss">\n(.*?)</style>', m, re.S).group(1)
    gv = re.search(r'(\.grid\.gv\{grid-template-columns:repeat\(auto-fill.*?)</style>', m, re.S).group(1)
    return '<style id="mqcss">\n' + gv + '\n' + mq + CSS_EXTRA + '</style>'


# ------------------------------------------------------------------------------------------------ conversão
RX_PAG = re.compile(
    r'^(?P<head>.*?)(?P<bt><body[^>]*>)?\s*<div class="wrap">\s*(?P<top><div class="top">.*?</div>)\s*'
    r'<div class="crumb">(?P<crumb>.*?)</div>\s*<h1(?P<h1a>[^>]*)>(?P<h1>.*?)</h1>(?P<pre>.*?)'
    r'<h2>(?P<h2>[^<]*\(\d+\))</h2>\s*(?P<fx><div class="fxwrap">.*?</div>)?\s*'
    r'<div class="grid">\n(?P<grade>.*?)\n</div>(?P<post>.*)$', re.S)


def converte(f, t, rel_stat):
    m = RX_PAG.match(t)
    if not m:
        raise ValueError(f'{f}: estrutura inesperada')
    itens = itens_antigos(m.group('grade'))
    h2 = m.group('h2')
    n = len(itens)
    nome_cat = re.sub(r'^Produtos de\s+', '', re.sub(r'\s*\(\d+\)$', '', h2))
    marca_padrao = nome_cat
    cartoes, sem_foto, usa_cat = [], [], False
    for pos, i in enumerate(itens):
        h_, rel, motivo = cartao(i, pos, marca_padrao)
        cartoes.append(h_)
        if rel and rel.startswith('img/cat/'):
            usa_cat = True
        if not rel:
            sem_foto.append((i['codigo'], motivo))
    rel_stat.update(n=n, sem_foto=sem_foto)
    pre = m.group('pre')
    tipos = ''
    mt = re.search(r'<!--seo0812:tipos-->.*?<!--/seo0812:tipos-->', pre, re.S)
    if mt:
        tipos = mt.group(0)
        pre = pre.replace(tipos, '')
    cls = 'grid gv cm' + ('' if usa_cat else ' sq') + (' big' if n >= GRANDE else '')
    frase = (f'{n} produto{"s" if n != 1 else ""} com nota fiscal (NF-e) e envio para todo o Brasil. '
             'Preço único para CNPJ e CPF.')
    novo = (
        m.group('head') + (m.group('bt') or '</head>\n<body>') + '\n<div class="wrap">\n' + m.group('top') + '\n</div>\n'
        f'<header class="hero"><div class="mqin"><div class="crumb">{m.group("crumb")}</div>'
        f'<h1{m.group("h1a")}>{m.group("h1")}</h1><p>{frase}</p>{PILLS}</div></header>\n'
        f'<main class="mq"><div class="mqin">\n<h2 class="sr">{h2}</h2>\n'
        + tipos + (m.group('fx') + '\n' if m.group('fx') else '')
        + f'<div class="{cls}">\n' + '\n'.join(cartoes) + '\n</div>\n</div></main>\n'
        '<section class="mqb help"><div class="mqin"><h3>Quer cotar mais de um produto?</h3>'
        '<p>Fale com a SULLAB e informe o nome do seu laboratório.</p>'
        '<a class="wab" href="https://wa.me/5524999593100" target="_blank" rel="noopener">WhatsApp (24) 99959-3100</a></div></section>\n'
        f'<div class="wrap">\n<h2>Sobre {nome_cat}</h2>' + pre.lstrip('\n') + m.group('post').lstrip('\n')
    )
    # confere a lista de produtos: mesmos links, mesma ordem
    antes = [i['url'] for i in itens]
    depois = re.findall(r'<a class="nm" href="([^"]+)">', novo)
    assert antes == depois, f'{f}: lista de produtos mudou'
    novo = novo.replace('</head>', FONTE + '\n' + css_modelo() + '\n</head>', 1)
    return novo, itens


def sincroniza(f, t):
    """Página já convertida: CSS do modelo + preço de cada cartão (data/precos.json)."""
    t = re.sub(r'<style id="mqcss">.*?</style>', lambda _: css_modelo(), t, count=1, flags=re.S)

    def troca(m):
        kind, codigo = m.group(2), html.unescape(m.group(1))
        if kind != 'cart':
            return m.group(0)
        return m.group(0).replace(m.group(3), bloco_preco('cart', codigo), 1)
    t = re.sub(r'<div class="it" data-c="([^"]*)" data-k="(\w+)">.*?(<div class="pr">.*?</div>)', troca, t, flags=re.S)
    return t


def main():
    resumo = []
    sem_total = []
    for f in sorted(glob.glob(R + 'categoria/*.html')):
        rel = os.path.relpath(f, R)
        if rel in MODELOS or rel in NAO_MEXER:
            continue
        t = le(rel)
        st = {}
        if 'id="mqcss"' in t:
            novo = sincroniza(rel, t)
            acao = 'já convertida'
        else:
            if '<div class="grid">' not in t:
                print(f'{rel}: sem grade, ignorada')
                continue
            novo, _ = converte(rel, t, st)
            acao = 'convertida'
        mudou = novo != t
        if mudou and not DRY:
            open(f, 'w', encoding='utf-8').write(novo)
        resumo.append((rel, acao, mudou, st.get('n'), len(st.get('sem_foto', [])), len(novo.encode('utf-8'))))
        sem_total += [(rel,) + x for x in st.get('sem_foto', [])]
    for r in resumo:
        print(f'{r[0]:55s} {r[1]:14s} {"alterada" if r[2] else "igual":9s} produtos={r[3]} sem_foto={r[4]} bytes={r[5]}')
    if sem_total:
        print('\nFoto em breve:')
        for r in sem_total:
            print('  ', *r)
    if DRY:
        print('\n(--dry: nada foi gravado)')


if __name__ == '__main__':
    main()
