# Bases 6 · El día a día (y cuánto tiempo te va a pedir)

> **Para qué:** antes de gastar en anuncios hay que saber quién atiende el WhatsApp y cuánto tiempo toma. Es lo que más falla en los que parten: el anuncio trae mensajes y nadie responde a tiempo, o se despachan pedidos sin confirmar.
> Armado el 2026-12-14. Los agentes **no pueden** responder WhatsApp, crear pedidos en Dropi ni enviar mensajes: eso lo haces tú (o alguien que tú elijas).

## 1. Lo que pasa cada día con una prueba andando
| Hora | Qué | Tiempo |
|---|---|---|
| Durante el día | Responder WhatsApp: precio, dudas, pedir datos | ~3 min por conversación |
| 2 veces al día (ej. 13:00 y 20:00) | Confirmar pedidos ("responde SÍ") y crearlos en Dropi | ~3 min por pedido |
| 1 vez al día | Revisar en Dropi los pedidos con "novedad" (no encontraron la dirección, cliente no estaba) y escribirle al cliente | 10 min |
| 1 vez al día | Dictarme los números del día: gasto, mensajes, pedidos, confirmados | 2 min |
| Día 3 y día 7 | Decidir con la regla de corte (el equipo te dice el número) | 5 min |

**Cuenta rápida:** con $8.500 al día de anuncios llegan unas 10–20 conversaciones y 1–3 pedidos (estimado). Son **45 a 90 minutos al día**, repartidos.

## 2. El problema: tienes un trabajo
Un cliente que escribe y espera horas se enfría. Opciones, de más fácil a más trabajo:
1. **Anuncios solo en tu horario libre:** Meta permite programar en qué horas se muestra el anuncio (requiere presupuesto total, no diario) [verificar en tu cuenta]. Ej.: 12:30–14:00 y 19:00–23:00.
2. **Respuestas automáticas de WhatsApp Business:** mensaje de bienvenida con precio, foto, cómo se paga y "en un rato te confirmo"; respuestas rápidas guardadas con "/" para lo de siempre. El cliente recibe algo al instante.
3. **Catálogo de WhatsApp Business:** el producto con foto y precio, para que el cliente vea todo sin esperarte.
4. **Una persona de confianza** que confirme pedidos (familiar), con WhatsApp Business en su celular (hasta 4 usuarios en la app, ver guía 3).
5. Más adelante: un asistente automático (WhatsApp API). **No** al principio.

## 3. Las reglas fijas (con lo que enseñan los operadores, ver guía 7)
**Lista de chequeo antes de cargar CADA pedido en Dropi:**
1. El cliente respondió a "¿la dirección está bien?" (mejor que "¿confirmas?") con dirección completa: calle, número, depto/casa, comuna.
2. La dirección existe en **Google Maps**. **No** parcelas ni tomas (Dropi Chile no despacha ahí). Si es zona de faena o rural, preguntar dónde va a estar ese día.
3. En Dropi, el **historial del cliente**: si tiene rechazos anteriores, no se despacha.
4. El **flete** de esa comuna no es mucho más caro que el promedio (si lo es, se le avisa o no se despacha).
5. El cliente sabe el **total a pagar** y el **día aproximado** de llegada.
- **Nunca** cargar un pedido en Dropi sin un "SÍ" escrito del cliente.
- Precio total con envío **desde el primer mensaje**.
- Si el cliente no responde la confirmación tras 2 intentos, no se despacha.
- Un día antes de la entrega: "mañana te llega, ten listos $X".
- La regla de corte se decide **antes** de partir y no se cambia en el camino.
- Cada día: revisar en Dropi las "novedades" (no estaba, dirección incompleta) y resolverlas **en menos de 24 h**; una novedad sin resolver se vuelve devolución. Revisar guías sin movimiento por más de 5 días.
- **Si confirma otra persona:** se le entrega esta lista escrita y se revisan juntos sus primeros 20 pedidos. (Julian SC, Chile, perdió ~$1.700.000 en 2 semanas por no hacerlo: la entrega cayó de 75% a 56%.)

## 4. Cómo se hace una prueba (lo que recomiendan para presupuesto chico, ver guía 7)
- **1 campaña, 1 conjunto de anuncios**, público amplio (Chile, edad del cliente, sin intereses).
- **3 a 5 ideas realmente distintas** (otra persona, otro ángulo, otro formato), mezclando **video e imagen**. No 10 copias con distinto texto: Meta las trata como iguales.
- Video **real y simple** (celular, una persona mostrando el producto); los primeros 3 segundos deciden.
- Objetivo: mensajes a WhatsApp (o clientes potenciales). **Nunca "Tráfico"** ni "Promocionar publicación".
- **No tocar nada** durante la prueba salvo la regla de corte.
- **Regla de corte:**
  - Si se gastó **2 veces el CPA máximo** de la ficha **sin ningún pedido confirmado → se apaga** (no se espera al día 3).
  - Si hay pedidos: el día 3 y el día 7 se mira el costo por pedido **entregado** contra el CPA máximo de la ficha.
- Recordar: una prueba de ~$60.000 es una **señal**, no una prueba definitiva; solo 5–10% de los productos probados funciona (estimado de la industria).

## 5. Qué tiene que estar listo antes del primer anuncio
- [ ] WhatsApp Business con mensaje de bienvenida, de ausencia y respuestas rápidas (textos listos en la guía 9).
- [ ] Saber tu horario real para responder.
- [ ] Planilla diaria `ensayos/planilla_prueba.csv` (una fila por día; me la puedes dictar: "hoy gasté 8.500, 9 conversaciones, 1 confirmado"). El equipo corre `herramientas/prueba.py` y te dice **SEGUIR / APAGAR / FUNCIONA** con la regla de corte.
- [ ] Saber cómo crear un pedido en Dropi (curso Dropi Academy, guía 1).
- [ ] La plata de la prueba separada en la cuenta del negocio.
