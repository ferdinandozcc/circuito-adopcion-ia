(function(){
var tabs=[].slice.call(document.querySelectorAll('nav.tabs a')),secciones=[].slice.call(document.querySelectorAll('.tab'));
function abrir(id,mover){if(!document.getElementById(id))id=tabs[0].dataset.t;
tabs.forEach(function(a){var on=a.dataset.t===id;a.classList.toggle('on',on);if(on)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
secciones.forEach(function(s){s.classList.toggle('on',s.id===id);});
if(mover!==false&&location.hash!=='#'+id)history.replaceState(null,'','#'+id);}
tabs.forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();abrir(a.dataset.t);});});
[].forEach.call(document.querySelectorAll('[data-ir]'),function(a){a.addEventListener('click',function(e){e.preventDefault();abrir(a.dataset.ir);document.querySelector('nav.tabs').scrollIntoView({block:'start'});});});
window.addEventListener('hashchange',function(){abrir(location.hash.slice(1),false);});
abrir(location.hash.slice(1)||tabs[0].dataset.t,false);
var G=window.GUIA;if(!G)return;
var caja=document.createElement('div');caja.className='guia';caja.setAttribute('role','navigation');caja.setAttribute('aria-label',G.titulo);
caja.innerHTML='<span class="t">'+G.titulo+'</span>';
var quieto=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
G.pasos.forEach(function(p,i){var b=document.createElement('button');b.type='button';
b.innerHTML='<span class="n">'+(i+1)+'</span><span>'+p.t+'</span>';
b.addEventListener('click',function(){abrir(p.tab);setTimeout(function(){var el=document.querySelector(p.el);if(!el)return;
[].forEach.call(document.querySelectorAll('.mira'),function(x){x.classList.remove('mira');});
el.setAttribute('data-mira',G.mira);void el.offsetWidth;el.classList.add('mira');
el.scrollIntoView({behavior:quieto?'auto':'smooth',block:'center'});clearTimeout(el._t);
el._t=setTimeout(function(){el.classList.remove('mira');},5000);b.classList.add('visto');},120);});
caja.appendChild(b);});
var nav=document.querySelector('nav.tabs');nav.parentNode.insertBefore(caja,nav.nextSibling);
})();
