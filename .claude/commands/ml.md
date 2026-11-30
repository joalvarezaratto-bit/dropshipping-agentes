---
description: Lee MercadoLibre Chile desde el Chrome del dueño (Claude in Chrome) para los productos que avanzan y guarda datos reales en datos/ml_chrome.json.
---
MercadoLibre bloquea a los bots (en la nube y desde el Mac con curl), pero el Chrome real del dueño sí ve los listados. Este comando usa **Claude in Chrome** (herramientas `mcp__claude-in-chrome__*`) para leer el listado público y deja los datos para el turno. Solo corre en el Mac del dueño, no en la rutina de la nube.

Pedido: `$ARGUMENTS` (vacío = los productos que tocan; o ids como `P-040 P-041`).

## Pasos
1. `cd ~/dropshipping-agentes && git pull --rebase` (si falla, sigue).
2. Lee `datos/tablero.json` y `datos/ml_chrome.json`.
3. Elige los productos:
   - Si `$ARGUMENTS` trae ids, esos.
   - Si no: los que están en `espera_ml`, `cola`, `filtrado`, `proveedores`, `finanzas`, `juez` o `HOLD` y **no tienen lectura** en `ml_chrome.json` o la tienen con más de 7 días. Prioridad: `espera_ml` → `juez` y `HOLD` → `finanzas` → `proveedores` → `filtrado` → `cola`. Máximo 15 por vez.
4. Carga las herramientas de Chrome en una sola llamada: `ToolSearch` con `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__tabs_close_mcp`. Abre una pestaña nueva propia (`tabs_create_mcp`).
5. Por cada producto arma 2-4 palabras clave del producto genérico (sin marca), en minúsculas, sin tildes y unidas con guiones (ej. `biombo-separador-de-ambientes`). Usa `browser_batch`: `navigate` a `https://listado.mercadolibre.cl/<palabras>` → `computer wait 3` → `javascript_tool` con el contenido de `herramientas/ml_extractor.js`.
   - Si la página dice "revisión de seguridad", espera 6 segundos y vuelve a leer. **Si aparece un captcha que pide hacer algo, no lo resuelvas**: detente, avisa al dueño que lo resuelva él en Chrome y sigue cuando diga.
   - Si no hay resultados o son de otro producto, prueba otras palabras (máximo 2 intentos).
   - **Fotos para el Curador de diseño:** después de extraer, toma `computer zoom` de la fila de las primeras publicaciones (región bajo los filtros, que muestre fotos, títulos y precios) con `save_to_disk: true` y `scale: 0.6`, y copia el archivo a `datos/fotos/<id>/ml_1.jpg` (crea la carpeta). Una sola imagen por producto, máximo ~300 KB.
   - **Ventas estimadas por reseñas (consejo Cannobbio):** para los productos de `datos/config.json` → `foco.productos` y los que están en `juez` o `HOLD`, abre las **3 primeras publicaciones con +100 vendidos** (o las 3 primeras si ninguna tiene) y lee el número de **opiniones** (el número junto a las estrellas; usa `computer zoom` si no sale en texto). Calcula `ventas_estimadas` = opiniones ÷ 0,08 (solo ~8% de los compradores deja reseña). Guarda en `competidores`: `[{"titulo","precio_clp","vendidos","opiniones","ventas_estimadas","url"}]`. Es una estimación: dilo así en la lectura.
6. Guarda en `datos/ml_chrome.json`, en `productos.<id>`:
   `{"fecha","busqueda","url","resultados","precio_min_clp","precio_mediana_clp","precio_mediana_con_ventas_clp","top10_llega_manana","top10_oficial_o_lider","top10_internacional","max_vendidos","lectura","top10":[...],"competidores":[...],"dato":"real"}`
   `precio_mediana_con_ventas_clp` = mediana de los precios de las publicaciones del top 10 con +100 vendidos o más (si no hay ninguna, 0). Compáralo con `precio_estimado_clp` del producto y dilo en la lectura. `lectura` = 2-3 frases en español simple: ¿hay demanda probada (algo con +100 vendidos o más)?, rango de precios, ¿quién domina (tiendas oficiales que llegan mañana = hace falta stock en Chile; internacionales baratos = guerra de precios)? Nunca inventes: solo lo que leíste. Actualiza `actualizado`.
7. Valida el JSON (`python3 -m json.tool datos/ml_chrome.json > /dev/null`), luego `git add datos/ml_chrome.json datos/fotos && git commit -m "ML desde Chrome: <ids>" && git push` (si falla, `git pull --rebase` y reintenta).
8. Cierra la pestaña que abriste. Termina con una tabla corta: id · más vendido · precio mín/mediana · llegan mañana · oficiales · internacionales.

## Nunca
No inicies sesión, no compres, no preguntes a vendedores, no agregues al carrito, no marques favoritos, no resuelvas captchas. Solo lectura de páginas públicas.
