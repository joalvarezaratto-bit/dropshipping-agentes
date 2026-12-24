#!/usr/bin/env python3
"""Plan completo por producto (dueño, 2026-12-24): al dueño le llega el plan entero, no avances.

Un plan dice qué comprar, a quién, cuánta plata poner, a qué precio vender, la publicación escrita, los pasos y cuándo parar.
Camino:  falta_precio → en_revision → LISTO   (o caido, con el motivo)

  python3 herramientas/plan.py nuevo "<clave de al_reves>"        → lo crea con el proveedor y la compra ya medidos
        --pack 3 --precio_pack 29990   cuando conviene vender varios juntos (el piso también tiene que ser del pack)
  python3 herramientas/plan.py escribir P-001 archivo.json        → publicación, antes_de_pagar, riesgos, sin_confirmar, peso
  python3 herramientas/plan.py precio P-001 10990 "<link>" --vendidos 500 --igual si --nota "qué se comparó"
        piso de MercadoLibre: el mismo producto más barato que ya vendió 100 o más. Rehace la cuenta y lo pasa a revisión o lo cae.
  python3 herramientas/plan.py revisar P-001 si|no "<por qué>"    → veredicto del Juez y del Abogado; "si" lo deja LISTO
  python3 herramientas/plan.py caer P-001 "<motivo>"
  python3 herramientas/plan.py lista | pendientes

LISTO exige: precio de MercadoLibre de 7 días o menos, la cuenta pasa sin factura, la compra cabe en el tope y la publicación
está escrita. Nadie compra, publica ni escribe a proveedores: eso lo hace el dueño cuando decide.
Datos: datos/planes.json (indent=1).
"""
import argparse, datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formula_ml as fm
import mayoristas as my

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCH = os.path.join(RAIZ, "datos", "planes.json")
HOY = os.environ.get("REVISAR_AHORA", datetime.date.today().isoformat())[:10]
NOTA = ("Planes completos por producto (plan.py). LISTO = el dueño puede decidir ponerle plata. "
        "Las ganancias son cálculos, no promesas: nadie sabe cuánto se venderá hasta probar.")
PUBLICACION = ("titulo", "descripcion", "ficha", "fotos", "preguntas")


def cargar():
    if os.path.exists(ARCH):
        with open(ARCH, encoding="utf-8") as f:
            return json.load(f)
    return {"nota": NOTA, "planes": []}


