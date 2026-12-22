# Agencia de dropshipping — sistema nuevo (desde 2026-12-11)

**Objetivo:** que el dueño solo tenga que decir "pongo la plata". El equipo encuentra productos que ya se venden, busca proveedores en todo internet (no solo Dropi) con su contacto, hace todas las cuentas y entrega una **ficha** por producto: cuánto poner, cuánto se gana, cuánto se puede perder como máximo, a quién escribir y qué decirle.

El dueño no sabe de dropshipping ni tiene contactos de proveedores: todo se le explica en español simple, con pasos cortos.

## Etapa actual: BASES (desde 2026-12-14)
El dueño decidió **no partir con ningún producto todavía**. Primero se arman las bases: (0) decisiones del dueño (plata total, tiempo, quién confirma, regla de aprobación), (1) aprender cómo funciona, (2) dejar el negocio en regla, (3) armar las cuentas para vender, (4) conseguir números reales, (5) estándar para cotizar (preguntas fijas, puntaje 0–10, 3 escenarios en la calculadora), (6) el día a día. Todo está en `manuales/bases/` y el avance en `datos/bases.json` (se muestra arriba en `fichas.html`).
- **Decisiones del dueño (2026-12-14):** plata total $250.000 (3 pruebas + $20.000 de reserva en Dropi); **tope de pérdida $130.000** (si se llega, se para todo); el dueño confirma los pedidos por WhatsApp, mañana (7:30–8:30) y noche (19:00–21:00). No proponer gastos que superen esto sin preguntar.
- El equipo **sigue buscando** productos y armando fichas (la búsqueda nunca para), pero **no se le pide al dueño** que contacte proveedores, pida muestras ni ponga plata hasta que él diga que terminaron las bases. Las fichas LISTO quedan guardadas "para después".

## Cómo trabaja el equipo (5 puestos)
| Puesto | Dónde | Cuándo | Qué deja |
|---|---|---|---|
| 1. **Escuela** (`.claude/agents/escuela.md`) | nube | 1 vez al día (en el turno) | lecciones con fuente en `manuales/lo_aprendido.md` y `datos/escuela.json` |
| 2. **Cazador de ganadores** (`.claude/commands/cazar.md`) | Mac, Chrome | cada 3 h | productos que ya se venden (anuncios 30+ días en Chile y Latinoamérica, más vendidos de AliExpress/Amazon) en `datos/caza.json` |
| 3. **Buscador de proveedores** (`.claude/commands/proveedores.md`) | Mac, Chrome | 11:00 y 19:00 | proveedores de AliExpress, CJ, Alibaba, Made-in-China, Chile y Dropi, **con correo/WhatsApp/teléfono/página** y mensaje listo, en `datos/proveedores_global.json` |
| 4. **Financista** (`herramientas/ficha_decision.py`) | nube y Mac | con cada proveedor | costo puesto en Chile (IVA, aduana), ganancia por venta, plata total y pérdida máxima |
| 4b. **Analista de producto** (`.claude/commands/analista.md`) | Mac, Chrome | 14:00 y 22:00 | reseñas (qué falla, riesgo de devolución, qué no prometer) y archivo de anuncios ganadores (ganchos, ofertas, 3 ideas de anuncio) en `datos/analisis.json` |
| 5. **Juez + Abogado del diablo** → **Ficha** (`.claude/commands/turno.md`) | nube | cada 4 h | `datos/fichas.json`: LISTO / FALTA / DESCARTAR, con pasos para el dueño |

Además: `filtro-regulatorio` revisa lo legal (SEC, ISP, marcas, prohibidos) de cada candidato nuevo; si descarta algo pero una versión parecida pasaría, deja una **pista** (`datos/pistas.json`) que el Cazador busca. El Cazador usa tres herramientas (2026-12-17): `herramientas/espia_tienda.js` + `espia.py` (**espía de tiendas**: catálogo y "más vendidos" de las tiendas seguidas con historial → señales ESTABLE/SUBE/NUEVO/SACADO en `datos/espia/`), `herramientas/banco.py` (**banco de búsquedas** por categoría y país → mapa de oportunidades afuera vs Chile en `datos/banco_busquedas.json`) y `herramientas/puntaje_ganador.py` (**puntaje 0–100** de la prueba de venta, con castigo por temporada y por rival más barato). Desde 2026-12-18 además: `herramientas/packs.py` (**armador de packs**: para ganadores chilenos de $20–40 mil prueba venderlos de a 2 o 3 en $45–60 mil, saliendo 10% más barato por unidad que la tienda chilena, y dice hasta cuánto puede costar cada unidad → `datos/packs.json`), `herramientas/espera.py` (**lista de espera**: productos con señal a los que les falta tiempo, con fecha para revisarlos → `datos/en_espera.json`) y la **segunda mirada de costo** (precio mayorista de Alibaba/Made-in-China antes de descartar por costo un producto con venta fuerte). `herramientas/filtro_ml.py` (**filtro de MercadoLibre**, aprobado por el dueño 2026-12-22: antes de buscar costos o anotar un candidato se mira MercadoLibre; si el mismo modelo está más barato y no podemos igualarlo sobre $45.000, no se anota → `datos/filtro_ml.json`). `herramientas/ml_piso.js` + `piso_ml.py` (**búsqueda al revés**, 2026-12-22: parte de lo más vendido en MercadoLibre a $50–80 mil, bota lo que tiene un parecido bajo $45.000 y dice hasta cuánto puede costar lo que queda → `datos/piso_ml.json`; MercadoLibre se usa solo para mirar, no para vender). `herramientas/dropi_catalogo.py` (**catálogo de Dropi**, 2026-12-22: foto diaria de precio y stock con el conector oficial, solo lectura; cruza lo que venden las tiendas espiadas con lo que hay en Dropi a un costo que pasa la cuenta → `datos/dropi_oportunidades.json`; las fotos completas quedan solo en el Mac, `datos/local/`). `herramientas/rendimiento.py` mide qué fuente rinde (embudo por fuente → `datos/rendimiento.json`) y el Cazador le da más tiempo a la mejor. `herramientas/causas.py` cuenta **por qué se caen los productos** y qué tendría que cambiar para que pasaran, sin cambiar reglas (→ `datos/causas.json`, en la página). `herramientas/revisar_datos.py` es el **revisor de salud** (productos trabados, links que faltan, agentes que no corren): lo corre cada turno y deja `datos/salud.json`, que se ve en `fichas.html`.
Camino de un producto en `datos/ganadores.json`: `busca_proveedor` → (`falta`) → `lista` o `descartado`.

