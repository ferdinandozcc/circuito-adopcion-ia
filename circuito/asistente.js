/* El asistente del equipo. Un guion con reglas, sin modelo. Hace la primera conversación que hoy pide una sesión con el equipo
   experto, y deja una ficha para el programa. La conversación es una función pura, `paso`, que las pruebas ejecutan con Node. */
(function(raiz){
'use strict';
var T=raiz.Taller||(typeof require!=='undefined'?require('./taller.js'):null),A={};
A.SLOTS=['equipo','tarea','nombre','dolor','verbo','termina','dato','veces','minutos'];
A.plano=function(t){return String(t===null||t===undefined?'':t).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9,.]+/g,' ').trim();};
A.NUMEROS={un:1,una:1,uno:1,dos:2,tres:3,cuatro:4,cinco:5,seis:6,siete:7,ocho:8,nueve:9,diez:10,doce:12,quince:15,veinte:20,media:0.5,medio:0.5};
A.numero=function(s){if(/^\d+(?:[.,]\d+)?$/.test(s))return Number(s.replace(',','.'));return Object.prototype.hasOwnProperty.call(A.NUMEROS,s)?A.NUMEROS[s]:NaN;};
/* Cuántas veces al mes. "dos veces por semana", "cada lunes", "a diario", "una vez al mes", "cada dos semanas". */
A.frecuencia=function(texto){var t=A.plano(texto),por=null;
if(/\b(dia|dias|diario|diaria|diariamente)\b/.test(t))por=20;            /* días de trabajo */
else if(/\b(semana|semanas|semanal|semanalmente|lunes|martes|miercoles|jueves|viernes)\b/.test(t))por=4.3;
else if(/\b(mes|meses|mensual|mensualmente)\b/.test(t))por=1;
if(por===null)return null;
var cada=t.match(/\bcada (\d+|[a-z]+) (dias|semanas|meses)\b/),n=1;
if(cada){n=A.numero(cada[1]);if(!(n>0))return null;return T.redondea(por/n,1);}
var veces=t.match(/\b(\d+(?:[.,]\d+)?|[a-z]+) ve(?:z|ces)\b/);
if(veces){n=A.numero(veces[1]);if(!(n>0))return null;}
var v=T.redondea(n*por,1);return v>0&&v<=600?v:null;};
/* Cuántos minutos cada vez. "media hora", "un par de horas", "45 minutos", "1,5 horas". */
A.duracion=function(texto){var t=A.plano(texto),m=t.match(/\b(\d+(?:[.,]\d+)?|media|un par de|una|un|dos|tres|cuatro|cinco|seis|ocho|diez) ?(horas?|h|minutos?|min)\b/);
if(!m)return null;var n=m[1]==='un par de'?2:A.numero(m[1]);if(!(n>0))return null;var min=/^h/.test(m[2])?n*60:n;return min<=1440?min:null;};
A.casan=function(dichas,raices){return raices.filter(function(x){return dichas[x];});};
A.corrige=function(texto){return /^(no\b|no,|perdon)|\ben realidad\b|\bme refiero\b|\bquiero decir\b|\bno es es[oe]\b/.test(A.plano(texto));};
/* Lo que se saca de una frase. No entiende. Reconoce palabras, y por eso luego enseña lo que ha reconocido. */
A.entender=function(texto,e,D){var plano=A.plano(texto),dichas=T.raices(texto),o={reconocidas:[],candidatas:[]},negado={};
(plano.match(/\bno (?:es |son |lleva |toca |tiene )?(?:de |del |datos de |datos )?([a-z]+)/g)||[]).forEach(function(m){var p=m.split(' ').pop();if(p.length>=4)negado[p.slice(0,6)]=1;});
/* El equipo solo se busca si se ha preguntado o si la frase lo presenta. "Plan de medios" no dice que alguien sea de Medios. */
if(e.pregunta==='equipo'||/\b(soy|somos|estoy en|trabajo en|equipo)\b/.test(plano))D.equipos.forEach(function(n){var r=Object.keys(T.raices(n));
if(!o.equipo&&dichas[r[r.length-1]])o.equipo=n;});
/* Lo que duele. El verbo dicho tal cual pesa el doble que una queja parecida. Se devuelven todos los que casan, del más al menos claro. */
o.dolores=D.dolores.map(function(d,i){var v=D.verbos.filter(function(x){return x.v===d.verbo;})[0];return {id:d.id,verbo:d.verbo,n:A.casan(dichas,d.r).length+2*(v?A.casan(dichas,v.r).length:0),i:i};})
.filter(function(x){return x.n>0;}).sort(function(a,b){return b.n-a.n||a.i-b.i;});
var suyo=e.slots.equipo||o.equipo;
var puntos=D.tareas.filter(function(t){return !suyo||t.eq===suyo;}).map(function(t){var c=A.casan(dichas,t.r);return {t:t,n:c.length,c:c};})
.filter(function(x){return x.n>0;}).sort(function(a,b){return b.n-a.n||Number(a.t.id.slice(1))-Number(b.t.id.slice(1));});
if(puntos.length){var tope=puntos[0].n,primeros=puntos.filter(function(x){return x.n===tope;});
o.reconocidas=puntos[0].c;if(primeros.length===1&&tope>=2)o.tarea=primeros[0].t.id;else o.candidatas=puntos.slice(0,3).map(function(x){return x.t.id;});}
['cliente_personal','cliente','interno','publico'].forEach(function(k){if(o.dato)return;var c=A.casan(dichas,D.dato[k]).filter(function(x){return !negado[x];});if(c.length)o.dato=k;});
var mt=0;Object.keys(D.termina).forEach(function(k){var c=A.casan(dichas,D.termina[k]).length;if(c>mt){mt=c;o.termina=k;}});
o.veces=A.frecuencia(texto);o.minutos=A.duracion(texto);return o;};

