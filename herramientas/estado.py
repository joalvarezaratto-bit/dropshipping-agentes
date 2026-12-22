#!/usr/bin/env python3
"""Aviso en vivo: cada agente dice qué está haciendo (2026-12-22). Se ve en fichas.html.

Uso (desde la carpeta del proyecto):
  python3 herramientas/estado.py cazador inicio "Reviso las tareas asignadas"
  python3 herramientas/estado.py cazador paso   "Barrido de 12 categorías en MercadoLibre"
  python3 herramientas/estado.py cazador fin    "0 candidatos; 2 pistas nuevas"
Agentes: cazador, buscador, analista, juez, escuela.
Escribe datos/en_vivo/<agente>.json y sube SOLO ese archivo. Si no puede subir
no falla: queda guardado y sube con el próximo push. Usar --no-subir para probar.
"""
import datetime as dt, json, os, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTES = ("cazador", "buscador", "analista", "juez", "escuela")


def git(*a):
    try:
        return subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True, timeout=40).returncode == 0
    except Exception:
        return False


def main():
    args = [a for a in sys.argv[1:] if a != "--no-subir"]
    if len(args) < 2 or args[0] not in AGENTES or args[1] not in ("inicio", "paso", "fin"):
        sys.exit(__doc__)
    quien, que, texto = args[0], args[1], " ".join(args[2:])[:220]
    rel = f"datos/en_vivo/{quien}.json"
    ruta = os.path.join(RAIZ, rel)
    ahora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        d = json.load(open(ruta, encoding="utf-8"))
    except Exception:
        d = {"agente": quien, "corridas": []}
    c = d.setdefault("corridas", [])
    if que == "inicio" or not c or c[-1].get("fin"):
        c.append({"inicio": ahora, "fin": None, "resumen": "", "pasos": []})
    if que == "fin":
        c[-1].update(fin=ahora, resumen=texto)
    else:
        c[-1].setdefault("pasos", []).append({"hora": ahora, "que": texto})
    d.update(estado="listo" if que == "fin" else "trabajando", haciendo=texto, actualizado=ahora, corridas=c[-20:])
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta + ".tmp", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1); f.write("\n")
    os.replace(ruta + ".tmp", ruta)
    subido = False
    if "--no-subir" not in sys.argv:
        git("add", rel)
        subido = git("commit", "-qm", f"En vivo: {quien} {que}", "--", rel) and git("push", "-q", "origin", "HEAD:main")
    print(f"{quien}: {que} anotado" + (" y subido" if subido else " (sube con el próximo push)"))


main()
