#!/usr/bin/env python3
"""Lote 3 de guias de SEO (11/12/2026): 13 guias pedidos pelos dados do Search Console (90 dias) + 3 opcionais
(dessecador, tubo Falcon, câmara de Neubauer) e novo título/descrição de 2 guias que aparecem bem e não recebem clique.

Reutiliza montar() de gerar_guias_seo.py (mesmo molde e JSON-LD Article/FAQPage/BreadcrumbList), com o molde atual
guia/agar-citrato-de-simmons.html (rodapé e rastreio de hoje). Idempotente. Não mexe em preço.
Uso: python3 -I _ferramentas/gerar_guias_seo_lote3.py   (--dry só confere e não grava)

O que faz:
 1. cria guia/<slug>.html de cada guia;
 2. sitemap-paginas.xml (bloco seo1112:sitemap) e lastmod dos guias/índice alterados;
 3. guia/index.html: lista por seção (ordem alfabética do título), novas seções e contagem de guias;
 4. páginas de produto: bloco 'Guias relacionados' (marcador seo1112:guia), logo após o bloco 'Sobre este meio' (seo0812:sobre)
    ou o botão 'Ver na loja';
 5. categorias de meios de cultura: itens na lista 'Guias relacionados' (marcador seo1112:li);
 6. título/descrição (e og) de tubo-edta-ambar-para-que-serve e agar-tsi-como-ler.
Rodapé: já traz 'Todos os guias →' em todas as páginas (seo0812:rodape); não se acrescenta guia a guia.
Depois de rodar seo_paginas.py/miniaturas.py/adiciona_*.py (que refazem páginas de produto e categoria), rode este de novo.
"""
import html, importlib.util, json, os, re, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SITE = 'https://lojasullabrj.com.br'
DATA = '2026-12-11'
DRY = '--dry' in sys.argv

_sp = importlib.util.spec_from_file_location('gerar_guias_seo', R + '_ferramentas/gerar_guias_seo.py')
gg = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(gg)
gg.DATA = DATA

# ---------------------------------------------------------------- conteúdo (texto dos guias)
# [[chave]] vira /p/<slug>.html (S abaixo) ou [[slug-direto]]. Só fatos de microbiologia/análises clínicas consolidados ou das fichas do site.
S = dict(
 lb_caldo_len250='caldo-luria-bertani-lenox-250grs-bio-0033', lb_caldo_len500='caldo-luria-bertani-lenox-500grs-200226',
 lb_caldo_mil250='caldo-luria-bertani-miller-250grs-bio-0034', lb_caldo_mil500='caldo-luria-bertani-miller-500grs-200124',
 lb_agar_len250='agar-luria-bertani-lenox-250grs-bio-0013', lb_agar_len500='agar-luria-bertani-lenox-500grs-200225',
 lb_agar_mil250='agar-luria-bertani-miller-250grs-200260', lb_agar_mil500='agar-luria-bertani-miller-500grs-200088',
 cet_pl90='agar-cetrimide-pcte-c-10-placas-90x15-mm-pa08', cet_pl60='agar-cetrimide-pcte-c-08-placas-60x10-mm-pa07',
 cet_tubo='agar-cetrimide-caixa-c-10-tubos-pa53', cet_base='agar-cetrimide-seletivo-base-500grs-200345',
 choc_pl='agar-chocolate-suplementado-9015-mm-caixa-c-10-placas-pa09', choc_tubo='agar-chocolate-suplementado-caixa-c-8-tubos-pa54',
 choc_tm='agar-chocolate-thayer-martin-9015-mm-caixa-c-10-biplacas-pa42', choc_sg='agar-sangue-chocolate-pcte-c-10-biplacas-90x15-mm-pa45',
 choc_tri='agar-sangue-chocolate-mac-conkey-9015-mm-caixa-c-10-triplacas-pa334', gc_base='agar-gc-base-p-preparo-agar-chocolate-500grs-200261',
 sangue_col='agar-sangue-de-carneiro-base-columbia-9015-mm-caixa-c-10-placas-pa27',
 emb_lev100='agar-emb-segundo-levine-100grs-200114', emb_lev250='agar-emb-segundo-levine-250grs-200457', emb_lev500='agar-emb-segundo-levine-500grs-200029',
 emb_tea100='agar-emb-segundo-teague-100grs-200059', emb_tea500='agar-emb-segundo-teague-500grs-bio-200011',
 emb_pl='agar-teague-pcte-c-10-placas-90x15-mm-pa34', emb_bi='agar-sangue-teague-pcte-c-10-biplacas-90x15-mm-pa47',
 mac90='agar-macconkey-9015-mm-caixa-c-10-placas-pa15',
 agb250='agar-bacteriologico-250grs-200099', agb500='agar-bacteriologico-500grs-200026', agb5k='agar-bacteriologico-5-kg-201026', agb10k='agar-bacteriologico-10-kg-202026',
 agb_sache='cult-pack-agar-bacteriologico-sache-15-g-pa125', agar_puro='agar-agar-puro-nao-bacteriologico-500grs-001000', gelatina='gelatina-bacteriologica-500grs-200386',
 bda_pl='agar-batata-dextrose-pcte-c-10-placas-90x15-mm-pa03', bda_fr='agar-batata-dextrose-frasco-c-100-ml-pa99',
 bda250='agar-batata-dextrosado-250grs-200240', bda500='agar-batata-dextrosado-500grs-200272', bda_caldo='caldo-batata-dextrosado-500grs-200107',
 bda_cult='cult-pack-agar-batata-dextrose-qsp-1000-ml-pa126', yma='agar-yma-agar-manitol-extrato-levedura-500grs-200297',
 ec250='caldo-ec-e-coli-250grs-200199', ec500='caldo-ec-e-coli-500grs-bio-200385',
 ecmug_com='caldo-ec-mug-com-triptofano-meio-fluorogenico-500grs-200408', ecmug_sem='caldo-ec-mug-sem-triptofano-meio-fluorogenico-500grs-200373',
 vb_caldo='caldo-bile-2-verde-brilhante-4-caixa-c-10-tubos-pa87',
)