A.nuevo=function(){var s={};A.SLOTS.forEach(function(k){s[k]=null;});return {slots:s,pregunta:null,fallos:0,entrada:null,ultimo:null,listo:false,literal:false,texto:''};};
A.tarea=function(id,D){return D.tareas.filter(function(t){return t.id===id;})[0]||null;};
A.dolorDe=function(verbo,D){var d=D.dolores.filter(function(x){return x.verbo===verbo;})[0];return d?d.id:D.dolores[0].id;};
A.verboDe=function(dolor,D){var d=D.dolores.filter(function(x){return x.id===dolor;})[0];return d?d.verbo:null;};
A.op=function(etiqueta,slot,valor){return {etiqueta:etiqueta,slot:slot,valor:valor};};
A.opciones=function(slot,e,D,TD){var s=e.slots;
if(slot==='equipo')return D.equipos.map(function(n){return A.op(n,'equipo',n);});
if(slot==='dolor')return D.dolores.map(function(d){return A.op(d.queja,'dolor',d.id);});
if(slot==='termina')return [A.op('Un documento que se repite','termina','documento'),A.op('Una decisión o una recomendación','termina','decisión'),A.op('Una idea','termina','idea')];
if(slot==='dato')return TD.orden_dato.map(function(k){return A.op(TD.datos[k],'dato',k);});
if(slot==='veces')return [A.op('Una vez al mes','veces',1),A.op('Cada semana','veces',4),A.op('Dos veces por semana','veces',8),A.op('Cada día','veces',20)];
if(slot==='trabajo'){var verbo=s.dolor?A.verboDe(s.dolor,D):null,suyas=D.tareas.filter(function(t){return t.eq===s.equipo;});
var afines=suyas.filter(function(t){return verbo&&t.verbos.indexOf(verbo)>=0;});
return (afines.length?afines:suyas).map(function(t){return A.op(t.nombre,'tarea',t.id);}).concat([A.op('Es otro trabajo','otro',1)]);}
return [];};
A.PREGUNTAS={equipo:'¿De qué equipo eres?',dolor:'¿Qué es lo que más te duele de ese trabajo?',termina:'¿En qué termina ese trabajo?',
dato:'¿Qué dato toca? Si dudas, elige el más delicado.',veces:'¿Cada cuánto lo haces?',nombre:'Escríbelo con tus palabras, en una frase.'};

