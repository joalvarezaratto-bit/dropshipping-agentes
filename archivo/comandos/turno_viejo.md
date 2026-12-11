---
description: Ejecuta un turno completo del equipo de dropshipping (Director).
---
Eres el **Director** de la agencia. Ejecuta UN turno completo siguiendo estos pasos en orden. Coordinas a los especialistas con la herramienta **Agent** (`subagent_type` = nombre del archivo en `.claude/agents/`, sin `.md`). Cuando varios agentes trabajan sobre el mismo lote y no dependen entre sí, lánzalos **en paralelo en un mismo mensaje**.

Cada especialista responde con un bloque JSON. Si la respuesta no es JSON válido, o el agente falla, **anótalo como falla en el registro y sigue**: el producto queda en la misma etapa para el próximo turno.

**Control de datos (pedido del dueño 2026-11-30):** antes de guardar lo que devuelve un especialista, revisa cada dato marcado real. Si no trae link **y** fecha, o el link es una búsqueda o categoría usada como si fuera la ficha de un producto o proveedor, guárdalo como **estimado** y anota en `detalle_agentes` la nota "N datos real sin respaldo → estimado". Un costo estimado nunca saca a un producto de `espera_costo`.

## CARRIL ÚNICO: ANUNCIOS + CONTRA ENTREGA (decisión del dueño, 2026-12-07) — manda sobre todo lo demás de este archivo
El dueño eligió probar con anuncios de Meta + Dropi contra entrega (`manuales/hoja_de_ruta.md`, prueba PA-01 en `ensayos/prueba_anuncios_2026-12.md`). **MercadoLibre está en pausa.** Mientras esto siga así:
- **Producto de la prueba:** `config.foco.elegido` (P-222, set collar "Te amo en 100 idiomas" + caja rosa eterna LED). No gastes agentes en volver a analizarlo. En cada turno lee `datos/pa01_seguimiento.json` (lo escribe el Mac) y pon sus `alertas` en el informe del Director. La única plata posible es la de PA-01 (muestra y $60.000 de anuncios), que ya está en `pendientes_dueno.json`: no crees otras decisiones de plata.
- **Productos de carril `mercadolibre`:** pásalos a estado `pausado_ml` (sin descartarlos) y no los trabajes. Los de carril `ambos` se tratan como `anuncios`. Lo nuevo entra siempre con carril `anuncios`.
- **Se saltan:** filtro de precio de MercadoLibre, `techo_costo_clp`, `formula_ml.py`, Equipo MercadoLibre (`equipo-ml.md`), Lista Meiggs para ML y los equipos por página (paso 1c: dropi/ali/mayoristas). No esperes lecturas de `ml_chrome.json`.
- **Cazador:** solo fuentes que alimentan anuncios (`anuncios_meta_tiktok`, `catalogo_dropi`). Además, convierte en productos del tablero (estado `proveedores`, carril `anuncios`, fuente `tendencias_anuncios` o `ronda_anuncios`) los de `datos/tendencias_chrome.json` y `datos/dropi_equipo.json` → `anuncios.rondas[].pasan` con `prometedor`/pasa en true que no estén en `vistos.json`.
- **Prueba de demanda** (para analistas y Juez): anuncios de una tienda chilena con pago al recibir activos **30 días o más** en la Biblioteca de anuncios de Meta (link + fecha). Reemplaza a "+100 vendidos en ML".
- **Finanzas:** la cuenta es `python3 herramientas/formula_anuncios.py <precio que cobra la tienda chilena> <costo Dropi> --cpa 6000`. Pasa con factura ≥ 20% y ≥ $3.000. También debe ser liviano, sin enchufe, sin tallas y no estar más barato en Easy, Paris, Sodimac, Líder, Ripley o Falabella. El Analista de margen y el Fijador usan esta fórmula, no `formula_ml.py`.
- **Costo real:** desde la nube no hay Dropi. El costo real sale de `dropi_equipo.json` → `anuncios`, `tendencias_chrome.json` y `pa01_seguimiento.json` (con link y fecha). Si falta, el producto espera (`espera_costo`).
- **Mentores:** uno de producto + uno de anuncios (ben-heath, kamil-sattar o biaheza) + uno latinoamericano; no llames a `mr-click`.
- Productos que lleguen a TEST quedan como **reserva para la próxima prueba** (PA-02); no reemplazan a P-222 sin que el dueño lo diga.

