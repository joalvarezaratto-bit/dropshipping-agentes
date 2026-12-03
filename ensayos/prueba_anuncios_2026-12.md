# Prueba chica: anuncios + Dropi contra entrega (plan, 2026-12-03)

**Estado:** propuesta. No se gasta nada hasta que el dueño elija el presupuesto y diga "partimos".

## Qué queremos saber (una sola cosa)
**Cuánto cuesta en anuncios conseguir cada pedido** (CPA). Todo lo demás depende de eso.
Además se miden: % de pedidos confirmados, % entregados (rechazos) y el flete real de Dropi.

| Costo del anuncio por pedido | Qué significa |
|---|---|
| $3.000 o menos | El carril sirve: gana ~$5.000-6.500 por venta (más de 20%). Se escala. |
| $3.000 – $7.000 | Gana poco o queda tablas. Se prueba otro video u otro producto. |
| Más de $7.000 | Pierde plata. Se para y se descarta el carril (con datos, no con suposiciones). |

Cuenta hecha con `herramientas/formula_anuncios.py` (con factura del proveedor; flete $5.000, rechazo 20% y recaudo 3% siguen estimados hasta tener datos).

## Productos (2, ambos baratos en Dropi y con precio de competencia real)
| | Producto Dropi | Costo Dropi | Precio de prueba | Competencia que ya lo vende con anuncios |
|---|---|---|---|---|
| A | Masajeador facial con microcorriente (IMPORTADORA RVG) | $4.500 | $24.990 | rayzer.shop: masajeador facial $24.990 |
| B | Masajeador anticelulitis giratorio (MEIBO.CL) | $6.500 | $27.990 | tiendavalkyria.com: masajeador corporal $27.990 |

Riesgos: son eléctricos (posible certificación SEC: preguntar al proveedor) y **no se puede prometer nada médico** ("quema grasa", "quita arrugas"); se habla de sensación y uso ("masaje relajante", "rutina de cuidado").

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