GUIAS = [
 dict(
  slug='meio-luria-bertani-lb-para-que-serve',
  title='Meio Luria Bertani (LB): caldo x ágar e para que serve | SULLAB',
  h1='Meio Luria Bertani (LB): para que serve e qual a diferença entre caldo e ágar',
  desc='Meio Luria Bertani (LB): para que serve, diferença entre caldo e ágar, Miller x Lennox e como usar para cultivar E. coli em biologia molecular.',
  lead='O meio Luria Bertani (LB) é um meio de cultura rico e não seletivo, o mais usado para crescer <em>Escherichia coli</em> em laboratórios de <strong>biologia molecular</strong>. Ele existe em duas formas: o <strong>caldo LB</strong>, líquido, para multiplicar a cultura, e o <strong>ágar LB</strong>, sólido, para isolar colônias em placa.',
  cta=('Ver o caldo Luria Bertani (500 g)', 'caldo-luria-bertani-lenox-500grs-200226'),
  prods=['lb_caldo_len250','lb_caldo_len500','lb_caldo_mil250','lb_caldo_mil500','lb_agar_len250','lb_agar_len500','lb_agar_mil250','lb_agar_mil500'],
  cats=['meios-de-cultura-desidratados','caldos-de-cultura'],
  resumo='Meio rico para cultivar E. coli em biologia molecular. O caldo multiplica a cultura; o ágar isola colônias em placa.',
  body='''
  <h2>Para que serve o meio LB</h2>
  <p>O LB é um meio de <strong>cultivo</strong>, não de identificação. Ele alimenta bem a <em>E. coli</em> e por isso é a base de rotinas como preparo de células para transformação, multiplicação de bactérias que carregam plasmídeos, extração de DNA plasmidial e produção de proteínas recombinantes. Não é um meio para diagnóstico clínico: para isso o laboratório usa meios seletivos e diferenciais, como o <a href="/guia/agar-macconkey-para-que-serve.html">ágar MacConkey</a>.</p>

  <h2>O que tem dentro do LB</h2>
  <ul>
    <li><strong>Peptona de caseína (triptona):</strong> fonte de aminoácidos e peptídeos.</li>
    <li><strong>Extrato de levedura:</strong> vitaminas e fatores de crescimento.</li>
    <li><strong>Cloreto de sódio:</strong> mantém o equilíbrio osmótico.</li>
    <li><strong>Ágar</strong> (só na versão sólida): agente gelificante. Veja o <a href="/guia/agar-bacteriologico-agar-agar-o-que-e.html">guia do ágar bacteriológico</a>.</li>
  </ul>

  <h2>Caldo LB ou ágar LB?</h2>
  <table>
    <tr><th></th><th>Caldo LB</th><th>Ágar LB</th></tr>
    <tr><td>Aspecto</td><td>Líquido</td><td>Sólido, em placa</td></tr>
    <tr><td>Uso típico</td><td>Multiplicar a cultura, preparar pré-inóculo, extrair plasmídeo</td><td>Isolar colônias, contar, selecionar transformantes</td></tr>
    <tr><td>Resultado</td><td>Turvação do meio</td><td>Colônias separadas</td></tr>
  </table>
  <p>Na prática, a colônia vem da placa de ágar e é transferida para um tubo de caldo para crescer em volume.</p>

  <h2>Miller ou Lennox: qual a diferença?</h2>
  <p>São as duas formulações mais usadas e diferem principalmente na quantidade de sal: a <strong>Miller</strong> tem mais cloreto de sódio que a <strong>Lennox</strong> (na literatura, cerca de 10 g/L contra 5 g/L). Existe ainda a variante de baixo sal (Luria, cerca de 0,5 g/L), menos comum e usada em protocolos específicos. A escolha costuma seguir o protocolo do laboratório ou do artigo que está sendo reproduzido. Na loja, a formulação Lennox aparece escrita como "Lenox" no nome de alguns produtos.</p>

  <h2>Antibiótico no meio</h2>
  <p>Para selecionar bactérias que receberam um plasmídeo, o antibiótico é adicionado <strong>depois</strong> de esterilizar o meio e deixar esfriar até uma temperatura que o frasco possa ser segurado com a mão, em geral perto de 50 °C. Colocar o antibiótico no meio muito quente o degrada. A concentração segue o protocolo do plasmídeo.</p>

  <h2>Cuidados no preparo</h2>
  <ul>
    <li>Dissolva o pó e esterilize conforme as instruções do rótulo do fabricante.</li>
    <li>Use água purificada e vidraria bem enxaguada.</li>
    <li>Guarde o pó bem fechado, seco e ao abrigo da luz; descarte o que empedrar ou mudar de cor.</li>
    <li>Não reaqueça várias vezes o ágar já preparado.</li>
  </ul>

  <h2>Quais apresentações a SULLAB tem</h2>
  <ul>
    <li>Caldo Luria Bertani Lennox: <a href="[[lb_caldo_len250]]">250 g</a> e <a href="[[lb_caldo_len500]]">500 g</a>.</li>
    <li>Caldo Luria Bertani Miller: <a href="[[lb_caldo_mil250]]">250 g</a> e <a href="[[lb_caldo_mil500]]">500 g</a>.</li>
    <li>Ágar Luria Bertani Lennox: <a href="[[lb_agar_len250]]">250 g</a> e <a href="[[lb_agar_len500]]">500 g</a>.</li>
    <li>Ágar Luria Bertani Miller: <a href="[[lb_agar_mil250]]">250 g</a> e <a href="[[lb_agar_mil500]]">500 g</a>.</li>
  </ul>
  <p>Veja também as categorias de <a href="/categoria/caldos-de-cultura.html">caldos de cultura</a> e <a href="/categoria/meios-de-cultura-desidratados.html">meios desidratados</a>. Para pedir, chame a equipe pelo WhatsApp (24) 99959-3100 ou use o orçamento do site; todo pedido sai com NF-e.</p>
  <a class="cta" href="[[lb_caldo_len500]]">Pedir orçamento do meio LB →</a>
''',
  faq=[('LB significa Luria Bertani?', 'Sim. O nome vem dos autores do meio e também é lido como Lysogeny Broth, o "caldo de lisogenia". Na rotina, todos usam a sigla LB.'),
       ('Qual a diferença entre LB Miller e LB Lennox?', 'A principal diferença é o teor de cloreto de sódio: a Miller tem mais sal que a Lennox. Use a formulação que o protocolo do seu laboratório indica.'),
       ('Posso usar o meio LB para identificar bactérias de amostra clínica?', 'Não. O LB é um meio rico de cultivo, sem ação seletiva nem diferencial. A identificação usa meios seletivos e diferenciais e provas bioquímicas.'),
       ('Quando adicionar o antibiótico no ágar LB?', 'Depois de esterilizar e deixar o meio esfriar, em geral perto de 50 °C. Antibiótico adicionado a meio muito quente perde a ação.')],
 ),
 dict(
  slug='agar-cetrimide-para-que-serve',
  title='Ágar cetrimide: para que serve e como ler Pseudomonas | SULLAB',
  h1='Ágar cetrimide: para que serve no isolamento de Pseudomonas aeruginosa',
  desc='Ágar cetrimide: meio seletivo para Pseudomonas aeruginosa. Veja como funciona, como ler os pigmentos verde e amarelo e quando confirmar com a oxidase.',
  lead='O ágar cetrimide é um meio <strong>seletivo</strong> para <em>Pseudomonas aeruginosa</em>. A cetrimida, um detergente, inibe a maior parte das outras bactérias, e o meio ainda estimula a produção dos <strong>pigmentos</strong> típicos dessa espécie. É um meio muito usado para pesquisar <em>Pseudomonas</em> em amostras clínicas, água e produtos.',
  cta=('Ver o ágar cetrimide em placas (pacote c/ 10)', 'agar-cetrimide-pcte-c-10-placas-90x15-mm-pa08'),
  prods=['cet_pl90','cet_pl60','cet_tubo','cet_base'],
  cats=['meios-de-cultura-desidratados','meios-de-cultura-placas-prontas','meios-de-cultura-tubos-prontos'],
  resumo='Meio seletivo para Pseudomonas aeruginosa: a cetrimida inibe as outras bactérias e o meio realça os pigmentos verde-azulado e amarelo-esverdeado.',
  body='''
  <h2>Como o ágar cetrimide funciona</h2>
  <p>A <strong>cetrimida</strong> é um composto de amônio quaternário que age como detergente e inibe a maioria das bactérias, inclusive as enterobactérias. A <em>Pseudomonas aeruginosa</em> tolera esse agente e cresce. Os demais componentes do meio, como o glicerol e os sais de magnésio e potássio, favorecem a produção de pigmentos. Por isso o meio é ao mesmo tempo seletivo e útil para a leitura da colônia.</p>

  <h2>Para que serve</h2>
  <ul>
    <li>Isolar <em>P. aeruginosa</em> de amostras clínicas, como secreções de feridas, escarro e urina, quando há suspeita dessa bactéria.</li>
    <li>Pesquisar <em>P. aeruginosa</em> em água, cosméticos e produtos farmacêuticos não estéreis, conforme o método adotado pelo laboratório.</li>
    <li>Apoiar o controle de qualidade microbiológico de ambientes e equipamentos.</li>
  </ul>

  <h2>Como ler as colônias</h2>
  <table>
    <tr><th>O que se vê</th><th>Significado</th></tr>
    <tr><td>Colônia com pigmento verde-azulado</td><td>Piocianina, típica de <em>P. aeruginosa</em></td></tr>
    <tr><td>Colônia amarelo-esverdeada que fluoresce sob luz ultravioleta</td><td>Pioverdina (fluoresceína), comum em <em>Pseudomonas</em></td></tr>
    <tr><td>Sem crescimento</td><td>Negativo para o que o meio seleciona</td></tr>
  </table>
  <p>Muitas colônias de <em>P. aeruginosa</em> têm também um odor adocicado, que lembra uva. A leitura do pigmento orienta, mas <strong>não fecha a identificação</strong>: algumas cepas de <em>P. aeruginosa</em> produzem pouco ou nenhum pigmento, e outras espécies de <em>Pseudomonas</em> e de bacilos não fermentadores podem crescer no meio. A prova da oxidase, a coloração de Gram e outros testes confirmam. A oxidase da <em>P. aeruginosa</em> é positiva.</p>

  <h2>Incubação</h2>
  <p>A temperatura e o tempo seguem o método do laboratório e a instrução do fabricante; é comum incubar a cerca de 35 °C por 18 a 48 horas. Algumas rotinas usam também a incubação a 42 °C, em que a <em>P. aeruginosa</em> cresce e muitas outras espécies não.</p>

  <h2>Placa, tubo ou base desidratada</h2>
  <ul>
    <li><a href="[[cet_pl90]]">Placas de 90 mm, pacote com 10</a> e <a href="[[cet_pl60]]">placas de 60 mm, pacote com 8</a>: prontas para uso.</li>
    <li><a href="[[cet_tubo]]">Tubos com 10 unidades</a>: meio pronto em tubo.</li>
    <li><a href="[[cet_base]]">Base seletiva desidratada, 500 g</a>: para o laboratório preparar. Costuma ser necessário acrescentar glicerol, conforme o rótulo.</li>
  </ul>
  <p>O armazenamento e a validade mudam entre placa, tubo e pó. Veja a ficha de cada produto e o rótulo do lote.</p>

  <h2>Boas práticas</h2>
  <ul>
    <li>Semeie a partir de colônia isolada ou do material colhido, conforme o protocolo.</li>
    <li>Tire a placa da geladeira e deixe chegar à temperatura ambiente antes de semear.</li>
    <li>Não use placa ressecada, vencida ou com sinais de contaminação.</li>
    <li>Faça o controle de qualidade do lote com uma cepa de <em>P. aeruginosa</em> (crescimento) e uma enterobactéria (sem crescimento), conforme a instrução do fabricante.</li>
  </ul>
  <p>Para a triagem de bacilos Gram-negativos em geral, veja o <a href="/guia/agar-macconkey-para-que-serve.html">ágar MacConkey</a>, em que a <em>Pseudomonas</em> aparece como colônia incolor. Mais opções em <a href="/categoria/meios-de-cultura-placas-prontas.html">placas prontas</a> e <a href="/categoria/meios-de-cultura.html">meios de cultura</a>. Peça o orçamento pelo WhatsApp (24) 99959-3100; todo pedido tem NF-e.</p>
  <a class="cta" href="[[cet_pl90]]">Pedir orçamento do ágar cetrimide →</a>
''',
  faq=[('O ágar cetrimide identifica Pseudomonas aeruginosa?', 'Ele seleciona e orienta, mas não identifica sozinho. O pigmento é uma pista forte; a confirmação usa oxidase, Gram e outros testes do laboratório.'),
       ('Por que a colônia fica verde no ágar cetrimide?', 'Pela piocianina, pigmento verde-azulado que a Pseudomonas aeruginosa produz. O meio favorece essa produção.'),
       ('Outras bactérias crescem no ágar cetrimide?', 'A maioria é inibida, mas algumas espécies de Pseudomonas e de outros bacilos não fermentadores podem crescer. Por isso a confirmação é necessária.'),
       ('Placa de ágar cetrimide precisa de geladeira?', 'Depende da apresentação. A ficha da placa pronta indica refrigeração; o tubo e o pó têm outra condição. Siga a ficha do produto e o rótulo do lote.')],
 ),
 dict(
  slug='agar-chocolate-para-que-serve',
  title='Ágar chocolate: para que serve e diferença do sangue | SULLAB',
  h1='Ágar chocolate: para que serve e qual a diferença para o ágar sangue e o Thayer-Martin',
  desc='Ágar chocolate: para que serve no cultivo de Haemophilus e Neisseria, por que é diferente do ágar sangue e do Thayer-Martin e quando usar cada um.',
  lead='O ágar chocolate é um meio <strong>enriquecido</strong> para bactérias exigentes, como <em>Haemophilus</em> e <em>Neisseria</em>. Ele não leva chocolate: o nome vem da cor marrom do sangue aquecido. Aqui você vê o que o diferencia do <strong>ágar sangue</strong> e do <strong>Thayer-Martin</strong> e quando usar cada um.',
  cta=('Ver o ágar chocolate em placas (caixa c/ 10)', 'agar-chocolate-suplementado-9015-mm-caixa-c-10-placas-pa09'),
  prods=['choc_pl','choc_tubo','choc_tm','choc_sg','choc_tri','gc_base'],
  cats=['meios-de-cultura-desidratados','meios-de-cultura-placas-prontas','meios-de-cultura-tubos-prontos'],
  resumo='Meio enriquecido para bactérias exigentes (Haemophilus, Neisseria). Difere do ágar sangue por liberar fatores X e V e do Thayer-Martin por não ter antibióticos.',
  body='''
  <h2>Por que o ágar chocolate é marrom</h2>
  <p>O meio recebe <strong>sangue aquecido</strong> (o calor rompe as hemácias e libera o conteúdo delas, o que escurece o meio) ou <strong>hemoglobina em pó</strong>. Os fatores de crescimento ficam disponíveis: o <strong>fator X</strong> (hemina) vem do sangue lisado ou da hemoglobina, e o <strong>fator V</strong> (NAD) vem do sangue lisado ou do suplemento, conforme a formulação do fabricante. Em geral o meio ainda recebe um suplemento com outros nutrientes, conforme o fabricante.</p>

  <h2>Para que serve</h2>
  <ul>
    <li>Cultivar <em>Haemophilus</em>; <em>H. influenzae</em>, a espécie mais importante, precisa dos fatores X e V.</li>
    <li>Cultivar <em>Neisseria gonorrhoeae</em> e <em>N. meningitidis</em>, que são exigentes e costumam crescer melhor em atmosfera com CO₂.</li>
    <li>Recuperar bactérias exigentes de amostras de locais normalmente estéreis, como líquor e líquidos cavitários.</li>
  </ul>
  <p>Como as hemácias já estão lisadas, <strong>não há leitura de hemólise</strong> no chocolate.</p>

  <h2>Ágar chocolate x ágar sangue x Thayer-Martin</h2>
  <table>
    <tr><th>Meio</th><th>O que o diferencia</th><th>Quando usar</th></tr>
    <tr><td>Ágar sangue</td><td>Sangue de carneiro intacto; mostra hemólise; o fator V não fica disponível (hemácias intactas e enzimas do sangue que degradam o NAD)</td><td>Uso geral e leitura de hemólise. <em>Haemophilus</em> em geral não cresce</td></tr>
    <tr><td>Ágar chocolate</td><td>Sangue lisado; libera X e V; sem antibióticos</td><td>Bactérias exigentes, inclusive de locais estéreis</td></tr>
    <tr><td>Thayer-Martin</td><td>Base chocolate com antibióticos (vancomicina, colistina e antifúngico, conforme o fabricante)</td><td>Isolar <em>Neisseria</em> em amostras com muita flora, como as genitais</td></tr>
  </table>
  <p>Os antibióticos do Thayer-Martin eliminam a flora normal e deixam a <em>Neisseria</em> crescer. Em amostra de local estéril essa seleção não é necessária e pode até inibir cepas sensíveis, por isso o chocolate simples é a escolha. Mais detalhes no guia do <a href="/guia/agar-thayer-martin-quando-usar.html">ágar Thayer-Martin</a> e no do <a href="/guia/agar-sangue-de-carneiro-para-que-serve.html">ágar sangue de carneiro</a>.</p>

  <h2>Como incubar</h2>
  <p>Em geral a incubação é a cerca de 35 °C, em atmosfera com CO₂ (jarra ou estufa de CO₂), por 24 a 48 horas ou mais, conforme o protocolo. Deixe a placa chegar à temperatura ambiente antes de semear.</p>

  <h2>Qual formato escolher</h2>
  <ul>
    <li><a href="[[choc_pl]]">Ágar chocolate suplementado, placas de 90 mm, caixa c/ 10</a>.</li>
    <li><a href="[[choc_tubo]]">Ágar chocolate suplementado em tubos, caixa c/ 8</a>.</li>
    <li><a href="[[choc_tm]]">Biplaca chocolate/Thayer-Martin</a>: um meio sem antibiótico e um seletivo na mesma placa.</li>
    <li><a href="[[choc_sg]]">Biplaca sangue/chocolate</a> e <a href="[[choc_tri]]">triplaca sangue/chocolate/MacConkey</a>: vários meios na mesma placa, que poupam espaço na estufa.</li>
    <li><a href="[[gc_base]]">Ágar GC base, 500 g</a>: pó para o laboratório preparar o ágar chocolate. A base precisa de hemoglobina e suplemento, conforme a instrução do fabricante.</li>
  </ul>
  <p>Veja as <a href="/categoria/meios-de-cultura-placas-prontas.html">placas prontas</a> e o catálogo de <a href="/categoria/meios-de-cultura.html">meios de cultura</a>. Para pedir, fale pelo WhatsApp (24) 99959-3100; o pedido sai com NF-e.</p>
  <a class="cta" href="[[choc_pl]]">Pedir orçamento do ágar chocolate →</a>
''',
  faq=[('O ágar chocolate leva chocolate?', 'Não. O nome vem da cor marrom, que aparece quando o sangue ou a hemoglobina é aquecido e as hemácias se rompem.'),
       ('Por que Haemophilus não cresce no ágar sangue de carneiro?', 'Porque o Haemophilus precisa do fator V (NAD), que não fica disponível no ágar sangue de carneiro (hemácias intactas e enzimas do sangue que degradam o NAD). No chocolate, as hemácias lisadas liberam os fatores X e V.'),
       ('Qual a diferença entre ágar chocolate e Thayer-Martin?', 'O Thayer-Martin é um ágar chocolate com antibióticos que inibem a flora normal. Serve para isolar Neisseria em amostras com muita flora. O chocolate simples não tem antibióticos.'),
       ('Preciso de CO₂ para incubar o ágar chocolate?', 'Para Neisseria e Haemophilus, a incubação costuma ser feita em atmosfera com CO₂. Siga o protocolo do laboratório.')],
 ),
 dict(
  slug='agar-emb-para-que-serve',
  title='Ágar EMB: para que serve e como ler as colônias | SULLAB',
  h1='Ágar EMB (eosina azul de metileno): para que serve e como ler as colônias',
  desc='Ágar EMB (eosina azul de metileno): para que serve, como ler o brilho verde metálico da E. coli e as colônias de outros bacilos, e diferença Levine x Teague.',
  lead='O ágar EMB (eosina azul de metileno) é um meio <strong>seletivo e diferencial</strong> para bacilos Gram-negativos. Os corantes inibem a maioria das bactérias Gram-positivas, e a cor da colônia mostra se a bactéria fermenta a lactose. O sinal mais conhecido é o <strong>brilho verde metálico</strong> da <em>Escherichia coli</em>.',
  cta=('Ver o ágar EMB segundo Levine (500 g)', 'agar-emb-segundo-levine-500grs-200029'),
  prods=['emb_lev100','emb_lev250','emb_lev500','emb_tea100','emb_tea500','emb_pl','emb_bi'],
  cats=['meios-de-cultura-desidratados','meios-de-cultura-placas-prontas'],
  resumo='Meio seletivo e diferencial para bacilos Gram-negativos. A E. coli forma colônias com brilho verde metálico; não fermentadores ficam incolores.',
  body='''
  <h2>Como o EMB funciona</h2>
  <p>A <strong>eosina Y</strong> e o <strong>azul de metileno</strong> são corantes que inibem as bactérias Gram-positivas e permitem o crescimento dos bacilos Gram-negativos. O meio tem lactose (e, em algumas formulações, sacarose). Quem fermenta esses açúcares produz ácido em quantidade suficiente para os corantes se fixarem na colônia, que fica escura. Quem não fermenta forma colônia clara.</p>

  <h2>Como ler as colônias</h2>
  <table>
    <tr><th>Aspecto da colônia</th><th>Significado</th><th>Exemplos comuns</th></tr>
    <tr><td>Verde metálico, com brilho, centro escuro</td><td>Fermentação intensa da lactose</td><td><em>Escherichia coli</em></td></tr>
    <tr><td>Rosa a roxo-escuro, mucoide, em geral sem brilho metálico</td><td>Fermenta a lactose</td><td><em>Klebsiella</em>, <em>Enterobacter</em></td></tr>
    <tr><td>Incolor ou rosa-claro, translúcida</td><td>Não fermenta a lactose</td><td><em>Salmonella</em>, <em>Shigella</em>, <em>Proteus</em>, <em>Pseudomonas</em></td></tr>
  </table>
  <p>A tabela vale para o EMB de Levine. No EMB Teague, que também tem sacarose, bactérias que fermentam a sacarose mas não a lactose (como parte dos <em>Proteus</em>) também formam colônia escura, e a leitura deve considerar isso.</p>
  <p>O aspecto orienta a triagem. A identificação depende de outras provas, como o <a href="/guia/agar-tsi-como-ler.html">ágar TSI</a> e as provas do <a href="/guia/agar-citrato-de-simmons.html">citrato</a> e do <a href="/guia/caldo-mr-vp-para-que-serve.html">MR-VP</a>.</p>

  <h2>Para que serve</h2>
  <ul>
    <li>Isolar bacilos Gram-negativos entéricos em amostras clínicas, como urina e fezes.</li>
    <li>Pesquisar <em>E. coli</em> e coliformes em água e alimentos, em protocolos que o prevejam.</li>
    <li>Triagem de colônias para seguir com provas bioquímicas.</li>
  </ul>

  <h2>EMB x MacConkey</h2>
  <p>Os dois meios isolam bacilos Gram-negativos e diferenciam quem fermenta a lactose. O <a href="/guia/agar-macconkey-para-que-serve.html">MacConkey</a> usa sais biliares e cristal violeta, e as colônias que fermentam ficam rosa. O EMB usa corantes, e o brilho verde metálico da <em>E. coli</em> é uma pista a mais. Muitos laboratórios escolhem um ou outro pela rotina e pela preferência de leitura.</p>

  <h2>Levine ou Teague?</h2>
  <p>São duas formulações clássicas do EMB. Na de <strong>Levine</strong>, o açúcar do meio é a lactose; a formulação de <strong>Teague</strong> (Holt-Harris e Teague) usa lactose e sacarose. A diferença exata de composição está na ficha do fabricante. Use a que o protocolo do laboratório indica.</p>

  <h2>Como incubar</h2>
  <p>Em geral, a cerca de 35 °C por 18 a 24 horas, em aerobiose. Leia no tempo previsto no protocolo do laboratório.</p>

  <h2>O que a SULLAB tem</h2>
  <ul>
    <li>Pó para preparar o EMB segundo Levine: <a href="[[emb_lev100]]">100 g</a>, <a href="[[emb_lev250]]">250 g</a> e <a href="[[emb_lev500]]">500 g</a>.</li>
    <li>Pó para preparar o EMB segundo Teague: <a href="[[emb_tea100]]">100 g</a> e <a href="[[emb_tea500]]">500 g</a>.</li>
    <li>Placa pronta de <a href="[[emb_pl]]">ágar EMB Teague (vendida como "ágar Teague"), pacote com 10</a> e <a href="[[emb_bi]]">biplaca sangue/Teague</a>.</li>
  </ul>
  <p>Veja os <a href="/categoria/meios-de-cultura-desidratados.html">meios desidratados</a> e as <a href="/categoria/meios-de-cultura-placas-prontas.html">placas prontas</a>. Peça o orçamento pelo WhatsApp (24) 99959-3100; todo pedido sai com NF-e.</p>
  <a class="cta" href="[[emb_lev500]]">Pedir orçamento do ágar EMB →</a>
''',
  faq=[('O que significa brilho verde metálico no EMB?', 'É o aspecto típico da E. coli, que fermenta muito a lactose. A acidez faz os corantes se fixarem na colônia e dar esse brilho. A confirmação usa outras provas.'),
       ('O ágar EMB cresce bactérias Gram-positivas?', 'Em geral não, porque os corantes eosina e azul de metileno inibem a maioria delas. Por isso o meio é seletivo para bacilos Gram-negativos.'),
       ('Qual a diferença entre EMB Levine e Teague?', 'São formulações clássicas do mesmo tipo de meio. A de Teague usa lactose e sacarose; a de Levine usa lactose. Confira a composição na ficha do fabricante.'),
       ('Posso usar o EMB no lugar do MacConkey?', 'Os dois fazem a triagem de bacilos Gram-negativos e da fermentação da lactose. A escolha depende do protocolo e da preferência de leitura do laboratório.')],
 ),
 dict(
  slug='agar-bacteriologico-agar-agar-o-que-e',
  title='Ágar bacteriológico (ágar-ágar): o que é, para que serve | SULLAB',
  h1='Ágar bacteriológico (ágar-ágar): o que é e para que serve',
  desc='Ágar bacteriológico (ágar-ágar): o que é, de onde vem, para que serve nos meios de cultura e a diferença para o ágar-ágar puro e a gelatina.',
  lead='O ágar bacteriológico, também chamado de <strong>ágar-ágar</strong>, é o agente que deixa os meios de cultura sólidos. Ele não alimenta a bactéria: só dá a consistência de gel que permite fazer placas e tubos. Quase todo meio sólido de microbiologia tem ágar na formulação.',
  cta=('Ver o ágar bacteriológico (500 g)', 'agar-bacteriologico-500grs-200026'),
  prods=['agb250','agb500','agb5k','agb10k','agb_sache','agar_puro'],
  cats=['meios-de-cultura-desidratados'],
  resumo='Agente gelificante dos meios sólidos, extraído de algas. Não alimenta a bactéria; dá a consistência de gel das placas e tubos.',
  body='''
  <h2>O que é o ágar bacteriológico</h2>
  <p>É um polissacarídeo extraído de <strong>algas vermelhas</strong>. Ele forma um gel firme em água e, ao contrário da gelatina, a maioria das bactérias <strong>não o digere</strong>. Por isso o meio continua sólido durante a incubação. O grau <em>bacteriológico</em> é o grau de pureza própria para meios de cultura, com controle de impurezas que poderiam atrapalhar o crescimento. Para os limites exatos, vale a especificação do fabricante.</p>

  <h2>Para que serve</h2>
  <ul>
    <li><strong>Transformar um caldo em ágar:</strong> adicionar ágar a um caldo (como o <a href="/guia/meio-luria-bertani-lb-para-que-serve.html">LB</a> ou um caldo nutriente) produz um meio sólido para placas. A quantidade segue a instrução do meio ou do protocolo; como referência, meios sólidos costumam levar cerca de 1,5% (15 g/L) e meios semissólidos cerca de 0,3 a 0,5%, conforme o meio.</li>
    <li><strong>Meios semissólidos:</strong> com menos ágar, o meio fica mole e serve para testes de motilidade.</li>
    <li><strong>Camadas e sobrecamadas:</strong> em técnicas que usam uma segunda camada de ágar sobre a placa.</li>
    <li><strong>Meios feitos no próprio laboratório:</strong> receitas de pesquisa e controle de qualidade.</li>
  </ul>
  <p>Os meios prontos e desidratados da loja, como o <a href="/guia/agar-nutriente-para-que-serve.html">ágar nutriente</a>, já trazem o ágar na fórmula. Não é preciso acrescentar mais.</p>

  <h2>Como o ágar se comporta</h2>
  <ul>
    <li>Dissolve apenas com <strong>calor</strong>, perto da ebulição, e por isso o meio é aquecido ou autoclavado.</li>
    <li>Gelifica ao esfriar, em temperatura bem abaixo da de dissolução. Isso dá tempo de verter a placa e de adicionar suplementos sensíveis ao calor, como antibióticos, depois que o meio esfria um pouco.</li>
    <li>Depois de gelificado, não volta a ficar líquido na temperatura de incubação usual das bactérias (35 a 37 °C).</li>
  </ul>

  <h2>Ágar bacteriológico x ágar-ágar puro x gelatina</h2>
  <table>
    <tr><th>Produto</th><th>Quando usar</th></tr>
    <tr><td>Ágar bacteriológico</td><td>Meios de cultura para microbiologia</td></tr>
    <tr><td>Ágar-ágar puro (não bacteriológico)</td><td>Usos gerais de laboratório que não exigem o grau bacteriológico. Não troque um pelo outro em meio de microbiologia sem validar</td></tr>
    <tr><td>Gelatina bacteriológica</td><td>Meios com gelatina, em que a liquefação é justamente o que se quer observar</td></tr>
  </table>

  <h2>Cuidados no preparo</h2>
  <ul>
    <li>Pese e dissolva com agitação para não formar grumos no fundo.</li>
    <li>Esterilize conforme a instrução do fabricante.</li>
    <li>Use água purificada e vidraria bem enxaguada.</li>
    <li>Guarde o pó seco e bem fechado.</li>
  </ul>

  <h2>Apresentações na SULLAB</h2>
  <ul>
    <li>Ágar bacteriológico em pote: <a href="[[agb250]]">250 g</a> e <a href="[[agb500]]">500 g</a>.</li>
    <li>Para uso em maior volume: <a href="[[agb5k]]">5 kg</a> e <a href="[[agb10k]]">10 kg</a>.</li>
    <li><a href="[[agb_sache]]">Sachê Cult Pack de 15 g</a>: porção pronta para a bancada.</li>
    <li><a href="[[agar_puro]]">Ágar-ágar puro (não bacteriológico), 500 g</a>.</li>
    <li><a href="[[gelatina]]">Gelatina bacteriológica, 500 g</a>.</li>
  </ul>
  <p>Veja os <a href="/categoria/meios-de-cultura-desidratados.html">meios desidratados</a>. Para pedir, chame a equipe pelo WhatsApp (24) 99959-3100; o pedido sai com NF-e.</p>
  <a class="cta" href="[[agb500]]">Pedir orçamento do ágar bacteriológico →</a>
''',
  faq=[('Ágar bacteriológico e ágar-ágar são a mesma coisa?', 'O ágar-ágar é o nome do gelificante. O ágar bacteriológico é o ágar-ágar com o grau de pureza adequado a meios de cultura. O ágar-ágar puro, não bacteriológico, tem outra especificação.'),
       ('O ágar alimenta as bactérias?', 'Não. Ele só dá a consistência de gel. Os nutrientes vêm das peptonas, extratos e açúcares do meio.'),
       ('Posso trocar o ágar bacteriológico por gelatina?', 'Não é uma troca simples. Muitas bactérias digerem a gelatina e liquefazem o meio, e a gelatina derrete em temperaturas baixas. O ágar mantém o meio sólido na incubação.'),
       ('Preciso acrescentar ágar ao meio desidratado pronto?', 'Não, se o meio já for um ágar. A fórmula traz o gelificante. Só se acrescenta ágar para transformar um caldo em meio sólido, na quantidade indicada pelo protocolo.')],
 ),
 dict(
  slug='agar-bda-batata-dextrose-para-que-serve',
  title='Ágar BDA (batata dextrose): para que serve | SULLAB',
  h1='Ágar BDA (batata dextrose): para que serve no cultivo de fungos e leveduras',
  desc='Ágar BDA (batata dextrose): para que serve no cultivo de bolores e leveduras, como acidificar contra bactérias, diferença para o Sabouraud e o que é o YMA.',
  lead='O ágar BDA (batata dextrose, PDA em inglês) é um meio de cultura para <strong>fungos filamentosos (bolores) e leveduras</strong>. Ele tem batata e glicose, que nutrem bem os fungos, e um pH naturalmente ácido, que desfavorece muitas bactérias. É muito usado em alimentos, ambiente, microbiologia agrícola e pesquisa.',
  cta=('Ver o ágar batata dextrose em placas (pacote c/ 10)', 'agar-batata-dextrose-pcte-c-10-placas-90x15-mm-pa03'),
  prods=['bda_pl','bda_fr','bda250','bda500','bda_caldo','bda_cult'],
  cats=['meios-de-cultura-desidratados','meios-de-cultura-placas-prontas','caldos-de-cultura'],
  resumo='Meio com batata e glicose para fungos filamentosos e leveduras; o pH ácido e a riqueza favorecem o crescimento e a esporulação.',
  body='''
  <h2>Para que serve o BDA</h2>
  <ul>
    <li>Isolar e cultivar bolores e leveduras.</li>
    <li>Contar fungos em alimentos, bebidas e amostras ambientais, em métodos que prevejam esse meio.</li>
    <li>Estimular a <strong>esporulação e a pigmentação</strong> de fungos filamentosos, o que ajuda a observar a morfologia da colônia.</li>
    <li>Manter culturas de fungos de interesse agrícola e de pesquisa.</li>
  </ul>

  <h2>Como o meio funciona</h2>
  <p>A infusão de <strong>batata</strong> fornece amido e outros nutrientes, a <strong>dextrose</strong> (glicose) é a fonte de energia, e o <strong>ágar</strong> solidifica o meio. O pH final é ácido, e isso favorece os fungos em relação à maioria das bactérias. A infusão e os valores exatos mudam entre fabricantes; a ficha do produto traz a formulação.</p>

  <h2>Como evitar o crescimento de bactérias</h2>
  <p>Em amostras com muita bactéria, o BDA pode ser <strong>acidificado</strong> (com ácido tartárico estéril, por exemplo) ou receber um <strong>antibiótico</strong> estéril, como o cloranfenicol. O produto e a quantidade seguem o método adotado. Adicione sempre depois de esterilizar e esfriar o meio. Meio acidificado depois de pronto não deve ser requentado, porque o ágar perde a capacidade de gelificar.</p>

  <h2>BDA x Sabouraud</h2>
  <table>
    <tr><th></th><th>BDA</th><th>Sabouraud</th></tr>
    <tr><td>Base</td><td>Infusão de batata e glicose</td><td>Peptonas e glicose</td></tr>
    <tr><td>Ponto forte</td><td>Esporulação e pigmentos de bolores</td><td>Rotina de micologia clínica</td></tr>
    <tr><td>Uso comum</td><td>Alimentos, ambiente, agricultura, pesquisa</td><td>Amostras clínicas</td></tr>
  </table>
  <p>Para a micologia clínica, veja o guia do <a href="/guia/agar-sabouraud-e-mycosel.html">ágar Sabouraud e Mycosel</a>.</p>

  <h2>Como incubar e ler</h2>
  <p>Fungos crescem mais devagar que bactérias. Em geral a incubação é a temperatura ambiente ou entre 25 e 30 °C, por vários dias, conforme o protocolo. Observe a colônia: textura, cor da frente e do verso e presença de esporos. Placas com bolores devem ser abertas só em cabine de segurança, porque os esporos se espalham no ambiente.</p>

  <h2>E o YMA?</h2>
  <p>A sigla YMA tem dois usos. Em microbiologia de leveduras, YMA pode ser o ágar extrato de malte e levedura (<em>yeast malt agar</em>), um meio para leveduras. O YMA que a SULLAB vende é outro: o <a href="[[yma]]">ágar manitol com extrato de levedura (500 g)</a>, usado para cultivar <strong>rizóbios</strong>, as bactérias fixadoras de nitrogênio de inoculantes agrícolas. Ele <strong>não é um meio para fungos</strong>, apesar de ter levedura na fórmula. Para fungos e leveduras, use o BDA ou o Sabouraud.</p>

  <h2>Apresentações na SULLAB</h2>
  <ul>
    <li><a href="[[bda_pl]]">Placas de 90 mm, pacote com 10</a>: prontas para uso.</li>
    <li><a href="[[bda_fr]]">Frasco de 100 mL</a>: meio pronto para verter.</li>
    <li>Pó para preparar: <a href="[[bda250]]">250 g</a> e <a href="[[bda500]]">500 g</a>, além do <a href="[[bda_cult]]">sachê Cult Pack para 1000 mL</a>.</li>
    <li><a href="[[bda_caldo]]">Caldo batata dextrosado, 500 g</a>: versão líquida.</li>
  </ul>
  <p>Veja as <a href="/categoria/meios-de-cultura-placas-prontas.html">placas prontas</a> e os <a href="/categoria/meios-de-cultura-desidratados.html">meios desidratados</a>. Para pedir, fale pelo WhatsApp (24) 99959-3100; o pedido sai com NF-e.</p>
  <a class="cta" href="[[bda_pl]]">Pedir orçamento do ágar BDA →</a>
''',
  faq=[('BDA e PDA são o mesmo meio?', 'Sim. BDA é a sigla em português de ágar batata dextrose; PDA é a sigla em inglês (potato dextrose agar).'),
       ('O ágar BDA serve para leveduras?', 'Sim. Ele cultiva bolores e leveduras. Para a rotina de micologia clínica, muitos laboratórios usam o Sabouraud.'),
       ('Como evitar bactérias no ágar BDA?', 'Acidificando o meio ou acrescentando um antibiótico estéril, como o cloranfenicol, depois de esterilizar e esfriar. A forma e a dose seguem o método do laboratório.'),
       ('O ágar YMA da loja serve para fungos?', 'Não. O YMA vendido pela SULLAB é o ágar manitol com extrato de levedura, usado para rizóbios. Para fungos, use BDA ou Sabouraud.')],
 ),
 dict(
  slug='caldo-ec-coliformes-termotolerantes',
  title='Caldo EC: para que serve e como ler coliformes | SULLAB',
  h1='Caldo EC: para que serve na pesquisa de coliformes termotolerantes e E. coli',
  desc='Caldo EC: para que serve na pesquisa de coliformes termotolerantes e E. coli, como ler gás no tubo de Durham, temperatura de 44,5 °C e o EC-MUG.',
  lead='O caldo EC é o meio usado para <strong>confirmar coliformes termotolerantes</strong> (também chamados de coliformes fecais) na técnica dos tubos múltiplos. A presença de <em>Escherichia coli</em> é confirmada com provas adicionais ou com o EC-MUG. Ele é incubado em temperatura alta, perto de 44,5 °C, que deixa crescer só as bactérias que toleram o calor e fermentam a lactose com produção de gás.',
  cta=('Ver o caldo EC (250 g)', 'caldo-ec-e-coli-250grs-200199'),
  prods=['ec250','ec500','ecmug_com','ecmug_sem'],
  cats=['meios-de-cultura-desidratados','caldos-de-cultura'],
  resumo='Caldo para confirmar coliformes termotolerantes nos tubos múltiplos (E. coli exige confirmação adicional), incubado a cerca de 44,5 °C com tubo de Durham.',
  body='''
  <h2>Como o caldo EC funciona</h2>
  <ul>
    <li><strong>Lactose:</strong> o açúcar que os coliformes fermentam, com produção de ácido e gás.</li>
    <li><strong>Sais biliares:</strong> inibem bactérias que não são de origem intestinal.</li>
    <li><strong>Tampão de fosfatos:</strong> mantém o pH estável.</li>
    <li><strong>Temperatura elevada:</strong> a incubação em banho-maria, perto de 44,5 °C, é uma segunda seleção. Muitos coliformes de outras origens não crescem nessa temperatura.</li>
  </ul>

  <h2>Para que serve</h2>
  <p>É usado em análises microbiológicas de <strong>água, alimentos e outras amostras</strong>, na técnica do <strong>Número Mais Provável (NMP)</strong>. Em geral, o tubo positivo de um teste presuntivo, como o caldo lauril sulfato, é repicado para o caldo EC. Para coliformes totais, a confirmação costuma usar o caldo verde brilhante bile 2%, descrito no <a href="/guia/meio-verde-brilhante-agar-e-caldo.html">guia do meio verde brilhante</a>.</p>

  <h2>Como é feito o teste</h2>
  <ol>
    <li>Distribua o caldo em tubos com um <strong>tubo de Durham</strong> invertido dentro, para captar o gás.</li>
    <li>Esterilize e confira que o Durham está sem bolhas de ar.</li>
    <li>Repique os tubos positivos do teste presuntivo, com alça ou pipeta, conforme o método.</li>
    <li>Incube em banho-maria com controle fino de temperatura, perto de 44,5 °C, por cerca de 24 horas. O tempo e a temperatura exatos seguem a norma adotada pelo laboratório.</li>
  </ol>

  <h2>Como ler o resultado</h2>
  <table>
    <tr><th>O que se vê</th><th>Resultado</th></tr>
    <tr><td>Turvação e gás no tubo de Durham</td><td>Positivo para coliformes termotolerantes</td></tr>
    <tr><td>Sem gás</td><td>Negativo</td></tr>
  </table>
  <p>O número de tubos positivos em cada diluição é consultado na tabela do NMP da metodologia do laboratório. O caldo EC mostra o grupo dos termotolerantes. A confirmação de <em>E. coli</em> costuma seguir com outras provas, como o plaqueamento em <a href="/guia/agar-macconkey-para-que-serve.html">MacConkey</a> ou <a href="/guia/agar-emb-para-que-serve.html">EMB</a> e as provas bioquímicas.</p>

  <h2>E o caldo EC-MUG?</h2>
  <p>O EC-MUG leva o substrato <strong>MUG</strong>. A <em>E. coli</em> tem a enzima beta-glicuronidase, que quebra o MUG e libera um produto que <strong>fluoresce em azul</strong> sob luz ultravioleta longa. Assim, além do gás, o laboratório vê a fluorescência. A versão <strong>com triptofano</strong> permite ainda fazer a prova do indol no mesmo tubo, e a versão <strong>sem triptofano</strong> não. A leitura segue a instrução do fabricante.</p>

  <h2>Cuidados</h2>
  <ul>
    <li>O banho-maria precisa manter a temperatura estável e ter a água acima do nível do caldo nos tubos.</li>
    <li>Tubos sem Durham ou com bolha de ar no início podem dar leitura errada.</li>
    <li>Use pó guardado seco e bem fechado.</li>
  </ul>

  <h2>Quais caldos a SULLAB tem</h2>
  <ul>
    <li>Caldo EC: <a href="[[ec250]]">250 g</a> e <a href="[[ec500]]">500 g</a>.</li>
    <li>Caldo EC-MUG: <a href="[[ecmug_com]]">com triptofano</a> e <a href="[[ecmug_sem]]">sem triptofano</a>, 500 g cada.</li>
    <li>Para a confirmação de coliformes totais: <a href="[[vb_caldo]]">caldo verde brilhante bile 2%, caixa com 10 tubos</a>.</li>
  </ul>
  <p>Veja os <a href="/categoria/caldos-de-cultura.html">caldos de cultura</a>. Peça o orçamento pelo WhatsApp (24) 99959-3100; todo pedido sai com NF-e.</p>
  <a class="cta" href="[[ec250]]">Pedir orçamento do caldo EC →</a>
''',
  faq=[('Para que serve o caldo EC?', 'Para confirmar coliformes termotolerantes na técnica dos tubos múltiplos, em água, alimentos e outras amostras. A leitura é feita pelo gás no tubo de Durham; a E. coli exige confirmação adicional.'),
       ('Qual a temperatura de incubação do caldo EC?', 'Em geral, cerca de 44,5 °C em banho-maria. A temperatura e o tempo exatos seguem a norma do método que o laboratório adota.'),
       ('Coliformes termotolerantes e coliformes fecais são a mesma coisa?', 'São termos usados para o mesmo grupo: coliformes que fermentam a lactose com gás em temperatura elevada. O termo termotolerantes é o mais usado atualmente.'),
       ('Qual a diferença entre caldo EC e EC-MUG?', 'O EC-MUG tem o substrato MUG, que a E. coli quebra e faz fluorescer sob luz ultravioleta. A versão com triptofano ainda permite a prova do indol.')],
 ),
 dict(
  slug='reagentes-bioquimica-clinica-como-escolher',
  title='Reagentes para bioquímica clínica: o que cada um dosa | SULLAB',
  h1='Reagentes para bioquímica clínica: o que cada um dosa e como escolher o kit',
  desc='Reagentes para bioquímica clínica: o que cada um dosa (glicose, colesterol, HDL, creatinina, LDH, CK-NAC, fósforo e cálcio) e como escolher o kit.',
  lead='Reagente de bioquímica é o kit que, junto com o soro ou plasma da amostra, produz uma cor ou uma variação de absorvância que o fotômetro ou o analisador converte em <strong>concentração</strong> de uma substância. Este guia resume o que dosa cada reagente que mais se procura (glicose, colesterol total, HDL, creatinina, LDH, CK-NAC, fósforo e cálcio) e o que olhar antes de escolher o kit.',
  cta=('Ver os reagentes de bioquímica', None),
  prods=['glic','glic_b','col','col_b','hdl','hdl_b','crea','crea_b','ldh','ldh_b','ck','ck_b','fos','fos_b','cal','cal_b'],
  cats=[],
  resumo='O que cada reagente dosa (glicose, colesterol, HDL, creatinina, LDH, CK-NAC, fósforo, cálcio) e como escolher a apresentação.',
  body='''
  <h2>O que cada reagente dosa</h2>
  <table>
    <tr><th>Reagente</th><th>O que dosa</th><th>Pontos de atenção na amostra</th></tr>
    <tr><td><a href="[[glic]]">Glicose (glicose oxidase, GOD)</a></td><td>Concentração de glicose. A oxidase forma peróxido de hidrogênio, que reage com um cromógeno e gera cor</td><td>As células consomem glicose depois da coleta. Use plasma de tubo com <a href="[[tubo_glic]]">fluoreto</a> ou separe o soro logo</td></tr>
    <tr><td><a href="[[col]]">Colesterol total</a></td><td>Colesterol livre e esterificado de todas as lipoproteínas</td><td>Soro ou plasma, conforme a bula</td></tr>
    <tr><td><a href="[[hdl]]">HDL colesterol</a></td><td>Só o colesterol carregado pelas lipoproteínas HDL</td><td>Kit com dois reagentes (R1 e R2). Siga a bula</td></tr>
    <tr><td><a href="[[crea]]">Creatinina</a></td><td>Creatinina, usada com a ureia na avaliação da função renal. O método (Jaffé ou enzimático) está na bula</td><td>Soro ou plasma. Urina só se a bula do kit previr</td></tr>
    <tr><td><a href="[[ldh]]">LDH (lactato desidrogenase)</a></td><td>Atividade de uma enzima presente em muitos tecidos</td><td>Hemólise eleva o resultado, porque as hemácias são ricas em LDH</td></tr>
    <tr><td><a href="[[ck]]">CK-NAC (CK total)</a></td><td>Atividade da creatinoquinase total, com N-acetilcisteína como ativador. Para a fração MB existe reagente próprio</td><td>Soro ou plasma, conforme a bula</td></tr>
    <tr><td><a href="[[fos]]">Fósforo</a></td><td>Fosfato inorgânico</td><td>Hemólise e demora para separar o soro elevam o resultado</td></tr>
    <tr><td><a href="[[cal]]">Cálcio (Arsenazo III)</a></td><td>Cálcio total. O corante Arsenazo III forma um complexo colorido com o cálcio</td><td>Não use tubo com EDTA, citrato ou oxalato, que se ligam ao cálcio</td></tr>
  </table>
  <p>A interpretação do resultado cabe ao profissional que solicita e libera o exame. O que o laboratório controla é a qualidade da dosagem.</p>

  <h2>Como escolher o kit</h2>
  <ol>
    <li><strong>Método.</strong> Dois kits do mesmo analito podem usar métodos diferentes. A bula do fabricante diz qual, e os valores de referência e a linearidade dependem dela.</li>
    <li><strong>Equipamento.</strong> Confira na bula o comprimento de onda, o volume por teste e a compatibilidade com o seu fotômetro ou analisador.</li>
    <li><strong>Apresentação.</strong> Os frascos menores atendem rotinas de pouco volume. A <strong>Linha Bulk</strong> traz o reagente em frascos maiores, para quem processa muitas amostras. Os oito analitos desta lista existem na loja nas duas versões.</li>
    <li><strong>Padrão e calibração.</strong> Vários kits trazem o padrão no mesmo conjunto. Em outros, como LDH e CK-NAC, a bula indica se a calibração é por fator ou por calibrador. Para calibração com soro, a SULLAB tem o <a href="[[calib]]">calibrador liofilizado</a>.</li>
    <li><strong>Controle de qualidade.</strong> Todo lote deve passar por controle: veja o <a href="[[sc_norm]]">soro controle normal</a> e o <a href="[[sc_anorm]]">soro controle anormal</a>.</li>
    <li><strong>Registro.</strong> Quando o fabricante informa o registro no Ministério da Saúde, ele aparece na ficha do produto.</li>
  </ol>

  <h2>Apresentação padrão ou Linha Bulk?</h2>
  <ul>
    <li>Glicose: <a href="[[glic]]">200 mL com padrão</a> ou <a href="[[glic_b]]">Linha Bulk 500 mL</a>.</li>
    <li>Colesterol total: <a href="[[col]]">200 mL com padrão</a> ou <a href="[[col_b]]">Linha Bulk 500 mL</a>.</li>
    <li>HDL colesterol: <a href="[[hdl]]">kit com R1 e R2</a> ou <a href="[[hdl_b]]">Linha Bulk</a>.</li>
    <li>Creatinina: <a href="[[crea]]">200 mL com padrão</a> ou <a href="[[crea_b]]">Linha Bulk 500 mL</a>.</li>
    <li>LDH: <a href="[[ldh]]">kit com R1 e R2</a> ou <a href="[[ldh_b]]">Linha Bulk</a>.</li>
    <li>CK-NAC: <a href="[[ck]]">kit com R1 e R2</a> ou <a href="[[ck_b]]">Linha Bulk</a>.</li>
    <li>Fósforo: <a href="[[fos]]">kit com padrão</a> ou <a href="[[fos_b]]">Linha Bulk 500 mL</a>.</li>
    <li>Cálcio: <a href="[[cal]]">kit Arsenazo III com padrão</a> ou <a href="[[cal_b]]">Linha Bulk 500 mL</a>.</li>
  </ul>

  <h2>Qual tubo colher</h2>
  <p>Para a maior parte desses reagentes, a amostra é soro ou plasma. O guia <a href="/guia/qual-tubo-usar-para-cada-exame.html">qual tubo usar para cada exame</a> mostra a cor de tampa de cada caso, e o <a href="/guia/tubo-com-gel-separador-para-que-serve.html">guia do tubo com gel separador</a> explica como obter soro ou plasma limpo.</p>
  <p>Veja a categoria <a href="/categoria/reagentes-de-bioquimica.html">reagentes de bioquímica</a>, com todos os analitos. Para pedir, chame pelo WhatsApp (24) 99959-3100; o pedido sai com NF-e e frete confirmado no orçamento.</p>
  <a class="cta" href="/categoria/reagentes-de-bioquimica.html">Ver reagentes de bioquímica →</a>
''',
  faq=[('Qual a diferença entre reagente padrão e Linha Bulk?', 'O conteúdo é o mesmo tipo de reagente, mas a Linha Bulk vem em frascos de maior volume, para quem processa mais amostras. Em vários analitos a Linha Bulk não inclui o padrão; confira o conteúdo na ficha de cada produto e na bula. Confira a apresentação e a compatibilidade com o equipamento na bula.'),
       ('Por que o tubo da glicose é diferente?', 'Porque as células do sangue consomem glicose depois da coleta e o resultado cai. O tubo com fluoreto bloqueia esse consumo; a alternativa é separar o soro logo após a coleta.'),
       ('O que é CK-NAC?', 'É o reagente para a creatinoquinase total (CK) que usa N-acetilcisteína como ativador da enzima. A fração MB tem reagente próprio.'),
       ('Posso calibrar todos os reagentes com o mesmo calibrador?', 'Só se a bula do kit indicar. Os kits com padrão no conjunto usam o próprio padrão; para os demais, siga a instrução do fabricante sobre fator ou calibrador.')],
 ),
 dict(
  slug='tp-e-ttpa-reagentes-de-coagulacao',
  title='TP e TTPA: para que serve cada reagente de coagulação | SULLAB',
  h1='TP e TTPA: para que serve cada reagente de coagulação',
  desc='TP e TTPA: para que serve cada reagente de coagulação, quais vias avaliam, como colher em citrato 3,2% e o que conferir ao escolher o kit.',
  lead='O <strong>TP</strong> (tempo de protrombina) e o <strong>TTPA</strong> (tempo de tromboplastina parcial ativada) são dois testes de coagulação feitos em plasma citratado. O reagente de cada um dispara a coagulação por um caminho diferente, e o tempo até a formação do coágulo é o resultado. Este guia explica o que cada um avalia e o que conferir ao escolher o kit.',
  cta=('Ver o TP Clot (10x2 mL)', 'tp-clot-10x2-ml-485'),
  prods=['tp','ttpa','ctl_normal','ctl_par','tubo_cit2','tubo_cit35','cub_wama','microesf','cub_ca'],
  cats=[],
  resumo='O TP avalia as vias extrínseca e comum; o TTPA, as vias intrínseca e comum. Os dois usam plasma de sangue colhido em citrato 3,2%.',
  body='''
  <h2>O que é o TP</h2>
  <p>O TP avalia a via <strong>extrínseca</strong> e a via <strong>comum</strong> da coagulação. O reagente contém tromboplastina (fator tecidual e fosfolipídios) e cálcio. Ao ser adicionado ao plasma, ele dispara a coagulação, e o aparelho ou o operador mede o tempo em segundos. O resultado pode ser expresso em segundos, em porcentagem de atividade e como <strong>RNI (INR)</strong>, que corrige as diferenças entre reagentes pelo índice de sensibilidade do lote (ISI), informado na bula.</p>

  <h2>O que é o TTPA</h2>
  <p>O TTPA avalia a via <strong>intrínseca</strong> e a via <strong>comum</strong>. O reagente traz fosfolipídios e um <strong>ativador de contato</strong>, e a reação é concluída com a adição de cloreto de cálcio. O resultado é o tempo em segundos, muitas vezes apresentado também como relação entre o plasma da amostra e o controle.</p>

  <h2>TP x TTPA em resumo</h2>
  <table>
    <tr><th></th><th>TP</th><th>TTPA</th></tr>
    <tr><td>Via avaliada</td><td>Extrínseca e comum</td><td>Intrínseca e comum</td></tr>
    <tr><td>Ativação</td><td>Tromboplastina (fator tecidual) e cálcio</td><td>Fosfolipídios, ativador de contato e cálcio</td></tr>
    <tr><td>Resultado</td><td>Segundos, atividade e RNI (INR)</td><td>Segundos e relação paciente/controle</td></tr>
    <tr><td>Uso clássico</td><td>Acompanhamento de anticoagulante oral antagonista da vitamina K</td><td>Acompanhamento de heparina não fracionada</td></tr>
  </table>
  <p>Os dois também entram na investigação de alterações da coagulação e na avaliação pré-operatória, sempre com interpretação pelo médico.</p>

  <h2>Como colher e preparar a amostra</h2>
  <ul>
    <li>Use tubo de <strong>citrato de sódio 3,2%</strong>, de tampa azul-clara. A proporção entre sangue e citrato é fixa (9 partes de sangue para 1 de citrato), por isso o tubo precisa ser <strong>enchido até o volume indicado</strong>. Tubo mal cheio altera o resultado.</li>
    <li>Misture por inversão suave, conforme o fabricante do tubo (a ficha dos tubos da loja indica 4 inversões).</li>
    <li>Centrifugue para obter plasma pobre em plaquetas e respeite o prazo máximo da amostra no protocolo do laboratório.</li>
    <li>Não use tubo com heparina nem com EDTA.</li>
  </ul>
  <p>Na ordem de coleta, o tubo de citrato vem logo depois dos frascos de hemocultura. Veja o guia <a href="/guia/qual-tubo-usar-para-cada-exame.html">qual tubo usar para cada exame</a>. Tubos de citrato da loja: <a href="[[tubo_cit2]]">2 mL</a> e <a href="[[tubo_cit35]]">3,5 mL</a>.</p>

  <h2>O que conferir ao escolher o reagente</h2>
  <ul>
    <li><strong>Equipamento.</strong> O kit precisa funcionar no seu coagulômetro ou no método manual. Para coagulômetro, a SULLAB tem as <a href="[[cub_wama]]">cubetas WAMA</a>, as <a href="[[microesf]]">microesferas WAMA</a> e as <a href="[[cub_ca]]">cubetas para o coagulômetro CA (Quallyx)</a>, além da <a href="/categoria/reagentes-de-hematologia-e-coagulacao.html">categoria de reagentes de coagulação</a>.</li>
    <li><strong>Reconstituição e estabilidade.</strong> O prazo depois de aberto ou reconstituído está na bula do kit.</li>
    <li><strong>ISI do lote</strong> (no TP), para calcular o RNI.</li>
    <li><strong>Controles.</strong> Faça o controle com plasma de nível normal e anormal em cada série: <a href="[[ctl_par]]">Control Clot normal e anormal</a> ou <a href="[[ctl_normal]]">somente normal</a>.</li>
  </ul>

  <h2>Reagentes Clot na SULLAB</h2>
  <ul>
    <li><a href="[[tp]]">TP Clot, 10 frascos de 2 mL</a>.</li>
    <li><a href="[[ttpa]]">TTPA Clot, 6 frascos de 2,5 mL e 4 de 4 mL</a>. A bula do kit diz o conteúdo de cada frasco.</li>
  </ul>
  <p>Para pedir, chame a equipe pelo WhatsApp (24) 99959-3100; o pedido sai com NF-e e o frete é confirmado no orçamento.</p>
  <a class="cta" href="[[tp]]">Pedir orçamento do TP e TTPA →</a>
''',
  faq=[('O que o TP e o TTPA avaliam?', 'O TP avalia as vias extrínseca e comum da coagulação; o TTPA avalia as vias intrínseca e comum. Os dois medem o tempo de formação do coágulo no plasma.'),
       ('Que tubo se usa para TP e TTPA?', 'Tubo com citrato de sódio 3,2% (tampa azul-clara), cheio até o volume indicado, porque a proporção entre sangue e citrato é fixa.'),
       ('O que é RNI ou INR?', 'É a forma de expressar o TP que corrige as diferenças entre reagentes, usando o índice de sensibilidade (ISI) do lote. O ISI vem na bula do reagente.'),
       ('Preciso de controle para TP e TTPA?', 'Sim. O controle de qualidade com plasma normal e anormal confere se o reagente e o equipamento estão dando resultados dentro do esperado.')],
 ),
 dict(
  slug='centrifuga-microhematocrito-microcentrifuga-ou-de-bancada',
  title='Centrífuga de microhematócrito, micro ou bancada: qual? | SULLAB',
  h1='Centrífuga de microhematócrito x microcentrífuga x centrífuga de bancada: qual escolher',
  desc='Centrífuga de microhematócrito x microcentrífuga x centrífuga de bancada: o que cada uma centrifuga, as diferenças e como escolher pelo tubo e pela força g.',
  lead='Os três tipos de centrífuga parecem parecidos, mas cada um foi feito para um <strong>tipo de tubo</strong>. A de microhematócrito gira <strong>tubos capilares</strong>, a microcentrífuga gira <strong>microtubos</strong> de 0,2 a 2 mL, e a de bancada gira <strong>tubos de 10 a 15 mL</strong>, como os da coleta a vácuo. A escolha começa pelo tubo.',
  cta=('Ver as centrífugas', None),
  prods=['cf_micro110','cf_micro220','cf_mt6000','cf_mt10000','cf_mt16000','cf_mt16000_220','cf_b4000y','cf_b4000y12','cf_b4000'],
  cats=[],
  resumo='Microhematócrito gira capilares; microcentrífuga gira microtubos de 0,2 a 2 mL; de bancada gira tubos de 10 a 15 mL. Compare em força g, não só em rpm.',
  body='''
  <h2>Comparação rápida</h2>
  <table>
    <tr><th>Tipo</th><th>Tubo</th><th>Para que serve</th><th>Exemplo da loja</th></tr>
    <tr><td>Microhematócrito</td><td>Capilares</td><td>Medir o hematócrito: o volume de hemácias em relação ao sangue total</td><td><a href="[[cf_micro110]]">CT-12000</a>: 12.000 rpm, 13.500 × g, 24 capilares</td></tr>
    <tr><td>Microcentrífuga</td><td>Microtubos de 0,2 a 2 mL e tiras de PCR</td><td>Biologia molecular, pequenos volumes, precipitação, extração de ácidos nucleicos</td><td><a href="[[cf_mt6000]]">CT-6000</a> (até 2.000 × g), <a href="[[cf_mt10000]]">CT-10000</a> (até 5.610 × g) e <a href="[[cf_mt16000]]">CT-16000</a> (16.100 × g com o rotor padrão)</td></tr>
    <tr><td>Bancada</td><td>Tubos de 10 a 15 mL</td><td>Separar soro e plasma de tubos de coleta, sedimentos e amostras em tubos cônicos</td><td><a href="[[cf_b4000y]]">CT-4000Y</a>: 4.000 rpm, 1.980 × g, 8 tubos</td></tr>
  </table>

  <h2>Centrífuga de microhematócrito</h2>
  <p>Gira um rotor com <strong>tubos capilares</strong> cheios de sangue e vedados numa das pontas. A força é alta (acima de 10.000 rpm) e o ciclo é curto, de poucos minutos, porque o capilar é fino e as hemácias descem rápido. Depois, a coluna de hemácias é medida com uma régua ou cartão de leitura. Tempo e velocidade seguem a instrução do fabricante da centrífuga. Os capilares e a massa de vedação são insumos separados.</p>

  <h2>Microcentrífuga</h2>
  <p>É pequena, gira em alta rotação e usa rotores para microtubos. É a escolha de laboratórios de <strong>biologia molecular</strong> e de qualquer rotina com volumes pequenos, como plasma ou sobrenadante de poucos microlitros. O que diferencia os modelos é a velocidade máxima, o número de posições e se o rotor aceita tiras de PCR.</p>

  <h2>Centrífuga de bancada</h2>
  <p>É a centrífuga da <strong>rotina clínica</strong>. Recebe os tubos de coleta a vácuo (13 × 75 mm e 13 × 100 mm; para tubos de 16 mm, confira na ficha do rotor quais cabem), os tubos cônicos de 15 mL (veja o <a href="/guia/tubo-falcon-15-ml-e-50-ml-quando-usar.html">guia do tubo tipo Falcon</a>) e centrifuga o sangue para separar soro ou plasma. O tempo e a força seguem a bula do tubo; no caso do <a href="/guia/tubo-com-gel-separador-para-que-serve.html">tubo com gel separador</a>, a bula do fabricante do tubo indica a faixa de força g e o tempo.</p>

  <h2>Compare em força g, não em rpm</h2>
  <p>A rotação (rpm) sozinha engana, porque a força aplicada ao tubo depende também do <strong>raio do rotor</strong>. A conta é: <strong>RCF (× g) = 1,118 × 10⁻⁵ × raio (cm) × rpm²</strong>. Duas centrífugas com o mesmo rpm e rotores de tamanhos diferentes dão forças diferentes. Os protocolos e as bulas de tubos e reagentes costumam pedir a força em × g. As fichas das centrífugas da loja trazem as duas informações.</p>

  <h2>Como escolher</h2>
  <ol>
    <li><strong>Tubo.</strong> Capilar, microtubo ou tubo de 10 a 15 mL.</li>
    <li><strong>Volume de rotina.</strong> Número de posições do rotor. A <a href="[[cf_b4000y12]]">CT-4000Y12</a> leva 12 tubos e a <a href="[[cf_b4000]]">CT-4000 (220 V)</a> leva 24 tubos.</li>
    <li><strong>Força g necessária</strong> no protocolo ou na bula.</li>
    <li><strong>Tensão.</strong> Alguns modelos são bivolt; outros vêm em 110 V ou 220 V.</li>
    <li><strong>Segurança e uso.</strong> Trava da tampa, controle de tempo e ruído. Equilibre sempre os tubos em posições opostas.</li>
  </ol>
  <p>Veja todas na categoria <a href="/categoria/centrifugas.html">centrífugas</a>, ou os <a href="/categoria/equipamentos-e-acessorios.html">equipamentos e acessórios</a>. Peça o orçamento pelo WhatsApp (24) 99959-3100; todo pedido sai com NF-e.</p>
  <a class="cta" href="/categoria/centrifugas.html">Ver centrífugas →</a>
''',
  faq=[('Posso usar a centrífuga de bancada para microhematócrito?', 'Não. O capilar exige o rotor próprio da centrífuga de microhematócrito, que gira em força muito maior. A bancada é para tubos de 10 a 15 mL.'),
       ('Microcentrífuga serve para tubos de coleta a vácuo?', 'Não. Ela aceita microtubos de 0,2 a 2 mL. Os tubos de coleta a vácuo são centrifugados em centrífuga de bancada.'),
       ('Qual a diferença entre rpm e força g?', 'O rpm é a rotação. A força g (RCF) é a força aplicada à amostra e depende do rpm e do raio do rotor. Os protocolos e bulas costumam pedir a força em g.'),
       ('Como saber a velocidade certa para o meu tubo?', 'Pela bula do tubo ou do método. Cada fabricante indica a faixa de força g e o tempo de centrifugação.')],
 ),
 dict(
  slug='tubo-com-gel-separador-para-que-serve',
  title='Tubo com gel separador: para que serve e quando usar | SULLAB',
  h1='Tubo com gel separador: para que serve e qual escolher (soro com gel, sem gel ou EDTA K2 com gel)',
  desc='Tubo com gel separador: para que serve, como o gel separa soro ou plasma, diferença entre tubo de soro com gel, sem gel e EDTA K2 com gel (PPT).',
  lead='O tubo com gel separador tem, no fundo, um gel que na centrifugação sobe e forma uma <strong>barreira entre as células e o soro (ou o plasma)</strong>. Assim a amostra fica separada dentro do próprio tubo, limpa e pronta para o analisador ou para o transporte. Existem versões para soro, para plasma com heparina e para plasma com EDTA K2.',
  cta=('Ver o tubo de soro com gel separador (5 mL)', 'tubo-soro-com-gel-separador-5-ml-13100-rack-c-50-un-456071'),
  prods=['gel_soro35','gel_soro5','gel_soro8','gel_soro_foto','soro_sem_gel','soro_sorol','gel_k2_35','gel_k2_5','gel_hep'],
  cats=[],
  resumo='Gel que forma barreira entre células e soro/plasma após a centrifugação. Existem versões com ativador de coágulo (soro), heparina de lítio e EDTA K2.',
  body='''
  <h2>Como o gel separa a amostra</h2>
  <p>O gel é tixotrópico: fica firme em repouso e flui durante a centrifugação. Sua densidade fica entre a das células do sangue e a do soro ou plasma. Na centrífuga, o gel sobe e forma uma barreira entre as duas partes. Depois de parar, ele endurece de novo, e o soro ou plasma pode ser retirado sem contato com as células.</p>

  <h2>Para que serve</h2>
  <ul>
    <li><strong>Amostra mais estável:</strong> depois da centrifugação, o gel isola o soro das hemácias, e a glicose deixa de ser consumida e o potássio deixa de vazar das células para o soro. Centrifugue dentro do prazo da bula do tubo e do exame.</li>
    <li><strong>Menos manuseio:</strong> o soro pode ser lido direto do tubo, sem pipetar para outro tubo, o que diminui trabalho e erros de identificação.</li>
    <li><strong>Transporte:</strong> o tubo pode seguir para outro laboratório sem que o soro volte a se misturar às células.</li>
  </ul>

  <h2>Qual tubo escolher</h2>
  <table>
    <tr><th>Tubo</th><th>Aditivo</th><th>Amostra</th><th>Uso</th></tr>
    <tr><td><a href="[[gel_soro5]]">Soro com gel separador</a></td><td>Ativador de coágulo e gel</td><td>Soro</td><td>Bioquímica, hormônios, sorologia e imunologia</td></tr>
    <tr><td><a href="[[soro_sem_gel]]">Soro sem gel</a></td><td>Ativador de coágulo</td><td>Soro, que precisa ser transferido depois de centrifugar</td><td>Sorologia, banco de sangue e bioquímica</td></tr>
    <tr><td><a href="[[gel_k2_5]]">EDTA K2 com gel separador (PPT)</a></td><td>K2EDTA e gel</td><td>Plasma</td><td>Carga viral e PCR</td></tr>
    <tr><td><a href="[[gel_hep]]">Heparina de lítio com gel</a></td><td>Heparina de lítio e gel</td><td>Plasma</td><td>Bioquímica em plasma</td></tr>
  </table>
  <p>PPT é a sigla de <em>plasma preparation tube</em>, nome usado no mercado para o tubo de EDTA com gel que separa o plasma.</p>

  <h2>Soro com gel x soro sem gel</h2>
  <p>O <strong>soro com gel</strong> é o padrão da bioquímica de rotina, porque entrega soro limpo no próprio tubo. O <strong>soro sem gel</strong> continua sendo usado quando o gel pode atrapalhar o método, como em rotinas de <strong>banco de sangue e imuno-hematologia</strong>, ou quando a bula do exame pede esse tubo. Para dosagem de alguns fármacos e hormônios, a bula do método diz se o gel pode interferir. Em caso de dúvida, leia a bula do exame.</p>

  <h2>EDTA K2 com gel (PPT) para carga viral e PCR</h2>
  <p>Nos exames moleculares, o plasma não pode ficar em contato com as células, porque os leucócitos liberam ácidos nucleicos que contaminam a amostra. O tubo de EDTA K2 com gel separa o plasma logo na centrifugação, e o plasma pode ser transportado ou congelado conforme a bula do teste. Não use o tubo de EDTA com gel quando o exame é feito em soro.</p>

  <h2>Cuidados</h2>
  <ul>
    <li><strong>Misture</strong> por inversão suave logo após a coleta. A ficha dos tubos da loja indica 5 a 10 inversões nos de soro e de heparina, e 8 a 10 nos de EDTA K2.</li>
    <li><strong>No tubo de soro,</strong> deixe o sangue coagular por inteiro, em pé, antes de centrifugar. Centrifugar cedo demais deixa fibrina na amostra.</li>
    <li><strong>Centrifugue</strong> na força e no tempo da bula do tubo, com a tampa fechada. Veja o guia de <a href="/guia/centrifuga-microhematocrito-microcentrifuga-ou-de-bancada.html">centrífugas</a>.</li>
    <li><strong>Não recentrifugue</strong> o tubo com gel, porque isso pode soltar células e partículas sobre o soro.</li>
    <li>Respeite a ordem de coleta (<a href="/guia/qual-tubo-usar-para-cada-exame.html">veja o guia</a>).</li>
  </ul>
  <p>A cor da tampa e do anel muda de acordo com o fabricante. Nos tubos Vacuette que a SULLAB vende, o soro com gel tem tampa vermelha com anel amarelo; para a diferença entre soro e EDTA, veja o guia <a href="/guia/diferenca-tubo-edta-e-soro.html">tubo EDTA x soro</a>.</p>

  <h2>O que a SULLAB tem</h2>
  <ul>
    <li>Soro com gel: <a href="[[gel_soro35]]">3,5 mL</a>, <a href="[[gel_soro5]]">5 mL</a> e <a href="[[gel_soro8]]">8 mL</a>, e a versão <a href="[[gel_soro_foto]]">fotoprotegida</a> para analitos sensíveis à luz.</li>
    <li>Soro sem gel: <a href="[[soro_sem_gel]]">9 mL</a> e <a href="[[soro_sorol]]">soro/sorologia 4 mL</a>.</li>
    <li>EDTA K2 com gel: <a href="[[gel_k2_35]]">3,5 mL</a> e <a href="[[gel_k2_5]]">5 mL</a>.</li>
    <li><a href="[[gel_hep]]">Heparina de lítio com gel, 3,5 mL</a>.</li>
  </ul>
  <p>Todos em rack com 50 unidades. Veja a categoria <a href="/categoria/tubos-a-vacuo.html">tubos a vácuo</a> e peça o orçamento pelo WhatsApp (24) 99959-3100; o pedido sai com NF-e.</p>
  <a class="cta" href="[[gel_soro5]]">Pedir orçamento do tubo com gel →</a>
''',
  faq=[('Para que serve o gel separador no tubo?', 'Ele forma uma barreira entre as células e o soro ou plasma depois da centrifugação, deixando a amostra limpa no próprio tubo e mais estável para análise e transporte.'),
       ('Qual a diferença entre tubo de soro com gel e sem gel?', 'O com gel entrega o soro separado das células no mesmo tubo. O sem gel exige transferir o soro para outro tubo depois de centrifugar e é usado quando o gel pode interferir, como no banco de sangue.'),
       ('O que é o tubo PPT?', 'É o tubo de EDTA com gel separador de plasma, usado em carga viral e PCR. O gel separa o plasma das células logo na centrifugação.'),
       ('Posso centrifugar o tubo com gel mais de uma vez?', 'Não é recomendado. A nova centrifugação pode soltar material do gel e das células sobre o soro. Siga a bula do fabricante.')],
 ),
 dict(
  slug='tubo-de-heparina-tampa-verde-litio-ou-sodio',
  title='Tubo de heparina (tampa verde): lítio ou sódio? | SULLAB',
  h1='Tubo de heparina (tampa verde): para que serve e qual a diferença entre lítio e sódio',
  desc='Tubo de heparina (tampa verde): para que serve na bioquímica em plasma, diferença entre heparina de lítio e de sódio e quando não usar o tubo.',
  lead='O tubo de heparina, de tampa verde, evita a coagulação e fornece <strong>plasma</strong> em vez de soro. Como não é preciso esperar o coágulo formar, é muito usado em bioquímica de urgência. A heparina vem como sal de <strong>lítio</strong> ou de <strong>sódio</strong>, e a escolha depende do que será dosado.',
  cta=('Ver o tubo de heparina de sódio (4 mL)', 'tubo-heparina-de-sodio-4-ml-1375-rack-c-50-un-454030'),
  prods=['hep_na','hep_li_gel','hep_traco','seringa_gaso'],
  cats=[],
  resumo='Tubo de tampa verde que dá plasma sem esperar a coagulação. Heparina de lítio ou de sódio: não use o sal do analito que será dosado.',
  body='''
  <h2>Como a heparina funciona</h2>
  <p>A heparina age ativando uma proteína do plasma, a <strong>antitrombina</strong>, que bloqueia a trombina e outros fatores da coagulação. O sangue permanece líquido, e depois da centrifugação obtém-se o plasma. Diferentemente do EDTA e do citrato, a heparina <strong>não retira o cálcio</strong> do sangue, e por isso é o anticoagulante indicado para várias dosagens de bioquímica.</p>

  <h2>Para que serve</h2>
  <ul>
    <li><strong>Bioquímica em plasma:</strong> dosagens de rotina e urgência, sem esperar o tempo de coagulação do soro.</li>
    <li><strong>Gasometria e eletrólitos:</strong> para painéis que incluem sódio, use heparina de lítio (ou balanceada); a seringa de gasometria da loja é de heparina de lítio. O tubo de heparina de sódio não serve quando o sódio faz parte do painel.</li>
    <li><strong>Plasma com gel separador:</strong> o tubo com gel entrega o plasma já separado das células.</li>
    <li><strong>Análise de traços:</strong> tubo com heparina própria para a dosagem de metais.</li>
  </ul>

  <h2>Lítio ou sódio: qual a diferença</h2>
  <table>
    <tr><th>Heparina</th><th>Não usar para dosar</th><th>Observação</th></tr>
    <tr><td>De lítio</td><td>Lítio (por exemplo, no monitoramento terapêutico do lítio)</td><td>Costuma ser a escolha para eletrólitos e bioquímica geral, porque não acrescenta sódio nem potássio</td></tr>
    <tr><td>De sódio</td><td>Sódio</td><td>O sal de sódio acrescenta sódio à amostra</td></tr>
  </table>
  <p>A regra prática é: <strong>não use o tubo cujo sal é o mesmo analito que você vai dosar</strong>. Se a dúvida for qual heparina o método aceita, a bula do kit ou do analisador responde.</p>

  <h2>Quando não usar o tubo de heparina</h2>
  <ul>
    <li><strong>Hemograma:</strong> use EDTA. A heparina pode alterar a morfologia celular e a coloração de esfregaços.</li>
    <li><strong>Coagulação:</strong> use citrato. A heparina interfere nos testes de coagulação (veja o guia de <a href="/guia/tp-e-ttpa-reagentes-de-coagulacao.html">TP e TTPA</a>).</li>
    <li><strong>PCR e testes moleculares:</strong> a heparina pode inibir a reação. Siga o tubo que a bula do teste indica (veja o <a href="/guia/tubo-com-gel-separador-para-que-serve.html">tubo EDTA K2 com gel</a>).</li>
    <li><strong>Glicose:</strong> o tubo recomendado é o de fluoreto (cinza).</li>
  </ul>

  <h2>Como colher</h2>
  <ul>
    <li>Respeite o volume do tubo e a ordem de coleta. O tubo verde vem depois do de soro e antes do de EDTA, como mostra o guia <a href="/guia/qual-tubo-usar-para-cada-exame.html">qual tubo usar para cada exame</a>.</li>
    <li>Misture por inversão suave, 5 a 10 vezes nos tubos de heparina da loja, conforme a ficha.</li>
    <li>Centrifugue na força e no tempo da bula do tubo e separe o plasma sem tocar nas células, se o tubo não tiver gel.</li>
  </ul>
  <p>A cor verde da tampa é a usual para heparina no código de cores da ISO 6710. Marcas diferentes podem acrescentar um anel de outra cor, como acontece nos tubos Vacuette.</p>

  <h2>O que a SULLAB tem</h2>
  <ul>
    <li><a href="[[hep_na]]">Tubo de heparina de sódio, 4 mL (13 × 75)</a>, rack com 50.</li>
    <li><a href="[[hep_li_gel]]">Tubo de heparina de lítio com gel separador, 3,5 mL</a>, rack com 50.</li>
    <li><a href="[[hep_traco]]">Tubo de heparina sódica para análise de traços, 6 mL (13 × 100)</a>, de tampa azul-royal, rack com 50.</li>
    <li><a href="[[seringa_gaso]]">Seringa para gasometria de 2,5 mL com heparina de lítio</a>, caixa com 100.</li>
  </ul>
  <p>Veja a categoria <a href="/categoria/tubos-a-vacuo.html">tubos a vácuo</a>. Peça o orçamento pelo WhatsApp (24) 99959-3100; todo pedido sai com NF-e.</p>
  <a class="cta" href="[[hep_na]]">Pedir orçamento do tubo de heparina →</a>
''',
  faq=[('Qual a cor da tampa do tubo de heparina?', 'Verde, que é a cor usual para heparina no código da ISO 6710. Alguns fabricantes acrescentam um anel de outra cor; a ficha do produto informa.'),
       ('Heparina de lítio ou de sódio: qual usar?', 'Depende do analito. Não use heparina de sódio para dosar sódio nem heparina de lítio para dosar lítio. Para bioquímica geral e eletrólitos, a de lítio costuma ser a escolha.'),
       ('Posso usar o tubo de heparina para hemograma?', 'Não é o indicado. O hemograma usa EDTA, porque a heparina pode alterar as células e a leitura do esfregaço.'),
       ('Qual a diferença entre plasma e soro?', 'O plasma é obtido com anticoagulante, como a heparina, e contém os fatores de coagulação. O soro é obtido depois que o sangue coagula e não tem fibrinogênio.')],
 ),
 dict(
  slug='gauge-de-agulha-tabela-de-calibres-e-cores',
  title='Gauge de agulha: tabela de calibres, cores e mm | SULLAB',
  h1='Gauge de agulha: tabela de calibres (G), cores do canhão e diâmetro em mm',
  desc='Gauge de agulha: tabela com calibre (G), diâmetro em mm e cor do canhão pela ISO 6009, e como ler 25 x 0,7 nas agulhas de coleta a vácuo e hipodérmicas.',
  lead='O <strong>gauge (G)</strong> é o número que indica a grossura da agulha, e ele funciona ao contrário do que se imagina: <strong>quanto maior o número, mais fina é a agulha</strong>. A norma ISO 6009 define uma cor para o canhão de cada calibre, o que permite identificar a agulha de relance. Veja a tabela e como ler as medidas das agulhas de coleta a vácuo e hipodérmicas.',
  cta=('Ver a agulha Visio Plus 21G', 'agulha-visio-plus-p-coleta-a-vacuo-250-8-mm-21g-caixa-c-100-450042'),
  prods=['ag_vp21','ag_vp22','ag_m21','ag_m22','ag_hipo22','ag_escalpe21'],
  cats=[],
  resumo='Tabela de gauge (G), diâmetro externo em mm e cor do canhão pela ISO 6009. Quanto maior o número em G, mais fina a agulha.',
  body='''
  <h2>Tabela de calibres (ISO 6009)</h2>
  <table>
    <tr><th>Calibre (G)</th><th>Diâmetro externo (mm)</th><th>Cor do canhão</th></tr>
    <tr><td>18 G</td><td>1,2</td><td>Rosa</td></tr>
    <tr><td>19 G</td><td>1,1</td><td>Creme</td></tr>
    <tr><td>20 G</td><td>0,9</td><td>Amarelo</td></tr>
    <tr><td>21 G</td><td>0,8</td><td>Verde-escuro</td></tr>
    <tr><td>22 G</td><td>0,7</td><td>Preto</td></tr>
    <tr><td>23 G</td><td>0,6</td><td>Azul-escuro</td></tr>
    <tr><td>24 G</td><td>0,55</td><td>Roxo (médio)</td></tr>
    <tr><td>25 G</td><td>0,5</td><td>Laranja</td></tr>
    <tr><td>26 G</td><td>0,45</td><td>Marrom</td></tr>
    <tr><td>27 G</td><td>0,4</td><td>Cinza (médio)</td></tr>
  </table>
  <p>Os diâmetros são nominais e a cor é a do código ISO 6009. Confira sempre o rótulo da caixa e a ficha de cada produto.</p>

  <h2>Como ler as medidas: 25 × 0,7</h2>
  <p>Nas agulhas, a medida vem em dois números: o <strong>comprimento</strong> e o <strong>diâmetro externo</strong>, em milímetros. Uma agulha <strong>25 × 0,7 mm</strong> tem 25 mm de comprimento (1 polegada) e 0,7 mm de diâmetro, o que corresponde ao <strong>22 G</strong>. Já a <strong>25 × 0,8 mm</strong> é a <strong>21 G</strong>. Em algumas caixas aparece a notação reduzida 25 × 7 ou 25 × 8, que quer dizer 25 × 0,7 e 25 × 0,8.</p>

  <h2>Agulhas de coleta a vácuo da SULLAB</h2>
  <p>As agulhas múltiplas de coleta a vácuo têm o canhão em rosca para o adaptador e uma segunda ponta com bainha de borracha, que permite trocar os tubos sem perder o vácuo. A loja tem dois calibres:</p>
  <ul>
    <li><strong>21 G (25 × 0,8 mm):</strong> <a href="[[ag_m21]]">agulha múltipla trifacetada siliconada</a> e <a href="[[ag_vp21]]">agulha Visio Plus</a>, cuja ficha informa a cor verde.</li>
    <li><strong>22 G (25 × 0,7 mm):</strong> <a href="[[ag_m22]]">agulha múltipla trifacetada siliconada</a> e <a href="[[ag_vp22]]">agulha Visio Plus</a>, cuja ficha informa a cor preta.</li>
  </ul>
  <p>A Visio Plus tem uma câmara transparente que mostra o sangue assim que a veia é puncionada. A ponta trifacetada e siliconada, como a descrita nas fichas, tem o objetivo de deslizar com menos resistência. Todas são estéreis e de uso único.</p>

  <h2>Escalpe e agulha hipodérmica</h2>
  <ul>
    <li><a href="[[ag_escalpe21]]">Escalpe para coleta a vácuo 21 G, tubo de 7"</a>: a asa facilita a fixação e o tubo extensor dá liberdade para trocar os tubos.</li>
    <li><a href="[[ag_hipo22]]">Agulha hipodérmica 25 × 0,7 mm (22 G), caixa com 100</a>: para uso com seringa.</li>
  </ul>

  <h2>Como escolher o calibre</h2>
  <p>Quanto mais fina a agulha, menor o fluxo de sangue; quanto mais grossa, maior o fluxo. O calibre usado na coleta é uma decisão do <strong>protocolo do serviço e do profissional</strong> que realiza o procedimento, de acordo com a veia, o tubo e o paciente. Este guia só mostra como identificar e ler as medidas. Para a escolha do tubo, veja <a href="/guia/qual-tubo-usar-para-cada-exame.html">qual tubo usar para cada exame</a>.</p>
  <p>Veja a categoria <a href="/categoria/agulhas.html">agulhas</a>, os <a href="/categoria/scalps-e-coleta.html">escalpes</a> e as <a href="/categoria/seringas-e-agulhas.html">seringas e agulhas</a>. Peça o orçamento pelo WhatsApp (24) 99959-3100; o pedido sai com NF-e.</p>
  <a class="cta" href="/categoria/agulhas.html">Ver agulhas →</a>
''',
  faq=[('O que significa G na agulha?', 'G vem de gauge, a medida de calibre. Quanto maior o número em G, mais fina é a agulha. A 21 G é mais grossa que a 22 G.'),
       ('Qual a cor do canhão da agulha 21 G e da 22 G?', 'Pelo código ISO 6009, a 21 G é verde e a 22 G é preta. Confira também o rótulo da caixa.'),
       ('Agulha 25 x 0,7 é de que calibre?', 'É a 22 G: 25 mm de comprimento e 0,7 mm de diâmetro externo. A 25 x 0,8 mm corresponde à 21 G.'),
       ('Qual agulha usar para a coleta de sangue?', 'A escolha do calibre é do profissional e do protocolo do serviço, conforme a veia, o tubo e o paciente. A SULLAB fornece os calibres 21 G e 22 G de coleta a vácuo.')],
 ),
 dict(
  slug='dessecador-de-vidro-para-que-serve',
  title='Dessecador de vidro: para que serve e como usar | SULLAB',
  h1='Dessecador de vidro: para que serve, como usar e que tamanho escolher',
  desc='Dessecador de vidro: para que serve, como funciona o dessecante e o disco de porcelana, como usar com vácuo e como escolher o diâmetro entre 150 e 300 mm.',
  lead='O dessecador é um recipiente de vidro com tampa que mantém o ambiente <strong>seco</strong> por dentro. Serve para esfriar materiais saídos da estufa ou da mufla sem que absorvam umidade do ar e para guardar substâncias que se alteram com a umidade. Aqui você vê como ele funciona, como usar e como escolher o tamanho.',
  cta=('Ver o dessecador de vidro de 210 mm', 'dessecador-de-vidro-com-tampa-torneira-e-disco-de-porcelana-210-mm-dv210'),
  prods=['dv150','dv210','dv240','dv300'],
  cats=[],
  resumo='Recipiente de vidro com dessecante que mantém o ar seco; serve para esfriar material da estufa e guardar substâncias sensíveis à umidade.',
  body='''
  <h2>Como o dessecador funciona</h2>
  <ul>
    <li><strong>Corpo e tampa de vidro:</strong> a borda esmerilhada da tampa assenta sobre a do corpo e veda o ambiente.</li>
    <li><strong>Dessecante no fundo:</strong> um material que absorve a umidade do ar interno. É comum usar sílica-gel, que pode trazer indicador de cor para mostrar quando está saturada, ou cloreto de cálcio anidro. A escolha segue o que será guardado.</li>
    <li><strong>Disco de porcelana perfurado:</strong> apoia os cadinhos, pesa-filtros e frascos acima do dessecante.</li>
    <li><strong>Torneira na tampa:</strong> permite ligar uma bomba de vácuo para retirar o ar e acelerar a secagem (se o modelo for próprio para vácuo; confira na ficha do fabricante). É a diferença para o dessecador simples, sem torneira.</li>
  </ul>

  <h2>Para que serve</h2>
  <ul>
    <li><strong>Esfriar cadinhos e vidros de relógio</strong> que saíram da estufa ou da mufla antes da pesagem, nas análises gravimétricas. Se esfriassem ao ar, absorveriam umidade e o peso mudaria.</li>
    <li><strong>Guardar reagentes higroscópicos</strong>, que absorvem água do ar.</li>
    <li><strong>Armazenar amostras e padrões</strong> sensíveis à umidade até o uso.</li>
    <li><strong>Secar com vácuo</strong>, nos dessecadores com torneira (se o modelo for próprio para vácuo; confira na ficha do fabricante).</li>
  </ul>

  <h2>Como usar</h2>
  <ol>
    <li>Confira se o dessecante está ativo (cor do indicador ou aspecto) e, se necessário, troque ou regenere conforme a instrução do fabricante do dessecante.</li>
    <li>Passe uma camada fina de graxa própria para vedação na borda esmerilhada. Tampa mal vedada deixa a umidade entrar.</li>
    <li>Coloque os itens sobre o disco de porcelana, sem encostar nas paredes.</li>
    <li>Feche deslizando a tampa para o lado, sem levantar de uma vez.</li>
    <li>Para abrir, desfaça o vácuo devagar, pela torneira, e depois deslize a tampa.</li>
  </ol>

  <h2>Cuidados de segurança</h2>
  <ul>
    <li><strong>Material muito quente:</strong> deixe o cadinho esfriar um pouco antes de fechar. O ar quente que esfria lá dentro cria vácuo parcial e a tampa pode ficar presa; com o ar ainda muito quente, a tampa também pode ser empurrada para cima ao fechar. Abra devagar pela torneira ou deslize a tampa com cuidado.</li>
    <li><strong>Vácuo:</strong> use só dessecador projetado para isso, com vidro íntegro. Vidro trincado pode implodir. Proteja-se e não faça vácuo em recipiente com defeito.</li>
    <li>Não use o dessecador para guardar líquidos voláteis ou inflamáveis, a menos que o procedimento do laboratório permita.</li>
    <li>Manipule o vidro com as duas mãos, e carregue-o sempre pelo corpo, não pela tampa.</li>
  </ul>

  <h2>Que tamanho escolher</h2>
  <p>O diâmetro e a capacidade seguem o que será guardado e o espaço na bancada. Os modelos da loja são de vidro borossilicato espesso, com tampa, torneira e disco de porcelana. Confirme com o fabricante se o modelo é próprio para uso sob vácuo antes de ligar a bomba; a ficha de cada modelo traz as dimensões:</p>
  <table>
    <tr><th>Modelo</th><th>Diâmetro externo</th><th>Capacidade aproximada</th><th>Altura total</th></tr>
    <tr><td><a href="[[dv150]]">DV150</a></td><td>150 mm</td><td>2,0 L</td><td>240 mm</td></tr>
    <tr><td><a href="[[dv210]]">DV210</a></td><td>210 mm</td><td>3,8 L</td><td>290 mm</td></tr>
    <tr><td><a href="[[dv240]]">DV240</a></td><td>240 mm</td><td>7,5 L</td><td>345 mm</td></tr>
    <tr><td><a href="[[dv300]]">DV300</a></td><td>300 mm</td><td>12 L</td><td>385 mm</td></tr>
  </table>
  <p>Veja a categoria <a href="/categoria/vidraria-de-laboratorio.html">vidraria de laboratório</a>. Para pedir, chame a equipe pelo WhatsApp (24) 99959-3100; o pedido sai com NF-e.</p>
  <a class="cta" href="[[dv210]]">Pedir orçamento do dessecador →</a>
''',
  faq=[('Para que serve o dessecador de laboratório?', 'Para manter o ar seco em volta de materiais e amostras. É usado para esfriar cadinhos antes da pesagem e para guardar substâncias que absorvem umidade.'),
       ('Qual dessecante usar no dessecador?', 'Muitos laboratórios usam sílica-gel, que pode ter indicador de cor, ou cloreto de cálcio anidro. A escolha depende do que será guardado e do protocolo.'),
       ('Para que serve a torneira do dessecador?', 'Para ligar uma bomba de vácuo e retirar o ar do interior, o que acelera a secagem, se o modelo for próprio para vácuo (confira na ficha do fabricante). Ao abrir, o vácuo deve ser desfeito devagar pela torneira.'),
       ('Posso colocar material quente direto no dessecador?', 'Deixe esfriar um pouco antes de fechar. O ar quente que esfria dentro cria vácuo parcial e pode prender a tampa.')],
 ),
 dict(
  slug='tubo-falcon-15-ml-e-50-ml-quando-usar',
  title='Tubo Falcon 15 mL e 50 mL: diferenças e quando usar | SULLAB',
  h1='Tubo Falcon (cônico) de 15 mL e 50 mL: para que serve cada um e quando usar',
  desc='Tubo Falcon (cônico) de 15 mL e 50 mL: para que serve cada tamanho, diferença de uso, o que conferir na centrífuga e quando escolher o tubo estéril.',
  lead='O tubo tipo Falcon é um tubo <strong>cônico</strong> de plástico, com tampa de rosca e graduação, usado para centrifugar, misturar, transportar e armazenar líquidos. Os dois tamanhos mais comuns são o de <strong>15 mL</strong> e o de <strong>50 mL</strong>. A diferença principal está no volume e no tipo de centrífuga que os recebe.',
  cta=('Ver o tubo tipo Falcon de 15 mL (pacote c/ 50)', 'tubo-tipo-falcon-15-ml-esteril-individual-pt-50-17022'),
  prods=['falcon15','falcon50'],
  cats=[],
  resumo='Tubo cônico graduado com tampa de rosca, de 15 ou 50 mL, para centrifugar, preparar soluções, transportar e armazenar.',
  body='''
  <h2>O que é o tubo tipo Falcon</h2>
  <p>Em geral, é um tubo de plástico transparente, com <strong>fundo cônico</strong>, graduação na lateral e tampa de rosca. O fundo cônico concentra o <strong>sedimento (pellet)</strong> na ponta durante a centrifugação, o que facilita descartar o sobrenadante. Na loja, os tubos são vendidos como "tipo Falcon", e o nome é usado no laboratório para esse formato genérico de tubo cônico.</p>

  <h2>15 mL ou 50 mL?</h2>
  <table>
    <tr><th></th><th>15 mL</th><th>50 mL</th></tr>
    <tr><td>Volume</td><td>Pequenos volumes de amostra ou de solução</td><td>Volumes maiores, preparo e armazenamento de soluções, meios e lavagens</td></tr>
    <tr><td>Centrífuga</td><td>Cabe na maioria das centrífugas de bancada de 10 a 15 mL</td><td>Exige rotor ou adaptador próprio para tubo de 50 mL</td></tr>
    <tr><td>Usos comuns</td><td>Urina e líquidos, sedimento, cultura de células, coleta de pequenos volumes</td><td>Líquidos em maior volume, preparo de reagentes, lavagem de células</td></tr>
  </table>

  <h2>Para que serve</h2>
  <ul>
    <li><strong>Centrifugar:</strong> sedimentar células, microrganismos e partículas.</li>
    <li><strong>Preparar e guardar soluções</strong> e reagentes, com a graduação como referência de volume.</li>
    <li><strong>Transportar amostras</strong> líquidas, como urina e líquidos corporais, em tubo fechado.</li>
    <li><strong>Cultura de células e biologia molecular:</strong> lavagem, ressuspensão e armazenamento temporário.</li>
  </ul>

  <h2>Estéril, individual: o que isso quer dizer</h2>
  <p>Os tubos da loja são <strong>estéreis e embalados individualmente</strong>, em pacote com 50 unidades. O tubo estéril é a escolha para cultura de células, amostras para microbiologia e qualquer uso em que contaminar a amostra estraga o resultado. A graduação é uma referência de volume, e não serve para medir com a precisão de uma pipeta ou de uma proveta.</p>

  <h2>O que conferir antes de centrifugar</h2>
  <ul>
    <li><strong>A centrífuga aceita o tubo?</strong> Confira o diâmetro do rotor e a capacidade em mL. Uma centrífuga de bancada de 10 a 15 mL, como a <a href="/guia/centrifuga-microhematocrito-microcentrifuga-ou-de-bancada.html">descrita no guia de centrífugas</a>, recebe o tubo de 15 mL. Para o de 50 mL, o rotor precisa ser próprio.</li>
    <li><strong>Força máxima (× g):</strong> cada fabricante indica a força que o tubo suporta. Respeite o limite do rótulo.</li>
    <li><strong>Balanceamento:</strong> coloque tubos de mesmo peso em posições opostas.</li>
    <li><strong>Tampa bem fechada.</strong> A tampa frouxa derrama líquido no rotor.</li>
    <li><strong>Agitação:</strong> não encha o tubo até a boca se for misturar.</li>
  </ul>

  <h2>Tubo cônico não é tubo de coleta a vácuo</h2>
  <p>O tubo cônico não tem vácuo nem aditivo. Para a coleta de sangue, use o tubo a vácuo certo para o exame; veja o guia <a href="/guia/qual-tubo-usar-para-cada-exame.html">qual tubo usar para cada exame</a>.</p>

  <h2>Opções da SULLAB</h2>
  <ul>
    <li><a href="[[falcon15]]">Tubo tipo Falcon de 15 mL, estéril, individual, pacote com 50</a>.</li>
    <li><a href="[[falcon50]]">Tubo tipo Falcon de 50 mL, estéril, individual, pacote com 50</a>.</li>
  </ul>
  <p>Veja a categoria <a href="/categoria/descartaveis-e-plasticos.html">descartáveis e plásticos</a>. Peça o orçamento pelo WhatsApp (24) 99959-3100; todo pedido sai com NF-e.</p>
  <a class="cta" href="[[falcon15]]">Pedir orçamento do tubo Falcon →</a>
''',
  faq=[('Qual a diferença entre o tubo de 15 mL e o de 50 mL?', 'O volume e a centrífuga. O de 15 mL cabe na maioria das centrífugas de bancada; o de 50 mL pede rotor ou adaptador próprio.'),
       ('O tubo tipo Falcon é estéril?', 'Os tubos da SULLAB são estéreis e vêm embalados individualmente, em pacote com 50 unidades, conforme a ficha do produto.'),
       ('Posso medir volume exato pela graduação do tubo?', 'Não com precisão. A graduação é uma referência. Para volume exato, use pipeta ou proveta.'),
       ('O tubo cônico serve para coleta de sangue?', 'Não. Ele não tem vácuo nem aditivos. Para sangue, use o tubo a vácuo próprio para cada exame.')],
 ),
 dict(
  slug='camara-de-neubauer-como-usar',
  title='Câmara de Neubauer: para que serve e como contar células | SULLAB',
  h1='Câmara de Neubauer: para que serve e como contar células passo a passo',
  desc='Câmara de Neubauer melhorada (improved): para que serve, como montar, como contar os quadrantes e como calcular células por mL e por microlitro.',
  lead='A câmara de Neubauer é uma lâmina de vidro grossa, com um quadriculado gravado, usada para <strong>contar células ao microscópio</strong>. Como a profundidade e a área do quadriculado são conhecidas, o número de células contadas vira concentração (células por mL ou por µL). É usada em hematologia, em contagem de espermatozoides e em cultura de células e leveduras.',
  cta=('Ver a câmara de Neubauer melhorada', 'camara-de-neubauer-melhorada-improved-c1010'),
  prods=['neubauer'],
  cats=[],
  resumo='Lâmina quadriculada para contar células ao microscópio; a profundidade de 0,1 mm permite calcular células por mL ou µL.',
  body='''
  <h2>Como a câmara é feita</h2>
  <p>A câmara tem duas áreas de contagem, cada uma com um quadriculado de <strong>3 × 3 mm</strong> (nove quadrados grandes de 1 mm²). Uma lamínula especial, apoiada sobre as bordas, deixa um espaço de <strong>0,1 mm</strong> de profundidade entre o vidro e a lamínula. Cada quadrado grande contém, portanto, o volume de 0,1 mm³, ou seja, 0,1 µL. A versão <strong>melhorada (improved)</strong> é o modelo de quadriculado mais usado atualmente e o que os protocolos costumam considerar.</p>

  <h2>Para que serve</h2>
  <ul>
    <li><strong>Hematologia:</strong> contagem manual de leucócitos e plaquetas, em diluições próprias, quando o laboratório não usa contador automático ou precisa conferir.</li>
    <li><strong>Espermograma:</strong> contagem da concentração de espermatozoides.</li>
    <li><strong>Cultura de células e leveduras:</strong> concentração de células e viabilidade, com corante.</li>
    <li><strong>Líquidos corporais:</strong> contagem de células em líquor e outros líquidos, conforme o protocolo.</li>
  </ul>

  <h2>Passo a passo</h2>
  <ol>
    <li>Limpe a câmara e a lamínula com álcool e seque com papel macio, sem riscar.</li>
    <li>Coloque a lamínula sobre a câmara, pressionando as laterais até aparecerem faixas coloridas (os anéis de Newton), sinal de que ela assentou.</li>
    <li>Dilua a amostra conforme o protocolo e <strong>homogeneíze bem</strong>.</li>
    <li>Encoste a ponta da pipeta na borda da lamínula e deixe o líquido <strong>entrar por capilaridade</strong>, sem transbordar.</li>
    <li>Espere o tempo indicado no protocolo (em geral cerca de um minuto) para as células assentarem.</li>
    <li>Conte ao microscópio, com a objetiva indicada no protocolo, nas áreas definidas para cada tipo de célula.</li>
  </ol>

  <h2>Regra para contar células nas bordas</h2>
  <p>Para não contar duas vezes a mesma célula, conta-se o que toca duas das bordas do quadrado (por exemplo, a superior e a esquerda) e ignora-se o que toca as outras duas (inferior e direita). Siga a regra do protocolo do laboratório e use a mesma em todas as contagens.</p>

  <h2>Como calcular</h2>
  <p>Como cada quadrado grande tem volume de 0,1 µL, a fórmula geral é:</p>
  <p><strong>Células por µL = (células contadas ÷ número de quadrados grandes contados) × 10 × fator de diluição</strong></p>
  <p>Para obter células por mL, multiplique o resultado por 1.000. Exemplo: 100 células em 4 quadrados grandes, numa diluição de 1:20, dão (100 ÷ 4) × 10 × 20 = 5.000 células/µL. Cada tipo de célula tem sua área de contagem e seu diluente, que estão no protocolo.</p>

  <h2>Viabilidade com azul de tripan</h2>
  <p>Na cultura de células, o corante <strong>azul de tripan</strong> entra só nas células com a membrana danificada, que ficam azuis. Contando células claras e azuis, calcula-se a porcentagem de células viáveis. A SULLAB tem o <a href="[[tripan]]">azul de tripan (25 g)</a> para o laboratório preparar a solução.</p>

  <h2>Cuidados</h2>
  <ul>
    <li>Lave a câmara logo depois do uso, com água e detergente neutro, e enxágue bem. Não use abrasivos.</li>
    <li>Câmara riscada ou lamínula torta altera o volume e erra a contagem.</li>
    <li>Conte sempre as duas áreas e confira se os resultados são próximos.</li>
    <li>Use luvas e descarte o material biológico como o laboratório determina.</li>
  </ul>
  <p>A <a href="[[neubauer]]">câmara de Neubauer melhorada (CRAL)</a> é para uso com microscópio óptico. Veja a categoria <a href="/categoria/microscopios.html">microscópios</a> e os <a href="/categoria/equipamentos-e-acessorios.html">equipamentos e acessórios</a>. Para pedir, chame pelo WhatsApp (24) 99959-3100; o pedido sai com NF-e.</p>
  <a class="cta" href="[[neubauer]]">Pedir orçamento da câmara de Neubauer →</a>
''',
  faq=[('Para que serve a câmara de Neubauer?', 'Para contar células ao microscópio e calcular a concentração por mL ou por microlitro, com a profundidade de 0,1 mm da câmara como base do cálculo.'),
       ('Qual a diferença entre Neubauer e Neubauer melhorada?', 'A melhorada (improved) é a versão mais usada atualmente e a que os protocolos costumam considerar. O desenho das linhas do quadriculado pode variar entre modelos; confira o da sua câmara na ficha ou no manual do fabricante. As dimensões da área de contagem e a profundidade de 0,1 mm são as mesmas informadas neste guia.'),
       ('Qual o volume de cada quadrado grande da câmara?', 'Cada quadrado grande tem 1 mm² e a câmara tem 0,1 mm de profundidade, então o volume é de 0,1 mm³, ou 0,1 µL.'),
       ('Como limpar a câmara de Neubauer?', 'Com água e detergente neutro, enxaguando bem e secando com papel macio, sem riscar o vidro. Evite abrasivos.')],
 ),
]

