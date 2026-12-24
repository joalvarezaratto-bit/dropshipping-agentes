// Cacería por anunciantes (paso 3A de cazar.md, desde 2026-12-23). Solo lee la Biblioteca de anuncios de Meta.
// Pégalo completo en la primera página; en las siguientes basta con:  await eval(sessionStorage.getItem('_m'))
// Cuenta anuncios POR PRODUCTO de cada tienda (no de la tienda entera) y la fecha del más antiguo.
// Devuelve "BUSQUEDA|país|leídos|total" y una línea por tienda+producto:
//   "anuncios|desde|precios vistos|tienda|link del producto|id del anuncio más antiguo (con _ al medio para que no lo tape el filtro de tarjetas)|texto". Se pega en `anunciantes.py leer`.
// Solo devuelve links de producto con 3+ anuncios o 30+ días (máx. 25).
var _m=async()=>{const S=n=>new Promise(r=>setTimeout(r,n)),U=new URL(location.href).searchParams;
for(let i=0;i<25&&!/Identificador de la biblioteca/.test(document.body.innerText);i++)await S(400);
let n=0;for(let i=0;i<9;i++){window.scrollTo(0,document.body.scrollHeight);await S(1300);const m=document.body.scrollHeight;if(m===n)break;n=m;}
const ME={ene:1,jan:1,apr:4,aug:8,dec:12,feb:2,mar:3,abr:4,may:5,jun:6,jul:7,ago:8,sept:9,sep:9,oct:10,nov:11,dic:12},G={};let L=0;
for(const e of document.querySelectorAll('span,div')){if(e.children.length||!/^Identificador de la biblioteca: \d+/.test(e.textContent))continue;
 let c=e,p=e;while(p.parentElement&&(p.parentElement.innerText.match(/Identificador de la biblioteca/g)||[]).length<2){p=p.parentElement;c=p;}
 const t=c.innerText,id=e.textContent.match(/\d+/)[0];L++;
 const f=t.match(/En circulación desde el (\d+) (\p{L}+)\.? (\d{4})/u);const d=f?f[3]+'-'+String(ME[f[2].toLowerCase()]||0).padStart(2,'0')+'-'+f[1].padStart(2,'0'):'';
 const k=+(t.match(/(\d+) anuncios usan/)||[0,1])[1];
 let u='',pg='';for(const a of c.querySelectorAll('a')){try{const x=new URL(a.href);if(x.hostname==='l.facebook.com'){const y=new URL(x.searchParams.get('u'));if(!u)u=y.hostname.replace(/^www\./,'')+(y.hostname.includes('whatsapp')?'':y.pathname.replace(/\/$/,''));}else if(!pg&&a.innerText.trim())pg=a.innerText.trim();}catch(z){}}
 const b=(t.split(/\nPublicidad\n/)[1]||'').replace(/[\s|​]+/g,' ').trim();
 if(!u)u='(sin link) '+b.slice(0,30);
 const pr=(b.match(/\$\s?\d{1,3}(?:\.\d{3})+/g)||[]).map(z=>+z.replace(/\D/g,''));
 const g=G[pg+'>'+u]=G[pg+'>'+u]||{k:0,d:'9999',pr:new Set(),pg,u,id,b};g.k+=k;pr.forEach(z=>g.pr.add(z));if(d&&d<g.d){g.d=d;g.id=id;}}
const _30=new Date(Date.now()-30*864e5).toISOString().slice(0,10);
const tot=(document.body.innerText.match(/~?[\d.,]+ resultados?/)||['?'])[0];
return [[U.get('q')||('pagina '+U.get('view_all_page_id')),U.get('country'),L,tot].join('|')].concat(Object.values(G).filter(g=>/product/.test(g.u)&&(g.k>2||g.d<_30)).sort((a,b)=>b.k-a.k).slice(0,25).map(g=>[g.k,g.d,[...g.pr].slice(0,4).join('/'),g.pg.slice(0,40),g.u.slice(0,110),g.id.slice(0,8)+'_'+g.id.slice(8),g.b.slice(0,90)].join('|')));};
sessionStorage.setItem('_m','('+_m.toString()+')()');await _m()
