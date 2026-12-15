/* El taller del equipo. Las mismas reglas que circuito/taller.py, escritas aquí porque la página no tiene servidor.
   tests/test_taller.py ejecuta las dos con los mismos casos y falla si no coinciden. */
(function(raiz){
'use strict';
var T={};
T.raices=function(t){var s=String(t).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').split(/[^a-z]+/),o={};
s.forEach(function(p){if(p.length>=4)o[p.slice(0,6)]=1;});return o;};
T.media=function(xs){return xs.reduce(function(a,b){return a+b;},0)/xs.length;};
T.pct=function(parte,total){return total?T.redondea(100*parte/total,1):0;};
/* Redondea como Python. toFixed trabaja con el valor exacto del número, así que acierta siempre salvo en un empate exacto,
   donde sube. Python en un empate va al par. Aquí se detecta el empate mirando el desarrollo decimal exacto. */
T.redondea=function(x,d){d=d||0;if(!isFinite(x))return x;var resto=(Math.abs(x).toFixed(Math.min(100,d+60)).split('.')[1]||'').slice(d);
if(resto.charAt(0)==='5'&&/^0*$/.test(resto.slice(1))){var f=Math.pow(10,d),k=Math.floor(Math.abs(x)*f);if(k%2)k+=1;return (x<0?-1:1)*k/f;}
return Number(x.toFixed(d));};
T.entorno=function(dato,contrato,disponible){var cliente=dato==='cliente_personal'||(dato==='cliente'&&!contrato);
return {donde:cliente?'Entorno del cliente':'Portal del grupo',parado:cliente&&!disponible};};
T.casar=function(trabajo,D){var verbo=T.verboDe(trabajo.dolor,D),dichas=T.raices(trabajo.nombre),mejor=null,puntos=0;
D.recetas.forEach(function(r){var n=r.raices.filter(function(x){return dichas[x];}).length;
if(r.verbos.indexOf(verbo)>=0&&n>puntos){mejor=r;puntos=n;}});return mejor;};
T.verboDe=function(dolor,D){var d=D.dolores.filter(function(x){return x.id===dolor;})[0];return d?d.verbo:D.dolores[0].verbo;};
T.mirar=function(trabajo,D){var r=T.casar(trabajo,D),s=D.s;
var tipo=r?r.tipo:(trabajo.termina==='documento'?'automatiza':'aumenta');
var dato=trabajo.dato;if(r&&D.orden_dato.indexOf(r.toca)>D.orden_dato.indexOf(dato))dato=r.toca;
var e=T.entorno(dato,trabajo.contrato,s.entorno_cliente_disponible),paso;
if(e.parado)paso='Espera al entorno del cliente';
else if(r&&r.estado==='publicada')paso='Puedes usarla hoy';
else if(r&&r.estado==='en piloto')paso='Súmate al piloto';
else if(trabajo.veces>3)paso='Proponlo como piloto';
else paso='No ahora';
return {nombre:trabajo.nombre,verbo:T.verboDe(trabajo.dolor,D),tipo:tipo,receta:r?r.id:null,donde:e.donde,paso:paso,
esfuerzo:D.esfuerzo[paso],horas_mes:T.redondea(trabajo.veces*trabajo.minutos/60,1),veces:trabajo.veces};};
T.ordenar=function(trabajos,D){return trabajos.map(function(t){return T.mirar(t,D);}).sort(function(a,b){
return a.esfuerzo-b.esfuerzo||b.horas_mes-a.horas_mes||T.compara(a.nombre,b.nombre);});};
T.hojaDeRuta=function(ordenados){var n=function(x){return x.nombre;};
var hoy=ordenados.filter(function(x){return x.paso==='Puedes usarla hoy';}).map(n);
var piloto=ordenados.filter(function(x){return x.paso==='Súmate al piloto'||x.paso==='Proponlo como piloto';}).map(n);
return [hoy.slice(0,2),piloto.slice(0,2),hoy.slice(2,4).concat(piloto.slice(2,3))];};
/* Enteros exactos, como en Python. Con números normales un combinatorio grande pierde precisión. */
T.comb=function(n,k){if(k<0||k>n)return 0n;k=Math.min(k,n-k);var r=1n,N=BigInt(n),K=BigInt(k);for(var i=1n;i<=K;i++)r=r*(N-K+i)/i;return r;};
T.azar=function(pares,preferidas){pares=Math.min(1000,Math.max(0,Math.floor(pares)||0));preferidas=Math.max(0,Math.floor(preferidas)||0);
if(preferidas>pares)return 0;var s=0n;for(var k=preferidas;k<=pares;k++)s+=T.comb(pares,k);return Number(s)/Math.pow(2,pares);};
T.decidir=function(reduccion,correcciones,n,revisor,dato,s){
if(!(revisor&&dato))return ['En espera','Falta un control. No se decide hasta que esté.'];
if(n<s.minimo_mediciones)return ['Seguir midiendo','Hay '+n+' mediciones y hacen falta '+s.minimo_mediciones+'.'];
var rapido=reduccion>=s.liston_reduccion,limpio=correcciones<=s.liston_correcciones;
if(rapido&&limpio)return ['Escalar','Pasa el listón de tiempo y el de calidad.'];
if(rapido)return ['Arreglar','Ahorra tiempo, pero se corrige demasiado. No se escala así.'];
return ['Parar','No llega al listón de tiempo acordado.'];};
T.decidirAutomatiza=function(antes,despues,corregidas,revisor,s){
if(!antes.length||!despues.length)return {decision:'Seguir midiendo',motivo:'Hay 0 mediciones y hacen falta '+s.minimo_mediciones+'.',reduccion_pct:0,correcciones_pct:0,n:0};
var n=despues.length,red=1-T.media(despues)/T.media(antes),d=T.decidir(red,corregidas/n,n,revisor,true,s);
return {decision:d[0],motivo:d[1],reduccion_pct:T.redondea(100*red,1),correcciones_pct:T.redondea(100*corregidas/n,1),n:n};};
T.decidirAumento=function(p,s){
if(!p.revisor)return ['En espera','Falta quien compare a ciegas. No se decide hasta que esté.'];
if(!p.seguidas)return ['En espera','Los trabajos comparados se eligieron a mano. Hay que comparar entregas seguidas.'];
if(p.pares<s.aumento_minimo_pares)return ['Seguir midiendo','Hay '+p.pares+' comparaciones y hacen falta '+s.aumento_minimo_pares+'.'];
if(p.dobles<s.aumento_minimo_dobles)return ['Seguir midiendo','Una segunda persona tiene que repetir al menos '+s.aumento_minimo_dobles+' comparaciones.'];
if(p.acuerdos/p.dobles<s.aumento_acuerdo_minimo)return ['Arreglar','Quienes comparan no coinciden entre sí. Hay que arreglar los criterios antes que la receta.'];
if(T.azar(p.pares,p.preferidas)>s.aumento_azar_maximo){
if(p.pares<s.aumento_tope_pares)return ['Seguir midiendo','La preferencia todavía puede ser azar.'];
return ['Parar','Tras '+p.pares+' comparaciones no se distingue del trabajo hecho sin ella.'];}
if(p.vueltas_despues>p.vueltas_antes)return ['Arreglar','Se prefiere a ciegas, pero vuelve más veces de fuera.'];
if(p.min_despues>p.min_antes*(1+s.aumento_tiempo_maximo))return ['Arreglar','El trabajo sale mejor, pero cuesta demasiado tiempo más.'];
return ['Escalar','Se prefiere a ciegas, no vuelve más veces de fuera y no cuesta mucho más tiempo.'];};
T.decidirAumenta=function(p,s){var d=T.decidirAumento(p,s);
return {decision:d[0],motivo:d[1],preferida_pct:T.pct(p.preferidas,p.pares),azar_pct:p.pares?T.redondea(100*T.azar(p.pares,p.preferidas),1):100,cambio_pct:T.pct(p.cambio,p.pares)};};
T.cuenta=function(usos,antes,despues,costeUso,s){var horas=T.redondea(usos*(antes-despues)/60,1),bruto=Math.round(horas*s.coste_hora_eur),
mant=Math.round(s.mantenimiento_horas_mes*s.coste_hora_eur);
return {horas_mes:horas,bruto_eur:bruto,mantenimiento_eur:mant,neto_eur:Math.round(bruto*s.realizacion-usos*costeUso-mant)};};
T.es=function(x,d){if(d===undefined)d=(Math.round(x)===x)?0:1;var p=T.redondea(Number(x),d).toFixed(d).split('.');
p[0]=p[0].replace(/\B(?=(\d{3})+(?!\d))/g,'.');return p.join(',');};
/* Compara dos textos como Python, por punto de código y no por unidad de UTF-16. */
T.compara=function(a,b){var A=Array.from(a),B=Array.from(b),n=Math.min(A.length,B.length);
for(var i=0;i<n;i++){var x=A[i].codePointAt(0),y=B[i].codePointAt(0);if(x!==y)return x-y;}return A.length-B.length;};
/* Un número escrito por una persona. Acepta coma decimal, no deja pasar infinitos y respeta un mínimo y un máximo. */
T.numero=function(valor,min,def,max){var t=String(valor===null||valor===undefined?'':valor).trim().replace(',','.'),x=t===''?def:Number(t);
if(!isFinite(x))x=def;return Math.min(max===undefined?100000:max,Math.max(min,x));};
T.tiene=function(o,k){return Object.prototype.hasOwnProperty.call(o,k);};
T.medidaNueva=function(){return {filas:[],revisor:true,seguidas:true,usos:null,coste:0.3,va:2,vd:2,ma:60,md:60};};
/* Lo guardado en el navegador puede venir de otra versión o estar roto. Se reconstruye campo a campo y lo que no vale se tira. */
T.limpiarEquipo=function(x,nombre,D){if(!x||typeof x!=='object'||Array.isArray(x)||!T.tiene(D.equipos,nombre))return null;
var e=D.equipos[nombre],vistos=Object.create(null),trabajos=[],texto=function(v,validos,def){return validos.indexOf(v)>=0?v:def;};
(Array.isArray(x.trabajos)?x.trabajos:[]).forEach(function(t){if(!t||typeof t!=='object'||typeof t.nombre!=='string')return;
var n=t.nombre.trim().slice(0,90);if(!n||vistos[n])return;vistos[n]=1;
trabajos.push({nombre:n,veces:T.numero(t.veces,1,1),minutos:T.numero(t.minutos,1,1),termina:texto(t.termina,['documento','decisión','idea'],'documento'),
dato:texto(t.dato,D.orden_dato,'interno'),contrato:!!t.contrato,dolor:texto(t.dolor,D.dolores.map(function(d){return d.id;}),D.dolores[0].id)});});
var medidas=Object.create(null);
if(x.medidas&&typeof x.medidas==='object'&&!Array.isArray(x.medidas))Object.keys(x.medidas).forEach(function(k){var m=x.medidas[k];
if(!vistos[k]||!m||typeof m!=='object'||!Array.isArray(m.filas))return;var base=T.medidaNueva();
base.filas=m.filas.filter(function(f){return f&&typeof f==='object';}).slice(0,500).map(function(f){return ('antes' in f)?
{antes:T.numero(f.antes,1,1),despues:T.numero(f.despues,1,1),corregido:!!f.corregido}:{preferida:!!f.preferida,cambio:!!f.cambio,doble:texto(f.doble,['si','no'],'')};});
base.revisor=!!m.revisor;base.seguidas=!!m.seguidas;base.usos=(m.usos===null||m.usos===undefined)?null:T.numero(m.usos,0,0);
base.coste=T.numero(m.coste,0,0.3,1000);base.va=T.numero(m.va,0,2,100);base.vd=T.numero(m.vd,0,2,100);base.ma=T.numero(m.ma,1,60);base.md=T.numero(m.md,1,60);medidas[k]=base;});
return {equipo:nombre,barrera:T.tiene(D.acciones,x.barrera)?x.barrera:e.barrera,trabajos:trabajos,caso:typeof x.caso==='string'&&vistos[x.caso]?x.caso:null,medidas:medidas};};
T.limpiar=function(x,D){if(!x||typeof x!=='object'||Array.isArray(x)||!x.equipos||typeof x.equipos!=='object')return null;
var equipos=Object.create(null);Object.keys(x.equipos).forEach(function(n){var e=T.limpiarEquipo(x.equipos[n],n,D);if(e)equipos[n]=e;});
var actual=T.tiene(D.equipos,x.actual)&&equipos[x.actual]?x.actual:Object.keys(equipos)[0];
return actual?{v:2,actual:actual,equipos:equipos}:null;};
raiz.Taller=T;
if(typeof module!=='undefined'&&module.exports)module.exports=T;
if(typeof document==='undefined')return;

/* ---- La pantalla ---- */
var D=raiz.TALLER,caja=document.getElementById('taller');if(!D||!caja)return;
var $=function(s,r){return [].slice.call((r||caja).querySelectorAll(s));},uno=function(s){return caja.querySelector(s);};
var esc=function(t){return String(t).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});};
var CLAVE='circuito-taller-v2',todo=null,estado=null,ultimoCaso=null,armado=0;
var CHIP={'Puedes usarla hoy':'si','Súmate al piloto':'arreglar','Proponlo como piloto':'espera','Espera al entorno del cliente':'espera','No ahora':'medir',
'Escalar':'si','Arreglar':'arreglar','Parar':'no','Seguir midiendo':'medir','En espera':'espera'};
function etq(tipo){return tipo==='automatiza'?'<span class="tipo auto"><i aria-hidden="true">↻</i>Lo hace por ti</span>':'<span class="tipo aum"><i aria-hidden="true">↗</i>Lo haces mejor</span>';}
function chip(t){return '<span class="chip '+(CHIP[t]||'medir')+'">'+esc(t)+'</span>';}
function nuevo(equipo){var e=D.equipos[equipo];return {equipo:equipo,barrera:e.barrera,trabajos:JSON.parse(JSON.stringify(e.trabajos)),caso:null,medidas:Object.create(null)};}
function guardar(){try{localStorage.setItem(CLAVE,JSON.stringify(todo));}catch(e){/* sin almacenamiento el taller sigue funcionando */}}
function cargar(){try{return T.limpiar(JSON.parse(localStorage.getItem(CLAVE)),D);}catch(e){return null;}}
/* Cada equipo guarda lo suyo. Cambiar de equipo no borra lo que escribió el anterior. */
function equipo(nombre){if(!T.tiene(D.equipos,nombre))return;if(!todo.equipos[nombre])todo.equipos[nombre]=nuevo(nombre);todo.actual=nombre;estado=todo.equipos[nombre];ultimoCaso=null;}
function receta(id){return D.recetas.filter(function(r){return r.id===id;})[0];}
function medida(nombre){if(!T.tiene(estado.medidas,nombre))estado.medidas[nombre]=T.medidaNueva();return estado.medidas[nombre];}
function usosDe(m,x){return (m.usos===null||m.usos===undefined)?x.veces:m.usos;}
function aviso(texto){var a=uno('#t-aviso');a.textContent=texto||'';a.hidden=!texto;}

