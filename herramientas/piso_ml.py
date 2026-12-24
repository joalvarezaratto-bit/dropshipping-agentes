#!/usr/bin/env python3
"""Búsqueda al revés desde MercadoLibre (desde 2026-12-22).

En vez de partir de un anuncio y descubrir al final que MercadoLibre lo vende más barato, parte de lo que
YA se vende mucho en MercadoLibre a $50.000–80.000 y descarta de inmediato lo que tiene un parecido barato.
Solo lo que queda "abierto" merece buscar costo. (Lo de $60.000–80.000 sirve: a $59.990 somos los más baratos.)

  python3 herramientas/piso_ml.py siguiente 3         → 3 búsquedas que tocan, con sus 2 direcciones (A con filtro de precio, B completa)
  python3 herramientas/piso_ml.py anotar "nivel láser" <<'FIN'
  <líneas de ml_piso.js en A>
  ---
  <líneas de ml_piso.js en B>
  FIN
  python3 herramientas/piso_ml.py barrido <<'FIN'     → anota de una vez muchas búsquedas leídas con ml_barrido.js
  python3 herramientas/piso_ml.py abiertos            → lo que falta revisar (con hasta cuánto puede costar)
  python3 herramientas/piso_ml.py cerrar MLC123 "C-044"   (o "nada: <por qué>")

El cruce es por palabras del título: descarta rápido, pero no prueba que dos productos sean iguales.
Antes de anotar un candidato siempre se confirma con foto y filtro_ml.py. Datos: datos/piso_ml.json.
"""
import argparse, datetime as dt, json, os, re, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from packs import costo_max
from espia import PROHIBIDO

ARCH = os.path.join(RAIZ, "datos", "piso_ml.json")
HOY = dt.date.today().isoformat()
MIN, MAX, VENDIDOS = 45000, 59990, 500
MARCAS = re.compile(r"\b(dewalt|ingco|bosch|black ?\+? ?(and|&)? ?decker|makita|einhell|stanley|milwaukee|total|philips|oster|xiaomi|samsung|"
                    r"apple|sony|jbl|logitech|catit|nike|adidas|lego|tefal|tramontina|braun|oral-b|gamma|ninja|karcher|k[aä]rcher|siegen|thomas|ursus)\b", re.I)
VACIAS = set("de para con y a la el en los las sin por color negro negra blanco blanca rojo verde azul gris amarillo rosa incluye envio gratis "
             "profesional portatil nuevo original set kit pack".split())


