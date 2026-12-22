# Bases 4 · Números reales

> **Para qué:** la calculadora (`herramientas/ficha_decision.py`) usa hoy supuestos: envío $5.000, rechazo 20%, comisión de cobro 3%, anuncio $6.000 por pedido. Si están mal, todas las fichas están mal. Aquí se cambian por datos de verdad.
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
- **Mercadería restringida:** la lista incluye "baterias, motores (sin identificacion)" y objetos cortopunzantes. No queda claro si alcanza a productos con batería recargable adentro: hay que preguntarlo antes de elegir uno.
- **Vuelta de un rechazo:** la planilla no dice a quién se le cobra ni cuánto. La calculadora sigue suponiendo que pagamos ida y vuelta.
- **Entregas por comuna:** el [semáforo de Dropi](https://docs.google.com/spreadsheets/d/1WGw1FCKRcyDkIZamrxpm7KTib11hs9hBvJr2-0OBhos/htmlview) muestra con colores qué transportadora entrega mejor en cada comuna (sin porcentajes).

## Conectar Dropi con Claude (lo haces tú, 5 min)
Dropi tiene una conexión oficial para asistentes de IA ([manual](https://drive.google.com/file/d/1ttJZuAY87atMg5azosR8SezrEjyLcKta/view)). Permite **cotizar envíos** y buscar productos. Según Dropi, nunca puede ver tu billetera ni mover plata.
1. En Claude: Configuración → Conectores → Agregar → Agregar conector personalizado.
2. Nombre `dropi-mcp`, dirección `https://mcp.dropi.co/mcp` → Continuar → Agregar → Conectar.
3. Elige Chile. Revisa que la página sea **oauth.dropi.co** y escribe ahí tu correo y contraseña. Nunca los pongas en el chat.
4. Revisa los permisos y autoriza. **Ojo:** la lista incluye "Crear orden".
5. De vuelta en Claude, en los permisos del conector, deja **bloqueada** la herramienta de crear orden. El equipo solo necesita cotizar y mirar.

Dropi avisa que solo se puede tener una sesión abierta por cuenta: puede que se cierre la de Chrome.

## Cómo conseguir los datos reales (en orden)
1. **Tarifas de envío y comisiones de Dropi** — en tu cuenta no aparecieron en las secciones revisadas el 22-dic. *Tú:* conectas Dropi con Claude (pasos arriba). *El equipo:* cotiza (sin crear pedidos) y anota envío Santiago / regiones, comisión de cobro, cobro de devolución y costo de retiro, con fecha.
2. **Qué pasa con un rechazo** — preguntar al soporte de Dropi (chat): "¿En un pedido contra entrega rechazado, me cobran el flete de ida, el de vuelta o los dos? ¿Cuánto?". *Tú* lo envías (el equipo deja el mensaje listo).
3. **Dropi Academy gratis** — el curso "Dropshipper desde cero" (32 lecciones, ~4 h) explica la plataforma desde adentro ([Dropi Academy](https://dropi.co/cl/dropi-academy)). Lo que diga de tarifas se anota aquí.
4. **El costo del anuncio y los rechazos de verdad** solo se saben con una prueba real chica (~$60.000). Eso es para **después** de las bases, cuando tú decidas.

## Dónde se anotan
Cuando haya un dato real (con fecha y de dónde salió) se cambia en la calculadora y en esta tabla:

| Número | Dato real | Fecha | De dónde |
|---|---|---|---|
| Envío Santiago | — | | |
| Envío regiones | — | | |
| Comisión de cobro | — | | |
| Devolución (flete de vuelta) | — | | |
| Costo de retiro a banco | — | | |
| Anuncio por pedido | — | | (prueba real) |
| Rechazos | — | | (prueba real) |
