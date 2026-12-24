# Cómo vendemos en MercadoLibre — nuestro método

> Base: el método de **Raimundo Cannobbio** (ET Brands, `mentores/cannobbio.md`; sobre todo la entrevista Haciendola E78). Se completa con Mr. Click (reputación y postventa), Mark Builds Brands (orden de fotos y título), Koenig/Pecka (ortografía y descuentos), Biaheza (compra de prueba), Ben Heath (cuándo tocar los anuncios) y St-Germain (reglas de corte).
> Las cifras de Cannobbio son autodeclaradas. Lo que dice "**[agencia]**" es una adaptación nuestra.
> **Lo leen:** Cazador, Analista de marketplaces, Analista de margen, Fijador de precios, Curador de diseño, Publicador, Juez y Director.
> **Desde el 2026-12-23 MercadoLibre es el canal principal (decisión del dueño).** Ese día se volvieron a leer los costos oficiales: la tabla de envío está igual y ahora tenemos la **comisión de cada rubro** en `datos/ml_comisiones.json` (335 rubros). La cuenta la hace `herramientas/formula_ml.py`; la búsqueda de productos, `herramientas/ml_caza.py`.
>
> **Actualizado el 2026-11-30** con las reglas oficiales de ML Chile (sección 8) y con tres vendedores chilenos reales: Cossio, Rodríguez y Saavedra (`mentores/vendedores-ml-chile.md`). Si una cifra oficial contradice a un mentor, **manda la oficial**.

## 1. Qué productos buscamos
**Tiene que cumplir todo esto (Cannobbio, salvo donde se indica otra fuente):**
1. **Demanda constante:** se compra todo el año, sin temporada ni moda.
2. **Ventas probadas en ML Chile:** +100 vendidos en el top 10, o ventas estimadas ≈ reseñas ÷ 0,08. El autocompletado del buscador también es una señal.
3. **Cabe en una caja de zapatos**, ojalá pesa menos de 500 g (Andrey) y no es frágil.
4. **Se devuelve poco:** sin tallas, sin piezas que fallen, nada que se coma ni se aplique en la piel.
5. **Sencillo de explicar y diferenciable:** pack, ángulo, especificación mejor o fotos propias.
6. **Precio de venta entre $10.000 y $19.989** (ideal, por ejemplo $19.890). **Desde $19.990 exacto** el envío gratis es obligatorio y nos cuesta ~$3.050 en lugar de ~$1.000 (oficial, sección 8). Se puede vender más caro, pero el margen tiene que aguantarlo.
7. **Sin SEC, marca, copia ni patente.** Lo recargable, solo con sello SEC.
8. **Brecha grande entre costo y valor percibido.** Su caso fue costo $10–12 mil y venta a $45 mil.

**Señales de alerta en la búsqueda de ML:**
- 7 o más de 10 llegan mañana o son Full, y no tenemos stock en Chile → no competimos. **[agencia]**
- Una marca dominante con miles de ventas → llegamos tarde (Fogarty).
- Los internacionales están más baratos que nuestro costo → guerra de precios.

## 2. Números: precio y ganancia por unidad
**Reglas (Cannobbio):**
- Precio de venta ≥ **2,5 veces el costo puesto en Chile** (los mentores dicen 2 a 2,5; usamos lo más exigente). Es nuestro techo: costo ≤ 40% del precio.
- Margen bruto ≥ 50%.
- Margen de contribución ≥ 20%, ojalá 25–30%.

**Costos de vender en ML** (~30% del precio, Cannobbio). Verificar siempre en la calculadora oficial de ML.
- Comisión: en publicación clásica, **8–17% según la categoría** (oficial). Desde el 2026-12-23 usamos la del rubro: `python3 herramientas/formula_ml.py --comision_de "<rubro>"` (ej.: organización y cocina 14%, mascotas e iluminación 15%, juguetes y textiles 16%, herramientas 12%). Dentro de un rubro puede cambiar 1 o 2 puntos: antes de publicar se confirma la categoría exacta en mercadolibre.cl/landing/costos-de-venta. Si el rubro no está, 17%. **[agencia]**
- Envío (oficial, reputación verde o sin reputación, producto nuevo; tabla de la sección 8):
  - **Siempre pagamos un cargo**, aunque el comprador pague el despacho.
  - Precio de $9.990 a $19.989: **$1.000** hasta 0,3 kg y $1.060 entre 1 y 1,5 kg.
  - Precio desde $19.990: envío gratis obligatorio, **$3.050** hasta 0,3 kg y $3.400 entre 1 y 1,5 kg.
  - Con reputación amarilla sube.
- Publicidad: TACOS sano 5–7%. Usamos 6%.
- Devoluciones: 1–2%. Usamos 2%.

**Fórmula de ganancia por unidad** (P = precio con IVA, C = costo con IVA) **[agencia]**:
```
IVA a pagar       = P × 0,19/1,19  −  (C × 0,19/1,19 si el proveedor da factura; si no, 0)
Ganancia/unidad   = P − IVA a pagar − P×comisión del rubro − envío − P×6% (Ads) − P×2% (devoluciones) − C
```
Con la herramienta: `python3 herramientas/formula_ml.py <P> <C> --comision <%> --peso <kg> --unidades <cuántas se compran>`. Además muestra el **escenario malo** (hay que bajar el precio 10%, la publicidad sube a 10%, las devoluciones a 4% y no hay factura; son supuestos nuestros, no datos) y cuánta plata hay que poner.
**Se aprueba solo si:**
- ganancia/unidad ≥ **20% de P**;
- ganancia/unidad ≥ **$2.000** (el dueño la bajó de $3.000 el 2026-12-23, solo para MercadoLibre: "Sí, bájalo a $2.000"; en anuncios sigue $3.000);
- **C ≤ 40% de P**;
- en el escenario malo pierde **como máximo $3.000** por venta (misma tolerancia que el dueño fijó para anuncios);
- la compra completa de unidades cabe en **$75.000** (con `--unidades`, la herramienta lo resume en `pasa_todo`).

**P es el piso, no el precio del más vendido** (2026-12-23): el **mismo producto** (mismas piezas, medida y material) más barato que ya vendió 100 o más, anotado con cuál aviso se comparó. En 22 categorías revisadas ese día, el más vendido costaba hasta 3 veces el piso (pelota de pilates de 75 cm con inflador: $15.990 el más vendido; la misma desde $5.990 con +100 vendidos y $6.590 con +1.000). Ese día también se anotaron 4 pisos de productos más chicos o más simples: no valen (`manuales/detalles_que_deciden.md`, "Antes de decir que es el mismo").

Si el proveedor no da factura, recalcular sin descontar su IVA. Muchas veces por eso no da.

**Ejemplo:** P = $14.990, C = $5.500 con factura, envío $1.000 (tarifa oficial hasta 0,3 kg):
- IVA a pagar ≈ $2.393 − $878 = $1.515
- Comisión $2.548 + Ads $899 + devoluciones $300
- Ganancia ≈ 14.990 − 1.515 − 2.548 − 1.000 − 899 − 300 − 5.500 = **$3.228 (21,5%)**: aprueba justo.

## 2b. Avisos internacionales: quién pone el precio más bajo (revisado el 2026-12-23)
En MercadoLibre Chile hay avisos que despachan **desde afuera** (dicen "internacional" y llegan en semanas). Con el filtro "Internacional" de Hogar y Muebles se ven productos con miles de ventas a $2.500–6.500: paños de microfibra x20 a $3.446 (+10.000 vendidos), set de 3 cajas organizadoras a $5.843 (+1.000), proyector astronauta a $6.100 (+1.000), pack de 4 barras LED con sensor a $6.265 (+5.000). Fuente: `listado.mercadolibre.cl/hogar-muebles/_NoIndex_True_SHIPPING*ORIGIN_10215069`, 2026-12-23.

Qué se comprobó ese día, en 4 búsquedas separando avisos de Chile y de afuera (`herramientas/ml_rapido.js`, última columna):
- **El precio bajo no es culpa de esos avisos.** Los vendedores **de Chile** con 100 o más ventas ya están ahí: pelota de pilates 75 cm con inflador $5.990 (`/pelota-pilates-75-cm`, sin ningún aviso internacional entre los que venden), cortina de baño waffle 180×180 $3.990 (`/cortina-bano-waffle`), proyector astronauta $5.862 con +10.000 vendidos (`/proyector-galaxia-astronauta`; el internacional vale $6.100).
- **El aviso internacional no es un costo.** El pack de 4 barras LED de 30 cm vale $6.265 en el aviso internacional y **$12.100 + IVA** en AliExpress eligiendo la variante real "30 cm, 4 unidades" (`es.aliexpress.com/item/1005008283354535.html`, 2026-12-23; la portada muestra $2.871, que es 1 barra de 10 cm). Son $3.600 por barra puesta en Chile y en MercadoLibre un vendedor de Chile la vende a $4.490–5.660: no da.
- **Conclusión para los agentes:** el piso se toma igual, sea de Chile o internacional. Saber de dónde despacha sirve para explicar el motivo, no para subir el precio de la cuenta. Cambiar eso (comparar solo con vendedores de Chile) sería cambiar una regla del dueño.

