#!/usr/bin/env python3
"""Cuenta para vender en MercadoLibre (canal principal desde 2026-12-23; manuales/mercadolibre.md, sección 2).

En MercadoLibre no hay anuncio por pedido ni rechazo en la puerta: se paga comisión, envío, algo de publicidad y devoluciones.
Pero el producto hay que TENERLO: se compran unidades antes de vender (o se despacha uno mismo en menos de 24 horas).
P = precio de venta con IVA, C = costo de cada unidad puesta en Chile, con IVA.

  python3 herramientas/formula_ml.py 14990 3800                         → ganancia con y sin factura (comisión 17%, hasta 0,3 kg)
  python3 herramientas/formula_ml.py 14990 3800 --comision 15 --peso 0.4 → con la comisión de su categoría y su peso embalado
  python3 herramientas/formula_ml.py 24990 --usd 3.2 --envio_usd 25 --unidades 10 --dolar 1039  → comprando afuera (suma envío e IVA)
  python3 herramientas/formula_ml.py 24990 --clp 6341 --envio_clp 40000 --unidades 5           → lo mismo cuando AliExpress o Alibaba muestran pesos
  python3 herramientas/formula_ml.py 14990 3800 --unidades 6            → además: plata que hay que poner y cuántas ventas la recuperan
  python3 herramientas/formula_ml.py 14990 3800 --unidades 6 --envio_clp 4500   → proveedor de Chile que cobra despacho: lo reparte entre las unidades
  python3 herramientas/formula_ml.py --techo 24990 [--comision 15] [--peso 0.4]   → hasta cuánto puede costar la unidad
  python3 herramientas/formula_ml.py --tabla [--comision 15]            → costo máximo para cada precio típico
  python3 herramientas/formula_ml.py --comision_de "organizadores"      → comisión leída en la página oficial para esa categoría

Datos OFICIALES leídos el 2026-12-23 (mercadolibre.cl/ayuda/40538 y mercadolibre.cl/landing/costos-de-venta):
- Envío que paga el vendedor (reputación verde o sin reputación, producto nuevo), según peso y precio: tabla ENVIO de abajo.
  Desde $19.990 el envío gratis es obligatorio y cuesta mucho más que bajo ese precio.
- Comisión de la publicación clásica: entre 8% y 17% según la categoría exacta (datos/ml_comisiones.json). Si no se sabe, 17%.
ESTIMADOS de la agencia (manual, mentores): publicidad 6% del precio, devoluciones 2%.
Escenario MALO (ESTIMADO): un rival baja y hay que vender 10% más barato, publicidad 10%, devoluciones 4%, sin factura.
IVA: se paga el de la venta; el de la compra se descuenta solo si el proveedor da factura chilena (--factura o "con_factura").
  Comprando afuera en plataformas (hasta US$500) se cuenta SIN descuento: es lo prudente, falta confirmarlo con contador.

REGLA para "pasa": gana >= 20% del precio y >= $2.000 por venta en el escenario normal (MIN_GANANCIA), el costo es <= 40% del precio,
  y en el escenario malo pierde como máximo $3.000 por venta. El mínimo por venta era $3.000 (dueño, 2026-12-14); el 2026-12-23 el dueño
  lo bajó a $2.000 SOLO para MercadoLibre ("Sí, bájalo a $2.000"): casi todo lo que se vende ahí cuesta menos de $15.000 y con $3.000 un
  producto de $9.990 tenía que costar $2.197 o menos. En el camino de anuncios (ficha_decision.py) sigue en $3.000. El 20%, el 40% y la
  pérdida máxima del escenario malo no cambiaron.
  "pasa_cuenta" es eso (la cuenta de UNA venta). "pasa_todo" suma lo que falta de la regla: que la compra de unidades quepa en
  $75.000 (por eso pide --unidades; sin ese dato queda en null y lo dice). "no_pasa_por" dice en palabras qué falló.
  Precio: el dueño quitó el mínimo de $45.000 para MercadoLibre el 2026-12-23 ("Sí, quítalo"); ese mínimo sigue en el camino de
  anuncios. Su tope de $60.000 no se le preguntó y sigue: "en_rango_dueno" es false sobre ese precio. Solo él cambia esa regla.
Con los valores por defecto da lo mismo que cuenta() y envioML() de panel_viejo.html.
"""
import argparse, json, math, os, re, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMISIONES = os.path.join(RAIZ, "datos", "ml_comisiones.json")
# (peso máximo en kg, precio < $9.990, $9.990–19.989, desde $19.990). Leída el 2026-12-23 en mercadolibre.cl/ayuda/40538
ENVIO = [(0.3, 800, 1000, 3050), (0.5, 810, 1020, 3150), (1, 830, 1040, 3250), (1.5, 850, 1060, 3400), (2, 870, 1080, 3600),
         (3, 900, 1100, 3950), (4, 1040, 1280, 4550), (5, 1180, 1460, 4900), (6, 1330, 1640, 5200), (8, 1470, 1820, 5800),
         (10, 1590, 1990, 6200), (15, 1740, 2290, 7200), (20, 1890, 2590, 8500), (25, 2040, 2890, 10000), (30, 2190, 3190, 13050)]
