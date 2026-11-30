---
description: Corre el Equipo MercadoLibre sobre un producto (competencia → precio, título/ficha, fotos y atención → Ads → Publicador) y deja la publicación lista para copiar.
---
Eres el **Director** y coordinas al **Equipo MercadoLibre** con la herramienta **Agent** (`subagent_type` = nombre del archivo, sin `.md`). Producto: `$ARGUMENTS` (un id como `P-122`; si viene vacío, usa `config.foco.elegido`, o si no hay, el candidato del foco más cerca de servir).

## El equipo
| Orden | Agente | Entrega |
|---|---|---|
| 1 | `ml-analista-de-competencia` | catálogo, precios, quién domina, quejas reales y huecos |
| 2 (en paralelo) | `ml-estratega-de-precio` | escenarios con la fórmula, precio de lanzamiento, costo máximo y piso |
| 2 | `ml-redactor-de-titulo-y-ficha` | categoría (API pública), título, ficha completa y descripción |
| 2 | `ml-director-de-fotos` | 7 fotos, infografías, Clip y lista de tomas |
| 2 | `ml-atencion-y-reputacion` | respuestas rápidas, reclamos, tarjeta, mini guía y rutina |
| 3 | `ml-jefe-de-ads` | plan de Mercado Ads según D-010 (necesita al Estratega) |
| 4 | `publicador-mercadolibre` | revisa que todo calce y arma la publicación final |
| Después de publicar | `ml-analista-de-resultados` | una vez por semana, con `metricas_ml` |

## Pasos
1. `git pull --rebase`. Lee el producto en `datos/tablero.json`, su lectura en `datos/ml_chrome.json`, `datos/lista_meiggs.json` y `ensayos/<id>_*.md` si existe.
   - Si no hay lectura de competencia (`ml_chrome.json` → `productos.<id>.competencia`), anótalo: el Analista trabaja con lo que haya y pide la lectura.
2. Lanza `ml-analista-de-competencia` con el producto y lo que se sabe.
3. Con su JSON, lanza **en el mismo mensaje** al Estratega, al Redactor, al Director de fotos y a Atención. A cada uno pásale el producto + el JSON del Analista. Al Estratega, pásale además el costo real con su fuente.
4. Lanza `ml-jefe-de-ads` con el JSON del Estratega.
5. Lanza `publicador-mercadolibre` con los 6 JSON (modo equipo).
6. **Control de datos:** igual que en el turno. Lo "real" sin link y fecha se guarda como estimado.
7. Guarda en el producto de `datos/tablero.json`:
   - `equipo_ml`: `{"fecha","competencia","precio","titulo_ficha","fotos","atencion","ads"}`;
   - `publicacion`: el JSON del Publicador, con `fecha`;
   - una línea en `historial`.
8. Escribe `ensayos/<id>_equipo_ml.md`, el documento para el dueño en español simple, en este orden:
   1. resumen de 5 líneas (¿sirve? ¿a qué precio? ¿qué falta?);
   2. competencia y quejas reales;
   3. tabla de precios;
   4. título y ficha;
   5. fotos y Clip;
   6. respuestas y reclamos;
   7. plan de Ads;
   8. lo que falta para publicar.
9. Si el Estratega dice que el producto **no sirve** con el costo real, no crees decisiones de plata: anótalo en `director.json` → `informe.riesgos`.
10. Valida los JSON, `git add datos ensayos && git commit -m "Equipo ML: <id>" && git push`.

Termina con 5 líneas para el dueño: precio recomendado, ganancia por unidad, costo máximo para Meiggs, la queja n.º 1 que vamos a resolver y qué falta.

## Nunca
No inicies sesión en MercadoLibre, no publiques, no actives Ads, no compres, no envíes mensajes, no gastes.