## 2c. Por qué no pasa nada todavía: se midió el 2026-12-23
El dueño preguntó si había que ajustar las reglas. Se probó con los datos guardados (`datos/ml_caza.json`, `datos/dropi_oportunidades.json`, `datos/packs.json`):
- **Hasta cuánto puede costar la unidad** (sin factura, comisión 14%, hasta 0,3 kg; con el mínimo de $2.000 por venta que rige desde ese día): a $7.990 → $2.156 (27%) · $9.990 → $3.197 (32%) · $12.990 → $4.460 (34%) · $14.990 → $5.300 (35%) · $17.990 → $6.561 (36%) · **$19.990 → $5.352 (27%)** · $24.990 → $7.454 (30%) · $29.990 → $9.555 (32%) · $49.990 → $17.962 (36%). Con el mínimo de $3.000 de antes eran $1.156 a $7.990, $2.197 a $9.990 y $4.058 a $12.990; desde $14.990 no cambia nada, porque ahí manda el 20%.
- **Dos zonas malas.** Bajo $8.000 manda el mínimo por venta: con $2.000 pide un costo de 27% del precio o menos (con los $3.000 de antes la zona mala llegaba hasta $10.000 y pedía 22%). Entre $19.990 y $24.990 el envío gratis obligatorio se come el margen.
- **El piso está al 60% del precio del más vendido** (mediana de 12 comparaciones confirmadas): lo que la lista muestra a $16.000 termina con piso cerca de $9.600.
- **Proveedores de Chile contra el piso** (13 casos con los dos datos): cobran 42%–236% del piso, mediana 89%. No pasa ninguno, ni con 15% de ganancia, $2.000 por venta y sin publicidad; 9 de 13 pierden plata sin pedir ninguna ganancia. Ejemplos: ventilador de techo LED, Dropi $5.500 y piso $7.990; compresor a batería, Dropi $6.850 y piso $13.990; cortador de césped, Dropi $15.992 y piso $17.990.
- **AliExpress al detalle** (5 casos): 4 costaban 94% o más del piso (cargador reparador $13.800 contra $8.110; luces RGB $12.971 contra $13.734; sellador $12.200 contra $10.980; 4 barras LED $12.100 + IVA contra un aviso de $6.265).
- **Qué mueve cada regla** (109 productos vivos, con su piso o el piso típico): con el mínimo de $3.000 el costo máximo típico era 20% del precio y 36 tenían espacio para $3.000 o más de costo; con el mínimo de $2.000 es 29% y son 52 productos; bajar el 20% a 15% no cambia nada por sí solo. **Con esos números a la vista, el dueño bajó el mínimo a $2.000 ese mismo día** (solo MercadoLibre). No hace pasar ninguno de los 13 casos medidos: abre más productos donde vale la pena buscar afuera.
- **Qué significa.** En lo más vendido, el que vende barato es el que importa en cantidad. Aflojar las reglas no hace pasar nada de lo medido; lo que cambia el resultado es **a quién se le compra** y **qué producto se elige** (versiones nuevas o con pocos vendedores, cosas chicas y livianas). Las reglas de ganancia son del dueño: solo él las cambia.
- **Qué se cambió ese día.** El costo de afuera se mira sin esperar el piso (`ml_caza.py costo`), para que las 40 búsquedas diarias se gasten solo en lo que afuera sí da.
- **Lo que dio mirar afuera sin esperar el piso** (misma tarde): 17 más vendidos de categorías grandes con su precio de AliExpress al detalle, puesto en Chile con IVA (`datos/ml_caza.json` → `afuera_costo`). Costaban entre **0,56 y 3,3 veces su precio de MercadoLibre**; la mitad, 1,1 veces o más; 10 de 17 costaban lo mismo o más que el precio de venta, y ninguno bajo el 40% que aguanta la cuenta. Ejemplos: 60 globos burbuja $18.992 contra $15.985; mantel antimanchas $17.374 contra $10.990; set de 4 bandas largas $21.182 contra $10.943; pack de 6 apliques solares $26.425 contra $12.619; esquinero de ducha x3 $7.854 contra $13.980 (el más cercano, y tampoco da). **En lo más vendido de las categorías grandes, AliExpress al detalle no es un proveedor: es más caro que MercadoLibre.**

## 2d. Repuestos compatibles de electrodomésticos chicos: la primera rama donde el costo de afuera sí es una fracción (abierta el 2026-12-23)
**Qué se midió.** Dos repuestos elegidos a mano, con su precio de AliExpress puesto en Chile con IVA comprando 10 unidades (el precio "≥ 10 Uds" baja cerca de 18%):

| Repuesto | Afuera, por kit | Link (2026-12-23) | Visto en MercadoLibre (sin confirmar) | Hasta cuánto puede costar |
|---|---|---|---|---|
| Kit filtros Dyson V7/V8: 1 prefiltro + 1 filtro HEPA posterior | **$4.864** (10 kits: $48.635) | es.aliexpress.com/item/1005003717320954.html · 1.000+ vendidos · nota 4,8 (159) | $13.500–17.700 | $5.001 a $14.990 · $5.401 a $15.990 |
| Kit robot Xiaomi S10/S12/T12, opción "FH": cepillo central + 2 laterales + 2 filtros + mopa | **$5.855** (10 kits: $58.548) | es.aliexpress.com/item/1005005571254012.html · 500+ vendidos · nota 4,7 (67) | $19.990–21.900 | $6.202 a $17.990 · $4.952 a $19.990 · $5.953 a $22.490 |

- **Lo que falta para decir que pasan:** los precios de MercadoLibre de la tabla salieron de un buscador web (sin fecha, sin ventas, sin saber si traen las mismas piezas). No hay piso confirmado: ese día el cupo de páginas de MercadoLibre estaba gastado. A $14.990 el kit Dyson deja $3.135 por venta (20,9%, `formula_ml.py 14990 --clp 4087 --unidades 10 --comision 16`): pasa en el papel **si** el mismo kit con 100 o más ventas no está más barato que eso.
- **Por qué puede haber margen aquí y no en lo masivo:** son piezas chicas y livianas (100 g el kit de filtros, según su ficha), se recompran varias veces al año, el dueño del aparato busca por su modelo exacto y cada modelo es un mercado chico donde entran menos vendedores. Es una hipótesis: la confirma o la bota el piso de cada uno.
- **Qué hace la herramienta desde ese día:** `ml_caza.py` lee las ramas "Repuestos y Accesorios" de electrodomésticos chicos (antes vetadas por la palabra "repuesto"), baja hasta el nivel 6 del árbol y las entrega primero (`ml_caza.py primero`). Los demás repuestos (autos, motos, celulares, línea blanca) siguen fuera.
- **Mismo producto en un repuesto = mismos modelos + mismas piezas + mismo material.** V7/V8 no es V10/V11; un kit de 6 piezas no es uno de 16. AliExpress vende cada combinación como una opción distinta de la misma publicación: se abre la opción y se cuentan las piezas en su foto.
- **Calidad vista (solo ficha y reseñas, nadie lo tuvo en la mano):** las dos fichas declaran plástico; "HEPA" es palabra del vendedor, sin certificado. Reseñas de 3 estrellas o menos: 4 de 159 en el kit Dyson (2 hablan del calce del prefiltro largo: queda suelto o cuesta meterlo) y 4 de 67 en el kit Xiaomi (una "no es compatible con mi Xiaomi", una por el embalaje, dos sin texto). El riesgo que se repite es **el calce con el modelo exacto**, no el material.
- **Qué manda eso en la publicación:** el título dice "compatible con" y los modelos exactos; la primera foto muestra las piezas contadas y los modelos; nunca "original", ni el logo ni las fotos de la marca. La política de marcas de MercadoLibre para repuestos compatibles **no se ha leído: sin confirmar**; la revisa el `filtro-regulatorio` antes de que algo de esta rama llegue a la página del dueño.
- **Zona mala de precio:** entre $19.990 y unos $22.500 el envío gratis obligatorio deja menos costo máximo que a $17.990. Un kit cuyo piso cae ahí necesita costar menos de $5.000 o armarse más grande para venderse sobre $22.500.

## 2e. Con qué eligen los cazadores: criterios revisados el 2026-12-24
El dueño pidió mejorar los parámetros con que se eligen los productos, "sobre todo lo de los cazadores". Antes de cambiar nada se midió con lo guardado (`datos/ml_caza.json`).