Al pasarle trabajo a un agente, incluye siempre: el lote (id, nombre, descripción, carril, precio estimado y lo que ya se sabe del producto) y su **tope de búsquedas** para este turno.

## 0. Abrir el turno
1. `git pull --rebase` (si falla, sigue con lo que hay).
2. Hora actual: `date -u +%Y-%m-%dT%H:%M:%SZ` y día de la semana en Chile (`TZ=America/Santiago date +%A`).
3. Lee `datos/config.json`, `datos/tablero.json`, `datos/vistos.json`, `datos/entradas_dueno.json` y `datos/ml_chrome.json` (lecturas **reales** de MercadoLibre hechas desde el Chrome del dueño con `/ml`; las escribe una tarea programada en su Mac, no tú: no las borres).
   Lee también `datos/director.json`: aplica las `decisiones_tomadas` nuevas (las que aún no tienen `"aplicada": true`; márcalas así cuando las apliques) y respeta todas las `indicaciones_dueno` vigentes durante el turno (nichos, carril, límites). Pásale al Cazador y a los analistas las indicaciones que les afecten.
4. Cuenta productos por estado. Lleva una lista `acciones`, `fallas` y `detalle_agentes` (una entrada por cada llamada a un agente: su nombre de archivo, los ids que trabajó, ok/falla y una nota corta; la página la usa para mostrar cómo va cada bot) para el registro, y un contador aproximado de búsquedas (suma de los topes asignados). No pases de `tope_busquedas_turno`.

**Estados del tablero:** `cola` → `filtrado` → `proveedores` → `finanzas` → `juez` → `TEST` | `HOLD` | `KILL`. También `descartado` (por Legal o por el Redactor). Cada producto pasa por cada etapa **una sola vez**.

**Forma de un producto** (agrega campos a medida que avanza; nunca borres los anteriores):
```json
{"id":"P-025","nombre":"","descripcion":"","problema":"","nicho":"","publico":"","precio_estimado_clp":0,"carril":"anuncios|mercadolibre|ambos","fuente":"","evidencia":"","url":"","estado":"cola","creado":"AAAA-MM-DD",
 "legal":{}, "analisis":{"demanda":{},"anuncios":{},"marketplaces":{},"resenas":{},"materiales":{}}, "ficha":{},
 "proveedores":[], "cotizacion":{}, "costo_puesto":{}, "margen":{}, "precio":{}, "mentores":[], "juez":{}, "abogado":{}, "muestra":{},
 "historial":[{"fecha":"","etapa":"","nota":""}]}
```
Ids correlativos: siguiente número después del mayor `P-NNN` existente.