/* La respuesta final. Un trabajo conocido lleva ya su respuesta calculada. Uno nuevo se mira con las reglas del taller. */
A.responder=function(e,D,TD){var s=e.slots,t=s.tarea?A.tarea(s.tarea,D):null,res,ids;
var hecha=t&&D.resultados[t.id+'-'+s.verbo];
if(hecha){res=JSON.parse(JSON.stringify(hecha));res.trabajo=t.nombre;ids=res.cadena.map(function(r){return r.id;});}
else{var dolor=s.dolor||A.dolorDe(s.verbo,D),dato=t?t.dato:s.dato,trabajo={nombre:t?t.nombre:s.nombre,veces:t?t.veces:s.veces,minutos:t?t.minutos:(s.minutos||60),
termina:t?t.termina:s.termina,dato:dato,contrato:t?t.contrato:dato!=='cliente_personal',dolor:dolor};
var m=T.mirar(trabajo,TD),r=m.receta?TD.recetas.filter(function(x){return x.id===m.receta;})[0]:null,extra=r?D.recetas[r.id]:null,parado=m.paso==='Espera al entorno del cliente';
var datoFinal=r&&TD.orden_dato.indexOf(r.toca)>TD.orden_dato.indexOf(dato)?r.toca:dato,propio=datoFinal==='publico'||datoFinal==='interno';
res={trabajo:trabajo.nombre,tipo:m.tipo,cadena:r?[{id:r.id,nombre:r.nombre,tipo:r.tipo,estado:r.estado,mantiene:r.mantiene,llamada:r.llamada}]:[],
frase:r?(trabajo.nombre+'. Con '+r.llamada+', '+extra.paso+'. Lo que queda en mis manos es '+r.tuyo.charAt(0).toLowerCase()+r.tuyo.slice(1)):null,
tuyo:r?r.tuyo:null,paso:m.paso,entorno:m.donde,dato:datoFinal,medida:D.medida[m.tipo],otros_equipos:r&&r.mantiene!==s.equipo?[r.mantiene]:[],falta:[],mezcla:false,
motivo:parado?'El dato no puede salir del entorno del cliente y hoy no hay dónde correr allí.':!r?(m.paso==='No ahora'?'No hay receta y se hace tres veces al mes o menos.':'No hay receta y se hace más de tres veces al mes.'):
r.estado==='publicada'?'La receta está publicada.':r.estado==='en piloto'?'La receta está todavía en piloto.':'La receta está escrita y todavía no se ha medido con ningún equipo.',
antes:[['El dato puede correr donde toca',!parado,TD.datos[datoFinal]+'. '+m.donde+'.'],
['El contrato con el cliente lo permite',propio||trabajo.contrato,propio?'No usa datos del cliente.':(trabajo.contrato?'El contrato permite el portal del grupo.':'El contrato no permite sacar el dato.')],
['Una persona responde del resultado',!!r,r?extra.firma+'.':'Sin receta no hay quien firme.']]};ids=r?[r.id]:[];}
var ultima=ids.length?D.recetas[ids[ids.length-1]]:null;
return {res:res,vecino:ultima?ultima.vecino:null,siguen:ultima?ultima.siguen:[],
ficha:{equipo:s.equipo,entrada:e.entrada||'libre',trabajo:String(res.trabajo).slice(0,90),tipo:res.tipo,dato:res.dato,
salida:Object.prototype.hasOwnProperty.call(D.salida,res.paso)?D.salida[res.paso]:'sin_receta',recetas:ids,utilidad:null}};};

/* Un paso de la conversación. Recibe el estado y lo que dice la persona, y devuelve el estado nuevo y lo que contesta el asistente.
   mensaje es null para empezar, {texto} si escribe o {slot, valor} si pulsa una opción. No toca la pantalla ni guarda nada. */