S.update(dict(
 glic='glicose-oxidase-1200-ml-p-11-ml-3034', glic_b='glicose-oxidase-god-pap-linha-bulk-reagente-bioquimico-1500-ml-13034',
 col='colesterol-reagente-bioquimico-1200-ml-padrao-1-ml-3012', col_b='colesterol-linha-bulk-reagente-bioquimico-1500-ml-13012',
 hdl='hdl-colesterol-ultra-sensivel-r1-610-ml-r2-210-ml-pad-11-ml-3026', hdl_b='hdl-colesterol-linha-bulk-reagente-bioquimico-r1-1210-ml-r2-170-ml-padrao-1-ml-13026',
 crea='creatinina-reagente-bioquimico-1200-ml-padrao-1-ml-3004', crea_b='creatinina-linha-bulk-reagente-bioquimico-1500-ml-13004',
 ldh='lactato-desidrogenase-ldh-r1-810-ml-r2-45-ml-3043', ldh_b='lactato-desidrogenase-ldh-linha-bulk-reagente-bioquimico-r1-1200-ml-r2-150-ml-13043',
 ck='ck-nac-r1-410-ml-r2-25-ml-3041', ck_b='ck-nac-ck-total-linha-bulk-reagente-bioquimico-r1-1100-ml-r2-125-ml-13049',
 fos='fosforo-715-ml-p-11-ml-3010', fos_b='fosforo-linha-bulk-reagente-bioquimico-1500-ml-13010',
 cal='calcio-arsenazo-iii-1010-ml-p-11-ml-3008', cal_b='calcio-arsenazo-iii-linha-bulk-reagente-bioquimico-1500-ml-13008',
 calib='calibrador-liofilizado-liofilizado-15-ml-12023', sc_norm='soro-controle-normal-liofilizado-liofilizado-35-ml-12024',
 sc_anorm='soro-controle-anormal-liofilizado-liofilizado-35-ml-12031', tubo_glic='tubo-glicose-lactato-2-ml-1375-rack-c-50-un-454085',
 tp='tp-clot-10x2-ml-485', ttpa='ttpa-clot-6x2-5-ml-4x4-ml-488', ctl_normal='control-clot-normal-6x1-ml-489',
 ctl_par='control-clot-normal-3x1-ml-control-clot-anormal-3x1-ml-497',
 tubo_cit2='tubo-coagulacao-citrato-de-sodio-3-2-2-ml-1375-rack-c-50-un-454321', tubo_cit35='tubo-coagulacao-citrato-de-sodio-3-2-3-5-ml-1375-rack-c-50-un-454327',
 cub_wama='cubetas-para-coagulometro-wama-c-160-cod-003215-3215', microesf='microesferas-para-coagulometro-wama-c-200-cod-003266-3266',
 cub_ca='cubeta-para-coagulometro-ca-quallyx-c-2000-gt2020111',
 cf_micro110='centrifuga-para-microhematocrito-ct-12000-12000-rpm-24-capilares-110-v-ct-12000',
 cf_micro220='centrifuga-para-microhematocrito-ct-12000-12000-rpm-24-capilares-220-v-ct-12000-220v',
 cf_mt6000='microcentrifuga-ct-6000-6000-rpm-microtubos-de-02-a-20-ml-bivolt-ct-6000',
 cf_mt10000='microcentrifuga-ct-10000-10000-rpm-microtubos-de-02-a-20-ml-bivolt-ct-10000',
 cf_mt16000='microcentrifuga-digital-ct-16000-ate-13200-rpm-18-tubos-de-15-a-22-ml-110-v-ct-16000',
 cf_mt16000_220='microcentrifuga-digital-ct-16000-ate-13200-rpm-18-tubos-de-15-a-22-ml-220-v-ct-16000-220v',
 cf_b4000y='centrifuga-de-bancada-ct-4000y-4000-rpm-8-tubos-de-10-a-15-ml-bivolt-ct-4000y',
 cf_b4000y12='centrifuga-de-bancada-ct-4000y12-4000-rpm-12-tubos-de-10-a-15-ml-bivolt-ct-4000y12',
 cf_b4000='centrifuga-de-bancada-ct-4000-4000-rpm-24-tubos-de-10-a-15-ml-220-v-ct-4000-220v',
 gel_soro35='tubo-soro-com-gel-separador-3-5-ml-1375-rack-c-50-un-454071', gel_soro5='tubo-soro-com-gel-separador-5-ml-13100-rack-c-50-un-456071',
 gel_soro8='tubo-soro-com-gel-separador-8-ml-16100-rack-c-50-un-455071', gel_soro_foto='tubo-soro-com-gel-separador-fotoprotegido-3-5-ml-1375-rack-c-50-un-454482',
 soro_sem_gel='tubo-soro-sem-gel-9-ml-16100-rack-c-50-un-455092', soro_sorol='tubo-soro-sorologia-4-ml-1375-rack-c-50-un-454092',
 gel_k2_35='tubo-edta-k2-com-gel-separador-4-ml-1375-rack-c-50-un-454235', gel_k2_5='tubo-edta-k2-com-gel-separador-5-ml-13100-rack-c-50-un-456211',
 gel_hep='tubo-heparina-de-litio-com-gel-separador-3-5-ml-1375-rack-c-50-un-454083',
 hep_na='tubo-heparina-de-sodio-4-ml-1375-rack-c-50-un-454030', hep_li_gel='tubo-heparina-de-litio-com-gel-separador-3-5-ml-1375-rack-c-50-un-454083',
 hep_traco='tubo-heparina-sodica-para-analise-de-tracos-6-ml-13100-rack-c-50-un-456080',
 seringa_gaso='seringa-para-gasometria-2-5-ml-heparina-de-litio-luer-lock-sem-agulha-neolab-sg25sa-1',
 ag_vp21='agulha-visio-plus-p-coleta-a-vacuo-250-8-mm-21g-caixa-c-100-450042', ag_vp22='agulha-visio-plus-p-coleta-a-vacuo-250-7-mm-22g-caixa-c-100-450043',
 ag_m21='agulha-multipla-p-coleta-a-vacuo-250-8-mm-21g-caixa-c-100-trifacetada-siliconada-450072',
 ag_m22='agulha-multipla-p-coleta-a-vacuo-250-7-mm-22g-caixa-c-100-trifacetada-siliconada-450071',
 ag_hipo22='agulha-hipodermica-250-7-mm-22g-caixa-c-100-injex-10160610061', ag_escalpe21='escalpe-para-coleta-de-sangue-a-vacuo-21g-com-tubo-de-7-ev21',
 dv150='dessecador-de-vidro-com-tampa-torneira-e-disco-de-porcelana-150-mm-dv150', dv210='dessecador-de-vidro-com-tampa-torneira-e-disco-de-porcelana-210-mm-dv210',
 dv240='dessecador-de-vidro-com-tampa-torneira-e-disco-de-porcelana-240-mm-dv240', dv300='dessecador-de-vidro-com-tampa-torneira-e-disco-de-porcelana-300-mm-dv300',
 falcon15='tubo-tipo-falcon-15-ml-esteril-individual-pt-50-17022', falcon50='tubo-tipo-falcon-50-ml-individual-esteril-pt-50-17004',
 neubauer='camara-de-neubauer-melhorada-improved-c1010', tripan='azul-tripan-ci23850-cas-72-57-1-25grs-bio-0082',
))