function pintar(){var orden=T.ordenar(estado.trabajos,D);
$('.t-eq button').forEach(function(b){var on=b.dataset.eq===estado.equipo;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);});
uno('#t-barrera').value=estado.barrera;uno('#t-accion').textContent=D.acciones[estado.barrera];
uno('#t-trabajos').innerHTML=estado.trabajos.map(function(t,i){var d=D.dolores.filter(function(x){return x.id===t.dolor;})[0];
return '<tr><td><b>'+esc(t.nombre)+'</b></td><td>'+T.es(t.veces)+'</td><td>'+T.es(t.minutos)+' min</td><td>'+esc(t.termina)+'</td><td>'+esc(D.datos[t.dato])+'</td><td>'+esc(d?d.texto:'')+'</td><td><button type="button" class="quita" data-i="'+i+'" aria-label="Quitar '+esc(t.nombre)+'">Quitar</button></td></tr>';}).join('')||'<tr><td colspan="7">Todavía no hay ningún trabajo. Añade el primero.</td></tr>';
uno('#t-orden').innerHTML=orden.map(function(x,i){var r=x.receta&&receta(x.receta);
return '<tr><td>'+(i+1)+'</td><td><b>'+esc(x.nombre)+'</b><small>Verbo de la guía, '+esc(x.verbo)+'</small></td><td>'+etq(x.tipo)+'</td><td>'+(r?esc(r.nombre)+'<small><code>'+esc(r.llamada)+'</code> La mantiene '+esc(r.mantiene)+'. '+esc(r.estado.charAt(0).toUpperCase()+r.estado.slice(1))+'.</small>':'No hay receta todavía')+'</td><td>'+esc(x.donde)+'</td><td>'+(x.tipo==='automatiza'?T.es(x.horas_mes)+' h al mes':T.es(x.veces)+' veces al mes')+'</td><td>'+chip(x.paso)+'</td></tr>';}).join('');
var hoy=orden.filter(function(x){return x.paso==='Puedes usarla hoy';}).length,aum=orden.filter(function(x){return x.tipo==='aumenta';}).length;
uno('#t-resumen').textContent=orden.length?(hoy+' de '+orden.length+' se pueden empezar hoy. '+aum+' son para hacer mejor un trabajo y '+(orden.length-aum)+' para que salga hecho.'):'';
var ruta=T.hojaDeRuta(orden),por=Object.create(null);orden.forEach(function(o){por[o.nombre]=o;});
uno('#t-ruta').innerHTML=D.tramos.map(function(tr,i){var casos=ruta[i].map(function(n){var x=por[n];
return '<li>'+etq(x.tipo)+'<b>'+esc(n)+'</b><small>'+esc(x.paso)+'</small></li>';}).join('');
var extra=i===0?'<li class="fijo"><b>Lo que más os frena.</b> '+esc(D.acciones[estado.barrera])+'</li>':i===1?'<li class="fijo"><b>El listón se acuerda antes.</b> Y se apunta cada medición en el paso 5.</li>':'<li class="fijo"><b>Devolved algo.</b> Una corrección a una receta que uséis cada semana.</li>';
return '<div class="tramo"><b>'+esc(tr.cuando)+'</b><span>'+esc(tr.que)+'</span><ul>'+(casos||'<li class="vacio">Nada todavía en este tramo.</li>')+extra+'</ul></div>';}).join('');
var cola=orden.filter(function(x){return x.paso==='Espera al entorno del cliente'||x.paso==='No ahora';});
uno('#t-cola').textContent=cola.length?('Fuera de los 90 días quedan '+cola.map(function(x){return x.nombre+' ('+x.paso.toLowerCase()+')';}).join(', ')+'.'):'';
var sel=uno('#t-caso');sel.innerHTML=orden.map(function(x){return '<option value="'+esc(x.nombre)+'">'+esc(x.nombre)+'</option>';}).join('');
if(!estado.caso||!T.tiene(por,estado.caso))estado.caso=orden.length?orden[0].nombre:null;
if(estado.caso)sel.value=estado.caso;
pintarMedida(orden);guardar();}

