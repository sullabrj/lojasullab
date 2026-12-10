/* SULLAB — barra fixa de compra e ajustes de celular nas páginas de produto (26/10/2026) */
(function(){try{
  var buy=document.querySelector('a.btn-whats');if(!buy)return;
  var pr=document.querySelector('.preco>b');
  var href=buy.getAttribute('href')||'';
  /* 31/10/2026: "Comprar agora" soma ao carrinho (&add=1) em vez de substituir o que o cliente já tinha */
  if(/[?&]carrinho=/.test(href)&&!/[?&]add=1/.test(href)){href+='&add=1';buy.setAttribute('href',href);}
  var m=href.match(/carrinho=([^:&]+):(\d+)/);
  var precoTxt=pr?pr.textContent.trim():'';
  var v=precoTxt?parseFloat(precoTxt.replace(/[^\d,]/g,'').replace(',','.')):0;
  var brl=function(n){return 'R$ '+n.toFixed(2).replace('.',',').replace(/\B(?=(\d{3})+(?!\d))/g,'.');};
  /* preço no Pix: 5% off; 3% em tubos e agulhas Vacuette (mesma lista PIX3 da loja) — 31/10/2026 */
  var PIX3={"450071":1,"450043":1,"450072":1,"450042":1,"454036":1,"454087":1,"454921":1,"454235":1,"456211":1,"454071":1,"454482":1,"456071":1,"455071":1,"454092":1,"455092":1,"456001":1,"454327":1,"454321":1,"454085":1,"454091":1,"454030":1,"454083":1,"456080":1,"450539":1};
  var cod=m?decodeURIComponent(m[1]):'';var pct=3; /* 28/11/2026: Pix 3% em todo o site */
  if(false&&v>0&&m){var pb=document.querySelector('.preco');if(pb&&!pb.querySelector('.pmpix')){var px=document.createElement('span');px.className='pmpix';px.innerHTML='💚 '+brl(Math.round(v*(100-pct))/100)+' no Pix<span>'+pct+'% off</span>';pb.appendChild(px);}}
  var mob=window.matchMedia&&matchMedia('(max-width:700px)').matches;
  /* no celular o botão de compra fica logo abaixo do preço */
  /* 28/11/2026: também no computador */ if(true){var ref=document.querySelector('.tb')||document.querySelector('.preco');if(ref&&ref.parentNode===buy.parentNode)ref.parentNode.insertBefore(buy,ref.nextSibling);}
  /* barra fixa embaixo: preço + quantidade + comprar */
  var bar=document.createElement('div');bar.id='pmBar';
  var q=1,lbl=(buy.textContent||'').replace(/^[^A-Za-zÀ-ú]+/,'').trim()||'Comprar';
  if(/comprar/i.test(lbl))lbl='Comprar';
  bar.innerHTML='<div class="pmP">'+(v>0?'<small>Preço (NF-e)</small><b>'+precoTxt+'</b>':'<small>SULLAB</small><b style="font-size:16px;color:#1f3a5f">Sob consulta</b>')+'</div>'+
    (m?'<div class="pmQ"><button type="button" aria-label="Diminuir">−</button><span>1</span><button type="button" aria-label="Aumentar">+</button></div>':'')+
    '<a class="pmB" href="'+href.replace(/"/g,'&quot;')+'">🛒 '+lbl+'</a>';
  document.body.appendChild(bar);
  var a=bar.querySelector('.pmB');
  if(m){var bs=bar.querySelectorAll('.pmQ button'),sp=bar.querySelector('.pmQ span');
    var up=function(){sp.textContent=q;var h=href.replace(/(carrinho=[^:&]+:)\d+/,'$1'+q);a.setAttribute('href',h);buy.setAttribute('href',h);
      var pp=bar.querySelector('.pmP b');if(v>0&&pp)pp.textContent=brl(Math.round(v*q*100)/100);var sm=bar.querySelector('.pmP small');if(sm)sm.textContent=q>1?(q+' × '+precoTxt):'Preço (NF-e)';};
    bs[0].onclick=function(){if(q>1){q--;up();}};bs[1].onclick=function(){if(q<999){q++;up();}};}
}catch(e){}})();

/* 27/10/2026: clique na foto (era o clique "morto" mais comum no Clarity) abre a foto grande; toque fora ou ✕ fecha */
(function(){try{
  var ph=document.getElementById('ph');if(!ph)return;
  ph.style.cursor='zoom-in';ph.setAttribute('role','button');ph.setAttribute('aria-label','Ampliar foto');ph.tabIndex=0;
  var abrir=function(){
    var im=ph.querySelector('img'),u=im?im.src:'';if(!u){var m=(ph.style.backgroundImage||'').match(/url\(["']?([^"')]+)["']?\)/);u=m?m[1]:'';}if(!u)return;
    var o=document.createElement('div');o.id='pmZoom';
    o.setAttribute('style','position:fixed;inset:0;z-index:100001;background:rgba(10,20,35,.92);display:flex;align-items:center;justify-content:center;padding:16px;cursor:zoom-out');
    o.innerHTML='<img alt="Foto do produto ampliada" style="max-width:100%;max-height:100%;object-fit:contain;background:#fff;border-radius:12px;touch-action:pinch-zoom"><button type="button" aria-label="Fechar" style="position:absolute;top:12px;right:12px;width:46px;height:46px;border:0;border-radius:50%;background:#fff;font-size:22px;font-weight:800;color:#1f3a5f;cursor:pointer">✕</button>';
    o.querySelector('img').src=u;
    var fechar=function(){o.remove();document.removeEventListener('keydown',esc);};
    var esc=function(e){if(e.key==='Escape')fechar();};
    o.addEventListener('click',function(e){if(e.target.tagName!=='IMG')fechar();});
    document.addEventListener('keydown',esc);document.body.appendChild(o);
  };
  ph.addEventListener('click',abrir);
  ph.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();abrir();}});
}catch(e){}})();

