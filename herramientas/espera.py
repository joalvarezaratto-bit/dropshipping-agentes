#!/usr/bin/env python3
"""Lista de espera (desde 2026-12-18).

Productos con señal que todavía no cumplen algo que el tiempo resuelve (ej. "todas las tiendas
empezaron en diciembre: faltan 30 días de anuncios"). En vez de dejarlo en un resumen ("revisar en enero")
se anota con fecha, y el Cazador lo revisa ese día.

  python3 herramientas/espera.py agregar "partidor de batería" --motivo "9 páginas CL, todas desde diciembre" \
          --revisar 2027-01-15 --buscar "partidor de batería" --pais CL [--url URL]
  python3 herramientas/espera.py vencidos      → los que ya toca revisar (el Cazador los hace primero)
  python3 herramientas/espera.py cerrar E-001 "C-040"   (o "nada: <por qué>", o "otra vez 2027-02-15: <por qué>")
  python3 herramientas/espera.py lista

Datos en datos/en_espera.json (indent=1). El revisor de salud avisa si uno vencido lleva 3+ días sin revisar.
"""
import argparse, json, os, datetime, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCH = os.path.join(RAIZ, "datos", "en_espera.json")


def hoy():
    return os.environ.get("REVISAR_AHORA", datetime.date.today().isoformat())[:10]


def cargar():
    if os.path.exists(ARCH):
        return json.load(open(ARCH))
    return {"nota": "Lista de espera del Cazador (espera.py): productos con señal a revisar en una fecha.", "productos": []}


def guardar(d):
    json.dump(d, open(ARCH, "w"), ensure_ascii=False, indent=1)


def agregar(a):
    d = cargar()
    if any(x["nombre"].lower() == a.nombre.lower() and x["estado"] == "esperando" for x in d["productos"]):
        print("ya está esperando:", a.nombre)
        return
    n = max([int(x["id"][2:]) for x in d["productos"]] or [0]) + 1
    x = {"id": f"E-{n:03d}", "nombre": a.nombre, "anotado": hoy(), "revisar": a.revisar, "motivo": a.motivo,
         "buscar": a.buscar or a.nombre, "pais": a.pais, "url": a.url, "estado": "esperando", "historial": []}
    d["productos"].append(x)
    guardar(d)
    print(f"{x['id']} anotado: revisar el {a.revisar}")


def vencidos():
    v = [x for x in cargar()["productos"] if x["estado"] == "esperando" and x["revisar"] <= hoy()]
    for x in v:
        print(f"{x['id']} {x['nombre']} (desde {x['anotado']}, tocaba {x['revisar']}): {x['motivo']} → buscar '{x['buscar']}' en {x['pais']}")
    print(f"{len(v)} vencidos")
    return v


def cerrar(a):
    d = cargar()
    for x in d["productos"]:
        if x["id"] == a.id:
            x["historial"].append({"fecha": hoy(), "resultado": a.resultado})
            m = re.match(r"otra vez (\d{4}-\d{2}-\d{2})", a.resultado)
            if m:
                x["revisar"] = m.group(1)
            else:
                x["estado"] = "hecho"
                x["resultado"] = a.resultado
            guardar(d)
            print(x["id"], "→", x["estado"], x["revisar"])
            return
    raise SystemExit("no existe " + a.id)


def lista():
    for x in cargar()["productos"]:
        print(f"{x['id']} [{x['estado']}] {x['nombre']} · revisar {x['revisar']} · {x['motivo']}" + (f" · {x.get('resultado')}" if x.get("resultado") else ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("agregar")
    g.add_argument("nombre")
    g.add_argument("--motivo", required=True)
    g.add_argument("--revisar", required=True, help="AAAA-MM-DD")
    g.add_argument("--buscar")
    g.add_argument("--pais", default="CL")
    g.add_argument("--url")
    c = sp.add_parser("cerrar")
    c.add_argument("id")
    c.add_argument("resultado")
    sp.add_parser("vencidos")
    sp.add_parser("lista")
    a = ap.parse_args()
    {"agregar": lambda: agregar(a), "vencidos": vencidos, "cerrar": lambda: cerrar(a), "lista": lista}[a.cmd]()
