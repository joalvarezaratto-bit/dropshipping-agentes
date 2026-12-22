# Bases 4 · Números reales

> **Para qué:** la calculadora (`herramientas/ficha_decision.py`) usa el envío cotizado en Dropi ($7.300 promedio, desde el 2026-12-22) y todavía supone: rechazo 20%, anuncio $6.000 por pedido. Si están mal, todas las fichas están mal. Aquí se cambian por datos de verdad.
> Investigado el 2026-12-14. **Aviso:** Dropi no publica tarifas en su web, y casi todas las cifras de internet vienen de un mismo blog (andreybusiness.com) que gana comisión por registrar gente en Dropi. Por eso sirven para orientarse, **no** como dato.

## Lo que dice internet (orientación, no dato)
| Número | Nuestro supuesto | Lo que dicen las fuentes | Fuente |
|---|---|---|---|
| Envío contra entrega | $5.000 | $3.500–6.000 promedio; Chilexpress $3.500–12.000 según región | [andreybusiness](https://www.andreybusiness.com/chile/dropi), [andreybusiness](https://www.andreybusiness.com/chile/blog/dropi-costos-por-devolucion-cuanto-cobran-realmente) |
| Comisión por cobrar | 3% | 3,5–5% (cifra de Tiendanube, no de Dropi); otra página dice comisión Dropi 2–5% | [dropdata](https://www.dropdata.app/blog/que-es-dropi-confiable-como-funciona), [andreybusiness](https://www.andreybusiness.com/chile/blog/historial-de-cartera-dropi-como-funciona-tu-wallet-2026) |
| Rechazos | 20% | 15–25% común en Chile, 10–15% confirmando por WhatsApp; 20–40% sin confirmar en Latinoamérica | [andreybusiness](https://www.andreybusiness.com/chile/blog/que-de-devoluciones-es-sano-en-una-tienda-de-dropshipping-contra-entrega), [talkyria](https://talkyria.com/blog/dropshipping-contra-entrega-como-funciona) |
| Envío de vuelta de un rechazo | lo pagamos (ida + vuelta) | la ida se paga siempre; la vuelta: las fuentes se contradicen | [dropdata](https://www.dropdata.app/blog/que-es-dropi-confiable-como-funciona) |
| Anuncio por pedido (CPA) | $6.000 | $5.000–20.000 según el precio; ideal < $15.000 | [andreybusiness](https://www.andreybusiness.com/chile/blog/facebook-ads-dropshipping-contra-entrega-chile-estrategia) |
| Costo de mostrar 1.000 veces (CPM) | — | $3.000–10.000 en Chile | mismo |
| Plazo de entrega | — | 48–72 h Santiago; 4–7 días norte y sur | [andreybusiness](https://www.andreybusiness.com/chile/dropi) |
| Retiro de la ganancia | — | entra a la billetera el día de la entrega; retiro a banco 1–7 días hábiles; costo [no verificado] | [Dropi](https://dropi.co/cl/), andreybusiness |

**Lo que más preocupa:** nuestro supuesto de anuncio ($6.000 por pedido) está en la parte **baja** de lo que dicen las fuentes. Si en la realidad cuesta $10.000, un producto de $39.990 deja ~$6.500 en vez de ~$11.500.

## Lo que dice Dropi (dato real, leído el 2026-12-22)
De la planilla pública de Dropi ["Información transportadoras Chile"](https://drive.google.com/file/d/1Jv4fudYVGXpxGTCiBI9zj0ZkrZyDVGM-/view). No trae precios.

| Regla | Blue Express | Starken | Veloces | Wiilog |
|---|---|---|---|---|
| Comunas con cobertura | 350 | 329 | 34 (solo Región Metropolitana) | 38 (solo Región Metropolitana) |
| Peso máximo del convenio (si se pasa, pueden cobrar más) | 3 kg | 3 kg | 3 kg | 10 kg |
| Máximo a cobrar por pedido | $150.000 | $150.000 | $100.000 | $150.000 |
| Intentos de entrega | 2 | 3 | 3 | 3 |
| El cliente puede pagar con tarjeta | sí | sí | sí | no |
| ¿Cobra el despacho de vuelta (logística inversa)? | **no** | sí | sí | sí |

- **Problemas de entrega ("novedades"):** hay 72 horas hábiles para responder; si no, el paquete se devuelve.
- **Mercadería restringida:** la lista incluye "baterias, motores (sin identificacion)" y objetos cortopunzantes. Soporte (22-dic): los recargables "generalmente se transportan", pero hay que confirmarlo con la transportadora para cada producto.
- **Vuelta de un rechazo:** la planilla no dice a quién se le cobra ni cuánto. La calculadora sigue suponiendo que pagamos ida y vuelta.
- **Entregas por comuna:** el [semáforo de Dropi](https://docs.google.com/spreadsheets/d/1WGw1FCKRcyDkIZamrxpm7KTib11hs9hBvJr2-0OBhos/htmlview) muestra con colores qué transportadora entrega mejor en cada comuna (sin porcentajes).

## Precio real del envío (cotizado en Dropi el 2026-12-22)
Un producto de $49.990, pago contra entrega. Es una cotización, todavía no un cobro. Detalle en `datos/envios_dropi.json`.

| Ciudad | Blue Express | Starken | Veloces | Wiilog |
|---|---|---|---|---|
| Santiago | $6.248 | $6.697 | **$5.712** | $6.426 |
| Concepción | **$8.002** | $8.209 | no llega | no llega |
| Puerto Montt | $8.394 | **$8.209** | no llega | no llega |
| Antofagasta | $8.918 | **$8.661** | no llega | no llega |

- El contra entrega ya sube el precio entre $1.300 y $2.425 frente a un envío pagado antes. Dropi confirmó que no hay otra comisión.
- Promedio para todo Chile: ~$7.300 (**estimado**: 40% Santiago, 60% regiones). **La calculadora ya lo usa** desde el 2026-12-22 (antes $5.000): optimista $5.700, medio $7.300, pesimista $8.900. Desde la respuesta de Dropi (22-dic) la comisión es 0 en optimista y medio; el pesimista conserva 5% como colchón hasta ver el primer pago real.
- **Pregunta para el soporte de Dropi (la envías tú):** "Hola, soy dropshipper en Chile. 1) ¿El valor cotizado para contra entrega incluye todo o cobran otra comisión por recaudar? 2) Si el cliente rechaza el pedido, ¿me cobran la ida, la vuelta o ambas, y cuánto con cada transportadora? 3) ¿Cuánto cuesta retirar mi saldo al banco? 4) ¿Transportan productos con batería recargable adentro?"

## Conexión con Dropi
Conectada el 2026-12-22 en este computador (conector `dropi`). El equipo solo mira y cotiza; "Crear orden" está bloqueada.

## Cómo conseguir los datos reales (en orden)
1. **Tarifas de envío y comisiones de Dropi** — en tu cuenta no aparecieron en las secciones revisadas el 22-dic. Los envíos ya se cotizaron (tabla de arriba); la comisión ya se aclaró (no hay otra); falta el monto de la devolución y el costo de retiro.
2. **Qué pasa con un rechazo** — preguntar al soporte de Dropi (chat): "¿En un pedido contra entrega rechazado, me cobran el flete de ida, el de vuelta o los dos? ¿Cuánto?". *Tú* lo envías (el equipo deja el mensaje listo).
3. **Dropi Academy gratis** — el curso "Dropshipper desde cero" (32 lecciones, ~4 h) explica la plataforma desde adentro ([Dropi Academy](https://dropi.co/cl/dropi-academy)). Lo que diga de tarifas se anota aquí.
4. **El costo del anuncio y los rechazos de verdad** solo se saben con una prueba real chica (~$60.000). Eso es para **después** de las bases, cuando tú decidas.

## Dónde se anotan
Cuando haya un dato real (con fecha y de dónde salió) se cambia en la calculadora y en esta tabla:

| Número | Dato real | Fecha | De dónde |
|---|---|---|---|
| Envío Santiago (contra entrega) | $5.712–6.697 | 2026-12-22 | cotización Dropi |
| Envío regiones (contra entrega) | $8.002–8.918 | 2026-12-22 | cotización Dropi, 3 ciudades |
| Comisión de cobro | $0 aparte: ya va en el valor cotizado | 2026-12-22 | soporte de Dropi, respondido al dueño |
| Devolución (flete de vuelta) | "generalmente" cobran ida **y** vuelta; el monto depende de la transportadora | 2026-12-22 | soporte de Dropi (falta el monto) |
| Costo de retiro a banco | no lo respondieron | 2026-12-22 | soporte de Dropi |
| Anuncio por pedido | — | | (prueba real) |
| Rechazos | — | | (prueba real) |