COMISION, ADS, DEV = 17.0, 0.06, 0.02
MALO = dict(baja_precio=0.10, ads=0.10, dev=0.04)
TOPE_PRUEBA = 75000      # pérdida máxima por prueba (dueño, 2026-12-14): la compra de unidades no debe pasar de esto
TOPE_PRECIO_DUENO = 60000   # el mínimo de $45.000 no corre en MercadoLibre (dueño, 2026-12-23); el tope sí, hasta que él diga otra cosa
MIN_GANANCIA = 2000         # ganancia mínima por venta en MercadoLibre (dueño, 2026-12-23: "Sí, bájalo a $2.000"; antes $3.000). Solo él la cambia


def envio_ml(P, pesado=False, peso=None):
    """Lo que descuenta MercadoLibre por el envío. `peso` = kg del paquete ya embalado (manda el mayor entre real y volumétrico)."""
    if peso is None:
        peso = 1.5 if pesado else 0.3
    col = 1 if P < 9990 else 2 if P < 19990 else 3
    for fila in ENVIO:
        if peso <= fila[0]:
            return fila[col]
    return ENVIO[-1][col]


def cuenta(P, C, factura=True, pesado=False, comision=COMISION, peso=None, ads=ADS, dev=DEV):
    iva_v = P * 0.19 / 1.19
    iva_c = C * 0.19 / 1.19 if factura else 0
    com, env = P * comision / 100, envio_ml(P, pesado, peso)
    g = P - (iva_v - iva_c) - com - env - P * ads - P * dev - C
    return {
        "precio_venta_clp": P,
        "costo_clp": C,
        "ganancia_clp": round(g),
        "margen_pct": round(g / P * 100, 1) if P else 0,
        "pasa": g >= P * 0.2 and g >= MIN_GANANCIA and C <= P * 0.4,
        "detalle": {"iva_neto": round(iva_v - iva_c), "comision": round(com), "envio": env, "publicidad": round(P * ads), "devoluciones": round(P * dev)},
    }


def malo(P, C, comision=COMISION, peso=None, pesado=False):
    """Escenario malo (ESTIMADO): 10% más barato, publicidad 10%, devoluciones 4%, sin factura."""
    P2 = round(P * (1 - MALO["baja_precio"]))
    r = cuenta(P2, C, False, pesado, comision, peso, MALO["ads"], MALO["dev"])
    return {"precio_venta_clp": P2, "ganancia_clp": r["ganancia_clp"], "margen_pct": r["margen_pct"]}