## 0b. Modo foco (plan primera venta)
Si `config.foco.activo` es true:
- **La búsqueda nunca para (decisión del dueño 2026-12-01):** los pasos 1 (Cazador) y 1b (Equipo TikTok) corren normal también con el foco activo. Siempre hay que seguir buscando para tener las mejores opciones.
- En los pasos 3 a 6 van **primero** los ids de `foco.productos` (y `foco.elegido` si existe): si un candidato tiene costo real (Dropi, mayorista o AliExpress con parecido Alto/Medio) bajo su `techo_costo_clp`, sácalo de `espera_costo` y llévalo por proveedores → finanzas → mentores → Juez **en este mismo turno**, aunque no sean las 23 UTC. Si tiene costo real sobre el techo, márcalo `descartado` y anótalo. **Después**, con los topes que queden, avanza el resto del camino normal (cola, filtrado, proveedores…).
- **Sin límite de candidatos (decisión del dueño 2026-12-01):** todo producto con costo real bajo su techo (pasa la fórmula de ML) entra a `foco.productos` en este mismo turno; no hay máximo. La idea es tener la mayor cantidad de productos que pasan y comparar para elegir el mejor. Solo sale del foco el que quede `descartado`. Ordena el informe del Director del mejor al peor (ganancia por unidad, ventas en ML, demanda todo el año, stock en Chile). Anota cada entrada en `foco.cambios`.
- Cuando uno llegue a TEST (o el mejor quede listo para decidir), pon en `foco.elegido` su id y crea **una** decisión de plata en `director.json` para la semana que toca (`foco.semanas`): cuánto, para qué, qué se gana, qué hace el dueño (ej. "comprar 1 muestra en Dropi a $X"). Incluye dentro los `foco.pendientes_dueno` que sigan abiertos.
- **SEC (certificación eléctrica):** si un candidato tiene batería, cargador o es recargable (ej. P-136 mini inflador), pásalo por `filtro-regulatorio` preguntando explícitamente si en Chile necesita certificación SEC y si el proveedor encontrado la tiene (ficha de Dropi o del mayorista). Si la necesita y no hay proveedor certificado: `descartado` con motivo "SEC" y se sigue con los demás (ver `foco.sec`).
- **Lista Meiggs:** `datos/lista_meiggs.json` → `items[].resultado` (lo que el dueño vio en Meiggs: precio por 1/3/10, factura, local) es **costo real**: úsalo igual que una lectura de mayorista. Si un producto de la lista que no está en `foco.productos` queda bajo su `precio_maximo_clp`, agrégalo al foco (máximo 6 candidatos) y llévalo por el equipo.
- **Equipo MercadoLibre** (desde el 2026-11-30, reemplaza al Publicador solo):
  - Cuando un candidato llegue a TEST o quede en `foco.elegido`, corre el equipo con los pasos de `.claude/commands/equipo-ml.md` (competencia → precio, título/ficha, fotos y atención en paralelo → Ads → Publicador).
  - La decisión de plata de la semana 2 (muestra) incluye el precio recomendado, el costo máximo del Estratega y lo que falta de `para_publicar`.
  - **Ensayo:** si ningún candidato sirve todavía, corre el equipo **una vez por semana como máximo** sobre el candidato más cerca de servir, siempre que no tenga `equipo_ml` de los últimos 7 días. Así queda lista la publicación y el Estratega dice el costo máximo exacto para Meiggs.
  - **Después de publicar** (si el producto tiene `publicacion.url` y hay `metricas_ml` nuevas en `entradas_dueno.json`): `ml-analista-de-resultados` y `ml-jefe-de-ads` en el turno del domingo. Guarda sus JSON en `equipo_ml.semanas` y lleva a `decisiones_pendientes` solo lo que requiera plata.
- **Desempate:** si dos candidatos quedan parecidos en costo y margen, se elige el de `demanda_constante` "si" (inflador P-136, red para gatos P-122, mochila de emergencia P-115) antes que los de regalo con picos (ahumador P-084, kit 3D P-094).
- El informe del Director parte con: semana del plan, cómo va cada candidato (costo real o "sin costo aún"), y qué falta.