A.paso=function(estado,mensaje,D,TD){var e=JSON.parse(JSON.stringify(estado)),s=e.slots,out=[],lleno=false;
var di=function(tipo,texto,extra){var r={tipo:tipo,texto:texto};if(extra)Object.keys(extra).forEach(function(k){r[k]=extra[k];});out.push(r);};
var pon=function(slot,valor){s[slot]=valor;e.ultimo=slot;lleno=true;};
var pregunta=function(slot,texto,tipo){e.pregunta=slot;di(tipo||'pregunta',texto||A.PREGUNTAS[slot],{slot:slot,opciones:A.opciones(slot,e,D,TD)});};
if(mensaje===null||mensaje===undefined){e=A.nuevo();s=e.slots;e.pregunta='trabajo';
di('texto','Hago la primera conversación que harías con alguien del equipo experto. No soy un modelo. Sigo un guion y reconozco palabras, así que si no te entiendo te lo digo.');
di('pregunta','¿Qué trabajo te está dando guerra esta semana? Cuéntalo con tus palabras, o elige lo que más se parece a lo que te pasa.',{slot:'trabajo',opciones:A.opciones('dolor',e,D,TD)});
return {estado:e,respuestas:out};}
if(e.listo){var rehacer=!mensaje.slot&&A.corrige(mensaje.texto||'');e=A.nuevo();s=e.slots;
if(rehacer){e.pregunta='trabajo';di('pregunta','Vale, empezamos de nuevo. ¿Qué trabajo es?',{slot:'trabajo',opciones:A.opciones('dolor',e,D,TD)});return {estado:e,respuestas:out};}}
if(mensaje.slot){var v=mensaje.valor;
if(mensaje.slot==='humano'){e.listo=true;e.pregunta=null;
di('humano','De acuerdo. Lo dejo apuntado para el programa tal como lo has escrito, y pide quince minutos con quien hace de embajador en tu equipo.',
{datos:{ficha:{equipo:s.equipo,entrada:'libre',trabajo:String(e.texto).slice(0,90),tipo:null,dato:null,salida:'no_entendido',recetas:[],utilidad:null}}});return {estado:e,respuestas:out};}
if(mensaje.slot==='otro'){s.tarea=null;e.literal=true;e.pregunta='nombre';di('pregunta',A.PREGUNTAS.nombre,{slot:'nombre',opciones:[]});return {estado:e,respuestas:out};}
if(mensaje.slot==='nombre'){pon('nombre',String(v).trim().slice(0,90));if(!e.entrada)e.entrada='libre';}
else if(mensaje.slot==='tarea'&&A.tarea(v,D)){pon('tarea',v);s.nombre=null;if(!e.entrada)e.entrada='trabajo';}
else if(mensaje.slot==='verbo'){pon('verbo',v);}
else if(mensaje.slot==='dolor'&&A.verboDe(v,D)){pon('dolor',v);if(!e.entrada)e.entrada='queja';}
else if(A.SLOTS.indexOf(mensaje.slot)>=0){pon(mensaje.slot,v);}
}else{var texto=String(mensaje.texto===null||mensaje.texto===undefined?'':mensaje.texto).trim().slice(0,300);
if(!texto){pregunta(e.pregunta||'trabajo');return {estado:e,respuestas:out};}
if(A.corrige(texto)&&e.ultimo){var u=e.ultimo;s[u]=null;if(u==='tarea'||u==='nombre'){s.tarea=null;s.nombre=null;s.verbo=null;}if(u==='dolor')s.verbo=null;e.ultimo=null;e.fallos=0;
if(A.plano(texto).split(' ').length<=3){di('texto','Vale, lo quito.');lleno=true;texto='';}}
if(texto){e.texto=texto;var o=A.entender(texto,e,D),pl=A.plano(texto);
/* Dos casos que no son un trabajo. Alguien pregunta qué es esto, o escribe en otro idioma */
if(!o.tarea&&!o.candidatas.length&&!o.dolores.length&&!e.literal){var otra=null;
if(/\b(que puedes|que haces|que sabes|que eres|quien eres|para que sirves|como funciona|ayuda|hola|buenas|buenos dias)\b/.test(pl))
otra='Te ayudo a encontrar en qué trabajo tuyo te sirve la IA. Me dices un trabajo que repites o algo que te molesta de él, y te digo si hay una receta, cómo pedirla y qué sigue siendo tuyo. No escribo el trabajo por ti.';
else if(/\b(the|with|need|help|what|can you|report|please|want|my|our)\b/.test(pl))otra='En esta demo solo reconozco español. Escríbelo en español o elige una de las opciones.';
if(otra){di('texto',otra);pregunta(e.pregunta&&e.pregunta!=='nombre'?e.pregunta:'trabajo',e.pregunta&&e.pregunta!=='trabajo'&&e.pregunta!=='nombre'?null:'¿Qué trabajo te está dando guerra esta semana?');
if(e.pregunta==='trabajo'&&!e.slots.equipo)out[out.length-1].opciones=A.opciones('dolor',e,D,TD);return {estado:e,respuestas:out};}}
if(o.equipo&&!s.equipo)pon('equipo',o.equipo);
/* Si ya se sabe el trabajo, se prefiere un dolor que ese trabajo pueda atender */
var conocida=A.tarea(s.tarea||o.tarea,D),dol=o.dolores[0];
if(conocida)dol=o.dolores.filter(function(x){return conocida.verbos.indexOf(x.verbo)>=0;})[0]||dol;
if(dol&&(!s.dolor||e.pregunta==='dolor'))pon('dolor',dol.id);
if(!s.tarea&&!s.nombre){
if(e.literal){if(texto.split(/\s+/).filter(function(w){return w.length>=3;}).length>=2||o.dolores.length||o.dato||o.termina){pon('nombre',texto.slice(0,90));e.literal=false;e.entrada='libre';}}
else if(o.tarea){pon('tarea',o.tarea);if(!e.entrada)e.entrada='trabajo';}
else if(o.candidatas.length){if(!e.entrada)e.entrada=o.dolores.length?'queja':'trabajo';e.pregunta='trabajo';e.fallos=0;
di('pregunta','He reconocido «'+o.reconocidas.join(', ')+'». ¿Cuál de estos trabajos se parece más?',{slot:'trabajo',
opciones:o.candidatas.map(function(id){var t=A.tarea(id,D);return A.op(t.nombre+' ('+t.eq+')','tarea',id);}).concat([A.op('Ninguno, es otro trabajo','otro',1)])});
return {estado:e,respuestas:out};}}
if(o.dato&&!s.dato)pon('dato',o.dato);if(o.termina&&!s.termina)pon('termina',o.termina);
if(o.veces&&(!s.veces||e.pregunta==='veces'))pon('veces',o.veces);if(o.minutos)s.minutos=o.minutos;
if(!e.entrada&&o.dolores.length)e.entrada='queja';}}
if(lleno)e.fallos=0;else e.fallos+=1;
var t=s.tarea?A.tarea(s.tarea,D):null;
/* Sin trabajo todavía */
if(!t&&!s.nombre){
if(!lleno&&e.fallos>=2){e.pregunta='trabajo';di('no_entiendo','No conozco ningún trabajo ni receta que encaje con lo que has escrito. No me lo voy a inventar.',{slot:'trabajo',
opciones:[A.op('Apúntalo con mis palabras y sigue','nombre',e.texto),A.op('Prefiero hablar con una persona','humano',1)]});return {estado:e,respuestas:out};}
/* Escribió algo y no se parece a ningún trabajo apuntado. Se le pide un nombre corto y se conserva lo que sí se reconoció */
if(e.texto&&!mensaje.slot&&e.pregunta!=='equipo'){e.literal=true;e.pregunta='nombre';
di(lleno?'pregunta':'no_entiendo',(lleno?'No tengo apuntado ningún trabajo parecido':'No he reconocido ningún trabajo en lo que has escrito')+(s.equipo?' en '+s.equipo:'')+'. ¿Cómo lo llamarías, en pocas palabras? '+(s.equipo?'También puedes elegir uno de los habituales.':'Si lo prefieres, dime de qué equipo eres y te enseño los habituales.'),
{slot:'nombre',opciones:s.equipo?A.opciones('trabajo',e,D,TD).slice(0,-1):A.opciones('equipo',e,D,TD)});return {estado:e,respuestas:out};}
if(!s.equipo){pregunta('equipo');return {estado:e,respuestas:out};}
pregunta('trabajo',s.dolor?'¿En cuál de estos trabajos te pasa?':'Estos son trabajos habituales de '+s.equipo+'. ¿Cuál es el tuyo?');return {estado:e,respuestas:out};}
/* Trabajo conocido. Falta saber qué le ayudaría */
if(t){s.equipo=t.eq;
if(!s.verbo){if(s.dolor)s.verbo=A.verboDe(s.dolor,D);else if(t.verbos.length===1)s.verbo=t.verbos[0];
else{var tipos={};t.verbos.forEach(function(x){tipos[D.resultados[t.id+'-'+x].tipo]=1;});e.pregunta='verbo';
di('pregunta',Object.keys(tipos).length>1?'Para este trabajo hay dos caminos. ¿Quieres quitarte el borrador de encima, o prefieres que te ayude a hacerlo mejor?':'¿Qué te ayudaría más en este trabajo?',
{slot:'verbo',opciones:t.verbos.map(function(x){return A.op(D.verbos.filter(function(y){return y.v===x;})[0].quiero,'verbo',x);})});return {estado:e,respuestas:out};}}}
/* Trabajo nuevo. Se pregunta solo lo que falta */
else{var falta=['equipo','dolor','termina','dato','veces'].filter(function(k){return s[k]===null;})[0];
if(falta){if(!lleno&&e.fallos>=2){e.fallos=0;pregunta(falta,'No te he entendido. Elige una de estas opciones.','no_entiendo');}else pregunta(falta);return {estado:e,respuestas:out};}
s.verbo=A.verboDe(s.dolor,D);}
e.listo=true;e.pregunta=null;var fin=A.responder(e,D,TD);
di('final','Esto es lo que te propongo para «'+fin.res.trabajo+'».',{datos:fin});
if(fin.res.dato==='cliente_personal')di('humano','Este trabajo toca datos personales. No los pegues en ningún portal. Antes de seguir, habla con quien dirige el programa.');
return {estado:e,respuestas:out};};
/* Una conversación entera, para las pruebas. */
A.conversar=function(mensajes,D,TD){var r=A.paso(A.nuevo(),null,D,TD),todo=[r.respuestas];mensajes.forEach(function(m){r=A.paso(r.estado,m,D,TD);todo.push(r.respuestas);});return {estado:r.estado,turnos:todo};};

