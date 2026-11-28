// Se ejecuta en una página de listado de MercadoLibre Chile abierta en Chrome.
// Devuelve las 10 primeras publicaciones no promocionadas con precio, vendidos y señales de envío.
(()=>{const all=[...document.querySelectorAll('li.ui-search-layout__item')];
const lab=c=>[...c.querySelectorAll('[aria-label]')].map(e=>e.getAttribute('aria-label'));
const cards=all.filter(c=>!lab(c).includes('Promocionado')).slice(0,10);
const top=cards.map(c=>{const tx=c.innerText;const l=lab(c);return {titulo:(c.querySelector('.poly-component__title')?.innerText||'').slice(0,90),precio:+((c.querySelector('.poly-price__current .andes-money-amount__fraction')?.innerText||'0').replace(/\./g,'')),vendidos:(tx.match(/\+?[\d\.]+(mil)? vendidos/i)||[''])[0],llega_manana:/Llega (gratis )?(hoy|mañana|el lunes|el martes)/i.test(tx),internacional:/internacional|Compra internacional/i.test(tx),oficial:l.includes('Tienda oficial')||/MercadoL[ií]der/i.test(tx),vendedor:(c.querySelector('.poly-component__seller')?.innerText||'').replace('Por ','').trim()}});
const pr=top.map(x=>x.precio).filter(Boolean).sort((a,b)=>a-b);
const cv=top.filter(x=>/(\d{3,}|mil) vendidos/i.test(x.vendidos)).map(x=>x.precio).filter(Boolean).sort((a,b)=>a-b);
return JSON.stringify({precio_mediana_con_ventas:cv[Math.floor(cv.length/2)]||0,resultados:document.querySelector('.ui-search-search-result__quantity-results')?.innerText||'',promocionados:all.length-all.filter(c=>!lab(c).includes('Promocionado')).length,precio_min:pr[0]||0,precio_mediana:pr[Math.floor(pr.length/2)]||0,top10_llega_manana:top.filter(x=>x.llega_manana).length,top10_oficiales:top.filter(x=>x.oficial).length,top10_internacional:top.filter(x=>x.internacional).length,top});})()