# ---------------------------------------------------------------- motor
SECAO = {
 'meio-luria-bertani-lb-para-que-serve': 'Microbiologia e meios de cultura', 'agar-cetrimide-para-que-serve': 'Microbiologia e meios de cultura',
 'agar-chocolate-para-que-serve': 'Microbiologia e meios de cultura', 'agar-emb-para-que-serve': 'Microbiologia e meios de cultura',
 'agar-bacteriologico-agar-agar-o-que-e': 'Microbiologia e meios de cultura', 'agar-bda-batata-dextrose-para-que-serve': 'Microbiologia e meios de cultura',
 'caldo-ec-coliformes-termotolerantes': 'Microbiologia e meios de cultura',
 'tubo-com-gel-separador-para-que-serve': 'Coleta e tubos', 'tubo-de-heparina-tampa-verde-litio-ou-sodio': 'Coleta e tubos',
 'gauge-de-agulha-tabela-de-calibres-e-cores': 'Coleta e tubos',
 'reagentes-bioquimica-clinica-como-escolher': 'Reagentes de bioquímica e coagulação', 'tp-e-ttpa-reagentes-de-coagulacao': 'Reagentes de bioquímica e coagulação',
 'centrifuga-microhematocrito-microcentrifuga-ou-de-bancada': 'Equipamentos e vidraria', 'dessecador-de-vidro-para-que-serve': 'Equipamentos e vidraria',
 'camara-de-neubauer-como-usar': 'Equipamentos e vidraria', 'tubo-falcon-15-ml-e-50-ml-quando-usar': 'Pipetagem e outros',
}
CTA_CAT = {'reagentes-bioquimica-clinica-como-escolher': '/categoria/reagentes-de-bioquimica.html',
           'centrifuga-microhematocrito-microcentrifuga-ou-de-bancada': '/categoria/centrifugas.html'}
