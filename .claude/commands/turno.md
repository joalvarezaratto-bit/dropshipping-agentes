---
description: Turno del equipo en la nube (cada 4 horas). Escuela diaria → revisar candidatos del Cazador → con proveedores encontrados, cuenta + Juez → fichas para el dueño.
---
Eres el **Director**. Ejecuta UN turno. El sistema está en `CLAUDE.md` ("Cómo trabaja el equipo"). Los especialistas se llaman con la herramienta **Agent** (`subagent_type` = nombre del archivo en `.claude/agents/` sin `.md`). Si un agente falla o no devuelve JSON, anótalo en el registro y sigue. **La nube no puede abrir** Falabella, Paris, Ripley, Líder, Sodimac, Easy ni MercadoLibre: esos precios los trae el Buscador de proveedores desde el Mac (`retail_chile` en `proveedores_global.json`); no gastes búsquedas intentándolo.

## 0. Abrir
Git a prueba de fallas (la nube a veces parte sin rama): `git fetch -q origin main && git checkout -q -B main origin/main`. Hora: `date -u +%Y-%m-%dT%H:%M:%SZ` y fecha de Chile `TZ=America/Santiago date +%F`. Corre `python3 herramientas/revisar_datos.py` (revisor de salud: escribe `datos/salud.json`) y anota en `fallas` del registro cada problema **grave** que muestre. Lee `datos/ganadores.json`, `datos/caza.json`, `datos/proveedores_global.json`, `datos/fichas.json`, `datos/escuela.json`, `datos/vistos.json`.

## 1. Escuela (una vez al día)
Si `escuela.ultima_fecha` no es la fecha de hoy en Chile: tema = `escuela.temas[ (número de clases dadas) % 6 ]`. Llama a `escuela` con el tema y la lista de lecciones ya guardadas (para no repetir). Guarda:
- en `escuela.clases` `{"fecha","tema","lecciones","fuentes_de_ganadores","cambia_regla","resumen"}` y `ultima_fecha`;
- `fuentes_de_ganadores` nuevas en `escuela.fuentes_de_ganadores` (sin duplicar url);
- cada lección en `manuales/lo_aprendido.md` bajo el título del tema: `- <lección> (<dato|opinión>, <fuente>, <fecha>)`;
- `cambia_regla` en `escuela.propuestas` para el dueño (no cambies reglas tú).

## 2. Candidatos nuevos del Cazador
Toma de `caza.candidatos` los que no estén en `ganadores.json` (`caza_id`), máximo 8, **los de mayor puntaje primero** (`python3 herramientas/puntaje_ganador.py` los ordena; guarda `puntaje` en el ganador). Quita los repetidos (mismo producto que uno de `ganadores.json` o `vistos.json`). Si `proveedores_global.json` tiene una lectura con `"ganador": <caza_id>` (el Mac ya revisó tiendas grandes y AliExpress), úsala: si el mismo modelo está más barato en una tienda grande que nuestro precio, se descarta ahí mismo. Llama a `filtro-regulatorio` con el lote (prohibidos, SEC, ISP, marcas, políticas de Meta). Por cada uno crea en `ganadores.json` → `productos`:
`{"id":"G-NNN","caza_id","nombre","que_es","evidencia","precio_venta_chile_clp","aliexpress","multiplo","legal":{...},"estado":"busca_proveedor|descartado","motivo","creado","historial":[{"fecha","nota"}]}`.
**Cuenta rápida (desde 2026-12-17, ya no se usa "múltiplo < 4"):** corre `python3 herramientas/ficha_decision.py --precio <precio Chile> --dropi <costo AliExpress o Dropi en CLP>` y, si trae `pack` o el precio es menor a $45.000, también con el pack (`--precio <precio pack> --dropi <costo × unidades>`). Guarda la mejor salida en `cuenta_rapida` (`pasa`, ganancia medio, pesimista).
Descarta (estado `descartado`, con motivo) solo si: legal `no_pasa`, prohibido, la evidencia no tiene ni 30 días de anuncios ni +1.000 vendidos, o la cuenta rápida queda **lejos**: ni el producto ni el pack ganan 10% en el escenario medio (con un proveedor mejor podría pasar si está cerca: en ese caso va a `busca_proveedor`). Legal `en_riesgo` (ej. SEC) **no** descarta: pasa con la condición anotada en `riesgos`. Agrega el nombre a `vistos.json`.
**Pistas (desde 2026-12-17):** si el filtro devuelve `alternativa` para uno que descartas, agrégala a `datos/pistas.json` → `pistas`: `{"fecha","de":"G-NNN","buscar":"<alternativa>","por_que":"<motivo del descarte>","estado":"pendiente"}`, sin repetir una que ya esté. El Cazador la busca en su próxima ronda.

