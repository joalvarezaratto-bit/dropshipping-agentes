#!/usr/bin/env python3
"""Armador de packs (desde 2026-12-18).

Muchos ganadores chilenos se venden a $20.000–40.000, bajo la regla del dueño ($45.000–60.000).
Esta herramienta prueba si se pueden vender de a 2 o 3 en un pedido de $45.000–60.000:
  - el pack debe salir al menos 10% más barato por unidad que la tienda chilena (si no, el cliente compra suelto allá);
  - y debe pasar la calculadora (ficha_decision.py) con el costo × unidades.

Uso:
  python3 herramientas/packs.py probar "Fundas de sillón" --chile 29990 --costo 9000 [--url URL] [--costo_url URL] [--guardar]
  python3 herramientas/packs.py probar "Antena TV" --chile 29990 --usd 6.5 --envio_usd 2.5 [--guardar]
      (--usd = precio por unidad; --envio_usd = envío estimado POR UNIDAD a Chile)
  python3 herramientas/packs.py tope 29990    → hasta cuánto puede costar cada unidad para que el pack pase (antes de buscar el costo)
  python3 herramientas/packs.py pendientes     → señales del espía "venderlo pack xN" que todavía no tienen cuenta de pack
  python3 herramientas/packs.py descartar "Aspiradora robot" "pack sin sentido: nadie tiene 2" --url URL
  python3 herramientas/packs.py lista          → packs probados

Guarda en datos/packs.json. Costos sin link = estimados (se dice). Nunca inventar el costo: buscarlo en AliExpress/Dropi.
"""
import argparse, json, os, subprocess, sys, datetime, glob

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ARCH = os.path.join(RAIZ, "datos", "packs.json")
FICHA = os.path.join(AQUI, "ficha_decision.py")
MIN, MAX = 45000, 60000


def cargar():
    if os.path.exists(ARCH):
        return json.load(open(ARCH))
    return {"nota": "Packs probados por el Cazador (packs.py). pasa = el pack cumple la regla del dueño.", "packs": []}


def guardar(d):
    json.dump(d, open(ARCH, "w"), ensure_ascii=False, indent=1)


