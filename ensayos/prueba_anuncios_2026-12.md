# Prueba chica: anuncios + Dropi contra entrega (plan, 2026-12-03)

**Estado:** presupuesto elegido por el dueño: **$60.000** (1 producto). Producto **en revisión (2026-12-04)**: la pizarra depende de la ola de Navidad y ya hay 6+ tiendas bajando el precio a $19.990; se está revisando el foco solar tipo cámara con sensor (pack 3), con anuncios activos hace casi 4 meses en Chile. No pedir la muestra de la pizarra todavía. No se gasta nada hasta que el dueño diga "partimos".

## Qué queremos saber (una sola cosa)
**Cuánto cuesta en anuncios conseguir cada pedido** (CPA). Todo lo demás depende de eso.
Además se miden: % de pedidos confirmados, % entregados (rechazos) y el flete real de Dropi.

| Costo del anuncio por pedido | Qué significa |
|---|---|
| $3.000 o menos | El carril sirve: gana ~$5.000-6.500 por venta (más de 20%). Se escala. |
| $3.000 – $7.000 | Gana poco o queda tablas. Se prueba otro video u otro producto. |
| Más de $7.000 | Pierde plata. Se para y se descarta el carril (con datos, no con suposiciones). |

Cuenta hecha con `herramientas/formula_anuncios.py` (con factura del proveedor; flete $5.000, rechazo 20% y recaudo 3% siguen estimados hasta tener datos).

## Producto elegido (decisión de los agentes, 2026-12-03)
**Pizarra mágica LED acrílica 20x30 cm + 7 plumones** — Importadora JV, Dropi ID 199698, SKU IRM-14026.
- Costo Dropi $5.000 · stock 200 · bodega Santiago · garantía del proveedor 10 días (incompleto, mal funcionamiento, roto, diferente).
- Se conecta por USB (no trae batería): decirlo claro en el anuncio para evitar rechazos.
- Precio de prueba $24.990 (tiendavalkyria.com la vende a $24.990 con anuncios y pago al recibir).
- Reseñas del tipo de producto en AliExpress: 4,7 en 257 opiniones, sin quejas repetidas (https://es.aliexpress.com/item/1005012582383877.html).
- Cuenta (con factura): gana $4.799 (19%) si cada pedido cuesta $3.000 en anuncios; $3.549 (14%) con $4.000; $1.049 con $6.000. Llega al 20% con ~$2.900 por pedido.

Por qué JV y no los otros: Tendenza ($3.800) describe una "pantalla LCD" (texto copiado de otro producto, riesgo de "producto diferente"); Solo Cachureos ($5.990) cuesta más y dice menos; María ($4.000) tiene 5 de stock.
Descartados en la revisión: masajeador facial (queja n.º 1 "no funcional"), anticelulitis (3,4 estrellas y promesa médica), luces con sensor y cámara ampolleta quedan de reserva.

## Cómo se vende (lo más simple para una prueba)
1. Anuncio en Instagram/Facebook con un video corto del producto en uso.
2. El botón lleva a **WhatsApp** (no hace falta tienda online para probar).
3. El cliente da nombre, dirección y comuna; se **confirma por WhatsApp** (baja los rechazos).
4. El pedido se carga a mano en Dropi con "Enviar a cliente" y se cobra contra entrega.
Si la prueba sale bien, recién ahí se arma tienda y se integra con Dropi.

## Presupuesto (lo decide el dueño)
| Opción | Gasto máximo en anuncios | Pedidos esperables (si CPA $3.000-7.000) | Para qué alcanza |
|---|---|---|---|
| Mínima | $60.000 | 9-20 | Señal gruesa, 1 producto |
| Recomendada | $100.000 | 14-33 | 2 productos, ~7-10 días |
| Amplia | $150.000 | 21-50 | 2 productos + 2 videos cada uno |

Parte de esa plata vuelve como ventas; la pérdida máxima real es menor que el gasto.

**Regla de corte:** cuando un producto lleve $25.000 gastados, si tiene menos de 4 pedidos (más de $6.000 cada uno) se apaga ese producto.

## Quién hace qué
**Dueño (los agentes no pueden):** elegir presupuesto; crear/usar página de Instagram-Facebook y cuenta publicitaria con su tarjeta; responder WhatsApp o autorizar a alguien; cargar pedidos en Dropi; pedir 1 unidad de muestra para grabar (opcional, recomendado).
**Agentes:** guiones de 3 videos por producto, textos del anuncio y respuestas de WhatsApp, revisar ficha y proveedor en Dropi, llevar la planilla diaria (gasto, pedidos, confirmados, entregados, CPA) y decir cuándo aplicar la regla de corte.

## Antes de partir (pendiente de revisar en Dropi)
- Ficha de cada producto: stock real, si el proveedor da factura, garantía y videos/fotos disponibles.
- Flete real contra entrega a Santiago y regiones.

## Pasos del dueño antes de partir (en orden; los agentes no pueden hacerlos)
1. **Pedir la muestra** de la pizarra en Dropi (ficha 199698 → "Solicitar muestra"). Anotar cuánto cobraron de envío y cuántos días tardó (son el flete y plazo reales).
2. **WhatsApp Business** (app gratis) en un celular con un número para la tienda. Poner nombre, horario y un mensaje de bienvenida.
3. **Página de Facebook + cuenta de Instagram** de la tienda (nombre neutro, no de marca ajena). Conectar el WhatsApp Business a la página.
4. **Cuenta publicitaria en Meta** (desde Meta Business Suite) con tu tarjeta. No lanzar nada todavía.
5. **Boletas**: para cobrar ventas hay que estar al día con el SII (ver `manuales/abrir_negocio.md`).
6. Con la muestra en la mano: grabar los 3 videos de `ensayos/prueba_anuncios_pizarra_material.md` y mandarlos al chat. Los agentes revisan y arman la campaña (1 campaña, mensajes a WhatsApp, tope $60.000, 7–10 días).
