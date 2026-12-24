// Tablero de la página (2026-12-22): agentes en vivo, horario, tareas y embudo. Todo sale de datos/.
(()=>{
const DIA=864e5,HORA=36e5;
const AG={
 cazador:{ic:"🔎",n:"Cazador",hace:"Busca lo más vendido de MercadoLibre y dónde conseguirlo más barato",dias:[[0,30],[3,30],[6,30],[9,30],[12,30],[15,30],[18,30],[21,30]],cada:"cada 3 horas",mac:true},
 buscador:{ic:"📦",n:"Buscador de proveedores",hace:"Encuentra quién lo vende barato y de buena calidad",dias:[[11,9],[19,9]],cada:"11:00 y 19:00",mac:true},
 analista:{ic:"⭐",n:"Analista",hace:"Lee reseñas y anuncios de la competencia",dias:[[14,12],[22,12]],cada:"14:00 y 22:00",mac:true},
 juez:{ic:"⚖️",n:"Juez",hace:"Hace la cuenta y aprueba o descarta",utc:[0,4,8,12,16,20].map(h=>[h,28]),cada:"cada 4 horas"},
 escuela:{ic:"🎓",n:"Escuela",hace:"Aprende algo nuevo cada día y se lo enseña al equipo",utc:[[4,28]],cada:"1 vez al día"}};
const TU={ic:"🙋",n:"Tú"};
// Hora de Chile, aunque el teléfono esté en otra zona
const offset=()=>{const p=Object.fromEntries(new Intl.DateTimeFormat("en-US",{timeZone:"America/Santiago",hourCycle:"h23",year:"numeric",month:"numeric",day:"numeric",hour:"numeric",minute:"numeric"}).formatToParts(new Date()).map(x=>[x.type,+x.value]));return Math.round((Date.UTC(p.year,p.month-1,p.day,p.hour,p.minute)-Math.floor(Date.now()/6e4)*6e4)/6e4)*6e4};
const OFF=offset();
const inicioDia=t=>Math.floor((t+OFF)/DIA)*DIA-OFF;
const chile=(f,h)=>Date.parse(f+"T"+(h||"12:00").padStart(5,"0")+":00Z")-OFF;
const hhmm=t=>new Date(t).toLocaleTimeString("es-CL",{timeZone:"America/Santiago",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});
const fdia=t=>new Date(t).toLocaleDateString("es-CL",{timeZone:"America/Santiago",day:"numeric",month:"short"});
const cuando=t=>{const d=Math.round((inicioDia(Date.now())-inicioDia(t))/DIA);return d==0?"hoy "+hhmm(t):d==1?"ayer "+hhmm(t):fdia(t)};
const dura=ms=>{const m=Math.max(1,Math.round(ms/6e4));return m<60?m+" min":m<1440?Math.floor(m/60)+" h"+(m%60?" "+m%60+" min":""):Math.round(m/1440)+" días"};
const corto=(s,n)=>{s=String(s||"");return s.length>n?s.slice(0,n).replace(/\s+\S*$/,"")+"…":s};
const horarios=(a,d0)=>(a.dias?a.dias.map(([h,m])=>d0+h*HORA+m*6e4):a.utc.map(([h,m])=>{let t=Math.floor(d0/DIA)*DIA+h*HORA+m*6e4;return t<d0?t+DIA:t})).sort((x,y)=>x-y);

let D={},filtro="todos";
async function cargar(){
 const L=[["ca","caza.json",{rondas:[],candidatos:[]}],["pr","proveedores_global.json",{lecturas:[]}],["re","registro.json",{turnos:[]}],["es","escuela.json",{clases:[],temas:[]}],["an","analisis.json",{productos:[]}],["ga","ganadores.json",{productos:[]}],["fi","fichas.json",{fichas:[]}],["mi","en_la_mira.json",{productos:[]}],["ep","en_espera.json",{productos:[]}],["pi","pistas.json",{pistas:[]}],["pm","piso_ml.json",{productos:[]}],["ba","bases.json",{bloques:[]}],["sa","salud.json",null],["cs","causas.json",null],["ml","ml_resumen.json",null],["ar","al_reves.json",{medidos:[]}],["pl","planes.json",{planes:[]}]];
 const v=await Promise.all(L.map(x=>j(x[1],x[2])));L.forEach((x,i)=>D[x[0]]=v[i]);await vivos();
}
async function vivos(){const k=Object.keys(AG),v=await Promise.all(k.map(a=>j("en_vivo/"+a+".json",null)));D.vivo=Object.fromEntries(k.map((a,i)=>[a,v[i]]))}

function corridas(k){
 const L=((D.vivo[k]||{}).corridas||[]).map(c=>({t:Date.parse(c.inicio),curso:!c.fin&&Date.now()-Date.parse(c.inicio)<3*HORA,r:c.fin?c.resumen:"No avisó cómo terminó. Lo último: "+(((c.pasos||[]).slice(-1)[0]||{}).que||"")}));
 const mas=k=="cazador"?(D.ca.rondas||[]).map(r=>({t:chile(r.fecha,r.hora),r:r.resumen})):k=="juez"?(D.re.turnos||[]).map(r=>({t:Date.parse(r.inicio),r:r.resumen})):k=="escuela"?(D.es.clases||[]).map(c=>({t:chile(c.fecha,"01:30"),r:"Clase: "+c.tema,aprox:true})):k=="buscador"?(D.pr.lecturas||[]).map(l=>({t:chile(l.fecha,"11:09"),r:l.ganador+": "+(l.resumen||l.nota||""),aprox:true})):(D.an.productos||[]).map(p=>({t:chile(p.fecha,"14:12"),r:p.nombre+": "+(p.resumen||""),aprox:true}));
 // Si la misma ronda ya está en el aviso en vivo, se deja una sola
 mas.filter(m=>m.t&&!L.some(l=>m.aprox?inicioDia(l.t)==inicioDia(m.t):Math.abs(l.t-m.t)<1.4*HORA)).forEach(m=>L.push(m));
 return L.filter(x=>x.t).sort((a,b)=>a.t-b.t)}
function estadoDe(k){
 const a=AG[k],now=Date.now(),d0=inicioDia(now),H=[...horarios(a,d0-DIA),...horarios(a,d0),...horarios(a,d0+DIA)];
 const prox=H.find(t=>t>now),ant=H.filter(t=>t<=now).pop(),todas=corridas(k),C=todas.filter(c=>!c.curso),u=C[C.length-1],v=D.vivo[k]||{};
 const trabaja=v.estado=="trabajando"&&now-Date.parse(v.actualizado)<2.5*HORA;
 let cls="listo",txt="✓ Al día";
 if(trabaja){cls="activo";txt="● Trabajando ahora"}
 else if(!u||(u.t<ant-20*6e4&&now-ant>1.5*HORA)){cls="tarde";txt="! Atrasado"}
 else if(u.t<ant-20*6e4){cls="turno";txt="◔ Le toca ahora"}
 return {a,prox,u,v,trabaja,cls,txt,C}}

function tareas(){
 const T=[],hoy=new Date(Date.now()+OFF).toISOString().slice(0,10),add=(col,q,t,s,o)=>T.push({col,q,t,s:s||"",...o});
 (D.mi.productos||[]).forEach(p=>(p.tareas||[]).forEach(x=>add(x.estado=="pendiente"?"hacer":"hecho",x.quien,x.que,p.nombre+(x.resultado?" · "+x.resultado:""),{pri:1,t0:x.fecha?chile(x.fecha):0})));
 (D.ga.productos||[]).forEach(p=>{if(p.estado=="busca_proveedor")add("hacer","buscador","Buscar proveedor de "+p.nombre,p.id,{pri:1});if(p.estado=="falta")add("hacer","juez","Cerrar la ficha de "+p.nombre,p.id,{pri:1})});
 (D.pi.pistas||[]).filter(p=>(p.estado||"pendiente")=="pendiente").forEach(p=>add("hacer","cazador","Buscar: "+p.buscar,"Pista que dejó otro agente",{pri:2}));
 (D.pm.productos||[]).filter(p=>p.estado=="abierto").forEach(p=>add("hacer","cazador","Buscar a quién comprarle: "+corto(p.titulo,60),`+${p.vendidos} vendidos a ${clp(p.precio)} · sirve si cuesta hasta ${clp(p.costo_max)}`,{pri:3,url:p.url||(p.id?"https://www.mercadolibre.cl/p/"+p.id:"")}));
 ((D.ml||{}).pendientes||[]).forEach(p=>add("hacer","cazador",(p.estado=="afuera"?"Buscar en AliExpress y Alibaba: ":p.estado=="pista"?"Comparar con el proveedor: ":p.estado=="duda"?"Comparar los detalles con el más barato: ":"Ver a cuánto se vende de verdad: ")+corto(p.t,60),`+${(p.v||0).toLocaleString("es-CL")} vendidos en MercadoLibre · en la lista a ${clp(p.p)}`,{pri:2,url:p.url}));
 (D.ep.productos||[]).filter(p=>p.estado=="esperando").forEach(p=>add(p.revisar<=hoy?"hacer":"espera","cazador","Revisar de nuevo: "+p.nombre,p.motivo,{pri:2,fecha:p.revisar}));
 const tm=D.es.temas||[];if(tm.length)add(D.es.ultima_fecha==hoy?"espera":"hacer","escuela","Próxima clase: "+tm[(D.es.clases||[]).length%tm.length],"",{pri:2,fecha:new Date(Date.parse(hoy)+DIA).toISOString().slice(0,10)});
 const desde=Date.now()-2*DIA;
 Object.keys(AG).forEach(k=>corridas(k).filter(c=>c.t>desde&&!c.curso).forEach(c=>add("hecho",k,corto(c.r||"Terminó su ronda",150),c.aprox?fdia(c.t):cuando(c.t),{t0:c.t})));
 (D.ba.bloques||[]).flatMap(b=>b.pasos.filter(p=>p.quien=="dueño"&&p.estado=="pendiente").map(p=>({b,p}))).slice(0,5).forEach(({b,p})=>add("hacer","tu",p.paso,"Sin apuro"+(p.tiempo?" · "+p.tiempo:""),{pri:9,url:"bases.html?f="+b.guia}));
 return T}

function tarjeta(x){const a=AG[x.q]||TU,dias=x.fecha?Math.ceil((Date.parse(x.fecha)-Date.parse(new Date(Date.now()+OFF).toISOString().slice(0,10)))/DIA):null;
 return `<div class="tk"><div class="tkq"><span aria-hidden="true">${a.ic}</span> ${a.n}${x.col=="espera"&&dias!=null?`<em>${dias==1?"mañana":"en "+dias+" días"}</em>`:""}</div><div class="tkt">${esc(x.t)}</div>${x.s?`<div class="tks">${esc(corto(x.s,130))}</div>`:""}${x.url?`<a class="tks" href="${esc(x.url)}" ${/^http/.test(x.url)?'target="_blank" rel="noopener"':""}>${x.q=="tu"?"Abrir la guía":"Ver el producto"}</a>`:""}</div>`}
function pintarTareas(){
 const T=tareas(),q=T.filter(x=>filtro=="todos"?x.q!="tu":x.q==filtro);
 $("chips").innerHTML=[["todos","Todo el equipo"],...Object.entries(AG).map(([k,a])=>[k,a.ic+" "+a.n]),["tu",TU.ic+" Tú"]].map(([k,n])=>`<button aria-pressed="${filtro==k}" data-f="${k}">${n} <b>${T.filter(x=>x.col=="hacer"&&(k=="todos"?x.q!="tu":x.q==k)).length}</b></button>`).join("");
 const col=(c,t,s,ord)=>{const L=q.filter(x=>x.col==c).sort(ord),v=L.slice(0,7),m=L.slice(7);return `<section class="col ${c}"><h3>${t} <b>${L.length}</b></h3><p class="sub">${s}</p>${v.map(tarjeta).join("")||`<div class="vacio">Nada aquí por ahora.</div>`}${m.length?`<details><summary>Ver ${m.length} más</summary>${m.map(tarjeta).join("")}</details>`:""}</section>`};
 $("kanban").innerHTML=col("hacer","Por hacer",filtro=="tu"?"Tus próximos pasos, sin apuro":"Lo toman en sus próximos turnos, de arriba hacia abajo",(a,b)=>a.pri-b.pri)+col("espera","Esperando una fecha","Todavía es muy pronto para saber si se venden",(a,b)=>String(a.fecha).localeCompare(String(b.fecha)))+col("hecho","Hecho","Últimos 2 días",(a,b)=>b.t0-a.t0)}
document.addEventListener("click",e=>{const b=e.target.closest("[data-f]");if(b){filtro=b.dataset.f;pintarTareas()}
 const v=e.target.closest("[data-ver]");if(v){filtro=v.dataset.ver;pintarTareas();location.hash="tareas"}});

function pintarHoy(){
 const E=Object.fromEntries(Object.keys(AG).map(k=>[k,estadoDe(k)])),T=tareas(),now=Date.now(),d0=inicioDia(now);
 const act=Object.values(E).filter(e=>e.trabaja),tar=Object.values(E).filter(e=>e.cls=="tarde"),px=Object.values(E).sort((a,b)=>a.prox-b.prox)[0];
 const P=D.mi.productos||[],L=(D.fi.fichas||[]).filter(f=>f.veredicto=="LISTO").length+((D.pl||{}).planes||[]).filter(p=>p.estado=="listo").length,sem=(D.ca.rondas||[]).filter(r=>chile(r.fecha,r.hora)>now-7*DIA);
 $("resumen").className="hero "+(tar.length?"tarde":act.length?"activo":"listo");
 $("resumen").innerHTML=`<b>${tar.length?`${tar.map(e=>e.a.n).join(" y ")}: atrasado${tar.length>1?"s":""}`:act.length?`${act.map(e=>e.a.n).join(" y ")} trabajando ahora`:"El equipo está al día"}</b><span>${tar.length?(tar.some(e=>e.a.mac)?"Suele pasar cuando el Mac está apagado o dormido. Al prenderlo sigue solo.":"El próximo turno lo recupera."):act.length?esc(act[0].v.haciendo):`El próximo en trabajar es ${px.a.n}, en ${dura(px.prox-now)}.`}</span>`;
 $("kpis").innerHTML=[D.ml?["Más vendidos de MercadoLibre","guardados para revisar",D.ml.productos_guardados,"productos"]:["Anuncios revisados","esta semana",sem.reduce((s,r)=>s+(+r.leidos||0),0).toLocaleString("es-CL"),"productos"],["Planes en preparación","se completan solos",((D.pl||{}).planes||[]).filter(p=>p.estado=="falta_precio"||p.estado=="en_revision").length,"productos"],["Listos para decidir",L?"míralos en Productos":"ninguno todavía",L,"productos"],["Tareas del equipo","por hacer",T.filter(x=>x.col=="hacer"&&x.q!="tu").length,"tareas"]].map(([a,b,n,h])=>`<a class="kpi" href="#${h}"><span>${a}</span><b>${n}</b><span>${b}</span></a>`).join("");
 $("agentes").innerHTML=Object.entries(E).map(([k,e])=>{const m=T.filter(x=>x.q==k&&x.col=="hacer").sort((a,b)=>a.pri-b.pri),fijo={cazador:"Buscar lo más vendido en MercadoLibre",buscador:"Esperar el próximo producto aprobado",analista:"Esperar el próximo producto",juez:"Revisar lo que traiga el Cazador",escuela:"La clase de mañana"}[k],esp=T.find(x=>x.q==k&&x.col=="espera");
  return `<article class="ag ${e.cls}"><header><span class="ic" aria-hidden="true">${e.a.ic}</span><div><b>${e.a.n}</b><span class="sub">${e.a.hace}</span></div></header><div class="est ${e.cls}">${e.txt}</div>
  <dl>${e.trabaja?`<dt>Ahora</dt><dd>${esc(e.v.haciendo)}</dd>`:""}<dt>Tarea asignada</dt><dd>${esc(corto(m[0]?m[0].t:k=="escuela"&&esp?esp.t:fijo,120))}${m.length>1?` <button class="lk" data-ver="${k}">y ${m.length-1} más</button>`:""}</dd>
  <dt>Lo último${e.u?` · ${e.u.aprox?fdia(e.u.t):cuando(e.u.t)}`:""}</dt><dd>${esc(corto(e.u&&e.u.r||"Sin registro todavía",130))}</dd></dl>
  <footer>Próxima vez: <b>${hhmm(e.prox)}</b> (en ${dura(e.prox-now)}) · ${e.a.cada}</footer></article>`}).join("");
 // Horario de hoy
 const pct=t=>((t-d0)/DIA*100).toFixed(2);
 $("horario").innerHTML=`<div class="hz"><div class="hn"></div><div class="hl eje">${[0,6,12,18].map(h=>`<span style="left:${h/24*100}%">${h}:00</span>`).join("")}</div></div>`+Object.entries(E).map(([k,e])=>{const hechas=e.C.filter(c=>c.t>=d0),H=horarios(e.a,d0);
  return `<div class="hz"><div class="hn"><span aria-hidden="true">${e.a.ic}</span> ${e.a.n.split(" ")[0]}</div><div class="hl"><i class="ahora" style="left:${pct(now)}%"></i>${H.filter(t=>t>now).map(t=>`<button class="pt fut" style="left:${pct(t)}%" data-tip="${e.a.n} · ${hhmm(t)} · le toca trabajar" aria-label="${e.a.n}, ${hhmm(t)}, le toca"></button>`).join("")}${hechas.map(c=>`<button class="pt ok" style="left:${pct(c.t)}%" data-tip="${esc(e.a.n+" · "+(c.aprox?"hoy":hhmm(c.t))+" · "+corto(c.r||"ronda hecha",140))}" aria-label="${e.a.n}, ${hhmm(c.t)}, hecho"></button>`).join("")}</div></div>`}).join("");
 // Anuncios revisados por día
 const dias=[...Array(12)].map((_,i)=>d0-(11-i)*DIA+HORA*12),val=dias.map(t=>(D.ca.rondas||[]).filter(r=>inicioDia(chile(r.fecha,r.hora))==inicioDia(t)).reduce((s,r)=>s+(+r.leidos||0),0)),mx=Math.max(...val,1);
 $("barras").innerHTML=`<div class="bars">${val.map((v,i)=>`<button class="bc" data-tip="${fdia(dias[i])}: ${v.toLocaleString("es-CL")} anuncios" aria-label="${fdia(dias[i])}, ${v} anuncios"><span class="bv">${v==mx||i==11?v.toLocaleString("es-CL"):""}</span><i style="height:${Math.max(v/mx*110,v?3:0)}px"></i><span class="bd">${i==11?"hoy":i%2?fdia(dias[i]).split(/[ -]/)[0]:""}</span></button>`).join("")}</div>`;
 // Novedades
 const N=Object.entries(E).flatMap(([k,e])=>e.C.slice(-6).map(c=>({k,...c}))).sort((a,b)=>b.t-a.t).slice(0,8);
 $("novedades").innerHTML=N.map(c=>`<li><span class="ic s" aria-hidden="true">${AG[c.k].ic}</span><div><b>${AG[c.k].n}</b> <span class="sub">${c.aprox?fdia(c.t):cuando(c.t)}</span><br>${esc(corto(c.r||"Terminó su ronda",190))}</div></li>`).join("");
}
function pintarProductos(){
 const an=(D.ca.rondas||[]).reduce((s,r)=>s+(+r.leidos||0),0),F=D.fi.fichas||[];
 $("camino").innerHTML=[["🔎",an.toLocaleString("es-CL"),"anuncios mirados"],["🧐",(D.ga.productos||[]).length,"productos estudiados"],["🧮",F.length,"con todas las cuentas"],["✅",F.filter(f=>f.veredicto=="LISTO").length,"listos para decidir"]].map(([i,n,t])=>`<div class="paso"><span aria-hidden="true">${i}</span><b>${n}</b><span class="sub">${t}</span></div>`).join('<div class="fl" aria-hidden="true">→</div>');
 // MercadoLibre (canal principal): embudo y los últimos revisados, con barras de precio contra costo
 const M=D.ml;
 if(M&&$("mlcamino")){
  $("mlcamino").innerHTML=[["🗂️",M.categorias_leidas,"categorías leídas"],["🛒",M.productos_guardados,"más vendidos guardados"],["🔍",M.piso_confirmado??M.con_piso,"con el precio comparado contra el mismo producto"],["✅",M.a_la_mira,"pasan la cuenta"]].map(([i,n,t])=>`<div class="paso"><span aria-hidden="true">${i}</span><b>${n}</b><span class="sub">${t}</span></div>`).join('<div class="fl" aria-hidden="true">→</div>');
  const num=v=>typeof v=="number"&&isFinite(v);
  const fila=(n,v,mx,c)=>!num(v)?"":`<div class="hb ${c||""}"><span>${n}</span><div><i style="width:${Math.min(100,Math.max(v,0)/mx*100)}%"></i></div><b>${clp(v)}</b></div>`;
  // "costo" = proveedor revisado con el MISMO producto; "pista" = proveedor sin revisar (barra rayada); "duda" = el barato puede ser otro producto
  const uno=p=>{const pc=(p.pista||{}).c,mx=Math.max(p.lista||0,p.piso||0,p.costo||0,num(pc)?pc:0,1),duda=p.igual=="duda",veces=p.por>1&&num(p.rival_p)?` (${p.por} × ${clp(p.rival_p)})`:"";
   const comp=p.rival?`<p class="sub cmp">${duda?"❓ Parecido, sin confirmar que sea el mismo":p.igual=="si"?"✔ Comparado con el mismo producto":p.igual=="mejor"?"✔ Comparado con uno más grande o más completo que cuesta menos":"Comparado con"}: «${esc(corto(p.rival,72))}»${veces}</p>`:"";
   const dist=p.distinto&&p.distinto.nota?`<p class="sub cmp">✖ Había uno más barato${num(p.distinto.p)?" ("+clp(p.distinto.p)+")":""}, pero es otro producto: ${esc(p.distinto.nota)}</p>`:"";
   const techo=!num(p.techo)?"":p.techo<100?`<p class="sub cmp"><b>A ese precio no queda margen para ningún costo.</b></p>`:fila(duda?"Costo máximo si es el mismo":"Podría costarnos hasta",p.techo,mx,"gana");
   return `<div class="mlp"><div class="row" style="justify-content:space-between"><b>${esc(corto(p.t,64))}</b><span class="sub">+${(p.v||0).toLocaleString("es-CL")} vendidos</span></div>${fila("Precio del más vendido",p.lista,mx)}${fila(duda?"Parecido más barato":p.igual=="si"?"El mismo, más barato":p.igual=="mejor"?"Uno mejor, más barato":"El más barato que vende",p.piso,mx,duda?"duda":"")}${techo}${fila("Cuesta conseguirlo",p.costo,mx,"cuesta")}${fila("Proveedor sin revisar",pc,mx,"duda")}${comp}${dist}<p class="sub">${esc(String(p.por_que||"").replace(/^./,c=>c.toUpperCase()))}. ${link(p.url)}</p></div>`};
  // Freno de MercadoLibre (ml_caza.py bloqueo): pausa por una verificación y la semana a la mitad que le sigue. Se calcula con el reloj de quien
  // mira la página, a partir de la última pausa guardada, para que no quede pegado si el resumen es de hace unas horas.
  const fr=M.freno||{},ul=fr.ultima,hCh=x=>chile(String(x).slice(0,10),String(x).slice(11,16)),tH=ul?hCh(ul.hasta):0,tD=ul?hCh(ul.desde):0,enPausa=!!ul&&Date.now()<tH,finLento=ul?inicioDia(tH)+(fr.lento_dias||7)*DIA:0,lento=!!ul&&!enPausa&&Date.now()<finLento,nor=fr.normal||M.tope_dia||{};
  const U=M.ultimos||[],u=M.uso_hoy||{},t=lento?{paginas:Math.floor((nor.paginas||0)/2),busquedas:Math.floor((nor.busquedas||0)/2)}:nor,ab=(u.paginas||0)+(u.busquedas||0),tp=(t.paginas||0)+(t.busquedas||0),sobra=Math.max(0,(u.paginas||0)-(t.paginas||0))+Math.max(0,(u.busquedas||0)-(t.busquedas||0));
  const fa=M.freno_ali||{},ua=fa.ultima,aH=ua?hCh(ua.hasta):0,aD=ua?hCh(ua.desde):0,aliPausa=!!ua&&Date.now()<aH,aliFin=ua?inicioDia(aH)+(fa.lento_dias||7)*DIA:0,aliLento=!!ua&&!aliPausa&&Date.now()<aliFin;
  const pausaAli=aliPausa?`<div class="card" style="border-color:var(--warn)"><b class="warn">⏸ AliExpress en pausa hasta el ${fdia(aH)} a las ${hhmm(aH)}.</b> También pidió una verificación (${cuando(aD)}). El equipo no lo abre hasta esa hora y después va una semana a la mitad. Mientras tanto no se miran precios ahí.</div>`:aliLento?`<p class="sub">AliExpress va a la mitad del ritmo hasta el ${fdia(aliFin-DIA)}: pidió una verificación el ${fdia(aD)}.</p>`:"";
  const pausa=enPausa?`<div class="card" style="border-color:var(--warn)"><b class="warn">⏸ MercadoLibre en pausa hasta el ${fdia(tH)} a las ${hhmm(tH)}.</b> MercadoLibre le pidió al equipo una verificación (${cuando(tD)}), la que muestra cuando sospecha de un robot. Nadie la resuelve: el equipo dejó de abrirlo por ${ul.horas||24} horas y después vuelve a la mitad del ritmo por una semana. Mientras tanto sigue ${aliPausa?"con tiendas y anuncios":"mirando afuera: AliExpress, tiendas y anuncios"}.</div>`:"";
  const pg=ab==1?"1 página":ab+" páginas",usoTxt=enPausa?`Hoy el equipo abrió ${pg} de MercadoLibre antes de la pausa`:lento?`Hoy el equipo abrió ${pg} de MercadoLibre (hasta el ${fdia(finLento-DIA)} el tope es ${tp} al día, la mitad, porque pidió una verificación el ${fdia(tD)})`:`Hoy el equipo abrió ${pg} de MercadoLibre${sobra?` (el tope es ${tp} al día: se pasó por ${sobra} y la herramienta ya no entrega más por hoy)`:` (se pone un tope de ${tp} al día para mirar como una persona)`}`;
  const espera=[[M.en_duda,"comparaciones en duda (falta abrir las dos fichas)"],[M.para_buscar_afuera,"para buscar afuera"],[M.fuera_por_palabra,"quedaron fuera por marca o por no estar permitidos"]].filter(x=>x[0]>0).map(x=>`<b>${x[0]}</b> ${x[1]}`).join(" · ");
  // lo que los cazadores leen antes que el resto (ml_caza.py primero): cuántas categorías, las 3 más grandes y el motivo
  const px=M.proximo,prox=px&&px.n?`<p class="sub cmp">🎯 <b>Lo próximo que miran los cazadores:</b> ${px.n} categorías marcadas para leer primero (${(px.cuales||[]).map(esc).join(" · ")}${px.n>3?" y más":""}). Motivo: ${esc(px.por||"")}.</p>`:"";
  // Con qué eligen los cazadores (ml_caza.py criterios) y qué tan lejos quedó cada categoría medida (ml_caza.py mapa):
  // "veces" = costo de afuera ÷ lo que la cuenta aguanta (1 o menos pasa). Barra rayada = vistazo (cuesta eso o más).
  const CR=M.criterios||[],MP=M.mapa||{},CT=MP.cats||[],ES=MP.estados||{},TOPE=6,vx=v=>String(v).replace(".",",")+"×",EST={caliente:"🔥 caliente",tibia:"🌤️ tibia",fria:"❄️ fría: descansa","pocos datos":"… pocos datos"};
  const crit=CR.length?`<div class="card"><h3>Con qué eligen los cazadores</h3><p class="sub">Tus reglas de ganancia no cambiaron. Cambió a quién miran y en qué orden.</p><div class="crs">${CR.slice(0,4).map(c=>`<div class="cr"><span class="sub">${esc(c.que)}</span><b>${esc(c.valor)}</b><span class="sub">antes: ${esc(c.antes)}</span></div>`).join("")}</div>${CR.length>4?`<details><summary>Ver los ${CR.length} criterios y el porqué de cada uno</summary><ul class="crl">${CR.map(c=>`<li><b>${esc(c.que)}:</b> ${esc(c.valor)} <span class="sub">(antes: ${esc(c.antes)})</span><br><span class="sub">${esc(c.por)}</span></li>`).join("")}</ul></details>`:""}</div>`:"";
  const fmp=c=>{const vis=c.clase=="parecido",falta=vis&&!!c.falta,tip=`${c.n} · ${c.medidos} producto${c.medidos==1?"":"s"} medido${c.medidos==1?"":"s"} · el más cerca: ${corto(c.t,48)}, afuera cuesta ${clp(c.costo)}${vis?" o más (vistazo)":""} y la cuenta aguanta ${clp(c.tope)}${falta?". Todavía no se sabe si pasa: falta ver cuánto cuesta el mismo producto":""}`;
   return `<button class="hb mp${vis?" vis":c.veces<=1?" pasa":""}" data-tip="${esc(tip)}" aria-label="${esc(tip)}"><span>${esc(c.n.split(" > ").pop())}<em>${falta?"🔎 falta mirarlo":EST[c.estado]||esc(c.estado)}</em></span><div><i style="width:${Math.min(c.veces,TOPE)/TOPE*100}%"></i></div><b>${vis?"≥ ":""}${vx(c.veces)}</b></button>`};
  const mapa=CT.length?`<div class="card"><h3>Qué tan lejos queda cada categoría</h3><p class="sub">Cuántas veces cuesta afuera lo que la cuenta aguanta. La raya marca 1×: de ahí hacia la izquierda, pasa.</p>${CT.slice(0,8).map(fmp).join("")}${CT.length>8?`<details><summary>Ver ${CT.length-8} más</summary>${CT.slice(8).map(fmp).join("")}</details>`:""}<p class="sub">${MP.productos_medidos||0} productos medidos · ${(ES.caliente||0)+(ES.tibia||0)} categorías cerca de pasar · ${ES.fria||0} frías (${MP.duermen||0} productos duermen 60 días). Barra rayada = vistazo rápido: cuesta eso o más. 🔎 = todavía no se sabe si pasa: falta ver cuánto cuesta el mismo producto. Toca una barra para ver el producto.</p></div>`:"";
  // Planes completos (plan.py) y tipos que cayeron en la cacería al revés
  const EP={listo:["✅ Listo para decidir","ok",0],en_revision:["🔍 El Juez lo está revisando","warn",1],falta_precio:["⏳ Falta su precio en MercadoLibre","warn",2],caido:["✖ Cayó","",3]},PL=(D.pl||{}).planes||[],li=(L,t="ul")=>`<${t} class="crl">${(L||[]).map(x=>`<li>${esc(x)}</li>`).join("")}</${t}>`;
  const plan=p=>{const e=EP[p.estado]||EP.falta_precio,c=p.cuenta||{},b=p.publicacion||{},k=p.compra,pr=p.proveedor||{};return `<details class="plan"><summary><img src="${esc(p.foto)}" alt="" loading="lazy" onerror="this.remove()"><span><b>${esc(p.nombre)}</b><em class="${e[1]}">${e[0]}</em><span>Pones <b>${clp(k.total)}</b> · vendes a <b>${clp(c.precio)}</b> · ganas <b>${clp(c.ganancia)}</b> por venta</span></span></summary>
   <p>${esc(p.por_que||"")}</p>
   ${p.piso?`<p>Precio en MercadoLibre: <b>${clp(p.piso.precio)}</b>, el más barato igual con ${p.piso.vendidos} vendidos (<a href="${esc(p.piso.url)}" target="_blank" rel="noopener">verlo</a>, ${esc(p.piso.f)}).</p>`:`<p class="warn">Los números usan el precio de otra tienda (<a href="${esc(p.pista.url)}" target="_blank" rel="noopener">${clp(p.pista.precio)}</a>). Si en MercadoLibre está bajo ${clp(p.pasa_desde)}, se descarta solo.</p>`}
   <h4>1. Qué comprar</h4><p>${k.piezas||k.unidades} unidades a ${clp(k.precio_unidad)} con IVA${k.pack?` para armar ${k.unidades} packs de ${k.pack}`:""}${k.despacho?`, más ${clp(k.despacho)} de despacho${k.despacho_estimado?" (estimado)":""}`:", despacho gratis"}. <a href="${esc(pr.url)}" target="_blank" rel="noopener">Ver en ${esc(pr.nombre)}</a></p><p class="sub">${esc([pr.contacto,pr.donde].filter(Boolean).join(" · "))}</p>
   <h4>2. Qué revisar antes de pagar</h4>${li(p.antes_de_pagar)}
   <h4>3. La publicación, lista para copiar</h4><p><b>${esc(b.titulo||"")}</b></p><p class="desc">${esc(b.descripcion||"")}</p><details><summary>Ficha, fotos y preguntas</summary>${li(Object.entries(b.ficha||{}).map(x=>x.join(": ")))}<p><b>Fotos que hay que sacar</b></p>${li(b.fotos,"ol")}<p><b>Preguntas que van a hacer</b></p>${li(b.preguntas)}</details>
   <h4>4. La plata</h4><ul class="crl"><li>Con <b>${c.recupera_con} ventas</b> recuperas lo que pusiste.</li><li>Si se venden ${k.pack?`los ${k.unidades} packs`:`las ${k.unidades}`}, la ganancia calculada es ${clp(c.si_vende_todo)}.</li><li>Si hay que bajar el precio y gastar más en publicidad, quedan ${clp(c.malo)} por venta.</li><li>Lo máximo que pierdes es ${clp(k.total)}, si no se vende ninguna.</li></ul>
   <h4>5. Cuándo parar</h4>${li(["Día 14 sin ventas: cambiar la portada y el orden de las fotos.",`Día 30 con menos de ${Math.ceil(k.unidades/3)} ventas: bajar el precio, nunca bajo ${clp(p.pasa_desde)}.`,"Día 60 con stock: venderlo al costo y no comprar más.",`Comprar otro paquete solo después de ${c.recupera_con} ventas y sin reclamos por fallas.`])}
   <h4>Riesgos y lo que no sabemos</h4>${li([...(p.riesgos||[]),...(p.sin_confirmar||[]).map(x=>"Sin confirmar: "+x)])}</details>`};
  const vv=PL.filter(p=>p.estado!="caido").sort((a,b)=>EP[a.estado][2]-EP[b.estado][2]||b.cuenta.ganancia-a.cuenta.ganancia),cp=PL.filter(p=>p.estado=="caido"),cae=AR=>AR.filter(x=>!x.vive),cc=cae((D.ar||{}).medidos||[]);
  const rev=PL.length||cc.length?`<div class="card" id="planes"><h3>📋 Planes para ponerle plata</h3><p class="sub">Cada plan dice qué comprar, a qué precio vender y cuándo parar. Decide solo con los que digan <b>Listo para decidir</b>. Las ganancias son cálculos, no promesas.</p>${vv.map(plan).join("")||`<p class="sub">Ninguno por ahora. El equipo sigue buscando.</p>`}${cc.length+cp.length?`<details><summary>Ver los ${cc.length+cp.length} que cayeron</summary><ul class="crl">${cp.map(p=>`<li><b>${esc(p.nombre)}:</b> ${esc(p.motivo||"")}</li>`).join("")}${cc.map(x=>`<li><b>${esc(x.n.slice(0,60))}:</b> en otra tienda ${clp(x.tienda)}, tendría que venderse a ${clp(x.pasa_desde)}</li>`).join("")}</ul></details>`:""}</div>`:"";
  $("mlcaza").innerHTML=`${rev}${pausa}${pausaAli}<div class="card"><p>${esc(M.nota||"")}</p>${prox}${espera?`<p class="sub">${espera}.</p>`:""}${U.slice(0,3).map(uno).join("")||`<p class="sub">Todavía sin productos revisados.</p>`}${U.length>3?`<details><summary>Ver ${U.length-3} más</summary>${U.slice(3).map(uno).join("")}</details>`:""}<p class="sub">${usoTxt}. Datos del ${esc(M.fecha)}.</p></div>${crit}${mapa}`}
 const c=((D.cs||{}).causas||[]).filter(x=>x.ganadores).sort((a,b)=>b.ganadores-a.ganadores),m=Math.max(...c.map(x=>x.ganadores),1);
 $("porque").innerHTML=c.map(x=>`<div class="hb"><span>${esc(x.causa)}</span><div><i style="width:${x.ganadores/m*100}%"></i></div><b>${x.ganadores}</b></div>`).join("")}
// Globo de ayuda
const tip=document.createElement("div");tip.id="tip";tip.setAttribute("role","status");document.body.append(tip);
const ver=e=>{const b=e.target.closest&&e.target.closest("[data-tip]");if(!b){tip.style.display="none";return}
 tip.textContent=b.dataset.tip;tip.style.display="block";const r=b.getBoundingClientRect(),w=tip.offsetWidth;tip.style.left=Math.min(Math.max(8,r.left+r.width/2-w/2),document.documentElement.clientWidth-w-8)+"px";const y=r.top-tip.offsetHeight-6;tip.style.top=(y<4?r.bottom+6:y)+"px"};
["mouseover","focusin","click"].forEach(x=>document.addEventListener(x,ver));addEventListener("scroll",()=>tip.style.display="none",{passive:true});

// Pestañas
const TABS=["hoy","tareas","productos","pasos","detalle"];
function tab(){const h=TABS.includes(location.hash.slice(1))?location.hash.slice(1):"hoy";TABS.forEach(t=>{$("t-"+t).hidden=t!=h});document.querySelectorAll("nav a").forEach(a=>a.setAttribute("aria-current",a.hash=="#"+h?"page":"false"));scrollTo(0,0)}
addEventListener("hashchange",tab);tab();
const pintar=()=>{pintarHoy();pintarTareas();$("act").textContent="Actualizado "+hhmm(Date.now())+" (hora de Chile)"};
cargar().then(()=>{pintar();pintarProductos()}).catch(e=>{$("resumen").innerHTML="<b>No se pudieron leer los datos</b><span>Recarga la página en un minuto.</span>";console.error(e)});
setInterval(()=>{if(!document.hidden)vivos().then(pintar)},6e4);
setInterval(()=>{if(!document.hidden)cargar().then(()=>{pintar();pintarProductos()})},6e5);
})();