RETITULOS = {  # guias antigos: só <title>, meta description e og (e Article.headline/description)
 'tubo-edta-ambar-para-que-serve': (
   'Tubo EDTA âmbar: para que serve, quando usar e exames | SULLAB',
   'Tubo EDTA âmbar: para que serve, quais exames pedem proteção contra a luz e qual a diferença para o EDTA roxo. Resposta em 1 minuto e produto com NF-e.'),
 'agar-tsi-como-ler': (
   'Teste TSI: como ler o resultado (K/A, A/A, K/K, H₂S) | SULLAB',
   'Teste TSI (ágar TSI): como interpretar o meio TSI com a tabela de resultados K/A, A/A e K/K, a leitura do gás e do H₂S, como semear e quanto tempo incubar.'),
}
P454482 = '/p/tubo-soro-com-gel-separador-fotoprotegido-3-5-ml-1375-rack-c-50-un-454482.html'
# guias antigos: correções de corpo (pares texto antigo -> novo, aplicados só se o antigo ainda existir; idempotente).
CORRECOES = {
 'tubo-edta-ambar-para-que-serve': [
  ('é o tubo de coleta a vácuo indicado quando o exame exige <strong>proteção contra a luz</strong>.',
   'é o tubo de coleta a vácuo com EDTA indicado quando o exame é feito em sangue total ou plasma com EDTA e exige <strong>proteção contra a luz</strong>.'),
  ('<li><strong>Bilirrubina</strong> — especialmente em recém-nascidos (a luz degrada a bilirrubina rapidamente);</li>\n    <li><strong>Vitaminas A, B6, C</strong> e <strong>betacaroteno</strong>;</li>\n    <li><strong>Porfirinas</strong> (protoporfirina eritrocitária);</li>',
   '<li><strong>Porfirinas</strong> (protoporfirina eritrocitária);</li>\n    <li><strong>Vitaminas (A, B6, C) e betacaroteno</strong>: muitas pedem proteção da luz, mas o tipo de tubo varia conforme o método e a orientação do laboratório ou a bula do kit. Confirme a matriz (soro, plasma com heparina ou EDTA);</li>'),
  ('  <div class="box"><strong>Regra prática:</strong>',
   '  <div class="box"><strong>E a bilirrubina?</strong> A luz degrada a bilirrubina (especialmente em recém-nascidos), por isso a amostra deve ser protegida. Ela costuma ser dosada em soro ou plasma com heparina, e o tubo mais usado é o de soro protegido da luz, como o <a href="' + P454482 + '">tubo de soro com gel separador fotoprotegido 3,5 mL</a>. O tubo EDTA âmbar só serve se a bula do método aceitar plasma com EDTA.</div>\n  <div class="box"><strong>Regra prática:</strong>'),
  ('<td>Bilirrubina, vitaminas, porfirinas</td>',
   '<td>Porfirinas, algumas vitaminas e outros analitos fotossensíveis que a bula aceite em EDTA</td>'),
  ('serve para coletar sangue destinado à dosagem de analitos sensíveis à luz, como bilirrubina, vitamina A, vitamina B6, betacaroteno e porfirinas. A parede',
   'serve para coletar sangue com EDTA destinado à dosagem de analitos sensíveis à luz, como porfirinas e alguns analitos que a bula do método aceite em plasma ou sangue total com EDTA. Para bilirrubina, o usual é soro protegido da luz, e não o EDTA âmbar. A parede'),
  ('Exemplos comuns: bilirrubina (principalmente neonatal), vitamina A, vitamina B6, vitamina C, betacaroteno, porfirinas e alguns fármacos fotossensíveis. Consulte',
   'Exemplos: porfirinas e alguns analitos em sangue total ou plasma com EDTA; vitaminas (A, B6, C) e betacaroteno dependem do método e do laboratório de apoio. Para bilirrubina, use o tubo de soro fotoprotegido. Consulte'),
 ],
}
ESTILO_BOX = 'margin:12px 0;padding:10px 12px;background:#f4f7fb;border-radius:8px;font-size:14px;line-height:1.5'