/* Las fichas, guardadas en el navegador. Se limpian al leer y al escribir, y tienen tope. */
A.CLAVE='circuito-asistente-v1';A.TOPE=60;
A.VALORES={entrada:['queja','trabajo','libre'],tipo:['automatiza','aumenta'],dato:['publico','interno','cliente','cliente_personal'],
salida:['receta_lista','en_piloto','sin_receta','parado_por_dato','no_entendido'],utilidad:['sirve','no_sirve']};
A.limpiaFicha=function(f,equipos){if(!f||typeof f!=='object'||Array.isArray(f))return null;var de=function(k){return A.VALORES[k].indexOf(f[k])>=0?f[k]:null;};
if(A.VALORES.salida.indexOf(f.salida)<0)return null;
return {equipo:equipos.indexOf(f.equipo)>=0?f.equipo:null,entrada:de('entrada')||'libre',trabajo:String(f.trabajo===null||f.trabajo===undefined?'':f.trabajo).slice(0,90),tipo:de('tipo'),dato:de('dato'),salida:f.salida,
recetas:(Array.isArray(f.recetas)?f.recetas:[]).filter(function(x){return /^R\d{1,3}$/.test(x);}).slice(0,6),utilidad:de('utilidad'),
cuando:typeof f.cuando==='number'&&isFinite(f.cuando)?f.cuando:0};};
A.limpiaCola=function(x,equipos){if(!x||typeof x!=='object'||x.v!==1||!Array.isArray(x.fichas))return [];
return x.fichas.map(function(f){return A.limpiaFicha(f,equipos);}).filter(Boolean).slice(0,A.TOPE);};
A.resumenCola=function(fichas){var n=fichas.length,cuenta=function(f){return fichas.filter(f).length;};
return {n:n,aumenta:cuenta(function(f){return f.tipo==='aumenta';}),sin_salida:cuenta(function(f){return f.salida!=='receta_lista'&&f.salida!=='en_piloto';}),
no_sirve:cuenta(function(f){return f.utilidad==='no_sirve';}),pct_aumenta:T.pct(cuenta(function(f){return f.tipo==='aumenta';}),n)};};
raiz.Asistente=A;
if(typeof module!=='undefined'&&module.exports)module.exports=A;
if(typeof document==='undefined')return;