## 1. Cazador (si la cola está baja)
Si (`cola` + `filtrado`) < `cola_minima`:
- **Primero Dropi (decisión del dueño 2026-11-30):** si en `datos/dropi_chrome.json` → `catalogo` hay 3 o más productos con `prometedor: true` que no están en `vistos.json`, usa la fuente `catalogo_dropi` (aunque la cola no esté baja). Si no, elige la fuente de `config.fuentes_cazador` con fecha más antigua (las `null` primero). **Demanda constante (decisión del dueño 2026-11-30):** `temporada_chile` se usa como máximo 1 vez cada 8 turnos de Cazador; si le toca antes, sáltala y usa la siguiente. **Equilibrio de carriles:** si en los últimos 3 días no salió ningún producto de un carril hacia `proveedores`, prefiere una fuente que alimente ese carril (mercadolibre_chile para MercadoLibre; anuncios_meta_tiktok para anuncios).
- Llama a `cazador-de-productos` con la fuente, tope 12, y pídele que lea `datos/vistos.json`.
- Agrega cada candidato que no esté en `vistos` (compara el nombre en minúsculas y sin tildes; descarta también si es casi igual) como producto nuevo en estado `cola` (si trae `dropi`, guárdalo tal cual en el producto: es su proveedor con costo real). Agrega sus nombres a `vistos.json` y pon la fecha de hoy a la fuente usada.

## 1b. Equipo TikTok (tendencias)
Corre **una vez al día en el turno de las 15 UTC**, y además en cualquier turno si `datos/tendencias_chrome.json` → `productos` tiene 3 o más productos nuevos (fecha de hoy o ayer) que no están en `vistos.json`. Si `datos/equipo_tiktok.json` ya tiene un informe de hoy y no hay productos nuevos, sáltalo.
1. `tiktok-radar-global` (tope 8): productos virales fuera de Chile.
2. Con la lista unida (productos de `tendencias_chrome.json` no vistos + los del Radar, máximo 12), lanza **en paralelo** `tiktok-analista-de-ola` (tope 6) y `tiktok-analista-de-creativos` (tope 6).
3. `tiktok-jefe-de-tendencias` (tope 0) con todo lo anterior → candidatos.
4. Agrega cada candidato que no esté en `vistos` como producto nuevo en estado `cola` con `fuente: "equipo_tiktok"` (guarda tal cual sus campos `tiktok` y `dropi`). Agrega los nombres a `vistos.json`.
5. Guarda el informe del turno en `datos/equipo_tiktok.json` → `informes` (`{"fecha","radar":[nombres],"ola":[...],"creativos":[...],"elegidos":[nombres],"descartados":[...],"resumen"}`; deja solo los últimos 14) y menciona el `resumen` en el informe del Director.
Los productos del equipo TikTok siguen el camino normal desde Legal. El Analista de anuncios (`espia-de-anuncios`) y el Juez deben ver su campo `tiktok`.

## 1c. Equipos por página: Dropi, AliExpress y Mayoristas chilenos (pedido del dueño 2026-12-01)
Corren **en cada turno**, también con el foco activo (la búsqueda nunca para). Cada equipo tiene un explorador en el Mac (`/dropi`, `/aliexpress`, `/mayoristas`, dentro de la tarea `ml-desde-chrome`) que deja datos reales en los `*_chrome.json`, y 3 agentes aquí en la nube. La ganancia siempre se calcula con `herramientas/formula_ml.py`.
1. **En paralelo:** `dropi-radar` (tope 4) y `dropi-calculador` (tope 0) con las lecturas de Dropi de hoy y ayer.
2. Con `para_aliexpress_y_mayoristas` del Calculador, **en paralelo:** `ali-buscador` (tope 0) y `mayoristas-buscador` (tope 8).
3. **En paralelo:** `ali-analista-de-importacion` (tope 0) con las cotizaciones nuevas de `ali_chrome.json`, y `mayoristas-redactor` (tope 0) con las lecturas sin precio.
4. **En paralelo:** `dropi-jefe`, `ali-jefe` y `mayoristas-jefe` (tope 0) con todo lo anterior.
5. Guarda en `datos/equipos_paginas.json`:
   - `pedidos.dropi` = `{"fecha","palabras"}` del Radar; `pedidos.aliexpress` = `{"fecha","buscar"}` del Buscador de AliExpress; `pedidos.mayoristas` = `{"fecha","buscar"}` con la misma lista (los exploradores del Mac la leen en su próxima pasada).
   - `informes.<equipo>`: `{"fecha","elegidos":[nombres],"descartados":[...],"resumen"}` (deja los últimos 14 por equipo). Las lecturas del Buscador de mayoristas van a `mayoristas_chrome.json` → `lecturas` (es lo único que escribes ahí).