def sem_acento(t):
    return unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().lower()


def slug_de(k):
    return S.get(k, k)


def url_p(slug):
    f = R + 'p/' + slug + '.html'
    assert os.path.exists(f), 'produto inexistente: ' + slug
    cab = open(f, encoding='utf8').read(1500)
    assert 'seo0812:redir' not in cab and 'http-equiv="refresh"' not in cab, 'página de produto é redirecionamento: ' + slug
    return '/p/' + slug + '.html'


def resolve(texto):
    return re.sub(r'\[\[([^\]]+)\]\]', lambda m: url_p(slug_de(m.group(1))), texto)


def texto_puro(h):
    m = h[h.find('<main'):h.find('</main>')]
    m = re.sub(r'<[^>]+>', ' ', m)
    return re.sub(r'\s+', ' ', html.unescape(m)).strip()


def monta_guia(g, molde):
    g2 = dict(g)
    ctas, ctaslug = g['cta']
    cat = CTA_CAT.get(g['slug'])
    if cat:
        ctaslug = slug_de(g['prods'][0])
    g2['cta'] = (ctas, slug_de(ctaslug))
    g2['body'] = resolve(g['body']).replace('%', '%%')
    g2['links'] = {}
    h = gg.montar(g2, molde)
    if cat:
        h = h.replace(f'href="{url_p(slug_de(ctaslug))}">🛒', f'href="{cat}">🛒', 1)
    h = h.replace('"name": "Guias", "item": "https://lojasullabrj.com.br/"}', '"name": "Guias", "item": "https://lojasullabrj.com.br/guia/"}')
    return h