/* ---- La pantalla ---- */
var D=raiz.ASISTENTE,TD=raiz.TALLER,EQUIPOS=raiz.EQUIPOS||(D?D.equipos:[]);
var esc=function(t){return String(t).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});};
function leer(){try{return A.limpiaCola(JSON.parse(localStorage.getItem(A.CLAVE)),EQUIPOS);}catch(e){return [];}}
function escribir(fichas){try{localStorage.setItem(A.CLAVE,JSON.stringify({v:1,fichas:fichas.slice(0,A.TOPE)}));return true;}catch(e){return false;}}
var SALIDA={receta_lista:['si','Hay receta para usar hoy'],en_piloto:['arreglar','Hay receta en piloto'],sin_receta:['espera','No hay receta'],parado_por_dato:['espera','Parado por el dato'],no_entendido:['no','No se entendió']};
var DATO={publico:'Público',interno:'Interno',cliente:'De cliente',cliente_personal:'De cliente, con datos personales'};
function etq(tipo,corta){return tipo==='automatiza'?'<span class="tipo auto"><i aria-hidden="true">↻</i>'+(corta?'Automatiza':'Lo hace por ti')+'</span>':'<span class="tipo aum"><i aria-hidden="true">↗</i>'+(corta?'Aumenta':'Lo haces mejor')+'</span>';}