**Qué estaba fallando (medido el 2026-12-24):**
- Los 131 más vendidos guardados salieron todos de las 22 categorías más grandes. 19 tenían el costo del **mismo** producto: costaban entre **2,0 y 9,2 veces** lo que la cuenta aguanta (los más cercanos: cepillo quita pelos 2,04; pack x3 esquinero de ducha 2,08; cubrecolchón 2,42). Ninguno cerca, y nada separa a unos de otros dentro de esa población: hay que cambiar **dónde** se busca.
- La fila de "mirar afuera" partía por **lo más vendido**. Lo más vendido es lo que más vendedores copian y lo que alguien ya importa por contenedor.
- **193 de unos 440** más vendidos leídos (44%) se botaron por costar menos de $9.990. Ese mínimo venía de cuando se pedían $3.000 por venta; con los $2.000 de hoy, a $7.990 un producto todavía puede costar unos $2.000.
- Solo se miraban afuera los de **1.000+ ventas**. En un nicho o en un repuesto, 500 ya es mucho, y quedaban guardados sin que nadie los mirara.
- Cada producto se miraba **a fondo** (opción por opción, reseñas), 3 por ronda. Con 39 en la fila eran 13 rondas para recorrerla, sin aprender nada entre medio.
- **Nada de lo medido volvía a la búsqueda:** una categoría con 3 productos lejos se seguía mirando igual que una sin medir.
- La calidad del aviso de afuera era una nota escrita a mano: no se podía exigir ni contar.

**La medida nueva: "veces".** Costo puesto en Chile ÷ costo máximo que la cuenta aguanta (`formula_ml.py`, con las reglas del dueño). **1 o menos = pasa la cuenta de una venta.** Con eso cada categoría queda en un estado (`python3 herramientas/ml_caza.py mapa`):
- **caliente:** el mismo producto de uno pasa, con su piso confirmado · **tibia:** el mismo producto de uno quedó a 1,5 veces o menos · **fría:** 3 o más medidos y todos a más de 2 veces · **pocos datos:** el resto. Lo medido vale 60 días.

| Criterio (`ml_caza.py criterios`) | Ahora | Antes | Por qué |
|---|---|---|---|
| Precio mínimo para guardar un más vendido (`PRECIO_MIN`) | $7.990 | $9.990 | A $7.990 la cuenta deja $1.916–2.316 de costo máximo según la comisión; a $6.990, $1.326–1.675: no alcanza |
| Ventas mínimas para mirarlo afuera (`VENTAS_AFUERA`) | 500 | 1.000 | Los nichos y repuestos rara vez llegan a 1.000. **Sin calibrar:** se revisa con las primeras listas de repuestos |
| Costo máximo mínimo para buscar afuera (`MIN_TECHO_AFUERA`) | $2.000 | $3.000 | Sigue al mínimo por venta del dueño |
| Orden de la fila de afuera | espera piso → el vistazo no descartó → uno por categoría sin medir (`EXPLORAR`) → resto por espacio para el costo | lo más vendido primero | Medir pronto una de cada categoría dice cuáles sirven; sobre 1.000 ventas, vender más no adelanta |
| Mirar afuera | **vistazo** a 8 por ronda; a fondo hasta 4, solo lo que el vistazo no descarta | 3 por ronda, todos a fondo | Lo lejano se cierra con 1 o 2 páginas |
| Categorías grandes (`GRANDES_CADA`) | 1 de cada 8 páginas de más vendidos | 1 de cada 4 | 26 productos medidos en las 22 más grandes y ninguno cerca; con 20 páginas al día rinden más las chicas. No queda en cero: lo masivo se sigue muestreando |
| Categoría fría | descansa 60 días y sus productos duermen | se seguía mirando | 3 de 3 lejos en la misma lista de más vendidos |
| Vecinas de una tibia o caliente | se leen antes (hijas, hermanas, primas; no las categorías madre) | orden fijo por tamaño | Lo bueno se contagia a las vecinas; lo malo no (una categoría grande lejos no dice nada de sus nichos) |
| Calidad del aviso de afuera (`CALIDAD_AFUERA`) | nota 4,5+, 30+ reseñas, 100+ vendidos y la queja más repetida, como datos | nota a mano | Sin eso un producto no va a la mira aunque la cuenta dé |

**El vistazo (`ml_caza.py costo <id> <pesos> "<link>" --parecido --nota "<qué trae>"`).** Una búsqueda en AliExpress leída con `herramientas/ali_vistazo.js`. Se anota **lo más parecido** que trae **lo mismo o menos** y, de eso, el aviso más barato (hasta la ronda de las 03:32 del 2026-12-24 decía «el más barato del mismo tipo», y un parecido lejano no cerraba nada: ver más abajo). Si ni ese da (más de 1,3 veces el costo máximo), el producto se cierra: el mismo cuesta eso o más. Si no, pasa a mirarse a fondo. **Un vistazo solo prueba que algo está lejos:** que 12 lápices salgan baratos no dice nada de un estuche de 96, y por eso un vistazo nunca deja tibia a una categoría.

**Dos trampas de AliExpress vistas en la primera prueba:**
- **El precio de la lista es el de la opción más chica.** "Bolsas al vacío" a $3.448 era 1 bolsa de 35×50; las 10 de 50×70 costaban $31.600. "Rotuladores 12–80 colores" a $4.893 eran 12; los 36 costaban $11.600. `herramientas/ali_opciones.js` lee el precio de cada opción del aviso.
- **Precio de gancho.** "Columpio sensorial" a $1.867 era un gancho accesorio; la hamaca de 1 m costaba $7.500.

**Primera prueba con productos reales (2026-12-24, 00:15–00:20, solo AliExpress: no gastó cupo de MercadoLibre).** Precios de AliExpress con IVA 19%, links en `datos/ml_caza.json` → `afuera_parecido`:

| Más vendido en MercadoLibre | La cuenta aguanta | Afuera | Veces | Quedó |
|---|---|---|---|---|
| Estuche 96 lápices de colores, $10.590 | $3.345 | set de 96 piezas $44.625 (solo 12 colores: $3.663) | 13,3 | cerrado |
| 10 bolsas al vacío 100×70, $11.660 | $3.901 | 10 de 50×70 (más chicas) $37.604 | 9,6 | cerrado |
| Pack 12 bolsas al vacío 50×60, $9.990 | $3.197 | 10 de 40×60 $29.393 | 9,2 | cerrado |
| Set 36 plumones acrílicos, $14.990 | $5.150 | 36 colores $13.804 | 2,7 | cerrado |
| Selladora al vacío + 20 bolsas, $13.969 | $4.871 | mini de mano sin bolsas $10.829 | 2,2 | cerrado |
| Columpio sensorial con cojín, $13.890 | $4.699 | hamaca de 1 m sin cojín $8.925 | 1,9 | cerrado |
| **Estuche de crochet, $9.990** | $3.197 | la opción barata del aviso ($3.059) serían 100 marcadores de punto de plástico, no ganchillos (lo dice una reseña; foto sin ver); los kits con ganchillos del mismo aviso cuestan $10.948 (22 piezas) a $13.209 | sin medir | **no descartado:** falta ver qué trae el de MercadoLibre y encontrar el mismo kit |

Son 7 productos en unas 15 páginas de AliExpress; con la forma anterior eran 3 por ronda. 6 se cerraron y 1 sigue abierto (el crochet: la primera anotación decía "kit de 100 piezas a $3.059" y era la trampa de la opción más chica otra vez; se corrigió a los 10 minutos al leer las reseñas. **Antes de anotar un parecido barato, lee qué es esa opción**). **Los avisos de afuera de la tabla no tienen la calidad revisada** (varios son avisos nuevos sin ventas): sirven para cerrar, no para aprobar.

**Primera ronda del Cazador con vistazos (2026-12-24, 03:32–03:36, con MercadoLibre en pausa: no lo abrió).** 11 productos mirados en AliExpress en 4 minutos; el mapa pasó de 12 a 16 categorías con algo medido (0 calientes, 0 tibias, 10 con pocos datos, 6 frías).