def palabras(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return {w.rstrip("s") for w in re.findall(r"[a-z0-9]+", t) if w not in VACIAS and (len(w) > 2 or w.isdigit())}


def leer(texto):
    out = []
    for l in texto.splitlines():
        x = l.strip().strip('",').split("|", 4)
        if len(x) == 5 and x[0].isdigit() and x[2].isdigit():
            out.append({"vendidos": int(x[0]), "nota": float(x[1]) if x[1] else None, "precio": int(x[2]), "id": x[3], "titulo": x[4]})
    return out


def cargar():
    if os.path.exists(ARCH):
        with open(ARCH, encoding="utf-8") as f:
            return json.load(f)
    return {"nota": "Búsqueda al revés desde MercadoLibre (piso_ml.py).", "busquedas": {}, "productos": []}


def guardar(d):
    with open(ARCH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")


def parecido_barato(p, lista, termino):
    """El más barato de la lista completa con título parecido. Bajo 25% del precio se toma como accesorio."""
    base = palabras(p["titulo"])
    comun = palabras(termino)
    mejor = None
    for q in lista:
        if q["precio"] >= p["precio"] or q["precio"] < p["precio"] * 0.25:
            continue
        w = palabras(q["titulo"])
        propias, otras = base - comun, w - comun
        igual = len(propias & otras) / max(1, min(len(propias), len(otras)))
        if comun <= w | base and len(comun & w) >= max(1, len(comun) - 1) and igual >= 0.4:
            if mejor is None or q["precio"] < mejor["precio"]:
                mejor = q
    return mejor


def cupo_ml(usar=0):
    """Tope diario de páginas de MercadoLibre, compartido con ml_caza.py (cada búsqueda de aquí abre 2 páginas). Si no se puede leer, no frena."""
    try:
        import ml_caza
        return (ml_caza.contar("busquedas", usar) if usar else ml_caza.cupo())["busquedas"]
    except Exception:
        return 999


def siguiente(n):
    from urllib.parse import quote
    n = min(n, cupo_ml() // 2)
    if n <= 0:
        try:
            import ml_caza
            pausa = ml_caza.freno()[0]
        except Exception:
            pausa = None
        print(ml_caza.texto_pausa(pausa) if pausa else
              "Hoy ya se llegó al tope diario de páginas de MercadoLibre (python3 herramientas/ml_caza.py cupo). No abras más búsquedas hoy.")
        return
    d = cargar()
    banco = json.load(open(os.path.join(RAIZ, "datos", "banco_busquedas.json"), encoding="utf-8"))["terminos"]
    vistas = {}
    hechas = {}   # búsquedas por categoría: primero las categorías menos miradas
    for x in banco:
        hechas[x["cat"]] = hechas.get(x["cat"], 0) + (x["t"] in d["busquedas"])
    orden = sorted(banco, key=lambda x: (hechas[x["cat"]], d["busquedas"].get(x["t"], {}).get("fecha", "")))
    sal = []
    for x in orden:
        if d["busquedas"].get(x["t"], {}).get("fecha", "") > (dt.date.today() - dt.timedelta(days=30)).isoformat():
            continue
        if PROHIBIDO.search(x["t"]) or vistas.get(x["cat"], 0) > n // 12:
            continue
        vistas[x["cat"]] = vistas.get(x["cat"], 0) + 1
        sal.append(x)
        if len(sal) == n:
            break
    for x in sal:
        s = quote(re.sub(r"\s+", "-", "".join(c for c in unicodedata.normalize("NFD", x["t"].lower()) if unicodedata.category(c) != "Mn")))
        print(f"{x['t']} ({x['cat']})\n  A https://listado.mercadolibre.cl/{s}_PriceRange_50000-80000_NoIndex_True\n  B https://listado.mercadolibre.cl/{s}")
    if not sal:
        print("todas las búsquedas del banco se hicieron hace menos de 30 días")


def anotar(termino):
    partes = re.split(r"^\s*---\s*$", sys.stdin.read(), flags=re.M)
    if len(partes) != 2:
        sys.exit("faltan las dos listas separadas por una línea ---")
    A, B = leer(partes[0]), leer(partes[1])
    cupo_ml(2)
    if not B:
        sys.exit("la lista B está vacía: sin ella no se sabe el precio más barato (no se anotó nada)")
    d = cargar()
    ids = {p["id"] for p in d["productos"]}
    cuenta = {"barato": 0, "marca": 0, "prohibido": 0, "poca_venta": 0, "abierto": 0, "ya_estaba": 0}
    for p in A:
        if p["id"] and p["id"] in ids:
            cuenta["ya_estaba"] += 1
            continue
        if p["vendidos"] < VENDIDOS or (p["nota"] or 0) < 4.3:
            cuenta["poca_venta"] += 1
            continue
        if PROHIBIDO.search(p["titulo"]):
            cuenta["prohibido"] += 1
            continue
        if MARCAS.search(p["titulo"]):
            cuenta["marca"] += 1
            continue
        r = parecido_barato(p, A + B, termino)
        if r and r["precio"] < MIN:
            cuenta["barato"] += 1
            print(f"  fuera  ${p['precio']} {p['titulo'][:55]} ← parecido a ${r['precio']}: {r['titulo'][:50]}")
            continue
        venta = min(MAX, p["precio"], r["precio"] if r else MAX)
        tope = costo_max(venta, 1)
        d["productos"].append({**p, "busqueda": termino, "fecha": HOY, "venderlo_a": venta, "costo_max": tope, "estado": "abierto"})
        ids.add(p["id"])
        cuenta["abierto"] += 1
        print(f"  ABIERTO {p['id']} ${p['precio']} · +{p['vendidos']} vendidos · {p['nota']} · {p['titulo'][:60]} → venderlo a ${venta} si cuesta ≤ ${tope}")
    d["busquedas"][termino] = {"fecha": HOY, "leidos_A": len(A), "leidos_B": len(B), **cuenta}
    guardar(d)
    print(termino, cuenta)


def barrido():
    """Pega la salida de ml_barrido.js de muchas búsquedas: 'término|A|B|caídos' y debajo sus productos sin parecido barato."""
    d, termino, n = cargar(), None, 0
    ids = {p["id"] for p in d["productos"]}
    for l in sys.stdin.read().splitlines():
        l = l.strip().strip('",').replace('\\"', '"')
        c = l.split("|")
        if len(c) == 4 and all(x.isdigit() for x in c[1:]):
            termino = c[0]
            ya = d["busquedas"].get(termino) or {}
            d["busquedas"][termino] = {"fecha": HOY, "leidos_A": int(c[1]), "leidos_B": int(c[2]), "barato": int(c[3]), "abierto": 0, "rapido": True}
            if ya.get("fecha") == HOY and ya.get("contada"):      # la misma búsqueda pegada dos veces el mismo día se cuenta una sola vez
                d["busquedas"][termino]["contada"] = True
        elif l.startswith("ERROR"):
            print(" ", l)
        elif termino and len(c) >= 6 and c[0].isdigit() and c[2].isdigit() and c[4].isdigit():
            t = " ".join(c[5:])
            if c[3] in ids or not c[3] or PROHIBIDO.search(t) or MARCAS.search(t):
                continue
            venta = min(MAX, int(c[2]), int(c[4]) or MAX)
            if venta < MIN:
                continue
            tope = costo_max(venta, 1)
            d["productos"].append({"vendidos": int(c[0]), "nota": float(c[1] or 0), "precio": int(c[2]), "id": c[3], "titulo": t, "busqueda": termino,
                                   "fecha": HOY, "venderlo_a": venta, "costo_max": tope, "estado": "abierto"})
            d["busquedas"][termino]["abierto"] += 1
            ids.add(c[3])
            n += 1
            print(f"  ABIERTO {c[3]} ${int(c[2])} · +{c[0]} vendidos · {t[:62]} → si cuesta ≤ ${tope}")
    guardar(d)
    hechas = sum(1 for b in d["busquedas"].values() if b.get("fecha") == HOY and b.get("rapido") and not b.get("contada"))
    for b in d["busquedas"].values():
        if b.get("fecha") == HOY and b.get("rapido"):
            b["contada"] = True
    guardar(d)
    print(n, "abiertos nuevos · páginas de MercadoLibre que quedan hoy:", cupo_ml(2 * hechas) if hechas else cupo_ml())


def abiertos():
    ab = [p for p in cargar()["productos"] if p["estado"] == "abierto"]
    for p in sorted(ab, key=lambda p: -p["vendidos"]):
        print(f"{p['id']} +{p['vendidos']} · ${p['precio']} · {p['titulo'][:65]} → a ${p['venderlo_a']} si cuesta ≤ ${p['costo_max']}")
    print(len(ab), "abiertos")


def cerrar(i, r):
    d = cargar()
    for p in d["productos"]:
        if p["id"] == i:
            p.update(estado="cerrado", resultado=r, cerrado=HOY)
            guardar(d)
            print(i, "cerrado")
            return
    sys.exit("no existe " + i)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("siguiente").add_argument("n", type=int, nargs="?", default=3)
    sp.add_parser("anotar").add_argument("termino")
    sp.add_parser("abiertos")
    sp.add_parser("barrido")
    c = sp.add_parser("cerrar")
    c.add_argument("id")
    c.add_argument("resultado")
    a = ap.parse_args()
    {"siguiente": lambda: siguiente(a.n), "anotar": lambda: anotar(a.termino), "abiertos": abiertos, "barrido": barrido,
     "cerrar": lambda: cerrar(a.id, a.resultado)}[a.cmd]()