/* La conversación, en la página del equipo */
var caja=document.getElementById('charla');
if(caja&&D&&TD){var lista=caja.querySelector('.mensajes'),campo=caja.querySelector('input'),estado=A.nuevo(),ultima=null;
var burbuja=function(clase,texto){var d=document.createElement('div');d.className='bur '+clase;d.textContent=texto;lista.appendChild(d);return d;};
var tarjeta=function(f){var r=f.res,d=document.createElement('div');d.className='res '+(r.tipo==='automatiza'?'auto':'aum');
var cadena=r.cadena.length?'<ol class="cadena">'+r.cadena.map(function(p){return '<li class="'+(p.tipo==='automatiza'?'auto':'aum')+'">'+etq(p.tipo,true)+'<b>'+esc(p.nombre)+'</b><code>'+esc(p.llamada)+'</code><small>La mantiene '+esc(p.mantiene)+'. '+esc(p.estado.charAt(0).toUpperCase()+p.estado.slice(1))+'.</small></li>';}).join('')+'</ol>':
'<div class="hueco"><b>No hay receta para esto todavía.</b><p>Tu petición no se pierde. Va en la ficha para el programa.</p></div>';
var notas=[];if(r.mezcla)notas.push('Una receta que automatiza prepara el material y las que aumentan trabajan sobre él.');if(f.vecino&&r.cadena.length)notas.push(f.vecino);
if(f.siguen&&f.siguen.length)notas.push('Cuando la tengas, otros equipos siguen con '+f.siguen.join(' o con ')+'.');if(r.falta&&r.falta.length)notas.push('Tienes que traer '+r.falta.join(' y ')+'.');
d.innerHTML='<div class="res-cab">'+etq(r.tipo)+'<b>'+esc(r.trabajo)+'</b></div>'+cadena+(notas.length?'<p class="nota">'+esc(notas.join(' '))+'</p>':'')+
(r.frase?'<div class="frase"><span>La frase para tu portal</span><p>'+esc(r.frase)+'</p></div>':'')+
'<div class="antes"><span>Antes de usarla</span>'+r.antes.map(function(a){return '<div class="'+(a[1]?'ok':'ko')+'"><i aria-hidden="true">'+(a[1]?'✓':'✕')+'</i><b>'+esc(a[0])+'</b><small>'+esc(a[2])+'</small></div>';}).join('')+'</div>'+
'<div class="cuatro"><div><span>Lo que sigue siendo tuyo</span><p>'+esc(r.tuyo||'Todo, hasta que haya receta.')+'</p></div><div><span>Cómo sabremos si funciona</span><p>'+esc(r.medida)+'</p></div>'+
'<div><span>Dónde puede correr</span><p>'+esc(r.entorno)+'.</p></div><div><span>Siguiente paso</span><p><b>'+esc(r.paso)+'</b></p><small>'+esc(r.motivo)+'</small></div></div>';
lista.appendChild(d);};
var ficha=function(f){var d=document.createElement('div');d.className='ficha-a';
d.innerHTML='<b>La ficha que recibe el programa</b><dl><dt>Equipo</dt><dd>'+esc(f.equipo||'Sin decir')+'</dd><dt>Entrada</dt><dd>'+esc(f.entrada)+'</dd><dt>Trabajo</dt><dd>'+esc(f.trabajo)+'</dd><dt>Tipo</dt><dd>'+(f.tipo?esc(f.tipo):'Sin decidir')+'</dd><dt>Dato</dt><dd>'+esc(f.dato?DATO[f.dato]:'Sin decir')+'</dd><dt>Salida</dt><dd>'+esc(SALIDA[f.salida][1])+'</dd></dl>'+
'<p class="nota">Sin tu nombre y sin el del cliente. Es lo que le dice al equipo experto qué necesitan los equipos.</p><div class="ops"><button type="button" data-hacer="enviar">Enviar la ficha al programa</button><button type="button" data-hacer="no">Esto no es lo que buscaba</button><button type="button" data-hacer="otra">Otra conversación</button></div><p class="nota hecho" role="status"></p>';
lista.appendChild(d);};
var pinta=function(respuestas){$apaga();respuestas.forEach(function(r){var b=burbuja('ella'+(r.tipo==='no_entiendo'?' duda':r.tipo==='humano'?' persona':''),r.texto);
if(r.opciones&&r.opciones.length){var ops=document.createElement('div');ops.className='ops';r.opciones.forEach(function(o){var bt=document.createElement('button');bt.type='button';bt.textContent=o.etiqueta;bt.dataset.op=JSON.stringify({slot:o.slot,valor:o.valor});ops.appendChild(bt);});b.appendChild(ops);}
if(r.datos&&r.datos.res)tarjeta(r.datos);if(r.datos&&r.datos.ficha){ultima=r.datos.ficha;ficha(ultima);}});
var tj=lista.querySelectorAll('.res');var ult=respuestas.some(function(r){return r.datos&&r.datos.res;})?tj[tj.length-1]:null;
lista.scrollTop=ult?ult.offsetTop-lista.offsetTop-44:lista.scrollHeight;};
var $apaga=function(){[].forEach.call(lista.querySelectorAll('button[data-op]'),function(b){b.disabled=true;});};
var manda=function(mensaje,eco){if(eco)burbuja('yo',eco);var r=A.paso(estado,mensaje,D,TD);estado=r.estado;pinta(r.respuestas);campo.focus({preventScroll:true});};
var empieza=function(){lista.innerHTML='';ultima=null;var r=A.paso(A.nuevo(),null,D,TD);estado=r.estado;pinta(r.respuestas);};
caja.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
if(b.dataset.op){manda(JSON.parse(b.dataset.op),b.textContent);return;}
if(b.dataset.ejemplo){manda({texto:b.dataset.ejemplo},b.dataset.ejemplo);return;}
if(!b.dataset.hacer)return;var hecho=b.parentNode.parentNode.querySelector('.hecho');
if(b.dataset.hacer==='otra'){empieza();return;}
if(!ultima)return;var f=JSON.parse(JSON.stringify(ultima));f.cuando=Date.now();f.utilidad=b.dataset.hacer==='no'?'no_sirve':'sirve';
var ok=escribir([f].concat(leer()));[].forEach.call(b.parentNode.querySelectorAll('button[data-hacer="enviar"],button[data-hacer="no"]'),function(x){x.disabled=true;});ultima=null;
hecho.innerHTML=(b.dataset.hacer==='no'?'Apuntado como que no te ha servido. Pide quince minutos con quien hace de embajador en tu equipo. ':'')+(ok?'La ficha ya está en la cola del programa, en este navegador. <a href="programa.html#demanda">Verla en la página del programa</a>':'No se ha podido guardar en este navegador.');});
caja.querySelector('form').addEventListener('submit',function(e){e.preventDefault();var t=campo.value.trim();if(!t)return;campo.value='';manda({texto:t},t);});
empieza();}

