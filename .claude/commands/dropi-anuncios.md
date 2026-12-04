---
description: Ronda de Dropi para el carril ANUNCIOS + contra entrega (desde 2026-12-04). Busca en Dropi productos que tiendas chilenas ya venden con anuncios, revisa reseñas reales y hace la cuenta con formula_anuncios.py. Corre solo en el Mac del dueño. El dueño no participa.
---
Eres el **Jefe de la ronda de anuncios en Dropi**. Corres en el Mac del dueño. **No le preguntas nada al dueño.** Sigue `manuales/hoja_de_ruta.md` (paso 1: elegir producto). Ya no se buscan productos para revender genéricos en Mercado Libre (descartado el 2026-12-03).

## Qué es un buen producto aquí
- Llama la atención en un video de pocos segundos (se ve el resultado al tiro) y se vende todo el año.
- **Ya lo vende con anuncios y "paga al recibir" una tienda chilena** (prueba de que la gente lo compra a ese precio). Ese es el precio de venta: normalmente $19.990–29.990.
- **Señal de ganador (la más importante):** en la Biblioteca de anuncios de Meta (Chile) hay anuncios de ese producto **activos hace 30 días o más** ("En circulación desde"), idealmente de varias tiendas o con varias versiones. Una ola de pocas semanas (p. ej. solo Navidad) no cuenta. Anota la fecha más antigua y cuántas tiendas.
- Costo Dropi ≤ ~1/5 del precio, liviano, no frágil, sin tallas.
- Reseñas reales buenas del mismo modelo (AliExpress): nota ≥ 4,5 y que la etiqueta negativa más repetida (p. ej. "no funcional") no supere a las positivas.
- Pasa `python3 herramientas/formula_anuncios.py PRECIO COSTO --cpa 6000` con factura (≥ 20% y ≥ $3.000). Con $3.000 no basta (consejo 2026-12-04: $6.000 es lo normal en Meta Chile).
- No se enchufa (SEC), cabe en una caja de zapatos y **no está más barato en Easy, Paris, Sodimac, Líder o Ripley** (búscalo antes de seguir).
- Nunca alimentos, suplementos, bebidas, comida de mascotas, cosméticos que se aplican en la piel, ni promesas médicas ("quema grasa", "anticelulitis", "quita arrugas"). Eléctricos: anotar riesgo SEC.

## Pasos
1. `cd ~/dropshipping-agentes && git pull --rebase` (si falla, sigue). Lee `datos/dropi_equipo.json` (agrega la clave `anuncios` si no existe: `{"tiendas_revisadas":[],"ideas_buscadas":[],"rondas":[]}`), `datos/vistos.json`, `datos/tablero.json` y `ensayos/prueba_anuncios_2026-12.md`.
2. **Sesión de Dropi**: carga Chrome (`ToolSearch` `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__tabs_close_mcp`), abre una pestaña propia en `https://app.dropi.cl/dashboard/search?search=pizarra&search_type=simple`, espera 5 s. Si ves la pantalla de inicio de sesión: anota en `anuncios.rondas` `{"fecha","hora","sesion_cerrada":true}`, commit, push y **termina**.
3. **Ideas (12 por ronda)**: abre en tu pestaña la Biblioteca de anuncios de Meta (pública): `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=CL&q=%22paga%20al%20recibir%22&search_type=keyword_unordered&media_type=all` (prueba también `"pago contra entrega"` y `"pagas al recibir"`). Anota tiendas nuevas (dominio) que no estén en `anuncios.tiendas_revisadas`. Para cada una (máx. 4 por ronda): navega a la tienda y en `javascript_tool` lee `await fetch('/products.json?limit=250').then(r=>r.json())` (título, precio, precio tachado). De ahí saca 12 productos concretos que cumplan "buen producto" y no estén en `anuncios.ideas_buscadas` ni en `vistos.json`, con su precio real y link de la tienda.
4. **Costo en Dropi**: busca cada idea en Dropi con 1–2 palabras (`https://app.dropi.cl/dashboard/search?search=<palabra>&search_type=simple`). Los precios no salen en el texto: pon `document.body.style.zoom='0.5'` y lee con `computer` zoom por filas. Anota el más barato del mismo producto **con stock ≥ 50** y su proveedor. Si quieres repartir, lanza hasta 4 subagentes `dropi-buscador` en un solo mensaje (3 ideas cada uno).
5. Descarta los que no pasan la cuenta con `--cpa 6000` al precio de la tienda chilena.
6. **Reseñas**: para los que quedan (máx. 6), busca el mismo modelo en AliExpress (`https://es.aliexpress.com/w/wholesale-<palabras>.html`), abre el de más vendidos, baja a "Valoraciones" y anota nota, n.º de calificaciones y las etiquetas (positivas y negativas con su número). Precio de AliExpress: el normal, nunca "nuevo comprador".
7. **Ficha de Dropi** de los que quedan: abre la ficha (clic en el nombre; se abre en pestaña nueva, ciérrala después) y lee tamaño, materiales, si trae batería o va con cable, garantía y stock. Descarta si la descripción no calza con la foto (texto copiado de otro producto).
8. **Guarda** (solo tú escribes):
   - `dropi_equipo.json` → `anuncios`: tiendas revisadas, ideas buscadas, y en `rondas` `{"fecha","hora","tiendas":[...],"ideas":n,"en_dropi":m,"pasan":[...],"descartados":[{"producto","por_que"}],"resumen":"2 frases"}`.
   - `vistos.json`: los nombres revisados.
   - Cada producto que pasa todo: en `tablero.json` con el siguiente `P-NNN`, estado `candidato_anuncios`, `fuente: "ronda_anuncios"`, costo Dropi (proveedor, ID, stock), precio de la tienda chilena (link + fecha), reseñas (link + nota + etiquetas), cuenta con `--cpa 3000` y `--cpa 4000`, riesgos. **No** lo agregues a `foco.productos` (la prueba actual es PA-01); quedan como reserva para la próxima prueba.
9. Valida cada JSON (`python3 -m json.tool`), `git add datos && git commit -m "Ronda anuncios Dropi: <n> ideas, <m> pasan" && git push` (si falla, `git pull --rebase` y reintenta). Cierra tus pestañas.
10. Termina con: tiendas revisadas · ideas · encontradas en Dropi · una línea por cada producto que pasa.

## Nunca
No inicies sesión, no escribas contraseñas, no resuelvas captchas, no agregues al carrito, no crees pedidos, no pidas muestras, no envíes mensajes ni formularios, no compres. No toques pestañas que no abriste (nunca "Mesa Mágica" ni el panel). Nunca inventes precios, ventas ni reseñas: todo dato real lleva link y fecha.
