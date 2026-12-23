#!/usr/bin/env python3
"""¿Qué fuente de búsqueda rinde? (2026-12-17)

Para cada fuente del Cazador (espía de tiendas, banco/mapa de países, frases en
Meta, rescate, pistas, Dropdata, AliExpress…) cuenta cuántos candidatos dio,
cuántos sobrevivieron al turno (no descartados), cuántos llegaron a ficha y su
puntaje promedio. Escribe datos/rendimiento.json; el Cazador lo lee al empezar
para dedicarle más tiempo a lo que rinde (y menos a lo que no).

Uso: python3 herramientas/rendimiento.py
"""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from puntaje_ganador import puntaje, fuente, espia_index, analisis_index  # noqa: E402

L = lambda f, d: json.load(open(os.path.join(RAIZ, "datos", f), encoding="utf-8")) if os.path.exists(os.path.join(RAIZ, "datos", f)) else d
caza = L("caza.json", {"candidatos": []})
gan = {g.get("caza_id"): g for g in L("ganadores.json", {"productos": []}).get("productos", [])}
fichas = {f.get("id"): f for f in L("fichas.json", {"fichas": []}).get("fichas", [])}
esp = espia_index()
ana = analisis_index()

por = {}
for c in caza.get("candidatos", []):
    f = fuente(c)
    r = por.setdefault(f, {"candidatos": 0, "sobreviven_turno": 0, "con_ficha": 0, "listas": 0, "puntajes": []})
    r["candidatos"] += 1
    g = gan.get(c.get("id"))
    r["puntajes"].append(puntaje(c, g, esp, ana)["puntaje"])
    if g and g.get("estado") != "descartado":
        r["sobreviven_turno"] += 1
    if g and g.get("id") in fichas:
        r["con_ficha"] += 1
        if fichas[g["id"]].get("veredicto") == "LISTO":
            r["listas"] += 1

filas = []
for f, r in por.items():
    pr = round(sum(r["puntajes"]) / len(r["puntajes"])) if r["puntajes"] else 0
    # valor = lo que avanzó en el embudo, ajustado por calidad de la prueba
    # por candidato (no premia el volumen); +3 en el denominador para que 1-2 casos no manden
    valor = (r["listas"] * 10 + r["con_ficha"] * 3 + r["sobreviven_turno"] * 2) / (r["candidatos"] + 3) * 10 + pr / 10
    filas.append({"fuente": f, "candidatos": r["candidatos"], "sobreviven_turno": r["sobreviven_turno"], "con_ficha": r["con_ficha"],
                  "listas": r["listas"], "puntaje_promedio": pr, "valor": round(valor, 1)})
filas.sort(key=lambda x: -x["valor"])
nuevas = [x for x in ("anunciantes", "espia", "banco_mapa", "pista", "ml_piso", "dropi") if x not in por]
out = {"nota": "Embudo por fuente del Cazador. 'valor' = (listas×10 + con ficha×3 + sobreviven×2) ÷ (candidatos+3) × 10 + puntaje promedio ÷ 10: rinde por candidato, no por volumen. Las fuentes nuevas sin datos se prueban igual.",
       "fuentes": filas, "sin_datos_aun": nuevas,
       "consejo": (f"Más tiempo a: {', '.join(x['fuente'] for x in filas[:2])}. " if filas else "") +
                  (f"Probar sí o sí (nuevas): {', '.join(nuevas)}." if nuevas else "")}
with open(os.path.join(RAIZ, "datos", "rendimiento.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
print(f"{'fuente':16} cand  sobrev  ficha  listas  puntaje  valor")
for x in filas:
    print(f"{x['fuente']:16} {x['candidatos']:4}  {x['sobreviven_turno']:6}  {x['con_ficha']:5}  {x['listas']:6}  {x['puntaje_promedio']:7}  {x['valor']:5}")
print(out["consejo"])