def precios_pack(n, chile):
    """Precios terminados en 990 dentro de $45–60 mil y al menos 10% más baratos por unidad que la tienda chilena."""
    tope = min(MAX, n * chile * 0.90)
    out = []
    p = 44990
    while p <= tope:
        if p >= MIN - 10:
            out.append(p)
        p += 5000
    if not out and tope >= MIN:
        out.append(int(tope // 1000) * 1000 - 10)
    return out


def cuenta(precio, n, a):
    cmd = [sys.executable, FICHA, "--precio", str(precio)]
    if a.costo is not None:
        cmd += ["--dropi", str(a.costo * n)]
    else:
        packs = 15
        cmd += ["--usd", str(round(a.usd * n, 2)), "--envio_usd", str(round(a.envio_usd * n * packs, 2)), "--unidades", str(packs)]
    r = json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
    med = r["escenarios"]["medio"]
    return {
        "precio_pack": precio,
        "unidades": n,
        "por_unidad": round(precio / n),
        "pasa": r["pasa"],
        "margen_medio_pct": med["margen_1_pct"],
        "gana_medio_clp": med["ganancia_1_clp"],
        "pesimista_clp": r["escenarios"]["pesimista"]["ganancia_1_clp"],
    }


def costo_max(precio, n):
    """Costo máximo por unidad (CLP, tipo Dropi con factura) para que el pack de n a ese precio pase la regla."""
    lo, hi = 0, precio / n
    if not _pasa_dropi(precio, lo * n):
        return 0
    for _ in range(14):
        mid = (lo + hi) / 2
        if _pasa_dropi(precio, mid * n):
            lo = mid
        else:
            hi = mid
    return int(lo // 100 * 100)


_cache = {}
def _pasa_dropi(precio, costo):
    k = (precio, round(costo))
    if k not in _cache:
        r = subprocess.run([sys.executable, FICHA, "--precio", str(precio), "--dropi", str(round(costo))], capture_output=True, text=True, check=True)
        _cache[k] = json.loads(r.stdout)["pasa"]
    return _cache[k]


def topes(chile):
    """Para un precio suelto chileno: qué packs caben y hasta cuánto puede costar cada unidad."""
    out = []
    for n in (2, 3):
        ps = precios_pack(n, chile)
        if ps:
            p = max(ps)
            c = costo_max(p, n)
            if c > 0:
                out.append({"unidades": n, "precio_pack": p, "costo_max_unidad": c})
    return out


def probar(a):
    if (a.costo is None) == (a.usd is None):
        sys.exit("usa --costo (CLP por unidad, Dropi o puesto en Chile) o --usd (+ --envio_usd por unidad)")
    filas = []
    for n in (2, 3):
        for p in precios_pack(n, a.chile):
            filas.append(cuenta(p, n, a))
    buenas = [f for f in filas if f["pasa"]]
    mejor = max(buenas, key=lambda f: f["gana_medio_clp"]) if buenas else (max(filas, key=lambda f: f["margen_medio_pct"]) if filas else None)
    res = {
        "fecha": datetime.date.today().isoformat(),
        "nombre": a.nombre,
        "precio_chile_suelto": a.chile,
        "url_chile": a.url,
        "costo_unidad": {"clp": a.costo} if a.costo is not None else {"usd": a.usd, "envio_usd": a.envio_usd},
        "costo_url": a.costo_url,
        "costo_es": "real (link)" if a.costo_url else "estimado (sin link)",
        "pasa": bool(buenas),
        "mejor": mejor,
        "probados": filas,
    }
    if not filas:
        res["motivo"] = "ni 3 unidades caben en $45–60 mil saliendo 10% más baratas que la tienda chilena"
    elif not buenas:
        res["motivo"] = f"el mejor pack deja {mejor['margen_medio_pct']}% en el escenario medio: no pasa la regla"
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if a.guardar:
        d = cargar()
        d["packs"] = [x for x in d["packs"] if x["nombre"].lower() != a.nombre.lower()] + [res]
        guardar(d)


def pendientes():
    hechos = cargar()["packs"]
    hechos_url = {x.get("url_chile") for x in hechos}
    hechos_nom = {x["nombre"].lower() for x in hechos}
    out = []
    for f in sorted(glob.glob(os.path.join(RAIZ, "datos", "espia", "*.json"))):
        for s in json.load(open(f)).get("ultimas_senales", []):
            if s.get("senal") not in ("ESTABLE", "SUBE") or not str(s.get("como_venderlo", "")).startswith("pack"):
                continue
            if s.get("url") in hechos_url or s.get("producto", "").lower() in hechos_nom:
                continue
            out.append(s)
    out.sort(key=lambda s: (s.get("puesto") or 99, -(s.get("dias") or 0)))
    for o in out:
        t = topes(o["precio"] or 0)
        tt = "; ".join(f"x{x['unidades']} a ${x['precio_pack']:,} si cuesta ≤ ${x['costo_max_unidad']:,} c/u".replace(",", ".") for x in t) or "ningún pack sirve (ni a costo $0)"
        print(f"- {o['tienda']}: {o['producto'][:60]} ${o['precio']} · puesto {o.get('puesto')} · {o.get('dias')} días → {tt} · {o['url']}")
    print(f"{len(out)} señales de pack sin cuenta. Primero mira si alguien compraría 2 o 3 (regalo, varias piezas de la casa, 2 autos, repuesto); si no, anótalo como 'pack sin sentido'. Si sí: busca el costo (AliExpress precio normal o Dropi) y corre packs.py probar ... --url <url> --costo_url <link> --guardar")


def descartar(a):
    d = cargar()
    d["packs"] = [x for x in d["packs"] if x["nombre"].lower() != a.nombre.lower()] + [{
        "fecha": datetime.date.today().isoformat(), "nombre": a.nombre, "url_chile": a.url,
        "precio_chile_suelto": None, "costo_es": "-", "pasa": False, "motivo": a.motivo, "mejor": None}]
    guardar(d)
    print("descartado:", a.nombre)


def lista():
    for x in cargar()["packs"]:
        m = x.get("mejor") or {}
        if not m:
            print(f"no   {x['fecha']} {x['nombre']}: {x.get('motivo')}")
            continue
        print(f"{'PASA' if x['pasa'] else 'no  '} {x['fecha']} {x['nombre']}: suelto ${x['precio_chile_suelto']} → pack x{m.get('unidades')} ${m.get('precio_pack')} ({m.get('margen_medio_pct')}% medio) · costo {x['costo_es']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    pr = sp.add_parser("probar")
    pr.add_argument("nombre")
    pr.add_argument("--chile", type=float, required=True, help="precio suelto en la tienda chilena")
    pr.add_argument("--costo", type=float, help="costo por unidad CLP (Dropi o puesto en Chile)")
    pr.add_argument("--usd", type=float, help="precio por unidad USD (normal, no 'nuevo comprador')")
    pr.add_argument("--envio_usd", type=float, default=0, help="envío estimado por unidad USD")
    pr.add_argument("--url")
    pr.add_argument("--costo_url")
    pr.add_argument("--guardar", action="store_true")
    tp = sp.add_parser("tope")
    tp.add_argument("chile", type=float)
    ds = sp.add_parser("descartar")
    ds.add_argument("nombre")
    ds.add_argument("motivo")
    ds.add_argument("--url")
    sp.add_parser("pendientes")
    sp.add_parser("lista")
    a = ap.parse_args()
    if a.cmd == "probar":
        probar(a)
    elif a.cmd == "descartar":
        descartar(a)
    elif a.cmd == "tope":
        print(json.dumps(topes(a.chile), ensure_ascii=False, indent=1))
    else:
        {"pendientes": pendientes, "lista": lista}[a.cmd]()