def evalua(P, C, factura=True, pesado=False, comision=COMISION, peso=None):
    n, m = cuenta(P, C, factura, pesado, comision, peso), malo(P, C, comision, peso, pesado)
    aguanta = m["ganancia_clp"] >= -3000
    return {**n, "malo": m, "aguanta_malo": aguanta, "pasa_cuenta": n["pasa"] and aguanta,
            "en_rango_dueno": P <= TOPE_PRECIO_DUENO}


def techo(P, factura=True, pesado=False, comision=COMISION, peso=None, con_malo=False):
    """Costo máximo (con IVA) con el que P todavía pasa. con_malo=True exige además aguantar el escenario malo."""
    ok = (lambda c: evalua(P, c, factura, pesado, comision, peso)["pasa_cuenta"]) if con_malo else (lambda c: cuenta(P, c, factura, pesado, comision, peso)["pasa"])
    lo, hi = 0, int(P * 0.4)
    if not ok(0):
        return 0
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ok(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo


def _plano(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def comision_de(texto):
    """Busca en datos/ml_comisiones.json (leído de la página oficial). Devuelve [(categoría, clásica %, premium %)]."""
    if not os.path.exists(COMISIONES):
        return []
    with open(COMISIONES, encoding="utf-8") as f:
        d = json.load(f)
    pal = [w.rstrip("s") for w in re.findall(r"[a-z0-9]+", _plano(texto)) if len(w) > 2]
    out = [(c["categoria"], c["clasica_pct"], c["premium_pct"]) for c in d["categorias"] if pal and all(w in _plano(c["categoria"]) for w in pal)]
    return out


def importar(usd, envio_usd, unidades, dolar):
    """Costo por unidad puesta en Chile comprando afuera: (producto + envío) + IVA 19%. Hasta US$500 no hay arancel (Aduana, 2025-10)."""
    total_usd = usd * unidades + envio_usd
    cif = total_usd * dolar
    formal = total_usd > 500
    arancel, agente = (cif * 0.06, 120000) if formal else (0, 0)
    clp = (cif + arancel) * 1.19 + agente
    nota = []
    if formal:
        nota.append(f"Compra de US${total_usd:.0f} (> US$500): importación formal, se suma arancel 6% y agente de aduana ~$120.000 (ESTIMADO).")
    nota.append(f"Dólar ${dolar:,.0f} (verificar el día de la compra). IVA 19% incluido; se cuenta sin descuento de IVA (prudente).".replace(",", "."))
    return clp / unidades, round(clp), nota


def main(argv):
    ap = argparse.ArgumentParser(description="Cuenta para vender en MercadoLibre")
    ap.add_argument("precio", nargs="?", type=int)
    ap.add_argument("costo", nargs="?", type=int, help="costo por unidad puesta en Chile, con IVA")
    ap.add_argument("--techo", type=int, metavar="PRECIO")
    ap.add_argument("--tabla", action="store_true")
    ap.add_argument("--comision_de", metavar="TEXTO")
    ap.add_argument("--comision", type=float, default=COMISION, help="%% de la publicación clásica en su categoría (si no se sabe: 17)")
    ap.add_argument("--peso", type=float, help="kg del paquete embalado (si no se da: 0,3)")
    ap.add_argument("--pesado", action="store_true", help="igual que --peso 1.5")
    ap.add_argument("--usd", type=float, help="precio por unidad en dólares (comprando afuera)")
    ap.add_argument("--envio_usd", type=float, default=0, help="envío de TODO el pedido en dólares")
    ap.add_argument("--clp", type=float, help="lo mismo que --usd pero en pesos, como muestran los precios AliExpress y Alibaba en Chile")
    ap.add_argument("--envio_clp", type=float, default=0, help="envío de TODO el pedido en pesos")
    ap.add_argument("--dolar", type=float, default=950)
    ap.add_argument("--unidades", type=int, default=0, help="cuántas unidades se comprarían")
    a = ap.parse_args(argv)
    # Nada se ignora en silencio: lo que no se puede usar, se dice.
    if a.unidades < 0:
        ap.error("--unidades tiene que ser 1 o más")
    if a.peso is not None and a.peso <= 0:
        ap.error("--peso tiene que ser mayor que 0 (kg del paquete embalado)")
    if a.usd is not None and a.clp is not None:
        ap.error("da el precio de afuera de una sola forma: --usd o --clp")
    afuera = a.usd is not None or a.clp is not None
    if afuera and a.costo is not None:
        ap.error("da el costo de una sola forma: el número suelto es para un proveedor de Chile; --usd / --clp son para comprar afuera")
    if a.envio_usd and not afuera:
        ap.error("--envio_usd va con --usd o --clp. Para un proveedor de Chile que cobra despacho: --envio_clp y --unidades")
    if a.envio_clp and not afuera and not a.unidades:
        ap.error("con --envio_clp hay que decir --unidades: el envío se reparte entre las unidades compradas")
    if a.clp is not None:                      # precios de afuera mostrados en pesos: se pasan a dólares solo para saber si supera US$500
        a.usd = a.clp / a.dolar
    if afuera:
        a.envio_usd += a.envio_clp / a.dolar
    k = dict(pesado=a.pesado, comision=a.comision, peso=a.peso)

    if a.comision_de:
        r = comision_de(a.comision_de)
        print(json.dumps({"busqueda": a.comision_de, "fuente": "mercadolibre.cl/landing/costos-de-venta, leído 2026-12-23 (una subcategoría por rubro: confirmar la exacta en esa página)",
                          "categorias": [{"categoria": c, "clasica_pct": x, "premium_pct": y} for c, x, y in r[:25]]}, ensure_ascii=False, indent=1))
        return
    if a.tabla:
        filas = [{"precio": P, "costo_max_sin_factura": techo(P, False, **k), "costo_max_con_factura": techo(P, True, **k),
                  "costo_max_que_aguanta_el_malo": techo(P, False, con_malo=True, **k), "envio_ml": envio_ml(P, a.pesado, a.peso)}
                 for P in (12990, 14990, 17990, 19990, 24990, 29990, 34990, 39990, 44990, 49990, 59990)]
        print(json.dumps({"comision_pct": a.comision, "peso_kg": a.peso or (1.5 if a.pesado else 0.3), "tabla": filas}, ensure_ascii=False, indent=1))
        return
    if a.techo:
        P = a.techo
        print(json.dumps({"precio_venta_clp": P, "comision_pct": a.comision, "techo_con_factura_clp": techo(P, True, **k),
                          "techo_sin_factura_clp": techo(P, False, **k), "techo_que_aguanta_el_malo_clp": techo(P, False, con_malo=True, **k)}, ensure_ascii=False))
        return
    if a.precio is None:
        ap.error("falta el precio")
    if a.precio <= 0 or (a.costo is not None and a.costo < 0):
        ap.error("el precio y el costo van en pesos, sin signo")
    P, notas, compra = a.precio, [], None
    if a.usd is not None:
        if not a.unidades:
            ap.error("comprando afuera hay que decir --unidades")
        c_unit, total, notas = importar(a.usd, a.envio_usd, a.unidades, a.dolar)
        C = round(c_unit)
        compra = total
    elif a.costo is None:
        ap.error("falta el costo (o --usd)")
    else:
        C = a.costo
        compra = C * a.unidades if a.unidades else None
        if a.envio_clp:                        # proveedor de Chile que cobra el despacho hasta la casa: se reparte entre las unidades
            compra = round(C * a.unidades + a.envio_clp)
            notas.append(f"Costo por unidad con el envío repartido: ${round(compra / a.unidades):,.0f} (= ${C:,.0f} + ${a.envio_clp:,.0f} de envío entre {a.unidades}).".replace(",", "."))
            C = round(compra / a.unidades)
    if a.peso and a.peso > ENVIO[-1][0]:
        notas.append(f"Peso sobre {ENVIO[-1][0]} kg: se usó el envío de {ENVIO[-1][0]} kg; el real es más caro (ESTIMADO bajo). Un bulto así no sirve para una prueba chica.")
    cf, sf = evalua(P, C, True, **k), evalua(P, C, False, **k)
    corto = lambda r: {x: r[x] for x in ("ganancia_clp", "margen_pct", "pasa")}
    out = {"precio_venta_clp": P, "costo_clp": C, "comision_pct": a.comision, "envio_ml_clp": envio_ml(P, a.pesado, a.peso)}
    if a.usd is None:
        out["con_factura"] = corto(cf)
    out["sin_factura"] = corto(sf)
    out["malo"] = sf["malo"]
    base = sf if a.usd is not None else cf
    out.update(aguanta_malo=sf["aguanta_malo"], pasa_cuenta=(sf if a.usd is not None else cf)["pasa_cuenta"],
               pasa_cuenta_sin_factura=sf["pasa_cuenta"], en_rango_dueno=base["en_rango_dueno"],
               techo_con_factura_clp=techo(P, True, **k), techo_sin_factura_clp=techo(P, False, **k), detalle=sf["detalle"])
    if compra:
        g = sf["ganancia_clp"]
        queda = P - sum(sf["detalle"].values())      # lo que entra por cada venta antes de descontar el costo del producto
        out["compra"] = {"unidades": a.unidades, "plata_que_hay_que_poner_clp": compra, "cabe_en_una_prueba": compra <= TOPE_PRUEBA,
                         "ventas_para_recuperar_la_plata": math.ceil(compra / queda) if queda > 0 else None,
                         "ganancia_si_se_venden_todas_clp": g * a.unidades,
                         "si_no_se_vende_ninguna": f"quedan {a.unidades} unidades compradas por ${compra:,.0f}".replace(",", ".")}
    # Veredicto completo: la cuenta de una venta + que la compra de unidades quepa en una prueba. Y en palabras, qué falló.
    pesos = lambda x: "$" + f"{x:,.0f}".replace(",", ".")
    m, por = base["malo"]["ganancia_clp"], []
    if base["ganancia_clp"] < 0:
        por.append(f"pierde {pesos(-base['ganancia_clp'])} por venta (tiene que ganar {pesos(MIN_GANANCIA)} o más y 20% del precio)")
    else:
        if base["ganancia_clp"] < MIN_GANANCIA:
            por.append(f"gana {pesos(base['ganancia_clp'])} por venta (mínimo {pesos(MIN_GANANCIA)})")
        if base["ganancia_clp"] < P * 0.2:
            por.append(f"gana {str(base['margen_pct']).replace('.', ',')}% del precio (mínimo 20%)")
    if C > P * 0.4:
        por.append(f"el costo es {round(C / P * 100)}% del precio (máximo 40%)")
    if m < -3000:
        por.append(f"en el escenario malo pierde {pesos(-m)} por venta (máximo $3.000)")
    if compra and compra > TOPE_PRUEBA:
        por.append(f"la compra de {a.unidades} unidades cuesta {pesos(compra)} (tope por prueba {pesos(TOPE_PRUEBA)})")
    out["pasa_todo"] = (out["pasa_cuenta"] and compra <= TOPE_PRUEBA) if compra else (False if not out["pasa_cuenta"] else None)
    out["no_pasa_por"] = por
    if not compra and out["pasa_cuenta"]:
        out["falta_dato"] = "Falta --unidades (la compra mínima del proveedor): sin eso no se sabe si la compra cabe en los $75.000 de una prueba."
    if notas:
        out["notas"] = notas
    if not out["en_rango_dueno"]:
        out.setdefault("notas", []).append("Precio sobre $60.000: el dueño quitó el mínimo de $45.000 para MercadoLibre, pero no su tope de $60.000. Preguntarle antes de aprobar.")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
