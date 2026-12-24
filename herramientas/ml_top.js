// Los más vendidos de MercadoLibre por categoría (ronda MERCADOLIBRE de cazar.md, desde 2026-12-23). Solo lee.
// Pégalo completo en la primera página  https://www.mercadolibre.cl/mas-vendidos/<id de categoría>
// y en las siguientes de la misma pestaña basta con:  await eval(sessionStorage.getItem('_t'))
// Devuelve "TOP|categoría|id|leídos|fuera por precio" y una línea por producto de $7.990 o más: "puesto|precio|vendidos|nota|id|título"
// (bajo $7.990 la cuenta de MercadoLibre no deja ni $2.000 para el costo; era $9.990 hasta el 2026-12-24, de cuando el mínimo por venta
// era $3.000; el número vive en ml_caza.py → PRECIO_MIN). Eso se pega tal cual en `ml_caza.py anotar`.
// Si la dirección termina en #sub agrega "SUB|nombre|id" por cada subcategoría (normalmente no hace falta: `ml_caza.py` ya las conoce).
// Ojo: MercadoLibre se mira como una persona: pocas páginas por ronda (las que da `ml_caza.py siguiente`), nunca descargas masivas.
var _t=async()=>{for(let i=0;i<20&&!document.querySelector('.poly-card .poly-price__current');i++)await new Promise(r=>setTimeout(r,400));
await new Promise(r=>setTimeout(r,400));
const id=(location.pathname.match(/mas-vendidos\/(MLC\d+)/)||[])[1]||'';
const cat=((document.body.innerText.match(/Más vendidos en ([^\n]+)/)||[])[1]||'').trim();
const L=[],ya=new Set();let fuera=0;
for(const c of document.querySelectorAll('.poly-card')){
 const tx=c.innerText,pos=(tx.match(/(\d+)º MÁS VENDIDO/)||[])[1]||'',v=tx.match(/\+\s?(\d+)\s?(mil)?\s?vendidos/i),n=tx.match(/Calificación (\d(?:[.,]\d)?)/);
 const p=+((c.querySelector('.poly-price__current .andes-money-amount__fraction')||{}).innerText||'0').replace(/\./g,'');
 const t=((c.querySelector('.poly-component__title')||{}).innerText||'').replace(/[|\n]/g,' ').trim().slice(0,90);
 const h=(c.querySelector('a.poly-component__title,.poly-component__title a')||{}).href||'';
 const i=(h.match(/\/(?:p|up)\/(ML[A-Z]+\d+)|(MLC-?\d{6,})/)||[]).slice(1).filter(Boolean)[0]||'';
 if(!p||!t||ya.has(t+p))continue; ya.add(t+p); if(p<7990){fuera++;continue;}
 L.push([pos,p,v?+v[1]*(v[2]?1000:1):0,n?n[1].replace(',','.'):'',i,t].join('|'));}
const S=[],ys=new Set();
if(location.hash==='#sub')for(const a of document.querySelectorAll('a[href*="/mas-vendidos/"]')){const m=a.href.match(/mas-vendidos\/(MLC\d+)/),nm=a.innerText.trim().replace(/[|\n]/g,' ').slice(0,50);
 if(m&&m[1]!==id&&nm&&!ys.has(m[1])){ys.add(m[1]);S.push('SUB|'+nm+'|'+m[1]);}}
return ['TOP|'+cat+'|'+id+'|'+(L.length+fuera)+'|'+fuera,...L,...S];};
sessionStorage.setItem('_t','('+_t+')()');await _t()
