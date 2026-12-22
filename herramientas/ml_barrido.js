// Barrido rápido de MercadoLibre (paso 3f de cazar.md, desde 2026-12-22). Solo lee.
// Pégalo completo SOLO en la primera página; en las siguientes basta con:  await eval(sessionStorage.getItem('_b'))
// Mismo texto en las 2 direcciones de cada búsqueda, A (con _PriceRange_) y después B, en la misma pestaña:
//   en A guarda la lista en la memoria de la pestaña (se borra al cerrarla) y responde "A <n>";
//   en B compara y devuelve "BUSQUEDA|leidosA|leidosB|caídos" + solo lo que NO tiene un parecido bajo $45.000,
//   una línea por producto "vendidos|nota|precio|id|más barato parecido (0 = ninguno)|título". Eso se pega en `piso_ml.py barrido`.
var _b=async()=>{for(let i=0;i<20&&!document.querySelector('li.ui-search-layout__item .poly-price__current');i++)await new Promise(r=>setTimeout(r,400));
await new Promise(r=>setTimeout(r,500));
const A=/_PriceRange_/.test(location.pathname),T=decodeURIComponent(location.pathname.slice(1).split('_')[0]).replace(/-/g,' ');
const VAC=new Set('de para con y a la el en los las sin por color negro negra blanco blanca rojo verde azul gris amarillo rosa incluye envio gratis profesional portatil nuevo original set kit pack'.split(' '));
const W=t=>new Set((t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').match(/[a-z0-9]+/g)||[]).filter(w=>!VAC.has(w)&&(w.length>2||/^\d+$/.test(w))).map(w=>w.replace(/s+$/,'')));
const L=[],ya=new Set();
for(const c of document.querySelectorAll('li.ui-search-layout__item')){
 const tx=c.innerText,v=tx.match(/\+\s?(\d+)\s?(mil)? vendidos/i),n=tx.match(/Calificación (\d(?:[.,]\d)?)/);
 const p=+(c.querySelector('.poly-price__current .andes-money-amount__fraction')?.innerText||'0').replace(/\./g,'');
 const t=(c.querySelector('.poly-component__title')?.innerText||'').replace(/[|\n]/g,' ').trim().slice(0,85);
 const id=((c.querySelector('a.poly-component__title,.poly-component__title a')?.href||'').match(/\/(?:p|up)\/(ML[A-Z]+\d+)|(MLC-?\d{6,})/)||[]);
 if(!p||ya.has(t+p))continue; ya.add(t+p);
 L.push({v:v?+v[1]*(v[2]?1000:1):0,n:n?n[1].replace(',','.'):'',p,id:id[1]||id[2]||'',t});}
const K='barrido:'+T; if(A){sessionStorage.setItem(K,JSON.stringify(L));return ['A '+L.length];}
const a=JSON.parse(sessionStorage.getItem(K)||'null'); if(!a||!L.length)return ['ERROR '+T+': falta '+(a?'B (0 leidos: ¿captcha?)':'pasar primero por A')];
const com=W(T),out=[];let caidos=0;
for(const x of a){ if(x.v<500||+x.n<4.3)continue;
 const base=W(x.t),pr=[...base].filter(w=>!com.has(w));let m=0;
 for(const q of a.concat(L)){ if(q.p>=x.p||q.p<x.p*.25)continue;
  const w=W(q.t),o=[...w].filter(z=>!com.has(z)),s=new Set(o),ig=pr.filter(z=>s.has(z)).length/Math.max(1,Math.min(pr.length,o.length));
  if([...com].every(z=>w.has(z)||base.has(z))&&[...com].filter(z=>w.has(z)).length>=Math.max(1,com.size-1)&&ig>=.4&&(!m||q.p<m))m=q.p;}
 if(m&&m<45000){caidos++;continue;}
 out.push([x.v,x.n,x.p,x.id,m,x.t].join('|'));}
sessionStorage.removeItem(K);out.sort((x,y)=>parseInt(y)-parseInt(x));
return [T+'|'+a.length+'|'+L.length+'|'+caidos,...out.slice(0,8)];};
sessionStorage.setItem('_b','('+_b+')()'); await _b()
