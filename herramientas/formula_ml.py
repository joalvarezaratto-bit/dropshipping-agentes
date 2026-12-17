#!/usr/bin/env python3
"""Fórmula de ganancia por unidad en MercadoLibre (manuales/mercadolibre.md, sección 2).

Es la MISMA cuenta que cuenta() y envioML() de panel_viejo.html: si cambia una, cambia la otra.
P = precio de venta con IVA, C = costo puesto en Chile con IVA.

Uso:
  python3 herramientas/formula_ml.py 14990 3800            # con y sin factura
  python3 herramientas/formula_ml.py 14990 3800 --pesado   # envío de producto pesado
  python3 herramientas/formula_ml.py --techo 24990         # costo máximo que pasa
Responde en JSON para que los agentes lo copien tal cual.
"""
import json
import sys


def envio_ml(P, pesado=False):
    if P < 9990:
        return 850 if pesado else 800
    if P < 19990:
        return 1060 if pesado else 1000
    return 3400 if pesado else 3050


def cuenta(P, C, factura=True, pesado=False):
    iva_v = P * 0.19 / 1.19
    iva_c = C * 0.19 / 1.19 if factura else 0
    com, env, ads, dev = P * 0.17, envio_ml(P, pesado), P * 0.06, P * 0.02
    g = P - (iva_v - iva_c) - com - env - ads - dev - C
    return {
        "precio_venta_clp": P,
        "costo_clp": C,
        "ganancia_clp": round(g),
        "margen_pct": round(g / P * 100, 1) if P else 0,
        "pasa": g >= P * 0.2 and g >= 3000 and C <= P * 0.4,
    }


def techo(P, factura=True, pesado=False):
    """Costo máximo (con IVA) con el que P todavía pasa la fórmula."""
    lo, hi = 0, int(P * 0.4)
    if not cuenta(P, 0, factura, pesado)["pasa"]:
        return 0
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if cuenta(P, mid, factura, pesado)["pasa"]:
            lo = mid
        else:
            hi = mid - 1
    return lo


def main(argv):
    pesado = "--pesado" in argv
    args = [a for a in argv if not a.startswith("--")]
    if "--techo" in argv:
        P = int(args[0])
        print(json.dumps({"precio_venta_clp": P, "techo_con_factura_clp": techo(P, True, pesado),
                          "techo_sin_factura_clp": techo(P, False, pesado)}, ensure_ascii=False))
        return
    P, C = int(args[0]), int(args[1])
    cf, sf = cuenta(P, C, True, pesado), cuenta(P, C, False, pesado)
    print(json.dumps({"precio_venta_clp": P, "costo_clp": C,
                      "con_factura": {k: cf[k] for k in ("ganancia_clp", "margen_pct", "pasa")},
                      "sin_factura": {k: sf[k] for k in ("ganancia_clp", "margen_pct", "pasa")},
                      "techo_con_factura_clp": techo(P, True, pesado)}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
