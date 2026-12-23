# Detalles que hacen la diferencia

Pedido del dueño (2026-12-22): los agentes revisan los detalles **solos**, sin que él tenga que preguntarlos. Vale para todos los puestos. Misma foto no es mismo producto, y más caro no es siempre mejor.

## Las 7 preguntas de cada producto
1. **¿De qué está hecho?** Material exacto, peso y medidas.
2. **¿Qué trae?** Piezas, accesorios, estuche, repuestos, garantía.
3. **¿Qué falla?** La queja que más se repite y cuántas veces.
4. **¿Por qué uno se vende caro y otro barato?** Mejor material, más piezas, marca, opiniones, fotos o despacho rápido.
5. **¿El del proveedor es como el caro o como el barato?** Con prueba.
6. **¿Qué podemos hacer mejor nosotros?** Algo concreto: medida clara, accesorio que falta, video real, garantía.
7. **¿Qué no está confirmado?** Se escribe y se dice quién lo averigua.

## Qué mirar según el tipo
| Tipo | Detalles |
|---|---|
| Bolsos y mochilas | tela y grosor, peso, marca de los cierres, costuras, medidas abierta y cerrada, tamaño de notebook |
| Eléctricos y con batería | potencia, mAh, duración real, ruido, tipo de enchufe, certificado SEC |
| Cocina y hogar | tipo de acero o plástico, grosor, si va al lavavajillas, medidas |
| Auto | con qué autos sirve, instalación, conexión, temperatura que aguanta |
| Mascotas | tamaño y peso del animal, ruido, resistencia a mordidas, repuestos |
| Textiles y fundas | composición, gramaje, si destiñe o encoge, medidas reales |
| Joyas y regalos | metal y baño, si se pone negro, caja, tamaño real |

## Qué vale como prueba
- **Sí:** ficha técnica con el dato; foto de cliente; un cliente que comparó los dos; certificado; respuesta escrita del proveedor; la muestra.
- **No:** que la foto se parezca, que el título sea igual, que sea más caro, o "alta calidad" escrito por el vendedor.
- Si la ficha se contradice (dos marcas de cierre, un peso imposible), el dato queda **sin confirmar**.

## Qué se decide
| Lo que se vio | Qué se hace |
|---|---|
| El caro es de verdad mejor y conseguimos uno igual | es la mejor oportunidad: se sigue |
| El caro es igual al barato y solo cambia la marca | no se usa el precio del caro como si fuera nuestro; se sigue solo si hay una diferencia concreta que el cliente vea |
| El del proveedor es peor que el caro | se busca otro proveedor; no se vende al precio del caro |
| No se puede saber | "sin confirmar", y se deja escrita la pregunta al proveedor |

## Quién hace qué
| Puesto | Su parte | Dónde queda |
|---|---|---|
| Cazador | preguntas 1, 2 y 4, con lo que se ve en las publicaciones | `caza.json` → `detalles` |
| Analista | preguntas 3, 4 y 6, comparando el caro con el barato | `analisis.json` → `comparacion` |
| Buscador de proveedores | preguntas 1, 2 y 5 de cada proveedor | `proveedores_global.json` → `calidad` |
| Abogado del diablo | ataca con el detalle más débil | `ataque_principal` |
| Juez | no da LISTO con la calidad sin resolver | `fichas.json` → `calidad` |
| Revisor de datos | avisa si alguien se saltó su parte | `salud.json` |

## Ejemplo real (2026-12-22): mochila de viaje
MENNT a $59.990 y otra sin marca a $27.599, con la misma foto. Un cliente comparó las dos lado a lado y dijo que son iguales. Entonces lo que se paga es la marca: no podemos cobrar $59.990 solo porque MENNT lo cobra. El mayorista chileno no publica tela, peso ni cierres: queda sin confirmar. Detalle en `venden_caro_igual.md`.

## Caso: la mochila negra que "no estaba" en MercadoLibre (2026-12-22)
Se compararon unas 60 publicaciones a ojo y no apareció. Buscando **por foto** salió al tiro: la misma imagen a $18.990. Y una fábrica con esa mochila publica 40×25×20 cm (unos 20 litros), 0,85 kg y nailon 1680D, sin decir que se agrande, aunque el mayorista la llama "expandible".
- **Buscar por foto va primero**, antes de hacer la cuenta y antes de mostrarle algo al dueño.
- El nombre del mayorista no es un dato: "expandible" se confirma con la ficha o con una foto.
- Qué se ve en fotos: forma, bolsillos, tipo de cierre, costuras visibles. Qué no: grosor de la tela, peso, si aguanta agua, cuánto dura. Eso sale de la ficha, de las reseñas o de la muestra.