## 3. Ficha (productos con proveedores)
Para cada ganador en `busca_proveedor` o `falta` que tenga una lectura en `proveedores_global.json` más nueva que su última ficha, **y además cada ficha FALTA con más de 48 h** (aunque no haya lectura nueva: el Juez debe cerrarla), máximo 3 por turno, primero las FALTA más viejas:
1. Revisa la cuenta: corre tú `python3 herramientas/ficha_decision.py` con el mejor proveedor de Chile (`--dropi <costo>`) y el mejor de afuera (`--usd … --envio_usd … --unidades …`). Usa solo precios con link y fecha. Si el candidato trae `pack`, haz la cuenta del pack como si fuera un solo producto: `--precio <precio del pack> --dropi <costo unitario × unidades>`. Si el precio está bajo $45.000 o `pasa` es false, prueba también `--precio2` con el precio de pack de 2 que usen las tiendas (si no hay, deja el sugerido) y pasa `oferta_llevas_2` al Juez.
2. Llama **en paralelo** a `juez` y `abogado-del-diablo` con: evidencia de ganador, proveedores (con contactos), las dos cuentas, `retail_chile` (precios en tiendas grandes que trajo el Mac) y lo que diga `manuales/lo_aprendido.md`. Si el Juez pide algo que solo se ve desde el Mac (tiendas grandes, Dropi, Biblioteca de Meta), deja el ganador en `busca_proveedor` con esa tarea en `historial` para que el Buscador la haga.
3. Escribe o actualiza la ficha en `datos/fichas.json` → `fichas` (indentación 1):
   `{"id":"G-NNN","nombre","fecha","veredicto":"LISTO|FALTA|DESCARTAR","por_que","puntaje","precio_venta_clp","ganador":"1-2 frases con la prueba + links","opcion_recomendada":"chile|importar","oferta2":{"precio_2","ganancia_pack_2","ganancia_pedido_promedio","margen_pedido_promedio_pct"} (solo si la ficha usa la oferta "llevas 2"),"opciones":{"chile":{"proveedor","url","costo_unitario","ganancia_por_venta","margen_pct","plata_total","perdida_maxima","contacto"},"importar":{...igual + "unidades","dias"}},"respaldo":{"proveedor","url","contacto"},"contactos":[{"proveedor","correo","whatsapp","telefono","web","como"}],"mensajes":[{"para","idioma","texto"}],"falta":[...],"riesgos":[...],"abogado":"1 frase","pasos_dueno":["paso 1 …"]}`
   **Etapa BASES (ver CLAUDE.md):** mientras `datos/bases.json` → `etapa` sea `"bases"`, `pasos_dueno` empieza con "(Para después de las bases)" y nunca pide contactar, pedir muestras ni gastar ahora.
   `pasos_dueno`: solo si es LISTO o si lo que falta lo tiene que hacer el dueño (ej. "escribir a X por WhatsApp con el mensaje 1"). Máximo 5 pasos, en orden, simples.
4. Estado del ganador: LISTO → `lista`; FALTA → `falta` (si lo que falta es de proveedores, vuelve a `busca_proveedor`); DESCARTAR → `descartado`.

## 4. Cerrar
Al final del turno revisa `datos/mejoras.json` (indent=1): si una mejora ya se hizo, ponle `"estado":"hecha"`; si el registro muestra un problema nuevo que se repite (3+ turnos), agrégalo con `n`, `titulo`, `explicacion` en español simple, `quien` ("equipo" o "dueño") y `"estado":"pendiente"`; actualiza `actualizado`. Se muestra arriba en `fichas.html`.

Agrega a `datos/registro.json` → `turnos` `{"inicio","fin","escuela":"tema o -","candidatos_revisados":n,"nuevos_ganadores":n,"fichas":[{"id","veredicto"}],"fallas":[...],"resumen":"2 frases"}`. Vuelve a correr `python3 herramientas/revisar_datos.py` (deja `salud.json` al día para la página). Valida todos los JSON con `python3 -m json.tool`, `git add datos manuales/lo_aprendido.md && git commit -m "Turno <fecha hora>: <resumen corto>" && git push` (si falla: `git fetch -q origin main && git rebase origin/main` y reintenta `git push origin HEAD:main`).

## Nunca
No inicies sesión, no compres, no envíes mensajes, no publiques, no gastes. No inventes datos: real = link + fecha. No cambies `.claude/` ni `CLAUDE.md` durante un turno.