def guardar(d):
    d["nota"], d["actualizado"] = NOTA, HOY
    with open(ARCH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def buscar(d, i):
    return next((p for p in d["planes"] if p["id"] == i), None) or sys.exit(f"no existe {i}")


def numeros(p, precio):
    """La cuenta a un precio de venta, siempre sin factura (el caso más caro)."""
    c, com, peso, n = p["compra"]["cada_uno"], p["comision"], p["peso"], p["compra"]["unidades"]
    r = fm.cuenta(precio, c, False, comision=com, peso=peso)
    m = fm.malo(precio, c, comision=com, peso=peso)
    g, total = r["ganancia_clp"], p["compra"]["total"]
    entra = g + c                                       # plata que vuelve por venta, ya pagado todo lo demás
    return {"precio": precio, "ganancia": g, "margen_pct": r["margen_pct"], "malo": m["ganancia_clp"],
            "recupera_con": -(-total // entra) if entra > 0 else None, "si_vende_todo": g * n,
            "pasa": bool(r["pasa"] and m["ganancia_clp"] >= -3000 and total <= fm.TOPE_PRUEBA and precio <= fm.TOPE_PRECIO_DUENO)}


def falta(p):
    f = []
    if not p.get("piso"):
        f.append("precio en MercadoLibre")
    elif (datetime.date.fromisoformat(HOY) - datetime.date.fromisoformat(p["piso"]["f"])).days > 7:
        f.append("precio en MercadoLibre (el que hay tiene más de 7 días)")
    f += [f"publicación: {k}" for k in PUBLICACION if not (p.get("publicacion") or {}).get(k)]
    if not p.get("antes_de_pagar"):
        f.append("qué revisar antes de pagar")
    return f


def hist(p, t):
    p.setdefault("historial", []).append({"f": HOY, "t": t})


def nuevo(a):
    d = cargar()
    m = next((x for x in my.reves_cargar()["medidos"] if x["clave"] == a.clave and x["vive"]), None) or sys.exit("esa clave no está viva en al_reves.json")
    if any(p["clave"] == a.clave for p in d["planes"]):
        sys.exit("ya tiene plan")
    x = next((y for y in my.todos() if y["url"] == m["url"]), None) or sys.exit("el producto ya no está en el catálogo del mayorista")
    total, uno = my.lote(x)
    q = my.cantidad(x)
    pista, compra = m["tienda"], None
    if a.pack > 1:                                      # se vende en packs: se compra lo justo para 8 packs o más
        base = int(x["min"] or 1)
        q = next(k for k in range(base, base * 200, base) if k >= a.pack * 8 and k % a.pack == 0)
        gratis = x["c"] * q >= my.GRATIS.get(x["m"], float("inf"))
        total = x["c"] * q + (0 if gratis else my.lote(x)[0] - x["c"] * my.cantidad(x) or 5000)
        uno, pista = -(-total * a.pack // q), a.precio_pack or sys.exit("falta --precio_pack: lo que vale el pack en la otra tienda")
        compra = {"unidades": q // a.pack, "piezas": q, "pack": a.pack}
    p = {"id": f"P-{1 + max([int(p['id'][2:]) for p in d['planes']], default=0):03d}", "clave": a.clave, "nombre": a.nombre or m["n"], "foto": m["img"],
         "estado": "falta_precio", "creado": HOY, "comision": my.COMISION_REVES, "peso": 0.3,
         "proveedor": {"nombre": m["mayorista"], "url": m["url"]},
         "compra": {"unidades": q, "precio_unidad": x["c"], "despacho": total - x["c"] * q, "despacho_estimado": total > x["c"] * q, "total": total, "cada_uno": uno, **(compra or {})},
         "pasa_desde": my.pasa_desde(uno), "pista": {"precio": pista, "url": m["tienda_url"], "nota": m["nota"], "f": m["f"]}, "piso": None}
    p["cuenta"] = numeros(p, pista)
    hist(p, "Creado desde la cacería al revés")
    d["planes"].append(p)
    guardar(d)
    print(p["id"], p["nombre"], "· falta:", ", ".join(falta(p)))
    if not p["foto"]:
        print("sin foto: agrega \"foto\" (link de la imagen en la página del mayorista) con `escribir`")


def escribir(a):
    d = cargar()
    p = buscar(d, a.id)
    with open(a.archivo, encoding="utf-8") as f:
        c = json.load(f)
    ajenas = set(c) - {"nombre", "publicacion", "antes_de_pagar", "riesgos", "sin_confirmar", "peso", "por_que", "proveedor", "buscar_ml", "foto"}
    if ajenas:
        sys.exit(f"campos que no van aquí: {sorted(ajenas)}")
    t = (c.get("publicacion") or {}).get("titulo", "")
    if len(t) > 60:
        sys.exit(f"el título tiene {len(t)} letras: MercadoLibre acepta 60")
    if "proveedor" in c:
        c["proveedor"] = {**p["proveedor"], **c["proveedor"]}
    p.update(c)
    p["pasa_desde"] = my.pasa_desde(p["compra"]["cada_uno"], p["peso"])
    p["cuenta"] = numeros(p, (p["piso"] or p["pista"])["precio"])
    hist(p, "Publicación y revisión de compra escritas")
    guardar(d)
    print(p["id"], p["estado"], "· falta:", ", ".join(falta(p)) or "nada")


def precio(a):
    d = cargar()
    p = buscar(d, a.id)
    if a.igual != "si" or a.vendidos < 100:
        sys.exit("el piso tiene que ser del mismo producto (--igual si) y de un aviso con 100 o más vendidos")
    p["piso"] = {"precio": a.precio, "url": a.url, "vendidos": a.vendidos, "nota": a.nota, "f": HOY}
    p["cuenta"] = numeros(p, a.precio)
    if p["cuenta"]["pasa"]:
        p["estado"] = "en_revision"
        p.pop("motivo", None)
    else:
        p["estado"], p["motivo"] = "caido", f"en MercadoLibre está a ${a.precio:,} y pasa desde ${p['pasa_desde'] or 0:,}".replace(",", ".")
    hist(p, f"Precio en MercadoLibre ${a.precio:,}: {p['estado']}".replace(",", "."))
    guardar(d)
    print(p["id"], p["estado"], json.dumps(p["cuenta"], ensure_ascii=False), "· falta:", ", ".join(falta(p)) or "solo la revisión del Juez")


def revisar(a):
    d = cargar()
    p = buscar(d, a.id)
    if a.si == "si":
        f = falta(p)
        if f or not p["cuenta"]["pasa"]:
            sys.exit("no puede quedar LISTO, falta: " + (", ".join(f) or "que pase la cuenta"))
        p["estado"] = "listo"
        p.pop("motivo", None)
    else:
        p["estado"], p["motivo"] = "caido", a.por_que
    p["revision"] = {"si": a.si == "si", "por_que": a.por_que, "f": HOY}
    hist(p, f"Revisión: {a.si}. {a.por_que}")
    guardar(d)
    print(p["id"], p["estado"])


def caer(a):
    d = cargar()
    p = buscar(d, a.id)
    p["estado"], p["motivo"] = "caido", a.motivo
    hist(p, "Cayó: " + a.motivo)
    guardar(d)
    print(p["id"], "caido")


def lista(a):
    for p in cargar()["planes"]:
        if a.cmd == "pendientes" and p["estado"] not in ("falta_precio", "en_revision"):
            continue
        print(p["id"], p["estado"], p["nombre"], f"· compra ${p['compra']['total']:,} · pasa desde ${p['pasa_desde'] or 0:,} · falta:", ", ".join(falta(p)) or "nada", "·", p.get("buscar_ml", ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("nuevo"); b.add_argument("clave"); b.add_argument("--nombre"); b.add_argument("--pack", type=int, default=1, help="se vende en packs de N"); b.add_argument("--precio_pack", type=int); b.set_defaults(f=nuevo)
    b = sp.add_parser("escribir"); b.add_argument("id"); b.add_argument("archivo"); b.set_defaults(f=escribir)
    b = sp.add_parser("precio"); b.add_argument("id"); b.add_argument("precio", type=int); b.add_argument("url"); b.add_argument("--vendidos", type=int, required=True); b.add_argument("--igual", choices=["si", "no"], required=True); b.add_argument("--nota", required=True); b.set_defaults(f=precio)
    b = sp.add_parser("revisar"); b.add_argument("id"); b.add_argument("si", choices=["si", "no"]); b.add_argument("por_que"); b.set_defaults(f=revisar)
    b = sp.add_parser("caer"); b.add_argument("id"); b.add_argument("motivo"); b.set_defaults(f=caer)
    for c in ("lista", "pendientes"):
        sp.add_parser(c).set_defaults(f=lista)
    a = ap.parse_args()
    a.f(a)
