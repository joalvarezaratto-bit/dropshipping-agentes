#!/usr/bin/env python3
"""Cuenta de ganancia del carril ANUNCIOS (Meta/TikTok + Dropi contra entrega).

Uso:  python3 herramientas/formula_anuncios.py PRECIO COSTO_DROPI [--flete 7300] [--cpa 6000] [--rechazo 0.20]

Todo lo que no es precio/costo es ESTIMADO (2026-12-03) hasta tener datos propios:
- flete Dropi contra entrega: cotizado en Dropi 2026-12-22 ($5.712-8.918); se usa $7.300 (promedio país estimado).
- recaudo contra entrega: 0 (soporte de Dropi, 2026-12-22: no hay comisión aparte del envío cotizado).
- rechazo contra entrega: 20% de los pedidos no se reciben; cada rechazo pierde flete de ida y vuelta (2 x flete).
- CPA (costo de anuncio por pedido hecho): $6.000 (rango $5.000-7.000 Meta Chile).
- IVA: se vende con boleta; se paga el 19% del precio y se descuenta el IVA de la factura del proveedor (con_factura) o no (sin_factura).
Pasa si la ganancia por pedido ENTREGADO es >= 20% del precio y >= $3.000.
"""
import argparse, json

p = argparse.ArgumentParser()
p.add_argument("precio", type=float)
p.add_argument("costo", type=float)
p.add_argument("--flete", type=float, default=7300)
p.add_argument("--cpa", type=float, default=6000)
p.add_argument("--rechazo", type=float, default=0.20)
p.add_argument("--recaudo", type=float, default=0.0)
a = p.parse_args()

def cuenta(con_factura):
    P, C = a.precio, a.costo
    entregados_por_pedido = 1 - a.rechazo
    anuncio = a.cpa / entregados_por_pedido                # anuncio pagado por cada entrega
    rechazos = a.rechazo / entregados_por_pedido * 2 * a.flete  # flete perdido de los rechazados, por entrega
    iva = P * 0.19 / 1.19 - (C * 0.19 / 1.19 if con_factura else 0)
    g = P - C - a.flete - a.recaudo * P - rechazos - anuncio - iva
    return {"ganancia_clp": round(g), "margen_pct": round(100 * g / P, 1),
            "pasa": g >= 0.20 * P and g >= 3000,
            "detalle": {"costo": round(C), "flete": round(a.flete), "recaudo": round(a.recaudo * P),
                        "rechazos": round(rechazos), "anuncio": round(anuncio), "iva": round(iva)}}

print(json.dumps({"precio_clp": a.precio, "costo_clp": a.costo,
                  "supuestos": {"flete": a.flete, "cpa": a.cpa, "rechazo": a.rechazo, "dato": "estimado"},
                  "con_factura": cuenta(True), "sin_factura": cuenta(False)}, ensure_ascii=False))