/* 17/11/2026: a logo do topo não era link (toque "morto" mais comum nas páginas de produto no Clarity) — agora leva à loja */
(function(){try{
  var im=document.querySelector('.top>img');if(!im||im.closest('a'))return;
  var a=document.createElement('a');a.href='https://lojasullabrj.com.br/';a.setAttribute('aria-label','SULLAB — ir para a loja');a.style.cssText='display:inline-flex;align-items:center';
  im.parentNode.insertBefore(a,im);a.appendChild(im);
}catch(e){}})();

/* 30/11/2026: pedido direto pelo WhatsApp na página de produto. No GA4, 88,7% de quem vê um produto sai sem pôr no carrinho;
   quem chega do Google cai direto aqui. Um clique abre a conversa já com o item, a quantidade, o código e o preço. */
(function(){try{
  var buy=document.querySelector('a.btn-whats');if(!buy||document.getElementById('pmZap'))return;
  var WHATS='5524999593100';
  var h1=document.querySelector('h1');var nome=h1?h1.textContent.replace(/\s+/g,' ').trim():document.title;
  var m=(buy.getAttribute('href')||'').match(/carrinho=([^:&]+):(\d+)/);var cod=m?decodeURIComponent(m[1]):'';
  var pr=document.querySelector('.preco>b');var precoTxt=pr?pr.textContent.trim():'';
  var z=document.createElement('a');z.id='pmZap';z.href='#';z.setAttribute('role','button');
  var mob=window.matchMedia&&matchMedia('(max-width:700px)').matches;
  z.style.cssText='display:block;box-sizing:border-box;text-align:center;width:'+(mob?'100%':'fit-content')+';background:#25D366;color:#0b3b22;font-weight:800;padding:13px 20px;border-radius:999px;text-decoration:none;margin:4px 0 10px;font-size:15px';
  z.textContent='\uD83D\uDCAC Pedir este item pelo WhatsApp';
  z.addEventListener('click',function(e){e.preventDefault();
    var q=1;try{var sp=document.querySelector('#pmBar .pmQ span');if(sp)q=Math.max(1,parseInt(sp.textContent)||1);}catch(_){}
    var msg='Ol\u00e1! Quero pedir este item pelo WhatsApp.\n\n1) '+q+'x '+nome+(cod?' (c\u00f3d. '+cod+')':'')+(precoTxt?'\nPre\u00e7o no site: '+precoTxt:'')+'\nP\u00e1gina: '+location.origin+location.pathname+'\n\nMeu CNPJ/CPF: \nMeu CEP: ';
    try{if(typeof gtag==='function'){gtag('event','whatsapp_click',{origem:'pagina_produto',page:location.pathname,item_id:cod});gtag('event','conversion',{send_to:'AW-11390766577/uzk3CNufh9ocEPGbxbcq',value:1,currency:'BRL'});}}catch(_){}
    try{if(typeof fbq==='function')fbq('track','Contact',{content_name:'pagina_produto',content_ids:cod?[cod]:[]});}catch(_){}
    try{if(window.clarity)clarity('event','wa_direto');}catch(_){}
    window.open('https://wa.me/'+WHATS+'?text='+encodeURIComponent(msg),'_blank','noopener');
  });
  buy.parentNode.insertBefore(z,buy.nextSibling);
}catch(e){}})();