/* Lo que la persona tiene escrito y aún no ha apuntado no se pierde al repintar. */
var CAMPOS=['m-antes','m-despues','m-pref','m-doble'],CASILLAS=['m-corr','m-cambio'];
function escrito(){var o={v:{},c:{},foco:document.activeElement&&caja.contains(document.activeElement)?document.activeElement.id:''};
CAMPOS.forEach(function(id){var e=uno('#'+id);if(e)o.v[id]=e.value;});CASILLAS.forEach(function(id){var e=uno('#'+id);if(e)o.c[id]=e.checked;});return o;}
function reponer(o){Object.keys(o.v).forEach(function(id){var e=uno('#'+id);if(e)e.value=o.v[id];});Object.keys(o.c).forEach(function(id){var e=uno('#'+id);if(e)e.checked=o.c[id];});}

function pintarMedida(orden){var x=orden.filter(function(o){return o.nombre===estado.caso;})[0],zona=uno('#t-medir');
if(!x){zona.innerHTML='';ultimoCaso=null;return;}
var previo=escrito(),mismo=ultimoCaso===estado.equipo+'|'+x.nombre+'|'+x.tipo;ultimoCaso=estado.equipo+'|'+x.nombre+'|'+x.tipo;
var m=medida(x.nombre),s=D.s,auto=x.tipo==='automatiza';
var filas=m.filas.map(function(f,i){return auto?'<tr><td>'+(i+1)+'</td><td>'+T.es(f.antes)+' min</td><td>'+T.es(f.despues)+' min</td><td>'+(f.corregido?'Sí':'No')+'</td></tr>':
'<tr><td>'+(i+1)+'</td><td>'+(f.preferida?'Con receta':'Sin receta')+'</td><td>'+(f.cambio?'Sí':'No')+'</td><td>'+(f.doble==='si'?'Coincide':f.doble==='no'?'No coincide':'No se repitió')+'</td></tr>';}).join('');
var th=function(t){return '<th scope="col">'+t+'</th>';};
var cab=auto?th('')+th('Antes')+th('Con receta')+th('Hubo que corregir'):th('')+th('A ciegas se prefirió')+th('La persona cambió su trabajo')+th('Segunda persona');
var form=auto?'<label>Minutos antes<input type="number" id="m-antes" min="1" value="60"></label><label>Minutos con receta<input type="number" id="m-despues" min="1" value="30"></label><label class="ck"><input type="checkbox" id="m-corr">Hubo que corregir el resultado</label>':
'<label>A ciegas se prefirió<select id="m-pref"><option value="1">El trabajo hecho con receta</option><option value="0">El trabajo hecho sin receta</option></select></label><label class="ck"><input type="checkbox" id="m-cambio">La persona cambió su trabajo tras usarla</label><label>Una segunda persona la repitió<select id="m-doble"><option value="">No</option><option value="si">Sí, y coincide</option><option value="no">Sí, y no coincide</option></select></label>';
var comunes=auto?'<label class="ck"><input type="checkbox" id="m-rev"'+(m.revisor?' checked':'')+'>Alguien revisa cada resultado</label><label>Usos al mes<input type="number" id="m-usos" min="0" value="'+esc(usosDe(m,x))+'"></label><label>Coste por uso, en euros<input type="number" id="m-coste" min="0" step="0.05" value="'+esc(m.coste)+'"></label>':
'<label class="ck"><input type="checkbox" id="m-rev"'+(m.revisor?' checked':'')+'>Quien compara es de otro equipo y no sabe cuál es cuál</label><label class="ck"><input type="checkbox" id="m-seg"'+(m.seguidas?' checked':'')+'>Son entregas seguidas, no elegidas</label><label>Vueltas del cliente antes<input type="number" id="m-va" min="0" step="0.1" value="'+esc(m.va)+'"></label><label>Vueltas del cliente después<input type="number" id="m-vd" min="0" step="0.1" value="'+esc(m.vd)+'"></label><label>Minutos sin receta<input type="number" id="m-ma" min="1" value="'+esc(m.ma)+'"></label><label>Minutos con receta<input type="number" id="m-md" min="1" value="'+esc(m.md)+'"></label>';
var r,extra='';
if(auto){var antes=m.filas.map(function(f){return f.antes;}),desp=m.filas.map(function(f){return f.despues;}),corr=m.filas.filter(function(f){return f.corregido;}).length;
r=T.decidirAutomatiza(antes,desp,corr,m.revisor,s);
extra='<p>'+r.n+' mediciones. Un '+T.es(r.reduccion_pct,1)+'% menos de tiempo y un '+T.es(r.correcciones_pct,1)+'% corregido. El listón pide un '+Math.round(100*s.liston_reduccion)+'% menos, como mucho un '+Math.round(100*s.liston_correcciones)+'% corregido y '+s.minimo_mediciones+' mediciones.</p>';
if(r.decision==='Escalar'){var c=T.cuenta(usosDe(m,x),T.media(antes),T.media(desp),m.coste,s);
extra+='<p class="cuenta'+(c.neto_eur<0?' menos':'')+'"><b>'+(c.neto_eur<0?'Pasa el listón y todavía no compensa. ':'')+T.es(c.neto_eur)+' € netos al mes.</b> '+(c.neto_eur<0?'Se hace pocas veces al mes para lo que cuesta mantener la receta. Compensa si la usa algún equipo más. ':'')+T.es(c.horas_mes,1)+' horas a '+T.es(s.coste_hora_eur)+' € son '+T.es(c.bruto_eur)+' €. Solo cuenta el '+Math.round(100*s.realizacion)+'%. Se resta el coste de cada uso y '+T.es(c.mantenimiento_eur)+' € de mantener la receta.</p>';}}
else{var n=m.filas.length,pref=m.filas.filter(function(f){return f.preferida;}).length,dob=m.filas.filter(function(f){return f.doble;}).length,ac=m.filas.filter(function(f){return f.doble==='si';}).length,cam=m.filas.filter(function(f){return f.cambio;}).length;
r=T.decidirAumenta({revisor:m.revisor,seguidas:m.seguidas,pares:n,preferidas:pref,dobles:dob,acuerdos:ac,vueltas_antes:m.va,vueltas_despues:m.vd,min_antes:m.ma,min_despues:m.md,cambio:cam},s);
extra='<p>'+n+' comparaciones. Se prefirió con receta en '+pref+', el '+T.es(r.preferida_pct,1)+'%. La probabilidad de que sea azar es del '+T.es(r.azar_pct,1)+'%. La persona cambió su trabajo en '+cam+'. Aquí no hay euros. Hacer mejor un trabajo se demuestra comparando.</p>';}
zona.innerHTML='<div class="dos"><div class="caja"><h3>Apunta una '+(auto?'medición':'comparación')+'</h3><p>'+etq(x.tipo)+(auto?' Se mide en tiempo y en correcciones.':' Se mide comparando a ciegas. Nunca en horas.')+'</p><div class="form">'+form+'<button type="button" id="m-add">Apuntar</button></div><div class="form comunes">'+comunes+'</div><p><button type="button" class="enlace" id="m-ejemplo">Cargar un ejemplo de doce</button> <button type="button" class="enlace" id="m-borra">Borrar las de este caso</button></p></div>'+
'<div class="caja veredicto" aria-live="polite" aria-atomic="true"><h3>Lo que dicen las medidas</h3><p>'+chip(r.decision)+' '+esc(r.motivo)+'</p>'+extra+'</div></div>'+
(filas?'<div class="rueda"><table class="compacta"><thead><tr>'+cab+'</tr></thead><tbody>'+filas+'</tbody></table></div>':'');
if(mismo){reponer(previo);if(previo.foco){var el=document.getElementById(previo.foco);if(el&&caja.contains(el))el.focus();}}}

