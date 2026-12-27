// Opciones de un aviso de AliExpress con el precio de CADA una (ronda MERCADOLIBRE de cazar.md, punto 7, desde 2026-12-24). Solo lee:
// hace clic en cada opción para ver su precio; no agrega nada al carro ni compra.
// Pégalo completo en la página de un aviso  https://es.aliexpress.com/item/<id>.html
// y en los siguientes avisos de la misma pestaña basta con:  await eval(sessionStorage.getItem('_o'))
// Devuelve: el título, una línea con vendidos, nota, valoraciones y envío, y una línea por opción:  "opción|precio|precio con IVA 19%|agotada"
// (si el aviso tiene dos grupos de opciones, por ejemplo cantidad × medida, salen todas las combinaciones, hasta 48).
// Para qué: el precio de la lista de búsqueda es el de la opción MÁS CHICA del aviso (1 bolsa, 12 colores, un accesorio). Aquí se ve cuánto
// cuesta la opción que trae lo mismo que el producto de MercadoLibre (o lo más cercano por debajo). Ejemplos reales del 2026-12-24:
// "bolsas al vacío" a $3.448 en la lista era 1 bolsa de 35x50; las 10 de 50x70 costaban $31.600. "Columpio sensorial" a $1.867 era un gancho.
// Lee los textos del código de la página (no lo dibujado): funciona aunque la pestaña esté en segundo plano. Los precios son sin IVA.
// Si AliExpress muestra una verificación devuelve una sola línea "VERIFICACION|…" con la orden que hay que correr (2026-12-24): nadie la resuelve.
// (Ese día un aviso «no mostró precio» y era esto: la página de verificación no trae ni título ni precio.)
var _o=async()=>{const ver=()=>/punish|_____tmd_____/.test(location.href)||!!document.querySelector('iframe[src*="punish"],iframe[src*="_____tmd_____"]')||/no eres un robot|desliza para verificar|arrastra el deslizador|deslice para verificar|slide to verify|tr[aá]fico inusual|unusual traffic/i.test(((document.body&&document.body.innerText)||'').slice(0,4000));
const AV='VERIFICACION|AliExpress pide una verificación (captcha, "no eres un robot" o deslizar). NO la resuelvas ni recargues la página. Corre:  python3 herramientas/ml_caza.py bloqueo "<qué salió y en qué página>" --sitio aliexpress   y no abras más AliExpress: queda en pausa para todos los agentes.';
let RAF='';try{const t=+localStorage.getItem('_ali_t')||0,sg=Math.round((Date.now()-t)/1000);localStorage.setItem('_ali_t',Date.now());if(t&&sg<20)RAF=' · OJO: leíste otra página de AliExpress hace '+sg+' s. No las abras en ráfaga: anota lo que viste antes de abrir la siguiente.';}catch(e){}
const T=e=>{const o=[],w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const s=n.textContent.trim();if(s&&n.parentElement&&!['SCRIPT','STYLE','NOSCRIPT'].includes(n.parentElement.tagName))o.push(s);}return o;};
const espera=ms=>new Promise(r=>setTimeout(r,ms)), num=s=>+String(s||'').replace(/[^\d]/g,'')||0;
for(let i=0;i<20&&!T(document.body).some(s=>/^\$\s?[\d.]+$/.test(s));i++){if(i>5&&ver())return [AV];await espera(500);}
if(!T(document.body).some(s=>/^\$\s?[\d.]+$/.test(s)))return [ver()?AV:'SIN PRECIO|'+((location.pathname.match(/\d+/)||[''])[0])+'|la página no mostró el aviso (¿retirado?, ¿no cargó?). No anotes nada de aquí ni insistas: si pasa en dos avisos seguidos, deja AliExpress por esta ronda y dilo en el resumen.'];
const cab=()=>{const all=T(document.body);let i=all.findIndex(s=>/vendido\(s\)/.test(s));if(i<0)i=Math.max(0,all.findIndex(s=>/^\$\s?[\d.]+$/.test(s))-1);
 const pr=all.slice(i,i+16).filter(s=>/^\$\s?[\d.]+$/.test(s)).map(num);return {precio:pr[0]||0,lista:pr[1]||0,all};};
const c0=cab(),A=c0.all,j=A.slice(0,400).join(' | ');
const grupos=[...document.querySelectorAll('[class*="sku-item--property"]')].map(g=>({nombre:(g.textContent.split(':')[0]||'').trim().slice(0,30),ops:[...g.querySelectorAll('[data-sku-col]')]})).filter(g=>g.ops.length);
const nom=o=>((o.querySelector('img')||{}).alt||o.title||o.textContent||'').trim().replace(/\|/g,' ').slice(0,60), ago=o=>/soldOut|disabled/i.test(o.className);
const L=[];
if(grupos.length){const g0=grupos[0].ops.slice(0,24),g1=grupos[1]?grupos[1].ops.slice(0,12):[null];let n=0;
 for(const a of g0){if(ago(a)&&!grupos[1]){L.push([nom(a),'','','agotada']);continue;}a.click();await espera(650);
  for(const b of g1){if(n++>=48)break;if(b){b.click();await espera(650);}const c=cab();L.push([nom(a)+(b?' + '+nom(b):''),c.precio,Math.round(c.precio*1.19),(ago(a)||(b&&ago(b)))?'agotada':'']);}}}
return ['OPCIONES|'+((location.pathname.match(/\d+/)||[''])[0])+'|'+document.title.split(' - AliExpress')[0].slice(0,90),
 'vendidos: '+((j.match(/([\d.]+\+?) vendido\(s\)/)||[])[1]||'no dice')+' · nota: '+((j.match(/(\d[.,]\d)\s*\|\s*[\d.]+ valoraciones/)||[])[1]||'no dice')+' · valoraciones: '+((j.match(/([\d.]+) valoraciones/)||[])[1]||'no dice')
 +' · precio que muestra al abrir: $'+c0.precio+(c0.lista?' (tachado $'+c0.lista+')':'')+' · '+(A.find(s=>/^Envío gratis|^Envío:|^Envío \$/i.test(s))||'envío: no dice')
 +(/nuevo usuario|1er pedido|bienvenida/i.test(j)?' · OJO: muestra precio de primer pedido o de bienvenida (no es el costo)':'')+RAF,
 grupos.map(g=>g.nombre+' ('+g.ops.length+')').join(' × ')+' — opción|precio|con IVA 19%|agotada',...L.map(r=>r.join('|'))];};
sessionStorage.setItem('_o','('+_o+')()');await _o()