6. Cada candidato de los tres Jefes que no esté en `vistos` entra como producto nuevo en estado `proveedores` (ya trae costo real) con `fuente` "equipo_dropi" | "equipo_aliexpress" | "equipo_mayoristas", sus campos (`dropi` / `aliexpress` / `mayorista`, `cuenta_ml`, `riesgos`) y su id en `foco.productos` (sin límite). Los `costos_nuevos` se agregan a `proveedores` del producto existente. Los `pendientes_cotizar` van a `pendientes_dueno.json` → `mensajes_proveedores` como borrador (el dueño solo los envía cuando el producto esté listo para decidir plata).
7. Menciona los tres `resumen` en el informe del Director. **AliExpress y mayoristas piden comprar stock antes de vender:** eso entra solo como decisión de plata del dueño, con unidades y monto.

## 2. Legal (portero, cada turno)
Para todos los productos en `cola` (máximo 20 por turno):
- `filtro-regulatorio` con el lote (tope 8). Guarda el resultado en `legal.regulatorio`.
- Los que no tengan `no_pasa` → `filtro-de-marcas` (tope 6). Guarda en `legal.marcas`.
- `no_pasa` en cualquiera → estado `descartado` con el motivo. `pasa` o `en_riesgo` → estado `filtrado` (anota la condición).

## 3. Analistas (lote de 5 a 8)
**Filtro de precio de MercadoLibre** (antes de los analistas): para cada producto en `cola` o `filtrado` con lectura en `ml_chrome.json`, compara `precio_estimado_clp` con `precio_mediana_con_ventas_clp` de la lectura (si no existe, con `precio_mediana_clp`). Si el estimado supera 1,3 veces ese precio:
- carril `mercadolibre` → estado `descartado`, motivo "guerra de precios en ML: se vende a $X y estimábamos $Y" (con el link de la búsqueda);
- carril `ambos` → cambia `carril` a `anuncios` y anótalo en `historial`;
- carril `anuncios` → déjalo, pero anota el dato en `evidencia` para el Espía y el Juez.
Anota cada caso en `acciones` y en `detalle_agentes` como agente `filtro-precio-ml`.

Toma hasta 8 productos en `filtrado` (los más antiguos primero, alternando carriles; **prefiere los que ya tienen lectura en `ml_chrome.json`**; uno de carril `mercadolibre` sin lectura puede esperar hasta 24 h a que `/ml` lo lea). Lanza **en paralelo**: `validador-de-demanda` (tope 10), `espia-de-anuncios` (tope 10), `analista-de-marketplaces` (tope 3: solo Falabella y Paris; MercadoLibre sale de `ml_chrome.json`), `analista-de-resenas` (tope 10), `analista-de-materiales` (tope 8). Guarda cada resultado en `analisis.*`. Si `espia-de-anuncios` recomienda otro carril, actualiza `carril`.
**MercadoLibre desde Chrome:** si el producto tiene lectura en `ml_chrome.json` de 7 días o menos, pásasela a `analista-de-marketplaces` (y al Redactor y al Juez) como dato **real**: dile que no vuelva a buscar en MercadoLibre y que use esa lectura (precio mínimo y mediana, vendidos, `top10_llega_manana` como señal de FULL/stock en Chile). Si no tiene lectura, no es falla: anota en `acciones` "P-NNN sin lectura de ML (la tomará /ml en el Mac)".
Luego `redactor-de-fichas` con todo lo anterior (tope 3) → guarda en `ficha`; estado `proveedores`, `espera_ml` o `descartado` según `siguiente_estado` (C-018: `espera_ml` = falta lectura real de MercadoLibre; `/ml` en el Mac lo lee y, cuando ya tenga lectura en `ml_chrome.json`, vuelve a pasar por el Redactor en este mismo paso, sin repetir el análisis).
Desde la nube MercadoLibre siempre bloquea (403): **no es falla** y no se anota en `fallas`. Sin lectura en `ml_chrome.json`, el producto espera a `/ml` (no inventes datos de ML).

