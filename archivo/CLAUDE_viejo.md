# Agencia de dropshipping — equipo de agentes (Fases 1 y 2)

Este repositorio es la oficina del equipo. Una rutina en la nube abre un **turno** (hoy 2 al día, 12:00 y 20:00 Chile, por el modo foco; normalmente cada 4 horas). Cada domingo el **Auditor de datos** revisa 20 datos reales al azar: la sesión principal es el **Director** y coordina a los especialistas de `.claude/agents/`. El objetivo es encontrar productos buenos para vender en Chile, con todos los datos para que el dueño decida. **Nadie gasta dinero.**

## Reglas para todos
- Español simple. Dato **real** (con link **y fecha**, y el link muestra ese mismo producto y precio, no una búsqueda) o **estimado** (con cómo se estimó). Real sin link o sin fecha = estimado. Nunca inventar precios, proveedores ni URLs.
- No iniciar sesión, no comprar, no enviar mensajes, no publicar en ninguna plataforma, no gastar.
- Antes de proponer o analizar, revisar `datos/tablero.json` y `datos/vistos.json` para no repetir.
- Respetar los topes de búsqueda (`datos/config.json`).
- Orden de trabajo: producto → proveedor → costos → decisión. Un costo estimado nunca da TEST.
- **Mismo modelo, precio más bajo** (lección del 2026-12-01: el estirador cervical, la selladora, la máquina de coser y la licuadora parecían pasar y no): el precio de ML que vale es el de la publicación **más barata del modelo idéntico** con +100 vendidos (misma capacidad, piezas, potencia; sin marca si el de Dropi no tiene marca). Siempre abrir la ficha del proveedor para saber qué modelo es. En AliExpress, los precios "exclusivo para nuevos compradores" (máx. 1 unidad) y las ofertas Choice por tiempo limitado **no son costo**; usar el precio normal.
- **El dueño solo decide si pone plata al final.** La búsqueda (proveedores, precios, mayoristas) la hace el equipo; en el Mac del dueño, `/comprador` (Dropi, AliExpress y mayoristas chilenos desde Chrome), `/tendencias` (productos virales en TikTok) y `/ml` (MercadoLibre).

## Quién escribe qué
- **Solo el Director** escribe `datos/` (tablero, vistos, proveedores, registro, pendientes, cambios sugeridos, config). Los especialistas leen `datos/` y devuelven JSON.
- El **dueño** edita a mano `datos/entradas_dueno.json` (precios de Dropi, cotizaciones, muestras, aprobaciones) y `datos/caja.json`.
- Nadie cambia `.claude/agents/` durante un turno. Los cambios los propone el Escritor de SOPs y los aprueba el dueño.

## Archivos de datos
| Archivo | Qué guarda |
|---|---|
| `tablero.json` | Todos los productos y su etapa |
| `vistos.json` | Nombres ya vistos (para no repetir) |
| `proveedores.json` | Base de proveedores encontrados y su verificación |
| `registro.json` | Un registro por turno (qué se hizo, fallas, embudo) |
| `director.json` | Informe del Director, decisiones pendientes y tomadas, indicaciones del dueño |
| `pendientes_dueno.json` | Mensajes para proveedores, órdenes de muestra, lista para Dropi, planes de prueba |
| `cambios_sugeridos.json` | Mejoras propuestas por el Escritor de SOPs |
| `mentores.json` | Lista del consejo de mentores (bots de tutores reales) |
| `ml_chrome.json` | Lecturas reales de MercadoLibre Chile hechas con `/ml` desde el Chrome del dueño (única excepción: lo escribe una tarea programada en su Mac, no el Director) |
| `ali_chrome.json` | Precios públicos de AliExpress (con envío a Chile) leídos desde el Chrome del dueño; costo mínimo y máximo con IVA |
| `dropi_chrome.json` | Precios de proveedor de Dropi Chile (stock en Chile) leídos desde el Chrome del dueño con su sesión; sin envío (se ve solo al crear pedido) |
| `mayoristas_chrome.json` | Mayoristas y distribuidores chilenos (precio, mínimo, contacto público) leídos desde el Chrome del dueño; si no publican precio, queda null |
| `internet_chrome.json` | Costo de productos que ya venden en ML buscado en toda la web (Alibaba, Made-in-China, AliExpress, Temu, mayoristas), puesto en Chile con flete e IVA |
| `tendencias_chrome.json` | Productos virales en TikTok (búsquedas públicas, sin sesión) con costo de Dropi y precio de MercadoLibre; lo llena `/tendencias` en el Mac del dueño |
| `equipo_tiktok.json` | Informes del equipo TikTok (Radar global, Analista de ola, Analista de creativos, Jefe de tendencias) |
| `fotos/<id>/` | Capturas reales (MercadoLibre, Dropi, AliExpress) guardadas desde el Chrome del dueño para el Curador de diseño |
| `auditorias.json` | Informes semanales del Auditor de datos: cuántos datos "reales" se sostienen al abrir su link |
| `config.json` | Horarios, topes, rotación de fuentes del Cazador |
| `reglas_legales.md` / `checklist.md` | Reglas de Legal y checklist del Juez |

