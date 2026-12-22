#!/usr/bin/env python3
"""¿Por qué se caen los productos? (desde 2026-12-22)

  python3 herramientas/causas.py            → muestra y guarda datos/causas.json
  python3 herramientas/causas.py --no-guardar

1) Causas: lee el motivo de cada ganador descartado y de cada pack que no pasó, y lo clasifica POR PALABRAS
   (una sola causa, la primera que calza en el orden de CAUSAS: es una guía, no una cuenta exacta).
2) ¿Qué tendría que cambiar?: vuelve a pasar por la calculadora los packs con costo real (link) y prueba
   la regla de hoy, la misma regla sin el mínimo de $45.000 (vendiéndolo suelto al precio de la tienda chilena)
   y el escenario optimista. No cambia ninguna regla: solo el dueño las cambia.
3) Regla antigua ("4 veces el costo", eliminada el 2026-12-17): vuelve a probar los que cayeron por ella. Los que
   pasarían hoy los toma el Cazador en el paso "Rescate" (con filtro de MercadoLibre y costo al día).
"""
import collections, datetime as dt, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from packs import precios_pack  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
D = lambda n: os.path.join(os.path.dirname(AQUI), "datos", n)
CAUSAS = [
    ("legal", "No se puede vender (legal)", r"legal[^.;]{0,25}no[ _]pas|no_pasa|no pasa legal|\bems\b"),
    ("sin_sentido", "Nadie compraría 2 o 3", r"^pack sin sentido"),
    ("cuenta", "La cuenta no da", r"^costo:"),
    ("mas_barato", "Más barato en otra tienda", r"m[aá]s barat|mercadolibre|\bml\b|falabella|sodimac|easy|ripley|paris|l[ií]der|precio del rival"),
    ("regla_vieja", "Regla antigua: 4 veces el costo", r"m[uú]ltiplo"),
    ("cuenta", "La cuenta no da", r"no pasa la|la cuenta|cuenta no pasa|pierde|ganancia|costo:|costo y|gana \$|margen|piso de"),
    ("prueba", "Falta prueba de venta o proveedor", r"sin evidencia|30 d[ií]as|proveedor"),
]


def leer(n):
    with open(D(n), encoding="utf-8") as f:
        return json.load(f)


def clasificar(t):
    for k, _, rx in CAUSAS:
        if re.search(rx, t, re.I):
            return k
    return "otra"


def ficha(precio, costo):
    r = subprocess.run([sys.executable, os.path.join(AQUI, "ficha_decision.py"), "--precio", str(round(precio)), "--dropi", str(round(costo))],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def costo_clp(p):
    c = p.get("costo_unidad") or {}
    if c.get("clp"):
        return c["clp"]
    if c.get("usd"):
        return (c["usd"] + (c.get("envio_usd") or 0)) * 950 * 1.19   # dólar 950 e IVA, igual que ficha_decision
    return None


def main():
    gan = leer("ganadores.json")["productos"]
    packs = leer("packs.json")["packs"]
    desc = [g for g in gan if g.get("estado") == "descartado"]
    malos = [p for p in packs if not p["pasa"]]
    cg = collections.Counter(clasificar(str(g.get("motivo") or "")) for g in desc)
    cp = collections.Counter(clasificar(str(p.get("motivo") or "")) for p in malos)
    nombres = {k: n for k, n, _ in CAUSAS} | {"otra": "Otra"}
    causas = sorted(({"causa": nombres[k], "ganadores": cg[k], "packs": cp[k]} for k in nombres if cg[k] + cp[k]),
                    key=lambda x: -(x["ganadores"] + x["packs"]))
    n = hoy = sin_minimo = optimista = 0
    for p in packs:
        c, m = costo_clp(p), p.get("mejor")
        if not (p.get("costo_url") and c and m and p.get("precio_chile_suelto")):
            continue
        n += 1
        a = ficha(m["precio_pack"], c * m["unidades"])
        b = ficha(p["precio_chile_suelto"], c)
        ok = lambda r: r["pasa_escenario_medio"] and r["escenarios"]["pesimista"]["ganancia_1_clp"] >= -3000
        hoy += a["pasa"]
        sin_minimo += a["pasa"] or ok(b)
        optimista += a["pasa"] or a["escenarios"]["optimista"]["margen_1_pct"] >= 20
    # Los que cayeron por la regla antigua, con la calculadora de hoy. costo = precio / múltiplo que se anotó entonces.
    revivir, viejos = [], 0
    for g in desc:
        m, P = g.get("multiplo"), g.get("precio_venta_chile_clp")
        if clasificar(str(g.get("motivo") or "")) != "regla_vieja" or not isinstance(m, (int, float)) or m <= 0 or not P:
            continue
        viejos += 1
        c = P / m
        opciones = [(1, P)] + [(u, x) for u in (2, 3) for x in precios_pack(u, P)]
        buenas = [(u, x, r) for u, x in opciones for r in [ficha(x, c * u)] if r["pasa"]]
        if buenas:
            u, x, r = max(buenas, key=lambda b: b[2]["escenarios"]["medio"]["ganancia_1_clp"])
            revivir.append({"id": g["id"], "nombre": g["nombre"], "precio_chile": P, "costo_estimado": round(c), "unidades": u, "precio": round(x),
                            "margen_medio_pct": r["escenarios"]["medio"]["margen_1_pct"]})
    out = {"fecha": dt.date.today().isoformat(), "ganadores_descartados": len(desc), "packs_que_no_pasan": len(malos), "causas": causas,
           "que_cambiaria": {"packs_con_costo_real": n, "pasan_hoy": hoy, "pasan_sin_minimo_45000": sin_minimo, "pasan_si_todo_sale_optimista": optimista},
           "regla_vieja": {"revisados_de_nuevo": viejos, "pasarian_hoy": revivir},
           "nota": "Causas clasificadas por palabras (guía). 'Pasar' es solo la cuenta: no mira si hay alguien más barato ni lo legal."}
    if "--no-guardar" not in sys.argv:
        with open(D("causas.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
            f.write("\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    if "--detalle" in sys.argv:
        for g in desc: print(clasificar(str(g.get("motivo") or "")), "|", g["id"], str(g.get("motivo"))[:110])
        for p in malos: print(clasificar(str(p.get("motivo") or "")), "|", str(p.get("motivo"))[:110])


if __name__ == "__main__":
    main()
