// Precio de MercadoLibre rápido (pasos 3A y 3M de cazar.md, desde 2026-12-23). Solo lee.
// Pégalo completo en la primera búsqueda (https://listado.mercadolibre.cl/<palabras-con-guiones>);
// en las siguientes de la misma pestaña basta con:  await eval(sessionStorage.getItem('_p'))
// Con browser_batch salen 10 búsquedas por llamada. Devuelve la búsqueda y 9 líneas "precio|vendidos|título|id|origen":
// primero lo que ya vendió 100 o más, del más barato al más caro. Origen: CHILE, o INT si es un aviso internacional
// (despacha desde afuera y llega en semanas; se mira la etiqueta del aviso, no el título). Si el mismo tipo está muy por debajo, no sigas.
// El título sale cortado a 110 letras: para decidir si es el MISMO producto (piezas, medida, material) hay que abrir la ficha.
var _p=async()=>{for(let i=0;i<20&&!document.querySelector('li.ui-search-layout__item .poly-price__current');i++)await new Promise(r=>setTimeout(r,400));
await new Promise(r=>setTimeout(r,500));
return [decodeURIComponent(location.pathname)].concat([...document.querySelectorAll('li.ui-search-layout__item')].map(c=>{
const v=c.innerText.match(/\+\s?(\d+)\s?(mil)? vendidos/i),h=(c.querySelector('a.poly-component__title,.poly-component__title a')||{}).href||'',t=(c.querySelector('.poly-component__title')||{}).innerText||'';
return [+((c.querySelector('.poly-price__current .andes-money-amount__fraction')||{}).innerText||'0').replace(/\./g,''),v?+v[1]*(v[2]?1000:1):0,t.slice(0,110),(h.match(/\/(?:p|up)\/(ML[A-Z]+\d+)|(MLC-?\d{6,})/)||[]).slice(1).filter(Boolean)[0]||'',/internacional/i.test(c.innerText.replace(t,''))?'INT':'CHILE']})
.filter(x=>x[0]).sort((a,b)=>(b[1]>=100)-(a[1]>=100)||a[0]-b[0]).slice(0,9).map(x=>x.join('|')))};
sessionStorage.setItem('_p','('+_p+')()');await _p()