| Más vendido en MercadoLibre | La cuenta aguanta | Afuera (vistazo) | Veces | Quedó |
|---|---|---|---|---|
| Aspiradora vertical 700 W, $26.990 | $7.755 | la más barata del mismo tipo $23.800 | 3,1 | cerrado |
| Set mancuernas 20 kg, $16.500 | $5.770 | barra y pesas de 20 kg $15.946, sin sumar el envío | 2,8 | cerrado |
| 50 discos de corte 4,5", $10.450 | $3.601 | 6 discos $8.687 | 2,4 | cerrado |
| Set mancuernas 20 kg, $19.980 | $7.198 | el mismo aviso, $15.946 | 2,2 | cerrado |
| 10 botellas de vidrio de 1 litro, $13.990 | $4.880 | 1 sola botella $10.472 | 2,2 | cerrado |
| Batería de cocina 10 piezas, $55.280 | $20.186 | el juego más barato $39.151 (el de 5 piezas $43.792) | 1,9 | cerrado |
| Set mancuernas 20 kg con pesa rusa, $28.492 | $8.641 | el mismo aviso, $15.946 | 1,9 | cerrado |
| Tornillo de banco 4", $15.190 | $5.688 | uno de 4" para taladradora $6.783 | 1,2 | abierto: falta el mismo, con su envío (pesa) |
| Cortina lino blackout 2 paños, $19.980 | $7.398 | 1 paño translúcido $8.687 (la opaca de 1 paño: $12.852) | 1,2 | abierto, y con la opaca ya cerraba |
| Maletín 150 herramientas, $17.990 | $6.921 | juego de 13 piezas $6.545 | 0,95 | abierto: 13 piezas no dicen nada de 150 |
| Olla a presión Fantuzzi 10 L, $56.990 | $20.904 | genérica de 10 L $12.138, 2 vendidos, sin nota | 0,58 | **cerrado después: es de marca** |

Lo que enseñó, y lo que se cambió ese mismo día (03:55):
- **Un parecido lejano no cierra nada.** El Cazador anotó el más barato de todos, como decía la instrucción, y dos productos quedaron abiertos sin necesidad. Ahora se anota **lo más parecido** que traiga lo mismo o menos (y de eso el más barato), con una segunda búsqueda si la primera no trae nada cercano, y la herramienta lo recuerda cuando un vistazo no descarta.
- **Una marca se coló.** Fantuzzi (como Ilko y Marmicoc) es una marca chilena de menaje: se vende por la marca y no se consigue afuera. Las tres entraron a la lista de marcas de `ml_caza.py`, y **lo que el filtro bota ya no cuenta como medida de su categoría** (`no_mide`): la olla dejaba a "Cocina y Menaje" a 0,58 veces, y eso era el precio de la marca contra un genérico.
- **Un vistazo que no descartó no es "cerca".** En el mapa de la página esas categorías ahora dicen «🔎 falta mirarlo a fondo» (campo `falta` del resumen) mientras el producto siga abierto; `ml_caza.py mapa` lo avisa igual.
- **Con MercadoLibre en pausa no se puede abrir la ficha del producto.** Si falta un dato que solo está ahí (el estuche de crochet: cuántas piezas trae), va a la lista de espera (`espera.py`) para el día en que termina la pausa y no se repite la búsqueda en cada ronda.
- **La fila se quedó sin productos "limpios".** Los 27 que quedan por mirar afuera tienen todos algún «OJO» (18 pesados o voluminosos, 4 de temporada, 3 eléctricos de 220 V, el resto de nota baja o sobre $60.000): van al final y lo más probable es que se cierren. Productos nuevos solo entran leyendo MercadoLibre, y eso vuelve el 25-dic a las 00:33.

**Qué NO cambió.** Las reglas de ganancia son del dueño y siguen igual: 20% y al menos $2.000 por venta, costo de 40% del precio o menos, escenario malo, compra de prueba de hasta $75.000 y tope de $60.000. Los vendedores reales de MercadoLibre Chile que tenemos anotados (`mentores/vendedores-ml-chile.md`) dicen ganar 5–15% neto, o sea venden a 1,6–2 veces el costo; nuestra regla pide cerca de 3 veces. Si un producto concreto queda a un paso solo por esa regla, se le lleva **ese caso** al dueño; nunca se afloja por cuenta propia.

**Qué falta saber (sin verificar al 2026-12-24):** si los nichos y los repuestos dan productos cerca (la primera lectura de repuestos iba a ser la ronda de esa madrugada, pero MercadoLibre pidió verificación y quedó en pausa hasta el 25-dic a las 00:33: ver 2f); si 500 ventas es el número correcto; si 3 medidos bastan para dormir una categoría (es una decisión práctica, no una prueba). Se revisa con `ml_caza.py mapa` cuando haya 10 categorías chicas medidas.

## 2f. Cuando MercadoLibre pide verificación: la pausa (2026-12-24)

**Qué pasó.** El 2026-12-24 a las 00:34, en la primera búsqueda del día, MercadoLibre le mostró al Cazador una verificación (captcha), la que muestra cuando sospecha de un robot. El día anterior el equipo había abierto 23 listas de más vendidos y 42 búsquedas (el tope era 20 y 40). El Cazador no la resolvió y no abrió nada más. El Chrome del Mac tiene abierta la cuenta del dueño, la misma con la que vendería.

**El hueco que había.** La regla decía "se deja MercadoLibre por ese día", pero dependía de que cada agente se acordara: las herramientas seguían diciendo que quedaban 20 páginas y 39 búsquedas, y el agente siguiente (cada uno parte de cero) lo habría vuelto a abrir. Además, en esa ronda no se miró afuera ninguno de los 39 productos que esperaban, aunque mirar afuera no necesita MercadoLibre.

**La regla ahora (la llevan las herramientas, no la memoria):**

| Situación | Qué pasa |
|---|---|
| Aparece verificación, captcha, "actividad inusual" o un muro de inicio de sesión | Nadie la resuelve ni recarga. Se corre `python3 herramientas/ml_caza.py bloqueo "<qué salió>"` |
| Pausa | 24 horas sin abrir MercadoLibre, para **todos** los agentes: ni más vendidos, ni búsquedas, ni fichas |
| Semana siguiente a la pausa | La mitad del tope: 10 listas de más vendidos y 20 búsquedas al día |
| Vuelve a pedirla en esa semana | Pausa de 3 días, y otra semana a la mitad |
| El agente se olvidó de la orden pero anotó `"mercadolibre":"bloqueado"` en la ronda | La herramienta lo ve sola y deja la pausa con la hora de esa ronda |

- `python3 herramientas/ml_caza.py cupo` trae `pausa` (hasta cuándo y por qué) o `lento`. Con pausa, `ml_caza.py siguiente`, `piso_ml.py siguiente` y `filtro_ml.py` no entregan direcciones y lo dicen. `anunciantes.py ronda` lo avisa en una segunda línea.
- `filtro_ml.py revisar … --bloqueado "captcha…"` también deja la pausa. `--bloqueado "sin cupo"` o `"pausa"` no cuentan página ni crean pausa.
- La pausa vive en `datos/local/ml_uso.json` (solo en el Mac) y viaja copiada en `datos/ml_caza.json` → `uso`, para que la nube y la página la vean. La página la muestra arriba de la sección de MercadoLibre y la revisión de salud la marca como grave mientras dura.
- **Con MercadoLibre en pausa la ronda no se pierde:** se usa en mirar afuera (`ml_caza.py afuera -n 8`; eran 12 hasta que AliExpress también pidió verificación: ver 2g), tiendas y Biblioteca de Meta.

**Qué no se sabe.** Por qué la pidió justo ahí (puede ser la cantidad del día anterior, la velocidad con que se abren las páginas o las dos) y si deja algo anotado en la cuenta del dueño. Una sola verificación no es un bloqueo de cuenta, pero es un aviso. Los números de la regla (24 horas, una semana a la mitad, 3 días) son una decisión prudente, no una medida.

**La sesión del dueño: decidido el 2026-12-24.** Se le preguntó si cerraba su sesión de MercadoLibre en el Chrome del Mac (es la cuenta con la que vendería) y respondió **«La dejo abierta»**. El equipo sigue leyendo MercadoLibre en ese Chrome, con la pausa y los topes de esta sección. **No se le vuelve a preguntar.** Sí se le avisa cada vez que MercadoLibre pida una verificación (es su cuenta), y si pasa lo de «Si se sigue repitiendo» se le propone otra forma. Los agentes no inician ni cierran sesiones. (Nunca se probó si los lectores funcionan igual sin sesión.)

**Si se sigue repitiendo.** La pausa es para molestar menos, no para pasar desapercibidos: no se agregan esperas al azar, ni otro navegador, ni nada pensado para que MercadoLibre no note la lectura. Si después de la pausa de 3 días vuelve a pedirla, los agentes dejan de leer MercadoLibre y se le propone al dueño otra forma (por ejemplo, que él mire las listas, o la vía oficial para desarrolladores de MercadoLibre, que habría que estudiar).

## 2g. AliExpress también pide verificación (2026-12-24, 03:55)