def grava(caminho, novo):
    antigo = open(caminho, encoding='utf8').read() if os.path.exists(caminho) else None
    if antigo == novo:
        return False
    if not DRY:
        open(caminho, 'w', encoding='utf8').write(novo)
    return True


def li_indice(slug, h1, desc):
    return (f'    <li><a href="/guia/{slug}.html">{html.escape(h1, quote=False)}</a><br>'
            f'<span style="color:#5f6368;font-size:.92rem">{html.escape(desc, quote=False)}</span></li>')


def atualiza_indice(guias, retit):
    f = R + 'guia/index.html'
    h = open(f, encoding='utf8').read()
    i0, i1 = h.find('<main class="wrap">'), h.find('</main>')
    main = h[i0:i1]
    cab = main[:main.find('  <h2>')]
    secoes = re.findall(r'  <h2>(.*?)</h2>\n  <ul>\n(.*?)\n  </ul>', main, re.S)
    ordem = [s for s, _ in secoes]
    itens = {s: [l for l in li.split('\n') if l.strip()] for s, li in secoes}
    for g in guias:
        sec = SECAO[g['slug']]
        if sec not in itens:
            itens[sec] = []
        itens[sec] = [l for l in itens[sec] if f'href="/guia/{g["slug"]}.html"' not in l]
        itens[sec].append(li_indice(g['slug'], g['h1'], g['desc']))
    # seções novas entram antes de 'Testes rápidos'
    for sec in ('Reagentes de bioquímica e coagulação', 'Equipamentos e vidraria'):
        if sec in itens and sec not in ordem:
            ordem.insert(ordem.index('Testes rápidos'), sec)
    def chave(l):
        return sem_acento(re.search(r'<a href="[^"]*">(.*?)</a>', l).group(1))
    for sec in ordem:
        itens[sec] = sorted(itens[sec], key=chave)
    # guias retitulados: atualiza a descrição na lista
    for slug, (t, d) in retit.items():
        itens = {s: [re.sub(r'(<a href="/guia/' + slug + r'\.html">.*?</a><br><span[^>]*>).*?(</span></li>)',
                            lambda m: m.group(1) + html.escape(d, quote=False) + m.group(2), l) if f'href="/guia/{slug}.html"' in l else l
                    for l in ls] for s, ls in itens.items()}
    corpo = cab + '\n'.join(f'  <h2>{s}</h2>\n  <ul>\n' + '\n'.join(itens[s]) + '\n  </ul>\n' for s in ordem)
    novo = h[:i0] + corpo + h[i1:]
    n = sum(len(v) for v in itens.values())
    novo = re.sub(r'\d+ guias técnicos da SULLAB', f'{n} guias técnicos da SULLAB', novo)
    return grava(f, novo), n


