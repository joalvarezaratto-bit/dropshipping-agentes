// Úsalo con `await` delante. Si dice "0 leidos", la página no cargó, pidió captcha o no hay resultados: míralo antes de anotar.
// Corre en Chrome sobre un listado de MercadoLibre Chile con filtro de precio (paso 3f de cazar.md). Solo lee.
// Devuelve líneas "vendidos|nota|precio|id|título" para piso_ml.py. Con _PriceRange_ en la dirección: solo 100+ vendidos,
// los más vendidos primero. Sin filtro de precio: todos, el más barato primero.
(async()=>{for(let i=0;i<20&&!document.querySelector('li.ui-search-layout__item .poly-price__current');i++)await new Promise(r=>setTimeout(r,500));
await new Promise(r=>setTimeout(r,700));
const f=[],ya=new Set(),R=/_PriceRange_/.test(location.pathname);
for(const c of document.querySelectorAll('li.ui-search-layout__item')){
 const tx=c.innerText,v=tx.match(/\+\s?(\d+)\s?(mil)? vendidos/i),n=tx.match(/Calificación (\d(?:[.,]\d)?)/);
 const p=+(c.querySelector('.poly-price__current .andes-money-amount__fraction')?.innerText||'0').replace(/\./g,'');
 const t=(c.querySelector('.poly-component__title')?.innerText||'').replace(/[|\n]/g,' ').trim().slice(0,85);
 const id=((c.querySelector('a.poly-component__title,.poly-component__title a')?.href||'').match(/\/(?:p|up)\/(ML[A-Z]+\d+)|(MLC-?\d{6,})/)||[]);
 const vend=v?+v[1]*(v[2]?1000:1):0; if(!p||(R&&vend<100)||ya.has(t+p))continue; ya.add(t+p);
 f.push([vend,n?n[1].replace(',','.'):'',p,id[1]||id[2]||'',t].join('|'));}
f.sort((a,b)=>R?parseInt(b)-parseInt(a):a.split('|')[2]-b.split('|')[2]);
return [document.querySelectorAll('li.ui-search-layout__item').length+' leidos',...f.slice(0,R?25:60)];})()