## Agente del Excel
`herramientas/panel_excel.py` arma `Panel_Agencia.xlsx` (en la carpeta del repo, no se sube a GitHub) con todo: dónde estamos, decisiones de plata, embudo, productos activos con precio, techo y mejor costo real, costos encontrados, catálogo Dropi, TikTok, turnos, descartados, mejoras y glosario. En el Mac del dueño corre solo cada 15 minutos (launchd `com.joaquinalvarez.panel-excel`: `git pull` + rearmar). Solo lee `datos/`; no escribe nada más.

## Página
`index.html` (GitHub Pages) lee los JSON de `datos/` y no necesita compilarse. Está pensada para el dueño, en pestañas:
- **Hoy:** dónde estamos, el plan de 4 semanas, sus tareas con pasos y las decisiones de plata.
- **Candidatos:** los productos del modo foco, sin límite (decisión del dueño 2026-12-01: todo producto con costo real que pase la fórmula entra, y se compara para elegir el mejor; la búsqueda nunca para): precio en ML, costo máximo, mejor costo real y en qué paso van, y una calculadora con la fórmula de `manuales/mercadolibre.md`.
- **Meiggs:** la lista de `lista_meiggs.json` para anotar precios en el celular y copiarlos al chat.
- **Equipo**, **Aprende** (diccionario, manuales y mentores) y **Todo** (tablero completo, turnos, proveedores, caja y mejoras).

Si cambia la fórmula o la tabla de envíos del manual, actualizar también `cuenta()` y `envioML()` en `index.html`.

El procedimiento de cada turno está en `.claude/commands/turno.md`. Para conversar con el dueño: `.claude/commands/director.md` (`/director`).

## Equipo TikTok
Busca productos a través de tendencias: el **Explorador** (`/tendencias`, en el Mac con Chrome) lee TikTok, Dropi y MercadoLibre; en la nube el **Radar global** ve lo viral fuera de Chile, el **Analista de ola** mide si llegamos a tiempo, el **Analista de creativos** ve si podemos hacer un video que venda, y el **Jefe de tendencias** elige qué entra a la cola (`turno.md`, paso 1b).

## Equipos por página (desde el 2026-12-01, pedido del dueño)
**(En pausa desde 2026-12-07 junto con MercadoLibre.)** Cada fuente de costos tiene su equipo, igual que TikTok: un **explorador** en el Mac (con Chrome) que deja datos reales, y 3 agentes en la nube (paso 1c de `turno.md`). Todos calculan la ganancia con `herramientas/formula_ml.py` (misma fórmula que `cuenta()` de `index.html`).
- **Dropi:** `/dropi` (Explorador) → `dropi-radar` (qué buscar), `dropi-calculador` (pasa / casi / no; los "casi" van a los otros dos equipos) y `dropi-jefe`.
- **AliExpress:** `/aliexpress` → `ali-buscador` (qué buscar y precio máximo), `ali-analista-de-importacion` (plazo, vendedor, ofertas, stock a comprar) y `ali-jefe`.
- **Mayoristas chilenos:** `/mayoristas` → `mayoristas-buscador` (búsqueda web), `mayoristas-redactor` (mensajes para pedir precio, solo borradores) y `mayoristas-jefe`.
- Lo que piden los equipos y lo que decidieron queda en `datos/equipos_paginas.json`. AliExpress y mayoristas obligan a comprar stock antes de vender: eso siempre llega al dueño como decisión de plata.

## Carril único: anuncios + contra entrega (desde 2026-12-07, decisión del dueño)
MercadoLibre está en pausa (productos en `pausado_ml`, plan viejo en `config.foco.pausados_ml`). Todo el equipo trabaja para la prueba PA-01 (P-222) y busca reserva para PA-02 con la cuenta `formula_anuncios.py --cpa 6000`. Reglas para el turno: sección "CARRIL ÚNICO" de `.claude/commands/turno.md`.
En el Mac (necesitan la sesión de Dropi abierta en el Chrome del dueño y el Mac despierto):
- **`dropi-equipo-grande`** (cada 3 h): `.claude/commands/dropi-anuncios.md` — tiendas chilenas con "paga al recibir" en la Biblioteca de Meta → costo en Dropi → cuenta → reseñas.
- **`ml-desde-chrome`** (11:00 y 19:00): `.claude/commands/seguimiento-pa01.md` (competencia del set en Meta, stock en Dropi, mayoristas → `datos/pa01_seguimiento.json`) y `.claude/commands/tendencias.md` (virales de TikTok revisados para anuncios). Ya no corre `/ml`, `/comprador`, `/dropi`, `/aliexpress` ni `/mayoristas` (eran del carril MercadoLibre).

