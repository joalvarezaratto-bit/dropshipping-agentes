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

## Antes de decir que es el mismo (2026-12-23)
Vale para el proveedor (¿tiene lo que se vende?) y para el precio (¿el aviso más barato es el mismo producto?). Tres cosas, una por una, leídas en los dos lados:
1. **Piezas:** cuántas trae y cuáles. "15 bolsas y bomba" no es "8 bolsas y bomba"; "3 matrices" no es "1 matriz"; un pack de 3 se compara con 3 veces el de a 1.
2. **Medida:** largo, ancho, capacidad, peso, potencia. Pelota de 75 cm contra 55 cm; pizarra de 40×30 contra 20×30; toalla de 140×70 contra 75×35.
3. **Material:** ecocuero contra poliéster, algodón contra microfibra, metal contra plástico, tubo contra banda plana.

Qué hacer con lo que se ve:
- **Igual en las tres:** vale. Se escribe qué se comparó ("6 niveles y plegable los dos").
- **Más grande o más completo y más barato:** también manda el precio (nadie paga más por menos), y se escribe así.
- **Más chico, con menos piezas o de material más barato:** no vale. Se anota como "otro producto" y se sigue buscando.
- **El título no alcanza** (sale cortado, no dice material): es **duda** hasta abrir las dos fichas. Una duda no cierra ni aprueba nada.

Errores reales de ese día, todos por anotar el más barato sin mirar: bolsas al vacío (15 contra 8), fundas de asiento (ecocuero contra poliéster), bandas (set de tubos contra 5 bandas chicas), máquina de chapitas (3 matrices contra 1), zapatero ($14.098 anotado habiendo uno igual a $13.880). Y proveedores que solo se parecían en el nombre: "vela rectangular" por un toldo, "cepillo de pelo" por un quita pelos, "cargador de batería" de 9 cm por uno de auto.