**Qué pasó.** Entre las 03:32 y las 03:36 la ronda del Cazador leyó 11 búsquedas de AliExpress y varios avisos en 4 minutos (en el Chrome del Mac); en uno de esos avisos anotó que «no mostró precio». A las 03:54, desde el otro navegador del mismo computador, una búsqueda cargó bien (60 avisos). A las 03:55, al abrir un aviso (`/item/1005012995259976.html`), AliExpress mostró **«Necesitamos comprobar que no eres un robot»** con un reCAPTCHA. Nadie lo resolvió y la pestaña se cerró.

**Lo que no se sabe.** Qué lo gatilló (la cantidad, la velocidad o que el navegador lo maneja un programa); si el aviso «sin precio» del Cazador ya era esta misma pantalla (lo más probable: la pantalla de verificación no trae ni título ni precio, y el lector no la reconocía); cuánto dura; si las búsquedas también se cierran. Tampoco se sabe si el Chrome del Mac tiene abierta una cuenta de AliExpress del dueño.

**La regla, igual que con MercadoLibre (la llevan las herramientas):**

| Situación | Qué pasa |
|---|---|
| AliExpress muestra verificación, captcha, «no eres un robot» o deslizar | Nadie la resuelve ni recarga. `python3 herramientas/ml_caza.py bloqueo "<qué salió y en qué página>" --sitio aliexpress` |
| Pausa | **24 horas** sin AliExpress para todos los agentes (búsquedas y avisos). 3 días si se repite en la semana que sigue |
| Después | **Una semana a la mitad:** 4 vistazos y 2 revisiones a fondo por ronda |
| Siempre | **8 vistazos por ronda como máximo** (se acabaron los 12 de las rondas con MercadoLibre en pausa) y sin abrir páginas en ráfaga |

**Cómo lo dicen las herramientas.** `ml_caza.py afuera` muestra la pausa y no entrega la lista; `ml_caza.py cupo` trae `ali_pausa` (o `ali_lento`), y con las dos pausas `alcanza` queda en falso para que `anunciantes.py ronda` mande una ronda de anunciantes; `revisar_datos.py` lo avisa; la página muestra una tarjeta. Los lectores `ali_vistazo.js` y `ali_opciones.js` reconocen la pantalla de verificación (solo cuando la página no trae avisos ni precio) y devuelven `VERIFICACION|…` con la orden; un aviso que no carga devuelve `SIN PRECIO|…`; y avisan si la página anterior se leyó hace menos de 20 segundos. Si una ronda anota `"aliexpress":"bloqueado"` y nadie corrió `bloqueo`, la pausa se anota sola con la hora de la ronda.

**Qué hace el equipo mientras tanto.** Lo que no necesita AliExpress: Biblioteca de anuncios de Meta, espía de tiendas, catálogos guardados de mayoristas y Dropi (`cruzar`) y Alibaba. Lo que esperaba un vistazo o una revisión a fondo, espera.

**Lo que significa.** En una misma noche los dos sitios le pidieron verificación al equipo. Hasta el 25-dic (00:33 MercadoLibre, 03:55 AliExpress) no se miden productos nuevos, y después los dos van una semana a la mitad: la cacería va a ir más lenta que hasta ahora. El principio es el de 2f: la pausa es para molestar menos, no para pasar desapercibidos. Si alguno vuelve a pedirla después de su pausa de 3 días, los agentes dejan de leer ese sitio y se le propone al dueño otra forma.

## 2h. Cacería al revés y prueba de aflojar las reglas (2026-12-24)
El dueño pidió ver productos que puedan pasar y, si hacía falta, cambiar parámetros y reglas. Se probó con números antes de tocar nada.
- **Aflojar la ganancia no rescata nada.** Con los 23 más vendidos que tienen costo de afuera medido: con la regla actual (20%, $2.000, costo 40%) pasan 0; con 15% y $1.500, 0; con 10%, $1.000 y costo 50%, 0. Al precio del más vendido (que un vendedor nuevo no puede cobrar) pasan 1 o 2 guirnaldas solares. **Las reglas de plata quedan igual**: bajarlas solo daría productos que ganan menos, no más productos.
- **Lo que cambió es por dónde se parte.** Partir de lo más vendido lleva a donde ya compite el que importa por contenedor. Partir del **mayorista** muestra primero lo que se consigue barato y después se mira a cuánto se vende (`mayoristas.py al_reves` y `medido`; quedan en `datos/al_reves.json`).
- **Primera pasada: 16 tipos medidos, 3 siguen.** Los tres son de Colorina (billeteras y tarjetero); los 8 de Solo Mayorista cayeron porque otras tiendas ya los venden a menos de lo que tendríamos que cobrar. **Ninguno está aprobado:** falta su piso en MercadoLibre.
- **El lote mínimo real importa.** Solo Mayorista figuraba con mínimo de 1 unidad en sus 306 productos y era falso (hay de 10, 50 y 100): con el mínimo real solo 164 de 305 caben en $75.000. Colorina figuraba siempre con paquete de 6 y 309 de 743 son de 12. Los dos quedaron corregidos en `mayoristas.py`. Imblasco y Sumex no publican mínimo: no entran a esta cacería.
- **Comisión de moda y accesorios sin leer:** no está en `datos/ml_comisiones.json`; se usa 17%, la más alta. Leerla en la página oficial cuando toque.
- **Quejas vistas en un tarjetero parecido (nota 3,6):** se salió el botón al usarlo y la palanca no sacaba las tarjetas. Es lo que hay que revisar en el proveedor.

## 3. La publicación
**Título:** palabras clave reales del buscador, sin marcas ajenas. Formato: producto + atributo principal + uso o beneficio + medida o cantidad. Ejemplo: "Red Protección Gatos Balcón 3x3 m Transparente Con Kit Fijación". Claro, no ingenioso (Mark). Cada palabra tiene que ser algo que la gente escribe.

**Fotos** (Cannobbio; orden según Mark):
1. **Portada:**
   - El producto ocupa **~95%** del cuadro, sobre fondo blanco, en 1.200×1.200.
   - **Sin texto, logos ni marcas de agua**: es la regla oficial de ML.
   - El fondo blanco es obligatorio en Tecnología, Belleza, Salud y Supermercado; nosotros lo usamos siempre.
   - Truco legal de Cannobbio: una etiqueta impresa en el mismo producto o en el empaque.
2. **En uso o resultado:** antes y después, solo si es verdad.
3. **Infografía de beneficios:** 3–4 beneficios cortos con íconos.
4. **Infografía que mata la objeción n.º 1:** sale de las reseñas de 1★ de la competencia.
5. **Medidas y qué incluye:** el kit completo sobre fondo blanco con medidas.
6. **Para quién es o comparación:** "este vs. genérico" (Dara), **sin nombrar marcas, vendedores ni precios de otros**: ML finaliza las publicaciones que se comparan con otros usuarios (oficial). Si hay duda, se usa "para quién es / cómo se usa".
7. **Garantía y despacho:** "Garantía 6 meses · Envío rápido". Solo lo que cumplimos.

**Cómo hacerlas paso a paso (celular, fondo blanco gratis, Canva gratis, Clip):** `manuales/fotos_ml.md`. Las fotos 2 a 7 pueden llevar texto; la portada no.

Todas con la misma línea gráfica (colores y letra) y **todas propias**, hechas con la muestra (nunca fotos del proveedor ni de la competencia). Con personas dan más confianza (Biaheza).

**Clip** (~1 minuto, Cannobbio):
- Sale el producto real en uso. Los primeros 3 segundos muestran el problema y se cierra con qué incluye.
- Grabado con celular, vertical 9:16, de 10 a 60 segundos.
- Ayuda al algoritmo y baja las devoluciones.
- **Ojo (oficial):** ML exige tener color de reputación, y eso llega recién con **10 ventas**. Se graba con la muestra y se sube cuando lo permita.

**Descripción** (solo texto en ML):
1. Qué problema resuelve, en 2 líneas.
2. Beneficios en viñetas.
3. Especificaciones y qué incluye. **Decir también lo que el producto NO hace**, para bajar las devoluciones por mal uso (Rodríguez).
4. Preguntas frecuentes, sacadas de las preguntas de la competencia.
5. Garantía legal de 6 meses y retracto según la ley.

Español chileno, sin faltas de ortografía (Koenig/Pecka) y corta (Biaheza).

**Ficha técnica:** completar **todos** los atributos que pide ML. Suman a la búsqueda.

**Publicación clásica o Premium:** la Premium solo agrega cuotas sin interés y cobra más comisión (Cannobbio). Partimos con clásica. **[agencia]**

**Empaque:** una tarjeta que pida reseña ("¿Te gustó? Déjanos tu opinión en MercadoLibre") y explique el uso. Las reseñas son el motor (Cannobbio).

