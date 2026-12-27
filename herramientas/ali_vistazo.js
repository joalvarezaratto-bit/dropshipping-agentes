// Vistazo de AliExpress (ronda MERCADOLIBRE de cazar.md, punto 7, desde 2026-12-24). Solo lee.
// Pégalo completo en una búsqueda  https://es.aliexpress.com/w/wholesale-<palabras-separadas-con-guiones>.html
// y en las siguientes de la misma pestaña basta con:  await eval(sessionStorage.getItem('_v'))
// Devuelve una línea por aviso, del más barato al más caro:  "precio|precio con IVA 19%|vendidos|nota|reseñas|id|título"
// (vendidos, nota o reseñas vacíos = el aviso no los muestra en la lista; no significa cero)
// (AliExpress muestra el precio sin IVA; si el pedido entero no llega a $9.000 suma además el envío que diga el aviso).
// Sirve para el VISTAZO: elegir LO MÁS PARECIDO que traiga LO MISMO O MENOS (mismas piezas o menos, misma medida o más chico, mismo material o
// más simple) y, de eso, el aviso más barato, tenga o no ventas, y anotarlo con  ml_caza.py costo <id> <precio con IVA> "https://es.aliexpress.com/item/<id>.html" --parecido --nota "<qué trae>".
// El precio de la lista es el de la opción más barata del aviso: sirve para cerrar lo que está lejos, nunca para aprobar un producto.
// Lee los textos del código de la página (no lo que está dibujado): funciona aunque la pestaña esté en segundo plano.
// Si AliExpress muestra una verificación devuelve una sola línea "VERIFICACION|…" con la orden que hay que correr (2026-12-24): nadie la resuelve.
var _v=async()=>{const ver=()=>/punish|_____tmd_____/.test(location.href)||!!document.querySelector('iframe[src*="punish"],iframe[src*="_____tmd_____"]')||/no eres un robot|desliza para verificar|arrastra el deslizador|deslice para verificar|slide to verify|tr[aá]fico inusual|unusual traffic/i.test(((document.body&&document.body.innerText)||'').slice(0,4000));
const AV='VERIFICACION|AliExpress pide una verificación (captcha, "no eres un robot" o deslizar). NO la resuelvas ni recargues la página. Corre:  python3 herramientas/ml_caza.py bloqueo "<qué salió y en qué página>" --sitio aliexpress   y no abras más AliExpress: queda en pausa para todos los agentes.';
let RAF='';try{const t=+localStorage.getItem('_ali_t')||0,sg=Math.round((Date.now()-t)/1000);localStorage.setItem('_ali_t',Date.now());if(t&&sg<20)RAF=' · OJO: leíste otra página de AliExpress hace '+sg+' s. No las abras en ráfaga: anota lo que viste antes de abrir la siguiente.';}catch(e){}
const tx=a=>{const o=[],w=document.createTreeWalker(a,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const s=n.textContent.trim();if(s)o.push(s);}return o;};
const lee=()=>{const L=[],ya=new Set();
for(const a of document.querySelectorAll('a[href*="/item/"]')){
 const id=(a.href.match(/item\/(\d+)\.html/)||[])[1]; if(!id||ya.has(id))continue;
 const x=tx(a); if(x.length<2)continue;
 const h=a.querySelector('h3,h1,[class*="titleText"]'), t=((h&&h.textContent.trim())||x.slice().sort((p,q)=>q.length-p.length)[0]).replace(/[|\n]/g,' ').slice(0,110);
 const pm=x.find(s=>/^\$\s?[\d.]+$/.test(s)); if(!pm)continue;
 const p=+pm.replace(/[^\d]/g,''), j=x.join(' ');
 const vm=j.match(/(\d[\d.,]*)\s*(mil)?\+?\s*vendidos/i), v=vm?(vm[2]?Math.round(+vm[1].replace(',','.')*1000):+vm[1].replace(/[.,]/g,'')):'';
 const nr=j.match(/(?:^|\s)(\d[.,]\d)\s*\(\s*(\d+)\s*\)/), n=(nr?nr[1]:(x.find(s=>/^\d[.,]\d$/.test(s))||'')).replace(',','.'), rs=nr?nr[2]:'';
 ya.add(id); L.push([p,Math.round(p*1.19),v,n,rs,id,t]);}
return L;};
const espera=ms=>new Promise(r=>setTimeout(r,ms));
let L=[];
for(let i=0;i<25&&(L=lee()).length<6;i++){if(i>5&&!L.length&&ver())return [AV];await espera(500);}
let n=L.length,quieto=0;                                  // baja hasta que dejan de aparecer avisos nuevos (la lista se llena al bajar)
for(let i=0;i<16&&quieto<4;i++){window.scrollBy(0,1800);await espera(450);L=lee();if(L.length>n){n=L.length;quieto=0;}else quieto++;}
window.scrollTo(0,0);L.sort((a,b)=>a[0]-b[0]);
const q=decodeURIComponent((location.pathname.match(/wholesale-(.+)\.html/)||[])[1]||'');
if(!L.length)return [ver()?AV:'VISTAZO|'+q+'|0 avisos: la página no mostró resultados (¿cargó?). No insistas: si pasa en dos búsquedas seguidas, deja AliExpress por esta ronda y dilo en el resumen.'];
return ['VISTAZO|'+q+'|'+L.length+' avisos (precio|con IVA 19%|vendidos|nota|reseñas|id|título). Link de un aviso: https://es.aliexpress.com/item/<id>.html'+RAF,...L.map(r=>r.join('|'))];};
sessionStorage.setItem('_v','('+_v+')()');await _v()
