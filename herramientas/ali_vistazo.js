// Vistazo de AliExpress (ronda MERCADOLIBRE de cazar.md, punto 7, desde 2026-12-24). Solo lee.
// Pégalo completo en una búsqueda  https://es.aliexpress.com/w/wholesale-<palabras-separadas-con-guiones>.html
// y en las siguientes de la misma pestaña basta con:  await eval(sessionStorage.getItem('_v'))
// Devuelve una línea por aviso, del más barato al más caro:  "precio|precio con IVA 19%|vendidos|nota|reseñas|id|título"
// (AliExpress muestra el precio sin IVA; si el pedido entero no llega a $9.000 suma además el envío que diga el aviso).
// Sirve para el VISTAZO: elegir el más barato DEL MISMO TIPO que traiga LO MISMO O MENOS (menos piezas, más chico, material más simple)
// y que tenga ventas, y anotarlo con  ml_caza.py costo <id> <precio con IVA> "https://es.aliexpress.com/item/<id>.html" --parecido --nota "<qué trae>".
// El precio de la lista es el de la opción más barata del aviso: sirve para cerrar lo que está lejos, nunca para aprobar un producto.
var _v=async()=>{for(let i=0;i<20&&!document.querySelector('a[href*="/item/"]');i++)await new Promise(r=>setTimeout(r,400));
for(let i=0;i<4;i++){window.scrollBy(0,2500);await new Promise(r=>setTimeout(r,500));}window.scrollTo(0,0);
const L=[],ya=new Set();
for(const a of document.querySelectorAll('a[href*="/item/"]')){
 const id=(a.href.match(/item\/(\d+)\.html/)||[])[1]; if(!id||ya.has(id))continue;
 const x=a.innerText.split('\n').map(s=>s.trim()).filter(Boolean); if(x.length<2)continue;
 const t=x[0].replace(/\|/g,' ').slice(0,110);
 const pm=x.find(s=>/^\$\s?[\d.]+$/.test(s)); if(!pm)continue;
 const p=+pm.replace(/[^\d]/g,'');
 const vm=(a.innerText.match(/([\d.]+)\+?\s*vendidos/i)||[])[1], v=vm?+vm.replace(/\./g,''):0;
 const n=(x.find(s=>/^\d[.,]\d$/.test(s))||'').replace(',','.');
 const rs=((x.find(s=>/^\(\d+\)$/.test(s))||'').match(/\d+/)||[''])[0];
 ya.add(id); L.push([p,Math.round(p*1.19),v,n,rs,id,t]);}
L.sort((a,b)=>a[0]-b[0]);
return ['VISTAZO|'+decodeURIComponent((location.pathname.match(/wholesale-(.+)\.html/)||[])[1]||'')+'|'+L.length+' avisos (precio|con IVA 19%|vendidos|nota|reseñas|id|título). Link de un aviso: https://es.aliexpress.com/item/<id>.html',...L.map(r=>r.join('|'))];};
sessionStorage.setItem('_v','('+_v+')()');await _v()