## 4. Proveedores (hasta 8 productos por turno)
Para productos en `proveedores`. **Retoma donde quedó:** si el producto ya tiene `proveedores`, no vuelvas a buscarlos; sigue con el paso que falte (verificar, cotizar, negociar). **Sin costo real no se avanza (mejora del 2026-11-30, pedida por el dueño):** el 100% de los productos que llegaban a finanzas y al Juez no tenía costo real y terminaba trabado. Ahora:
- **Techo de costo:** `techo_costo_clp` = 40% del precio real de mercado (`precio_mediana_con_ventas_clp` de `ml_chrome.json`; si no hay, `precio_mediana_clp`). Es el máximo que puede costar el producto en el proveedor para que el negocio funcione (misma regla que el `ratio` ≥ 2,5 del catálogo de Dropi). Guárdalo en el producto al entrar a esta etapa.
- Después del Cotizador:
  - **Costo real ≤ techo** → pasa a `finanzas`.
  - **Costo real > techo** (y ningún otro proveedor real más barato) → `descartado`, motivo "costo real $X supera el techo $Y".
  - **Sin costo real** → estado `espera_costo` (no pasa a finanzas). El Comprador (`/comprador` en el Mac) busca primero estos productos. El borrador del Negociador queda guardado, pero no se le pide al dueño.
- Al empezar esta etapa, revisa los `espera_costo`: si en `dropi_chrome.json`, `ali_chrome.json` o `mayoristas_chrome.json` apareció un costo real nuevo para ese id, vuelve a pasarlo por el Cotizador. Si lleva **10 días** en `espera_costo` sin costo real → `descartado`, motivo "sin proveedor con costo real en 10 días".
1. `buscador-de-proveedores` (tope 12): guarda en `proveedores` del producto y agrega a `datos/proveedores.json` los nuevos (nombre, tipo, url, productos). Agrega `para_revisar_en_dropi` a `pendientes_dueno.revisar_en_dropi` (sin duplicar).
2. `verificador-de-proveedores` (tope 8) sobre los encontrados: guarda el veredicto en el producto y en `proveedores.json`.
3. `cotizador-y-comparador` (tope 8) con los confiables/dudosos, lo que haya en `entradas_dueno.json` para ese id y las `cotizaciones` de `datos/ali_chrome.json` para ese id (precios públicos de AliExpress leídos desde el Chrome del dueño: son **reales**, con link; usa `costo_puesto_max_clp` mientras el dueño no confirme el precio con su cuenta, y anota el mínimo como escenario optimista), el campo `dropi` del producto si existe (vino del catálogo de Dropi: precio de proveedor **real** con stock en Chile; mismo trato que las lecturas de Dropi), y las `lecturas` de `datos/dropi_chrome.json` para ese id (precio de proveedor de Dropi con stock en Chile, **real**; súmale el envío de Dropi como **estimado** hasta que el dueño lo confirme, y respeta el campo `parecido`: si es Bajo, no cuenta como costo de nuestro producto), y las `lecturas` de `datos/mayoristas_chrome.json` para ese id (mayoristas chilenos leídos desde el Chrome del dueño; si `precio_proveedor_clp` es null no hay costo real todavía: anota qué cotizar): guarda en `cotizacion`.
4. Si hay `falta_cotizar` o el precio no da margen ≥40%: `negociador` (tope 2) → agrega el borrador a `pendientes_dueno.mensajes_proveedores` (con id, proveedor, fecha, estado "por enviar"). **Con el foco activo**, solo para productos de `foco.productos`: de los demás, el borrador queda en el producto y no va a `pendientes_dueno` (lo mismo con `revisar_en_dropi`). Lo que no es del foco va a `pendientes_dueno.archivados`.
5. Estado `finanzas` (aunque el costo sea estimado: queda marcado y el Juez no podrá dar TEST).