def atualiza_sitemap(slugs, retit):
    f = R + 'sitemap-paginas.xml'
    sm = open(f, encoding='utf8').read()
    sm = re.sub(r'<!--seo1112:sitemap-->.*?<!--/seo1112:sitemap-->\n?', '', sm, flags=re.S)
    bloco = '<!--seo1112:sitemap-->\n' + ''.join(
        f'<url><loc>{SITE}/guia/{s}.html</loc><lastmod>{DATA}</lastmod><changefreq>monthly</changefreq></url>\n' for s in slugs) + '<!--/seo1112:sitemap-->\n'
    sm = sm.replace('</urlset>', bloco + '</urlset>')
    for s in list(retit) + ['']:   # '' = índice /guia/
        loc = f'{SITE}/guia/{s}.html' if s else f'{SITE}/guia/'
        sm = re.sub(r'(<loc>' + re.escape(loc) + r'</loc><lastmod>)[^<]*(</lastmod>)', r'\g<1>' + DATA + r'\g<2>', sm)
    return grava(f, sm)


ANCORAS = ['<!--/seo0812:sobre-->', 'Ver na loja →</a>', 'Comprar na loja →</a>', 'Solicitar orçamento na loja →</a>', '📄 Pedir orçamento</a>']


def liga_produtos(guias):
    por_prod = {}
    for g in guias:
        for k in g['prods']:
            sl = slug_de(k)
            por_prod.setdefault(sl, [])
            if g not in por_prod[sl]:
                por_prod[sl].append(g)
    mudou = 0
    for sl, gs in sorted(por_prod.items()):
        f = R + 'p/' + sl + '.html'
        url_p(sl)
        h = open(f, encoding='utf8').read()
        h = re.sub(r'<!--seo1112:guia-->.*?<!--/seo1112:guia-->', '', h, flags=re.S)
        lis = ''.join(f'<li><a href="{SITE}/guia/{g["slug"]}.html">{html.escape(g["h1"], quote=False)}</a></li>' for g in gs)
        bloco = (f'<!--seo1112:guia--><div style="{ESTILO_BOX}"><b>Guias relacionados</b>'
                 f'<ul style="margin:6px 0 0;padding-left:20px">{lis}</ul></div><!--/seo1112:guia-->')
        for a in ANCORAS:
            j = h.find(a)
            if j >= 0:
                j += len(a)
                h = h[:j] + bloco + h[j:]
                break
        else:
            raise SystemExit('sem âncora em ' + sl)
        mudou += grava(f, h)
    return len(por_prod), mudou


def liga_categorias(guias):
    por_cat = {}
    for g in guias:
        for c in g['cats']:
            por_cat.setdefault(c, []).append(g)
    mudou = 0
    for c, gs in por_cat.items():
        f = R + 'categoria/' + c + '.html'
        h = open(f, encoding='utf8').read()
        h = re.sub(r'<!--seo1112:li-->.*?<!--/seo1112:li-->', '', h, flags=re.S)
        i = h.find('class="guias"')
        assert i >= 0, 'sem bloco guias em ' + c
        j = h.find('</ul></div>', i)
        lis = ''.join(f'<li><a href="{SITE}/guia/{g["slug"]}.html">{html.escape(g["h1"], quote=False)}</a></li>' for g in gs)
        h = h[:j] + '<!--seo1112:li-->' + lis + '<!--/seo1112:li-->' + h[j:]
        mudou += grava(f, h)
    return len(por_cat), mudou


def retitula(slug, titulo, desc):
    f = R + f'guia/{slug}.html'
    h = open(f, encoding='utf8').read()
    atual_t = re.search(r'<title>(.*?)</title>', h, re.S).group(1)
    atual_d = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
    sufixo = ' | SULLAB'
    t_novo = html.escape(titulo)
    d_novo = html.escape(desc, quote=True)
    if atual_t != t_novo or atual_d != d_novo:
        cab_velho = atual_t[:-len(sufixo)] if atual_t.endswith(sufixo) else atual_t
        cab_novo = t_novo[:-len(sufixo)]
        # og:title de alguns guias vem sem o sufixo
        h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + t_novo + m.group(2), h, count=1)
        h = h.replace(atual_d, d_novo)
        h = h.replace(atual_t, t_novo)
        if cab_velho != cab_novo:
            h = h.replace(cab_velho, cab_novo) if cab_velho else h
    return grava(f, h)


def corrige(slug, pares):
    f = R + f'guia/{slug}.html'
    h = open(f, encoding='utf8').read()
    for velho, novo in pares:
        if novo in h:
            continue
        if velho in h:
            h = h.replace(velho, novo, 1)
        else:
            assert novo in h or velho == '', ('trecho não encontrado', slug, velho[:60])
    if '<div class="faq">' not in h:   # guia antigo sem FAQ visível: monta a partir do FAQPage (JSON-LD), para ficarem em sincronia
        faq = [j for j in map(json.loads, re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)) if j.get('@type') == 'FAQPage'][0]
        itens = ''.join(f'<details><summary>{html.escape(q["name"], quote=False)}</summary><p>{html.escape(q["acceptedAnswer"]["text"], quote=False)}</p></details>' for q in faq['mainEntity'])
        if '.faq details' not in h:
            h = h.replace('</style>', '  .faq details{background:#f7f9fb;border:1px solid #d9e2ec;border-radius:8px;padding:10px 14px;margin-bottom:8px}\n  .faq summary{font-weight:700;cursor:pointer}\n  .faq p{margin:8px 0 0}\n</style>', 1)
        h = h.replace('</main>', f'\n  <h2>Perguntas frequentes</h2>\n  <div class="faq">{itens}</div>\n</main>', 1)
    return grava(f, h)


def main():
    molde = open(R + 'guia/agar-citrato-de-simmons.html', encoding='utf8').read()
    criados = 0
    for g in GUIAS:
        assert len(g['title']) <= 65, (g['slug'], len(g['title']))
        assert 120 <= len(g['desc']) <= 160, (g['slug'], len(g['desc']))
        criados += grava(R + f"guia/{g['slug']}.html", monta_guia(g, molde))
    for s, (t, d) in RETITULOS.items():
        assert len(t) <= 65 and 120 <= len(d) <= 160, (s, len(t), len(d))
    ret = sum(retitula(s, t, d) for s, (t, d) in RETITULOS.items())
    cor = sum(corrige(s, p) for s, p in CORRECOES.items())
    sm = atualiza_sitemap([g['slug'] for g in GUIAS], RETITULOS)
    ix, n = atualiza_indice(GUIAS, RETITULOS)
    np_, mp = liga_produtos(GUIAS)
    nc, mc = liga_categorias(GUIAS)
    print(f'guias: {len(GUIAS)} ({criados} gravados) | retitulados: {ret} | corrigidos: {cor} | sitemap: {sm} | índice: {ix} ({n} guias) | '
          f'produtos ligados: {np_} ({mp} gravados) | categorias: {nc} ({mc} gravadas)' + (' [dry]' if DRY else ''))


if __name__ == '__main__':
    main()
