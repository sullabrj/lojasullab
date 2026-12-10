/* SULLAB — acessibilidade (09/12/2026). Só acrescenta: foco e teclado nos elementos clicáveis que não são botão nem link,
   nome nos campos e nos botões de quantidade, e marca as janelas como diálogo. Não muda visual nem o que cada clique faz. */
(function(){
  if(window.__slA11y)return;window.__slA11y=1;
  var SEL='div[onclick],span[onclick],li[onclick],img[onclick],figure[onclick],article[onclick],b[onclick],small[onclick]';
  var n=0;
  function nativo(e){return !!e.closest('a,button,input,select,textarea,label');}
  function marca(){
    try{
      [].forEach.call(document.querySelectorAll(SEL),function(e){
        if(e.hasAttribute('data-a11y'))return;
        if(e.classList.contains('cko')||nativo(e)||e.querySelector('a,button,input,select,textarea')){e.setAttribute('data-a11y','0');return;}
        e.setAttribute('data-a11y','1');
        if(!e.hasAttribute('tabindex'))e.setAttribute('tabindex','0');
        if(!e.hasAttribute('role'))e.setAttribute('role',e.tagName==='IMG'?'button':'button');
      });
      [].forEach.call(document.querySelectorAll('input,select,textarea'),function(i){
        if(i.type==='hidden'||i.hasAttribute('data-a11yl'))return;i.setAttribute('data-a11yl','1');
        if(i.getAttribute('aria-label')||i.getAttribute('aria-labelledby')||i.closest('label'))return;
        if(i.id){try{if(document.querySelector('label[for="'+i.id.replace(/"/g,'')+'"]'))return;}catch(_){}}
        var f=i.closest('.fld'),lb=f?f.querySelector('label'):null;
        if(lb&&!lb.getAttribute('for')){if(!lb.id)lb.id='slLb'+(++n);i.setAttribute('aria-labelledby',lb.id);return;}
        var ph=(i.getAttribute('placeholder')||'').split('\n')[0].trim();
        if(i.classList.contains('sq'))ph='Quantidade';
        if(ph)i.setAttribute('aria-label',ph);
      });
      [].forEach.call(document.querySelectorAll('button:not([aria-label])'),function(b){
        var t=(b.textContent||'').trim();
        if(t==='+'||t==='＋')b.setAttribute('aria-label','Aumentar quantidade');
        else if(t==='−'||t==='-'||t==='–')b.setAttribute('aria-label','Diminuir quantidade');
        else if(t==='×')b.setAttribute('aria-label','Fechar');
      });
      [].forEach.call(document.querySelectorAll('.cko>.ckb:not([role])'),function(d){
        d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');
        var h=d.querySelector('h2,h3');if(h){if(!h.id)h.id='slLb'+(++n);d.setAttribute('aria-labelledby',h.id);}
      });
    }catch(_){}
  }
  document.addEventListener('keydown',function(ev){
    if(ev.key!=='Enter'&&ev.key!==' '&&ev.key!=='Spacebar')return;
    var t=ev.target;if(!t||!t.getAttribute||t.getAttribute('data-a11y')!=='1')return;
    ev.preventDefault();t.click();
  });
  try{var st=document.createElement('style');st.textContent='[data-a11y="1"]:focus-visible{outline:3px solid #1F4E79;outline-offset:2px;border-radius:6px}';document.head.appendChild(st);}catch(_){}
  var tm=null;function agenda(){if(tm)return;tm=setTimeout(function(){tm=null;marca();},400);}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',marca);else marca();
  window.addEventListener('load',function(){setTimeout(marca,800);});
  try{new MutationObserver(agenda).observe(document.documentElement,{childList:true,subtree:true});}catch(_){}
})();