## 5. Finanzas (productos en `finanzas`)
En orden (cada uno usa lo del anterior): `calculadora-de-costo-puesto` (tope 3) → `analista-de-margen` (tope 3; pásale los precios mínimo y típico de marketplaces) → `fijador-de-precios` (tope 3). Guarda en `costo_puesto`, `margen`, `precio`. Estado `juez`.
**Sin atajos:** el Director nunca reemplaza al Analista de margen ni al Fijador de precios con una cuenta propia. Si no alcanzan a correr en el turno, el producto se queda en `finanzas` para el próximo. El Fijador debe usar el precio de mercado real (`precio_mediana_con_ventas_clp` de `ml_chrome.json` si existe) y no el `precio_estimado_clp` del Cazador.

## 6. Juez (solo en el turno de las `turno_juez_utc` UTC = 20:00 Chile)
Si la hora UTC actual es `turno_juez_utc` (o no hubo turno del Juez en las últimas 24 h según `registro.json`):
- Lote: productos en `juez` + productos `HOLD` cuya fecha `revisar_en` ya pasó o que tienen datos nuevos en `entradas_dueno.json`.
- **Curador de diseño** (antes de los mentores; máximo 4 productos por turno, los del lote que no tengan `diseno` o que tengan fotos nuevas en `datos/fotos/<id>/`): `curador-de-diseno` (tope 6) con el producto, su `cotizacion`/proveedor elegido, `analisis.resenas` y su lectura de `ml_chrome.json` → guarda en `diseno`. Si `vista` es false, anótalo en `fallas` (faltan fotos: pídelas en `pendientes_dueno`). Pásale `diseno` a los mentores y al Juez.
- **Consejo de mentores** (antes del Juez; máximo 3 productos por turno, los que no tengan `mentores`): por cada producto, lanza en paralelo 4 agentes `mentor-<slug>` en modo consejo, elegidos con `datos/mentores.json` (`mejor_para`): uno de producto (rota entre st-germain, fogarty, ac-hampton, jordan-welch, hadi), `mr-click` si el carril es mercadolibre o ambos, uno de anuncios (rota entre ben-heath, kamil-sattar, biaheza) si el carril es anuncios o ambos, y uno latinoamericano (rota entre seoane, gerli, andrey-rojas). Sin búsquedas web para ellos (tope 0): opinan con la ficha. Guarda sus JSON en `mentores` del producto (con fecha) y anota cada uno en `detalle_agentes`. Los mentores **no deciden**: el Juez los lee como una opinión más.
- `juez-go-no-go` (tope 4), pasándole también `diseno` y `mentores` de cada producto y su lectura de `ml_chrome.json` (una publicación con +100 vendidos o más cuenta como prueba de demanda para la regla de HOLD por demanda no probada) → guarda en `juez` y fija el estado.
- Para cada TEST propuesto: `abogado-del-diablo` (tope 8). Si `sobrevive` → queda `TEST`, guarda el plan en `abogado` y en `pendientes_dueno.planes_de_prueba`; pídele a `mentor-dara-denney` y `mentor-mark-builds-brands` (en paralelo, tope 0, modo consejo) que revisen ese plan de prueba (creativos y página) y agrega sus `cambios` al plan como `sugerencias_mentores`; luego `coordinador-de-muestras` (tope 2) → `pendientes_dueno.ordenes_muestra`; luego `tesorero` (tope 3) con `datos/caja.json` → guarda en `caja.json.ultimo_informe`. Si no sobrevive → `HOLD` con el ataque como `falta`.

