(function(){
var $=function(s,r){return [].slice.call((r||document).querySelectorAll(s));};
var tabs=$('nav.tabs a'),secciones=$('.tab'),modoDe={};
secciones.forEach(function(s){modoDe[s.id]=s.dataset.modo;});
function abrir(id,mover){if(!document.getElementById(id)||!modoDe[id])id=tabs[0].dataset.t;
var modo=modoDe[id];
$('[data-modo]').forEach(function(x){if(x.classList.contains('tab'))return;
if(x.classList.contains('modo')){x.classList.toggle('on',x.dataset.modo===modo);x.setAttribute('aria-selected',x.dataset.modo===modo);}
else x.hidden=x.dataset.modo!==modo;});
tabs.forEach(function(a){var on=a.dataset.t===id;a.classList.toggle('on',on);if(on)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
secciones.forEach(function(s){s.classList.toggle('on',s.id===id);});
if(mover!==false&&location.hash!=='#'+id)history.replaceState(null,'','#'+id);}
tabs.forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();abrir(a.dataset.t);});});
$('[data-ir]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();abrir(a.dataset.ir);var d=a.dataset.baja&&document.getElementById(a.dataset.baja);if(d)d.scrollIntoView({block:'start'});});});
window.addEventListener('hashchange',function(){abrir(location.hash.slice(1),false);});

/* equipo elegido, compartido entre las dos pestañas del equipo */
function equipo(eq){$('.eqb').forEach(function(b){b.classList.toggle('on',b.dataset.eq===eq);});
$('.eq').forEach(function(d){d.classList.toggle('on',d.dataset.eq===eq);});
$('.tb').forEach(function(b){b.hidden=b.dataset.eq!==eq;b.classList.remove('on');});
document.body.dataset.eq=eq;}
function limpiar(){$('#descubre .res').forEach(function(r){r.hidden=true;});var v=document.getElementById('b-verbo');if(v)v.hidden=true;
['dicho','entendido'].forEach(function(i){var x=document.getElementById(i);if(x)x.hidden=true;});}
function trabajo(t){$('.tb').forEach(function(b){b.classList.toggle('on',b.dataset.t===t);});
var ops=$('.vb');ops.forEach(function(b){b.hidden=b.dataset.t!==t;b.classList.remove('on');});
$('#descubre .res').forEach(function(r){r.hidden=true;});document.getElementById('b-verbo').hidden=false;
var suyas=ops.filter(function(b){return b.dataset.t===t;});if(suyas.length===1)respuesta(suyas[0].dataset.res,false);}
function respuesta(id,ir){var r=document.getElementById('res-'+id);if(!r)return;
$('#descubre .res').forEach(function(x){x.hidden=x!==r;});$('.vb').forEach(function(b){b.classList.toggle('on',b.dataset.res===id);});
if(ir!==false)r.scrollIntoView({behavior:quieto?'auto':'smooth',block:'nearest'});}
function caso(id){var t=id.split('-')[0],b=$('.tb').filter(function(x){return x.dataset.t===t;})[0];
if(b){equipo(b.dataset.eq);}limpiar();trabajo(t);respuesta(id);}
var quieto=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
$('.eqb').forEach(function(b){b.addEventListener('click',function(){equipo(b.dataset.eq);limpiar();});});
$('.tb').forEach(function(b){b.addEventListener('click',function(){limpiar();trabajo(b.dataset.t);});});
$('.vb').forEach(function(b){b.addEventListener('click',function(){respuesta(b.dataset.res);});});
function proceso(id){$('.prb').forEach(function(b){b.classList.toggle('on',b.dataset.pr===id);});$('.proc').forEach(function(d){d.classList.toggle('on',d.dataset.pr===id);});}
$('.prb').forEach(function(b){b.addEventListener('click',function(){proceso(b.dataset.pr);});});
if($('.prb')[0])proceso($('.prb')[0].dataset.pr);
$('.caso').forEach(function(b){b.addEventListener('click',function(){abrir('descubre');caso(b.dataset.res);});});

/* lo que alguien escribe con sus palabras. Coincidencia de raíces, igual que circuito/descubrir.py */
function raices(t){var s=t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').split(/[^a-z]+/),o={};
s.forEach(function(p){if(p.length>=4)o[p.slice(0,6)]=1;});return o;}
function casan(d,r){return r.filter(function(x){return d[x];});}
function entender(texto){var D=window.DESC,d=raices(texto),verbo=null,mejor=0;
D.verbos.forEach(function(v){var n=casan(d,v.r).length;if(n>mejor){mejor=n;verbo=v.v;}});
var con=D.tareas.filter(function(t){return verbo&&t.v.indexOf(verbo)>=0&&casan(d,t.r).length;});
var el=con.length?con:D.tareas.filter(function(t){return casan(d,t.r).length;});
if(!el.length)return null;var tarea=el[0];
el.forEach(function(t){if(casan(d,t.r).length>casan(d,tarea.r).length)tarea=t;});
return {t:tarea,v:tarea.v.indexOf(verbo)>=0?verbo:tarea.v[0]};}
var libre=document.getElementById('libre');
if(libre)libre.addEventListener('submit',function(e){e.preventDefault();var texto=document.getElementById('texto').value.trim();if(!texto)return;
limpiar();var dicho=document.getElementById('dicho'),ent=document.getElementById('entendido');dicho.textContent=texto;dicho.hidden=false;
var r=entender(texto);ent.hidden=false;
if(!r){ent.textContent='No he encontrado ninguna palabra que conozca.';document.getElementById('res-nada').hidden=false;return;}
equipo(r.t.eq);trabajo(r.t.id);
ent.innerHTML='He entendido que el trabajo es <b></b> y que el verbo de la guía es <b></b>. Si no es eso, elige otro arriba.';
ent.querySelectorAll('b')[0].textContent=r.t.nombre.toLowerCase();ent.querySelectorAll('b')[1].textContent=r.v;
respuesta(r.t.id+'-'+r.v);});

equipo(($('.eqb')[0]||{dataset:{}}).dataset.eq);
abrir(location.hash.slice(1)||tabs[0].dataset.t,false);

var G=window.GUIA;if(!G)return;
var caja=document.createElement('div');caja.className='guia';caja.setAttribute('role','navigation');caja.setAttribute('aria-label',G.titulo);
caja.innerHTML='<span class="t">'+G.titulo+'</span>';
var n=0;G.pasos.forEach(function(p,i){var b=document.createElement('button');b.type='button';b.className=p.pral?'pral':'resto';
b.innerHTML='<span class="n">'+(i+1)+'</span><span>'+p.t+'</span>';
b.addEventListener('click',function(){if(!document.getElementById(p.tab)){location.href=p.pag+'.html?paso='+i+'#'+p.tab;return;}
abrir(p.tab);if(p.res)caso(p.res);setTimeout(function(){var el=document.querySelector(p.el);if(!el)return;
$('.mira').forEach(function(x){x.classList.remove('mira');});
el.setAttribute('data-mira',G.mira);void el.offsetWidth;el.classList.add('mira');
el.scrollIntoView({behavior:quieto?'auto':'smooth',block:'center'});clearTimeout(el._t);
el._t=setTimeout(function(){el.classList.remove('mira');},5000);b.classList.add('visto');},140);});
caja.appendChild(b);});
var mas=document.createElement('button');mas.type='button';mas.className='mas';mas.dataset.a='1';mas.textContent=G.menos;   /* el recorrido completo se enseña de entrada */
mas.addEventListener('click',function(){var abierto=mas.dataset.a==='1';$('.guia .resto').forEach(function(b){b.hidden=abierto;});mas.dataset.a=abierto?'0':'1';mas.textContent=abierto?G.mas:G.menos;});
caja.appendChild(mas);
var ancla=document.querySelector('.tipos');ancla.parentNode.insertBefore(caja,ancla);
/* se llega desde la otra página a mitad de recorrido */
var llega=/[?&]paso=(\d+)/.exec(location.search);
if(llega&&G.pasos[+llega[1]]){var bt=caja.querySelectorAll('button')[+llega[1]];if(bt.hidden)mas.click();
for(var k=0;k<+llega[1];k++)caja.querySelectorAll('button')[k].classList.add('visto');bt.click();
history.replaceState(null,'',location.pathname+location.hash);}
})();