## 3b. Cómo decide ML a quién mostrar y las primeras 10 ventas sin publicidad
> Fuentes oficiales: notas de vendedores.mercadolibre.cl ("cómo posicionar tus productos", "títulos", "catálogo", "promociones", "preguntas") y developers.mercadolibre.cl (calidad de publicaciones, experiencia de compra, identificadores). Se revisaron el 2026-11-30.

**Lo que sube una publicación (oficial; ML no publica la fórmula):**
- **Ficha técnica completa**, incluidas las características opcionales. Además sirve para aparecer en los filtros.
- **Categoría exacta**: la que propone ML. Ejemplos: "Redes de protección" (MLC372907) y "Ahumadores Portátiles" (MLC430936).
- **Fotos que cumplan las reglas.** Si no las cumplen, la publicación no sale entre los primeros resultados.
- **Stock de 2 o más unidades** y sin "tiempo de disponibilidad".
- **Envío gratis.**
  - Ojo: bajo $19.990 es opcional y **nos sube el costo de envío de ~$1.000 a ~$3.050**. Solo conviene si la fórmula de la sección 2 sigue dando ≥20% con ese envío. **[agencia]**
- **Precio competitivo** frente a publicaciones iguales.
- **Reputación y experiencia de compra.**
  - ML califica cada publicación de 0 a 100 según sus reclamos y cancelaciones de los últimos 180 días.
  - Con nivel 30 la publicación **se pausa**, y con experiencia mala no se gana el catálogo.
- **Responder rápido.** Lo oficial es en menos de 1,5 h, para que se muestre el tiempo promedio de respuesta. Terceros recomiendan menos de 10 minutos.
- Según terceros, también pesan las ventas recientes y la conversión.

**Catálogo** (varios vendedores compiten por el primer lugar del mismo producto):
- Solo aplica si el producto ya existe en el catálogo de ML.
- **Ojo: un producto genérico también puede estar en catálogo.** Las mallas para gatos 6×3 genéricas tienen ficha de catálogo, con varios vendedores compitiendo; se vio en ML el 2026-11-30. Antes de elegir un producto, **revisar si su búsqueda muestra fichas "/p/" con "N productos nuevos desde $X"**: ahí se compite por precio, y con reputación nueva es difícil ganar.
- Si cae en catálogo, el primer lugar se gana con precio, cuotas, envío y stock inmediato. Con reputación naranja o roja no se puede ganar.

**Marca, modelo y código para un producto sin marca (oficial, API de ML Chile):**
- Marca: **"Genérica"**. Hay que indicar que es un producto genérico.
- Modelo: obligatorio en algunas categorías, como Ahumadores. Se usa uno descriptivo y real.
- Código universal (GTIN): se deja vacío y se elige el motivo **"El producto no tiene código registrado"**.
- **Nunca inventar un código**, porque no pasa la validación.

**Título (oficial):**
- Estructura: producto + marca + modelo + lo principal. Máximo 60 caracteres.
- **No poner:**
  - "oferta" ni "promoción";
  - envío gratis, cuotas ni devolución;
  - "nuevo";
  - **el color**, que va como variante;
  - palabras que no tengan relación con el producto;
  - frases como "pregunta por stock", porque pausan la publicación.
- **Dejarlo definitivo antes de la primera venta.** La documentación dice que con ventas no se puede cambiar.

**Variantes:** en esas dos categorías, solo por color y todas al mismo precio. Si se ponen precios distintos, se cobra el más alto.

**Promociones:**
- Exigen reputación verde o amarilla, o el Programa de Despegue, y una experiencia de compra de 50 o más. **Un vendedor nuevo sin color no puede usarlas.**
- Descuento propio: de 5% a 80%, por un máximo de 14 días.
  - El precio tachado debe ser el real de los últimos 30 días: **prohibido inflar el precio para "descontar"** (regla F4).
  - Lo paga el vendedor, salvo en campañas en que ML pone una parte.
- Junto con la regla N3: un descuento de 10–15% o nada.

**Cuotas:**
- La publicación clásica da hasta 6 cuotas sin interés, sin costo extra para nosotros.
- La Premium da 12 cuotas, pero cobra un costo adicional.
- Seguimos con clásica.

**Preguntas (oficial):**
- Responder **en menos de 1 hora**. Estructura: saludo + respuesta concreta + un dato extra + despedida.
- **Prohibido** en preguntas y respuestas: teléfono, correo, dirección, datos bancarios y enlaces fuera de ML.
- Si alguien deja sus datos para comprar por fuera, no se responde "ok": hasta eso puede contar como un sí.
- Dejar listas las **respuestas rápidas**: Preguntas → Configuración → Respuestas rápidas, se usan escribiendo "#", con hasta 1.000 caracteres cada una.

**Las primeras 10 ventas sin publicidad (lista de acción):**
1. Usar la categoría exacta y completar el 100% de la ficha.
2. Marca "Genérica" y código vacío con el motivo "no tiene código registrado".
3. Título final bien hecho desde el día 1.
4. Las 7 fotos (`manuales/fotos_ml.md`) y el Clip cuando ML lo permita.
5. Stock real de 2 o más unidades y sin tiempo de disponibilidad.
6. Precio competitivo con la fórmula; probar envío gratis solo si el margen lo aguanta.
7. Despachar el mismo día (`manuales/operacion_ml.md`).
8. Responder en menos de 1 hora con las respuestas rápidas que deja el Publicador.
9. Cero cancelaciones y embalaje cuidado.
10. Evaluar el Programa de Despegue (decisión D-010). Además de permitir Ads, da reputación verde claro, mejor posición y acceso a promociones.