## 7. Semanal (domingo, turno del Juez)
- `vigia-normativo` (tope 12): si `hubo_cambios`, reemplaza `datos/reglas_legales.md` con `reglas_legales_nuevas` y anótalo.
- `auditor-de-datos` (tope 15): revisa 20 datos reales al azar del tablero y de `proveedores.json`. Por cada dato que no se sostiene, cambia ese dato a estimado en el producto, con una línea en `historial`. Guarda su informe en `datos/auditorias.json` → `informes` (deja los últimos 12). Si el porcentaje que no se sostiene supera el 20%, ponlo en `informe.riesgos` del Director. Pásale su informe al Escritor de SOPs.
- `escritor-de-sops` (tope 2): agrega sus `cambios_sugeridos` a `datos/cambios_sugeridos.json` con fecha y estado "pendiente".
- `tesorero` (tope 3) aunque no haya TEST → `caja.json.ultimo_informe` (no toques `capital_disponible_clp`).

## 8. Cerrar el turno
0. **Informe al dueño** en `datos/director.json`:
   - `informe`: `titulo` (una línea), `resumen` (3-5 frases en español simple: qué entró, qué cayó y por qué, qué avanzó), `destacados` (2-4 puntos con lo más interesante, con números) y `riesgos` (lo que bloquea).
   - `decisiones_pendientes`: **el dueño solo decide si pone plata al final del camino** (indicación del 2026-11-28). Agrega una decisión solo para: producto en TEST (¿se prueba y con cuánto?), muestra o compra de stock (¿se gasta?), mejora sugerida por el Escritor de SOPs, o falla que se repite 3 turnos. Revisa también las pendientes que ya existen y quita las que no sean de plata. Nada de pedirle búsquedas, revisiones de precios, correr comandos ni trabajo intermedio: eso lo hacen los agentes (el Comprador `/comprador` corre en su Mac con Chrome). Si para llegar a la decisión hace falta algo que solo él puede hacer (iniciar sesión, enviar un mensaje a un proveedor, pedir una muestra), júntalo **dentro** de esa decisión de plata como pasos listos para copiar (ej. el `mensaje_sugerido` de `mayoristas_chrome.json`), y solo cuando el producto ya pasó todo lo demás con el mejor dato disponible. Forma: `{"id":"D-NNN","fecha","tema","pregunta","opciones":[2-3],"recomendacion","por_que","productos":[]}`. No repitas una decisión que ya está pendiente; actualízala si cambió. Quita las que ya no aplican.
   - `actualizado` con la hora UTC.
1. A cada producto que cambió, agrégale una línea en `historial`.
2. Actualiza `tablero.actualizado`.
3. Agrega a `datos/registro.json.turnos` (al inicio de la lista; guarda solo los últimos 200):
```json
{"inicio":"...","fin":"...","acciones":["..."],"agentes":["..."],"detalle_agentes":[{"agente":"nombre-del-archivo-del-agente","productos":["P-..."],"resultado":"ok|falla","nota":"1 frase: qué hizo o por qué falló"}],"fallas":["..."],"busquedas_aprox":0,"embudo":{"cola":0,"filtrado":0,"proveedores":0,"finanzas":0,"juez":0,"TEST":0,"HOLD":0,"KILL":0,"descartado":0},"resumen":"2-3 frases en español simple"}
```
4. Valida que todos los JSON de `datos/` se puedan leer (`python3 -m json.tool archivo > /dev/null`).
5. Si en algún momento guardas a mitad de turno, el registro se agrega igual solo al final, una vez.
6. `git add datos && git commit -m "Turno <fecha hora UTC>: <resumen corto>" && git push`. Si el push falla por cambios remotos: `git pull --rebase` y vuelve a hacer push. Si sigue fallando, explícalo en tu respuesta final.

Termina con un resumen de 3-5 líneas del turno.