function ejemplo(auto){var f=[],i;if(auto){var a=[62,58,65,60,55,63,61,59,64,57,60,62],d=[31,28,35,27,30,33,29,26,34,30,28,32];
for(i=0;i<12;i++)f.push({antes:a[i],despues:d[i],corregido:i===7});}
else{for(i=0;i<12;i++)f.push({preferida:i!==3&&i!==8,cambio:i%3===0,doble:i<6?(i===2?'no':'si'):''});}return f;}

caja.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var m;
if(b.id!=='t-cero'&&armado){armado=0;uno('#t-cero').textContent='Empezar de cero';}
if(b.parentNode.classList.contains('t-eq')){equipo(b.dataset.eq);aviso('');pintar();}
else if(b.classList.contains('quita')){var quitado=estado.trabajos.splice(+b.dataset.i,1)[0];if(quitado)delete estado.medidas[quitado.nombre];pintar();}
else if(b.id==='t-anade'){var nom=uno('#n-nombre').value.trim().slice(0,90);if(!nom){aviso('Escribe el nombre del trabajo.');uno('#n-nombre').focus();return;}
if(estado.trabajos.some(function(t){return t.nombre===nom;})){aviso('Ya hay un trabajo con ese nombre. Ponle otro para poder medirlos por separado.');uno('#n-nombre').focus();return;}
if(estado.trabajos.length>=40){aviso('Cuarenta trabajos son muchos para una reunión. Quita alguno antes de añadir otro.');return;}
estado.trabajos.push({nombre:nom,veces:T.numero(uno('#n-veces').value,1,1,10000),minutos:T.numero(uno('#n-min').value,1,1,10000),termina:uno('#n-termina').value,dato:uno('#n-dato').value,contrato:uno('#n-dato').value!=='cliente_personal'&&uno('#n-contrato').checked,dolor:uno('#n-dolor').value});
estado.caso=nom;uno('#n-nombre').value='';aviso('');pintar();}
else if(b.id==='m-add'){m=medida(estado.caso);if(m.filas.length>=500)return;
if(uno('#m-antes'))m.filas.push({antes:T.numero(uno('#m-antes').value,1,1,10000),despues:T.numero(uno('#m-despues').value,1,1,10000),corregido:uno('#m-corr').checked});
else m.filas.push({preferida:uno('#m-pref').value==='1',cambio:uno('#m-cambio').checked,doble:uno('#m-doble').value});pintar();}
else if(b.id==='m-ejemplo'){m=medida(estado.caso);m.filas=ejemplo(!!uno('#m-antes'));if(!uno('#m-antes')){m.va=2.2;m.vd=1.6;}ultimoCaso=null;pintar();}
else if(b.id==='m-borra'){delete estado.medidas[estado.caso];ultimoCaso=null;pintar();}
else if(b.id==='t-cero'){if(!armado){armado=1;b.textContent='Pulsa otra vez para borrar lo de este equipo';return;}
armado=0;b.textContent='Empezar de cero';todo.equipos[estado.equipo]=nuevo(estado.equipo);equipo(estado.equipo);pintar();}
else if(b.id==='t-baja'){var orden=T.ordenar(estado.trabajos,D);var plan={equipo:estado.equipo,lo_que_mas_frena:estado.barrera,trabajos:estado.trabajos,por_donde_empezar:orden,hoja_de_ruta:T.hojaDeRuta(orden),medidas:estado.medidas};
var url=URL.createObjectURL(new Blob([JSON.stringify(plan,null,1)],{type:'application/json'})),a=document.createElement('a');a.href=url;
a.download='plan-'+estado.equipo.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z]+/g,'-')+'.json';document.body.appendChild(a);a.click();a.remove();
setTimeout(function(){URL.revokeObjectURL(url);},0);}
else if(b.id==='t-copia'){var o=T.ordenar(estado.trabajos,D),ruta=T.hojaDeRuta(o);
var txt='Equipo. '+estado.equipo+'\nLo que más nos frena. '+estado.barrera+'\n\nPor dónde empezamos\n'+o.map(function(x,i){return (i+1)+'. '+x.nombre+'. '+(x.tipo==='automatiza'?'Lo hace por ti':'Lo haces mejor')+'. '+x.paso+'.';}).join('\n')+'\n\nHoja de ruta\n'+D.tramos.map(function(t,i){return t.cuando+'. '+(ruta[i].join('; ')||'Nada todavía')+'.';}).join('\n');
var ta=uno('#t-texto');ta.value=txt;ta.hidden=false;ta.select();
try{var pr=navigator.clipboard&&navigator.clipboard.writeText(txt);if(pr&&pr.catch)pr.catch(function(){/* queda seleccionado para copiarlo a mano */});}catch(err){/* queda seleccionado para copiarlo a mano */}}
});
caja.addEventListener('change',function(e){var t=e.target,m;
if(t.id==='t-barrera'){if(T.tiene(D.acciones,t.value))estado.barrera=t.value;pintar();}
else if(t.id==='t-caso'){estado.caso=t.value;pintar();}
else if(['m-rev','m-seg','m-usos','m-coste','m-va','m-vd','m-ma','m-md'].indexOf(t.id)>=0){m=medida(estado.caso);
if(t.id==='m-rev')m.revisor=t.checked;else if(t.id==='m-seg')m.seguidas=t.checked;else if(t.id==='m-usos')m.usos=T.numero(t.value,0,0);
else if(t.id==='m-coste')m.coste=T.numero(t.value,0,0,1000);else if(t.id==='m-va')m.va=T.numero(t.value,0,0,100);else if(t.id==='m-vd')m.vd=T.numero(t.value,0,0,100);
else if(t.id==='m-ma')m.ma=T.numero(t.value,1,60,10000);else m.md=T.numero(t.value,1,60,10000);pintar();}});
todo=cargar()||{v:2,actual:Object.keys(D.equipos)[0],equipos:Object.create(null)};equipo(todo.actual);pintar();
})(typeof window!=='undefined'?window:globalThis);