## 3c. Catálogo, Full/Flex y calidad de la publicación (fuentes oficiales, 2026-11-30)
**Catálogo (cómo se gana la ficha compartida)**
- Gana "la mejor experiencia de compra", según **precio, cuotas sin interés, envío, reputación y stock** ([ayuda/4676](https://www.mercadolibre.cl/ayuda/4676)).
- Suman puntos Full, cuotas sin interés, envío gratis, Colecta y envío en el día ([competencia en catálogo](https://developers.mercadolibre.cl/es_ar/competencia-en-catalogo)).
- **Reputación naranja o roja no gana nunca**: solo sale en "Otras opciones de compra".
- Mercado Ads no cambia quién gana: solo da más visibilidad al que ya va ganando.
- **Sin reputación** se puede ganar "temporalmente si no hay nadie mejor", o con el **Programa de Despegue**, que muestra la reputación en verde (ver D-010).
- ML "podrá exigir" publicar en catálogo. En los dominios obligatorios hay que estar en catálogo y la publicación tradicional queda como opcional ([publicaciones requeridas](https://developers.mercadolibre.cl/es_ar/publicaciones-requeridas-en-catalogo)). No se pudo ver si "Redes de protección" es obligatorio **[no verificado]**.
- **[agencia]** Con cuenta nueva y sin Despegue, el catálogo se gana solo con el precio más bajo. Por eso el costo debe dejar ganancia **al precio del ganador actual**, no al precio que nos gustaría.

**Full y Flex**
- **Full** (ML guarda y despacha el producto):
  - Hoy no cobra el almacenamiento diario en Chile "hasta nuevo aviso".
  - El stock de más de 120 días paga un cobro mensual.
  - Requisitos y mínimos de unidades **[no verificado]**.
  - Ayuda a ganar el catálogo, pero inmoviliza stock. **No es para empezar.**
- **Flex** (despacho uno mismo en el día):
  - Solo en la Región Metropolitana, en zona cubierta, con la app Envíos Flex ([envíos Flex](https://developers.mercadolibre.cl/es_ar/envios-flex)).
  - Que exija reputación amarilla o verde **[no verificado]**.
  - **[agencia]** Evaluarlo cuando tengamos reputación.

**Calidad de la publicación (0–100: Básica, Estándar o Profesional)** ([calidad](https://developers.mercadolibre.cl/es_ar/calidad-de-publicaciones))
- Para llegar a **Profesional** se necesita:
  - título de 3 palabras o más;
  - 3 fotos o más;
  - **todas las características requeridas completas**;
  - el código universal (GTIN), o el motivo para no tenerlo;
  - envío gratis o Mercado Envíos;
  - cuotas;
  - **stock de 2 unidades o más**.
- **Categoría:** el Publicador revisa la categoría con la [API pública domain_discovery](https://api.mercadolibre.com/sites/MLC/domain_discovery/search?q=malla%20proteccion%20gatos), porque las palabras cambian la categoría. Por ejemplo, "malla gatos" a secas cae en Mallas cerco o en Abrigos para mascotas. "Malla protección gatos balcón" cae en **Redes de protección (MLC372907)**, que pide **Marca** y **Tipo de red**.

## 3d. Tipo de publicación, cómo se ordena el buscador, preguntas y descuentos (fuentes oficiales, 2026-11-30)
**Tipo de publicación** ([costos de vender](https://www.mercadolibre.cl/ayuda/costos-de-vender-un-producto_870))
- **Clásica:** cobra 8–17% y da hasta 6 cuotas sin interés.
- **Premium:** cobra 11–21% y da hasta 12 cuotas sin interés. La página oficial no dice que Premium dé más exposición **[no verificado]**.
- **Gratuita:** exposición baja, dura 60 días y permite como máximo 5 ventas al año. No sirve.
- Publicar no cuesta nada. El precio mínimo es $1.100.
- El % de cada rubro está en `datos/ml_comisiones.json` (leído el 2026-12-23 en el buscador "Cargos por venta" de la página oficial de costos, sin iniciar sesión). Si un rubro no está, la fórmula usa 17%.
- **[agencia]** Partir con **Clásica**: es la más barata, y Premium solo agrega cuotas.

**Cómo se ordena el buscador** ([posicionar](https://vendedores.mercadolibre.cl/nota/como-posicionar-tus-productos-en-los-listados)). ML no publica la fórmula, pero nombra estos factores:
- la ficha técnica completa (también hace aparecer en los filtros);
- la categoría correcta;
- **fotos que cumplan los requisitos** (si no cumplen, la publicación no sale entre los primeros);
- el catálogo, que "siempre aparece primero";
- el precio competitivo;
- la reputación y despachar en menos de 24 h;
- la experiencia de compra;
- **el stock disponible:** el "tiempo de disponibilidad" baja la posición, e invitar a "preguntar por stock" pausa la publicación ([nota](https://vendedores.mercadolibre.cl/nota/preguntar-por-la-disponibilidad-por-que-no-deberias-incluirlo-en-tus-publicaciones)).

Que las ventas, la conversión o el tiempo de respuesta pesen directo en el orden: **[no verificado]**.

**Preguntas** ([herramientas](https://vendedores.mercadolibre.cl/nota/herramientas-para-responder-preguntas-mas-rapido))
- ML recomienda responder en los **primeros 10 minutos**. Nuestra meta de menos de 1 hora es el mínimo.
- Respuestas rápidas: hasta 1.000 caracteres, con un nombre de hasta 30, y se insertan escribiendo "#" ([cómo crearlas](https://vendedores.mercadolibre.cl/nota/como-crear-respuestas-rapidas)).
- Está prohibido dar datos de contacto, URL o datos bancarios. Se arriesga una suspensión.

**Envío gratis:** es obligatorio desde **$19.990** en productos nuevos ([ayuda/16467](https://www.mercadolibre.cl/ayuda/16467)). Bajo ese precio es opcional, y ofrecerlo cuesta lo mismo: $3.050 hasta 0,3 kg.

**Descuentos y promociones**
- **Precio tachado:** solo si es al menos 5% menor que el precio real de los últimos 30 días. Subir el precio para "descontar" está mal visto ([descuentos](https://vendedores.mercadolibre.cl/nota/como-ofrecer-descuentos-atractivos-para-vender-mas)).
- **Central de promociones y Oferta del día:** piden reputación verde o amarilla (o el Programa de Despegue), Clásica o Premium, y experiencia de compra de 50 o más ([promociones](https://vendedores.mercadolibre.cl/nota/conoce-tu-central-de-promociones-y-ofrece-descuentos)).

**Mercado Ads:** además de las 10 ventas o el Despegue, pide "al menos un artículo activo en el catálogo" ([requisitos](https://vendedores.mercadolibre.cl/nota/que-requisitos-debo-cumplir-para-usar-product-ads)). Hay que confirmar qué significa al activar.

## 4. Antes de publicar (lista de chequeo)
- [ ] Muestra probada en persona. Ficha técnica y foto de la muestra guardadas.
- [ ] Precio fijado **antes** de comprar las unidades, con la fórmula de la sección 2.
- [ ] Segundo proveedor identificado.
- [ ] Fotos e infografías propias, título y ficha técnica completos, ortografía revisada.
- [ ] Respuestas listas para las 5 preguntas más comunes y para un reclamo (Mr. Click, Andrey).
- [ ] Inicio de actividades en el SII y forma de emitir la boleta resuelta (paso a paso en `manuales/abrir_negocio.md`). **Es obligatorio:** por la Ley 21.713, ML y Mercado Pago deben verificar que el vendedor tenga inicio de actividades vigente (Res. SII 99/2025).
- [ ] Título de **60 caracteres como máximo**, sin color, sin "oferta" ni "envío gratis", y definitivo (sección 3b).
- [ ] Marca "Genérica" y código universal vacío con el motivo "no tiene código registrado"; ficha técnica al 100%.
- [ ] Stock real de 2 o más unidades. Impresora, bolsas y centro de envío listos (`manuales/operacion_ml.md`).
- [ ] Compra de prueba o revisión del flujo de envío a una dirección de regiones (Biaheza).

## 5. Lanzamiento y Mercado Ads
- **Despacho:**
  - Se parte con **Mercado Envíos**, dejando el paquete en un punto o con colecta.
  - **Flex** exige reputación amarilla o verde, así que recién después de ~10 ventas. Con Flex, ML nos **paga** $2.890–3.090 por envío bajo $19.990 y nosotros entregamos en Santiago el mismo día o el siguiente (oficial).
  - **Full solo cuando ya vende**, con rotación de unos 30 días (Cossio). ML aprueba la entrada. Tiene cuatro costos: flete, almacenamiento diario (desde $0,83 por unidad chica), cargo por stock con más de 4 meses, y retiro o descarte.
- **Las primeras ~10 ventas son las más difíciles:** antes de eso ML casi no muestra la publicación y no hay color de reputación (Cossio; oficial). Los Ads de lanzamiento se miden como inversión en posición, no por ganancia (Rodríguez cerró su primer semestre con pérdida por eso).
- **Mercado Ads: ojo con el requisito (oficial, nov-2026).** Una cuenta nueva **no puede usar Product Ads** hasta tener **10 ventas y reputación amarilla o verde**, al menos 15 días desde el registro, y sin deudas ni facturas vencidas. Por eso la idea de Cannobbio de usar Ads "desde las primeras ventas" en una cuenta nueva solo se puede aplicar de dos maneras:
  - **Camino A, sin Ads hasta 10 ventas:** las primeras ventas salen de un precio competitivo, buenas fotos, el título y preguntas bien respondidas. Es gratis, pero más lento.
  - **Camino B, Programa de Despegue:**
    - Es para quien tiene 0–9 ventas. Se dejan **$48.000 en garantía** en Mercado Pago por 365 días.
    - A cambio, la reputación se muestra verde y se puede usar Mercado Ads, **con una bonificación de monto no publicado**.
    - Se pierden $9.600 de la garantía por cada venta con reclamo, cancelación o despacho tardío. Con 5 ventas así se pierde toda.
    - Si no hay problemas, la garantía se recupera.
    - **Es decisión de plata del dueño.**
  - Fuentes: vendedores.mercadolibre.cl/nota/que-requisitos-debo-cumplir-para-usar-product-ads · mercadolibre.cl/ayuda/terminos-y-condiciones-programa-despegue_33285
- **Cómo se crea la campaña (oficial):**
  - Ruta: perfil → **Marketing → Publicidad → Comenzar ahora / Crear campaña** → elegir la publicación → **presupuesto promedio diario** + **ROAS objetivo** → nombre.
  - Hay una campaña **automática** (ML maneja el ROAS) y campañas **personalizadas** (tú eliges). Con un solo producto: **una personalizada**.
  - Se puede anunciar una publicación con 0 ventas y 0 reseñas, si está activa y con stock.
  - Se paga por clic. El presupuesto diario es un **promedio**: lo que no se gasta un día puede usarse otro día del mes.
  - Se cobra en la factura de ML, **más IVA**, y se descuenta de Mercado Pago.
- **ROAS objetivo** (ventas ÷ inversión, de 1x a 35x; reemplaza al ACOS desde 2026):
  - ROAS **más bajo** = más alcance y más ventas, con menos ganancia por venta. ROAS **más alto** = lo contrario.
  - El panel sugiere 3 valores; **al lanzar se usa el "equilibrado"** que sugiere ML (oficial) o uno cercano a nuestro **ROAS de equilibrio**. Este es precio ÷ ganancia por unidad antes de publicidad: con $15.000 de precio y $4.500 de ganancia, ~3,3x. **[agencia]**
  - Se sube cuando hay reseñas y ventas estables.
  - Nuestro tope de TACOS de 6% equivale a un ROAS de ~17x sobre todas las ventas; esa es la meta de largo plazo, no la del lanzamiento.
- **Presupuesto del plan:** ~$20.000. En 30 días son ~$650–700 al día **[agencia]**. ML no publica un mínimo.
- **Tiempos (oficial):**
  - Dejar la campaña **30 días** sin tocarla: es su período de aprendizaje.
  - Una venta cuenta para el anuncio hasta **14 días después del clic**, así que **no se juzga antes de 14 días**.
  - Si un anuncio gasta sin vender, se pausa **ese anuncio**, no la campaña.
  - Esto reemplaza nuestro "un cambio cada 7 días" solo para los Ads. En fotos y precio sigue la regla de un cambio a la vez.
- **Qué mirar cada lunes** (últimos 7 y 14 días):
  - inversión **× 1,19** (el panel la muestra sin IVA);
  - ventas por publicidad y ventas totales;
  - ROAS;
  - impresiones perdidas por presupuesto y por ranking;
  - CTR y CPC;
  - visitas, conversión, preguntas y reclamos.

  Ojo: como la inversión se muestra sin IVA, el ROAS del panel se ve mejor que el real. **ROAS real ≈ ROAS del panel ÷ 1,19** (Cannobbio; oficial que la inversión va sin IVA).

| Situación (con 14 días o más de datos) | Qué hacer |
|---|---|
| Hay clics, 0 ventas, y ya se gastó 3–5 veces la ganancia por unidad | Pausar ese anuncio; revisar fotos, precio y título (St-Germain, adaptado) |
| Se pierden muchas impresiones por ranking y se gasta poco | Bajar el ROAS un escalón, o mejorar la publicación |
| Se pierden impresiones por presupuesto y el ROAS real está sobre el equilibrio | Subir el presupuesto, dentro del tope del plan |
| ROAS real bajo el equilibrio después de 30 días, ya con reseñas | Subir el ROAS |
| Reclamos o cancelaciones | Resolverlos primero: con Despegue, ML puede pausar la publicidad hasta 5 días y se pierde garantía |

- **Cortar el producto:** si la conversión no se mueve después de 1 ajuste de fotos o precio (Mark: un solo relanzamiento).

## 6. Reputación y postventa (Mr. Click + reglas oficiales)
La reputación se mide desde las **10 ventas**. Con 41 o más ventas en 60 días se mide sobre esos 60 días; con menos, sobre 365 días (oficial).

| Métrica | Verde (60 días) | Verde (365 días) | MercadoLíder |
|---|---|---|---|
| Reclamos | ≤ 3,5% | ≤ 3,5% | < 2,5% |
| Envíos con demora | ≤ 12% | ≤ 15,5% | < 10% |
| Cancelaciones | ≤ 2,5% | ≤ 4% | < 1,5% |

- Solo cuentan los reclamos por producto defectuoso o incompleto, no el paquete dañado. Un reclamo resuelto en 48 h hábiles puede dejar de contar.
- **MercadoLíder** exige más de 4 meses, reputación verde y, en 60 días:
  - Líder: 90 ventas y $1.440.000.
  - Gold: 215 ventas y $4.300.000.
  - Platinum: 340 ventas y $11.000.000.
- **Devoluciones (oficial):**
  - El producto nuevo tiene 30 días para devolverse.
  - Si el comprador se arrepiente, la devolución es **gratis para nosotros** y no afecta la reputación.
  - Si está defectuoso o no es lo publicado, la pagamos nosotros y puede afectar la reputación.
- **Abrir cada devolución el mismo día:** el plazo oficial para reportar un problema (ladrillos, piezas usadas) es de 3 días hábiles, y Saavedra dice que en la práctica ML te cree si reclamas dentro de 24 h.
- **La plata:** un vendedor nuevo sin reputación la recibe **6 días después de la entrega**; con reputación, 2 días (oficial, Mercado Pago). Hay que contar con ese desfase al reponer.

- Responder preguntas en menos de 24 horas, idealmente en minutos.
- Despachar el mismo día o el siguiente.
- Garantía legal de 6 meses: cambio, reparación o devolución a elección del cliente (Ley 19.496).
- "Sin postventa no hay reputación" (Mr. Click). Con el termómetro en amarillo no se escala.
- Las primeras ~50 ventas, solo con productos de muy bajo riesgo de reclamo.

## 7. Cuándo crecer
1. **Reponer:** pedir más unidades cuando queden ~2 semanas de stock, según lo que rota. **Nunca quedarse sin stock** de lo que vende: el algoritmo lo castiga fuerte (Cossio). Liquidar lo que no rota en 60–90 días aunque se pierda (Saavedra).
   - **Nunca un préstamo** para crecer, ni siquiera el de Mercado Pago: a Cossio lo ahogó (regla C4).
2. **Pasar a proveedor directo** (importador de origen o fábrica): tras **15–20 ventas reales** como piso (Gerli) y rotación estable.
3. **Full:** cuando vende todas las semanas.
4. **Segundo producto:** del mismo nicho, cuando el primero se vende solo y la reputación está en verde.
5. **Marca propia e importación:** cuando haya caja para un pedido mínimo de 300–500 unidades (US$3.000–5.000) sin poner en riesgo la operación (Cannobbio).

## 8. Reglas oficiales de ML Chile (leídas el 2026-11-30)
Verificar de nuevo antes de publicar, porque ML las cambia.

| Tema | Regla | Fuente |
|---|---|---|
| Comisión | Clásica 8–17% y Premium 11–21%, según la categoría (releído el 2026-12-23; por rubro en `datos/ml_comisiones.json`). Publicar es gratis. | mercadolibre.cl/ayuda/costos-de-vender-un-producto_870 · mercadolibre.cl/landing/costos-de-venta |
| Envío que paga el vendedor (verde o sin reputación, hasta 0,3 kg) | $800 si el precio es menor a $9.990; $1.000 entre $9.990 y $19.989; **$3.050 desde $19.990** (ahí el envío gratis es obligatorio). Se cobra por el mayor entre el peso real y el volumétrico. | mercadolibre.cl/ayuda/40538 · /ayuda/16467 · /ayuda/costos-de-envios_3667 |
| Flex | Exige reputación amarilla o verde y repartidor propio o externo. ML paga $2.890–3.090 por envío bajo $19.990. | vendedores.mercadolibre.cl/nota/envios-flex-tarifas |
| Full | ML aprueba la entrada. Almacenamiento diario desde $0,83 por unidad chica. Cargo extra por stock con más de 4 meses. | envios.mercadolibre.cl/mercado-envios-full |
| Liberación de la plata | 6 días después de la entrega sin reputación; 2 días con reputación. | mercadopago.cl/ayuda/275 |
| Reputación | Se mide desde 10 ventas. Los límites están en la sección 6. | mercadolibre.cl/ayuda/866 · /ayuda/27672 · /ayuda/864 |
| Persona natural | Puede vender con su RUN. El acceso a facturación integrada y logística avanzada es "limitado". | vendedores.mercadolibre.cl (cómo crear una cuenta) |
| Inicio de actividades | Obligatorio: las plataformas deben verificarlo (Ley 21.713, Res. SII 99/2025). | sii.cl/normativa_legislacion/resoluciones/2025/reso99.pdf |
| Boleta | ML ofrece "Facturación por cuenta y orden": emite la boleta a tu nombre y la informa al SII. Declarar y pagar el IVA (F29) sigue siendo tuyo. **Por confirmar** si está disponible para persona natural; si no, se usa la boleta gratuita del SII. | vendedores.mercadolibre.cl/aprender/nota/que-es-facturacion-por-cuenta-y-orden |
| Eléctricos | Sello SEC (QR) obligatorio en la ficha. | vendedores.mercadolibre.cl/nota/como-publicar-productos-electricos |
| Fotos | Sin texto, logos ni marcas de agua. El producto ocupa el 95%. 1.200×1.200. Máximo 12 fotos. | vendedores.mercadolibre.cl (fotos de calidad) |
| Título | Máximo 60 caracteres en Hogar, Mascotas y Belleza. | api.mercadolibre.com/categories/MLC1071 |
| Clips | Vertical 9:16, de 10 a 60 segundos. Exige color de reputación. | vendedores.mercadolibre.cl (requisitos de clips) |
| Mercado Ads | Se paga por clic, con tope diario. Se mide con ROAS objetivo de 1x a 35x. Presupuesto mínimo: no confirmado. | vendedores.mercadolibre.cl (de ACOS a ROAS) |
| Devoluciones | 30 días para un producto nuevo. El arrepentimiento es gratis para el vendedor; el defecto lo paga el vendedor. Hay 3 días hábiles para reportar problemas con lo devuelto. | mercadolibre.cl/ayuda/3285 |
| Ley del consumidor | Retracto de 10 días en compras a distancia. Garantía legal de 6 meses (Ley 21.398). | sernac.cl |
| Publicación gratuita | No sirve: máximo 5 ventas al año y poca exposición. | ayuda 870 |