var kit=document.getElementById('kit-copia');
if(kit)kit.addEventListener('click',function(){var t=document.getElementById('kit').textContent,fin=function(ok){kit.textContent=ok?'Copiadas':'No se han podido copiar. Selecciona el texto.';};
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(function(){fin(true);},function(){fin(false);});else fin(false);});
/* La cola, en la página del programa */
var cola=document.getElementById('cola-viva');
if(cola){var pintaCola=function(){var fichas=leer(),r=A.resumenCola(fichas);
if(!fichas.length){cola.innerHTML='<p><b>Aquí todavía no hay fichas.</b> Esta demo no tiene servidor, así que cada ficha se queda en el navegador desde el que se envía. Si alguien envió una desde otro ordenador, la ve en el suyo y aquí no aparece.</p><p><a href="equipo.html#asistente">Habla con el asistente</a>, envía la ficha y vuelve. La verás llegar aquí. En un programa real las fichas irían a un registro común del portal.</p>';return;}
cola.innerHTML='<p><b>'+r.n+' '+(r.n===1?'ficha ha llegado':'fichas han llegado')+' desde el asistente en este navegador.</b> '+r.aumenta+' para hacer mejor un trabajo, '+r.sin_salida+' sin nada que usar todavía y '+r.no_sirve+' en que la respuesta no sirvió.</p>'+
'<div class="rueda"><table class="compacta"><thead><tr><th scope="col">Equipo</th><th scope="col">Trabajo, con sus palabras</th><th scope="col">Tipo</th><th scope="col">Dato</th><th scope="col">Con qué se encontró</th><th scope="col">Le sirvió</th></tr></thead><tbody>'+
fichas.map(function(f,i){return '<tr'+(i===0?' class="nueva"':'')+'><td><b>'+esc(f.equipo||'Sin decir')+'</b>'+(i===0?'<small>Recién llegada</small>':'')+'</td><td>'+esc(f.trabajo)+'<small>Entró como '+esc(f.entrada)+'</small></td><td>'+(f.tipo?etq(f.tipo,true):'')+'</td><td>'+esc(f.dato?DATO[f.dato]:'')+'</td><td><span class="chip '+SALIDA[f.salida][0]+'">'+esc(SALIDA[f.salida][1])+'</span>'+(f.recetas.length?'<small>'+esc(f.recetas.join(', '))+'</small>':'')+'</td><td>'+(f.utilidad==='no_sirve'?'No':f.utilidad==='sirve'?'Sí':'')+'</td></tr>';}).join('')+
'</tbody></table></div><p><button type="button" class="enlace" id="cola-vacia">Vaciar lo llegado en este navegador</button></p>';};
cola.addEventListener('click',function(e){if(e.target.id==='cola-vacia'){try{localStorage.removeItem(A.CLAVE);}catch(err){/* nada que vaciar */}pintaCola();}});
pintaCola();}
})(typeof window!=='undefined'?window:globalThis);