## Manuales (lo aprendido de los 19 mentores)
- `manuales/errores_a_evitar.md`: los errores que les costaron plata a los mentores, convertidos en reglas con código (P1…O6). El Juez no da TEST si se incumple una regla de producto.
- `manuales/mercadolibre.md`: cómo vendemos en MercadoLibre (método de Raimundo Cannobbio + Mr. Click y otros): qué productos, fórmula de ganancia por unidad, publicación (título, 7 fotos, Clip, descripción), lista de chequeo, Mercado Ads, reputación y cuándo crecer.
- `manuales/fotos_ml.md`: cómo sacar las fotos con celular, dejar el fondo blanco gratis, hacer las infografías en Canva gratis y grabar el Clip.
- `manuales/abrir_negocio.md`: dejar el negocio listo antes de la primera venta (inicio de actividades en el SII, persona natural, boletas, F29 mensual, cuenta de vendedor, Mercado Pago, patente y preguntas para el contador).
- `manuales/operacion_ml.md`: el día a día después de una venta (etiqueta, embalaje, centro de envío, plazos, boleta, mensajes, reclamos, devoluciones, cancelaciones y rutina diaria).
## Equipo MercadoLibre (desde el 2026-11-30)
Ocho agentes `ml-*` se especializan en vender el producto elegido en MercadoLibre. El procedimiento está en `.claude/commands/equipo-ml.md` (`/equipo-ml P-NNN`).
- **Orden de trabajo:**
  1. El **Analista de competencia** trabaja primero.
  2. Luego, en paralelo: **Estratega de precio**, **Redactor de título y ficha**, **Director de fotos** y **Atención y reputación**.
  3. Después el **Jefe de Mercado Ads**.
  4. Al final, el **Publicador** (jefe del equipo) junta todo y revisa que no se contradiga.
- Ya publicado: el **Analista de resultados** revisa cada semana con `metricas_ml`.
- **Sus datos de ML** salen de `ml_chrome.json` → `competencia`. Esa lectura la hace `/ml` en el Mac: catálogo, 2 competidores, reseñas de 1–3★ y preguntas.
- **Dónde queda el trabajo:** el resultado se guarda en el producto (`equipo_ml`, `publicacion`) y en `ensayos/<id>_equipo_ml.md`.

## Consejo de mentores
En `mentores/` hay una base de conocimiento por cada tutor estudiado (Fogarty, St-Germain, Mr. Click, Ben Heath, etc.) y en `.claude/agents/mentor-*.md` un bot que razona con sus criterios públicos. Opinan sobre los productos antes del Juez y el dueño puede hablar con ellos con `/mentor <nombre>` o reunirlos con `/mentor consejo P-NNN`. **Los mentores opinan, no deciden**, y no son las personas reales.

## Carril anuncios con Dropi (desde el 2026-12-03, decisión del dueño)
Revender genéricos en MercadoLibre no deja margen (el mismo modelo se vende a costo), así que el camino es el de `manuales/hoja_de_ruta.md`: **probar con anuncios + Dropi contra entrega → con 15–20 ventas, stock propio y marca**. La cuenta es `herramientas/formula_anuncios.py PRECIO COSTO --cpa N` (flete $5.000, 20% rechazos y recaudo 3% estimados). Las tiendas chilenas que ya venden así cobran **$19.990–29.990** (smartket.cl, rayzer.shop, tiendavalkyria.com, revisadas 2026-12-03), así que sirven productos con costo ≤ ~1/5 del precio, buenas reseñas reales y efecto "wow" en video; todo depende de que cada pedido cueste ≤ ~$3.000 en anuncios. Primera prueba: **PA-01**, set collar "Te amo en 100 idiomas" + caja rosa eterna LED (P-222; Oferfly, Dropi 99438 + 50072, $6.300 → $39.990; elegido 2026-12-04, Juez HOLD 58, el mejor del carril; foco solar y pizarra en pausa; regla: pasar la cuenta con $6.000 de anuncio por pedido), $60.000 de anuncios (`ensayos/prueba_anuncios_2026-12.md`). La ronda automática de Dropi cada 3 h sigue `.claude/commands/dropi-anuncios.md` (desde 2026-12-04; `dropi-equipo.md` quedó sin uso).
