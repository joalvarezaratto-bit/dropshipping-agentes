// Se ejecuta en una página de producto de AliExpress (es.aliexpress.com/item/<id>.html) abierta en Chrome.
(()=>{const tx=document.body.innerText;const L=tx.split('\n').map(s=>s.trim()).filter(Boolean);
const pi=L.findIndex(s=>/^\$[\d\.]+$/.test(s));const num=s=>+((s||'').replace(/[^\d]/g,''))||0;
const env=(tx.match(/(Estándar|Envío gratis|Envío)[^\n]{0,40}\$?[\d\.]*/)||[''])[0];
const ship=/Envío gratis/i.test(env)?0:num((env.match(/\$[\d\.]+/)||[''])[0]);
return JSON.stringify({id:(location.pathname.match(/\d+/)||[''])[0],titulo:(document.title||'').split(' - AliExpress')[0].slice(0,90),
precio_mostrado:num(L[pi]),precio_lista:num((L.slice(pi+1,pi+4).find(s=>/^\$[\d\.]+$/.test(s))||'')),
ahorro:(L.slice(pi,pi+3).find(s=>/Ahorra/.test(s))||''),primer_pedido:/1er pedido|nuevo usuario|Bienvenida/i.test(L.slice(pi-2,pi+6).join(' ')),
envio_linea:env,envio_clp:ship,entrega:(tx.match(/Envío: [^\n]{0,60}/)||[''])[0],vendidos:(tx.match(/[\d\.]+\+? vendido\(s\)/)||[''])[0],
valoracion:L[L.findIndex(s=>/valoraciones/.test(s))-1]||'',valoraciones:(tx.match(/[\d\.]+ valoraciones/)||[''])[0],
vendedor:L[L.findIndex(s=>s==='Vendido por')+1]||'',tallas:/Tamaño:|Talla:/i.test(tx),choice:/Choice/.test(L.slice(0,80).join(' '))})})()