## Reglas para todos
- Español simple. Dato **real** = link **y** fecha que muestran ese producto y precio; si no, es **estimado** y se dice cómo se estimó. Nunca inventar precios, ventas, proveedores, correos ni teléfonos.
- **Primero el ganador, después el proveedor.** Ganador = anuncios del mismo producto activos 30+ días (Biblioteca de anuncios de Meta) o ventas públicas altas (+1.000 vendidos, nota ≥ 4,5).
- **Proveedores de todas partes**, no solo Dropi. Siempre con forma de contacto pública y mensaje listo para que el dueño lo envíe.
- Canal de venta: anuncios (Meta) + pago contra entrega en Chile. **Regla para aprobar (dueño, 2026-12-14):** precio de venta **$45.000–$60.000**, gana ≥ 20% y ≥ $3.000 por venta en el escenario **medio** (anuncio $8.000, 20% rechazo) y en el **pesimista** (anuncio $12.000, 30% rechazo, sin factura) **pierde como máximo $3.000 por venta** (ajuste del dueño 2026-12-17; antes $0). El Cazador ya no usa atajos de costo (4x, ≤ $5.000 por unidad en packs): decide la calculadora. Lo calcula `ficha_decision.py` (`pasa`). Vender en MercadoLibre sigue en pausa, pero el dueño lo está **aprendiendo** como segundo camino (2026-12-22, `manuales/bases/13_version_chica.md`: comprar 3 unidades y vender ahí); no cambia lo que buscan los agentes. Las pruebas de venta quedan para el final, cuando él lo diga.
- Nunca: alimentos, suplementos, bebidas, comida de mascotas, cosméticos para la piel, medicamentos, promesas médicas, marcas ajenas. Masajeadores y eléctricos sí, avisando SEC; **fuera los masajeadores con EMS/TENS** (pulsos eléctricos, electroestimulación: decisión del dueño 2026-12-17).
- Preferir productos de todo el año. La búsqueda nunca para.
- Los agentes **no** inician sesión, no compran, no envían mensajes, no publican, no gastan, no resuelven captchas. Lo que exige al dueño se le deja escrito, paso a paso.
- En el Chrome del dueño: abrir pestaña propia y cerrarla; nunca tocar la del panel ni "Mesa Mágica".

## Quién escribe qué
- Mac (Chrome): `caza.json`, `filtro_ml.json`, `piso_ml.json` y `dropi_oportunidades.json` (Cazador), `proveedores_global.json` (Buscador), `analisis.json` (Analista), `pa01_seguimiento.json`.
- Nube (Director del turno): `ganadores.json`, `fichas.json`, `escuela.json`, `registro.json`, `vistos.json`, `manuales/lo_aprendido.md`.
- Dueño: `entradas_dueno.json` y `caja.json`.

## Página para el dueño
`fichas.html` (GitHub Pages): las fichas listas para decidir, lo que falta, qué aprendió la Escuela y si el equipo está funcionando. `index.html` solo redirige a `fichas.html`; el panel viejo está en `panel_viejo.html` (sus alarmas son del sistema anterior).

## Lo que quedó de antes
- Prueba **PA-01** (set collar "Te amo en 100 idiomas" + caja rosa eterna LED; antes P-222, ahora **G-001**): `ensayos/prueba_anuncios_2026-12.md`, material en `ensayos/prueba_anuncios_set_material.md`.
- El sistema anterior (28 agentes, 18 mentores, MercadoLibre, equipos por página) está en `archivo/` y `archivo/CLAUDE_viejo.md`; `datos/tablero.json` queda como historial. Manuales útiles: `manuales/errores_a_evitar.md`, `manuales/abrir_negocio.md`, `manuales/hoja_de_ruta.md`.
