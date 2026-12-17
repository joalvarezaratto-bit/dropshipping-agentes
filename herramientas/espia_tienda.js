// Espía de tiendas (2026-12-17). Se corre con javascript_tool en una pestaña
// abierta EN LA TIENDA (mismo dominio), p. ej. https://autopanel.cl/
// Lee el catálogo público de Shopify (products.json) y el orden "más vendidos"
// (collections/all?sort_by=best-selling) y deja un resumen compacto en window._espia.
// Para leerlo: window._espia.slice(0, 20000), luego .slice(20000, 40000)… (o completo si es corto).
// Después: el JSON → herramientas/espia.py lo guarda y lo compara con la vez anterior.
// Solo lectura: no toca el carrito ni inicia sesión.
(async () => {
  const out = { tienda: location.hostname.replace(/^www\./, ""), fecha: new Date().toISOString().slice(0, 10), productos: [], mas_vendidos: [], error: "" };
  try {
    // Orden de más vendidos (primeras 2 páginas de la colección)
    for (let page = 1; page <= 2; page++) {
      const r = await fetch(`/collections/all?sort_by=best-selling&page=${page}`, { credentials: "omit" });
      if (!r.ok) break;
      const html = await r.text();
      const seen = new Set(out.mas_vendidos);
      for (const m of html.matchAll(/\/products\/([a-z0-9%\-_.®]+)/gi)) {
        const h = decodeURIComponent(m[1]).split(/[?#"]/)[0];
        if (!seen.has(h)) { seen.add(h); out.mas_vendidos.push(h); }
      }
      // reseñas "4,8 de 5 estrellas, 311 reseñas" (varía por tema; si no hay, queda vacío)
      out.resenas = out.resenas || {};
      const bloques = html.split(/\/products\//).slice(1);
      for (const b of bloques) {
        const h = decodeURIComponent(b.split(/[?#"]/)[0]);
        const m = b.slice(0, 3000).match(/(\d[\d.]*)\s*(reseñas|reviews|opiniones|valoraciones)/i);
        if (m && !out.resenas[h]) out.resenas[h] = +m[1].replace(/\./g, "");
      }
    }
    // Detalle solo para el top 40 de más vendidos y lo creado en los últimos 60 días;
    // del resto (precio $13.000–75.000) solo el nombre corto, para saber si sigue o lo sacaron.
    const top = new Set(out.mas_vendidos.slice(0, 40));
    const hace60 = new Date(Date.now() - 60 * 864e5).toISOString().slice(0, 10);
    out.en_rango = [];
    let fuera = 0;
    for (let page = 1; page <= 4; page++) {
      const r = await fetch(`/products.json?limit=250&page=${page}`, { credentials: "omit" });
      if (!r.ok) { out.error = `products.json ${r.status}`; break; }
      const ps = (await r.json()).products || [];
      for (const p of ps) {
        const precios = p.variants.map(v => +v.price).filter(x => x > 0);
        const tachados = p.variants.map(v => +(v.compare_at_price || 0)).filter(x => x > 0);
        const pmin = precios.length ? Math.min(...precios) : 0;
        const creado = (p.created_at || "").slice(0, 10);
        if (!top.has(p.handle) && (pmin < 13000 || pmin > 75000)) { fuera++; continue; }
        if (!top.has(p.handle) && creado < hace60) { out.en_rango.push(p.handle); continue; }
        out.productos.push({
          h: p.handle, t: p.title.slice(0, 70), creado,
          precio: pmin, tachado: tachados.length ? Math.max(...tachados) : 0,
          disponible: p.variants.some(v => v.available !== false),
        });
      }
      if (ps.length < 250) break;
    }
    out.fuera_de_rango = fuera;
  } catch (e) { out.error = String(e); }
  out.mas_vendidos = out.mas_vendidos.slice(0, 40);
  window._espia = JSON.stringify(out);
  return `${out.tienda}: ${out.productos.length} productos, ${out.mas_vendidos.length} en más vendidos, ${out.en_rango.length} solo nombre, ${Object.keys(out.resenas || {}).length} con reseñas, ${window._espia.length} caracteres${out.error ? " · " + out.error : ""}`;
})();
