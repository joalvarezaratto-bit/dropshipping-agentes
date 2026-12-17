#!/usr/bin/env python3
"""Plata total del negocio vs las decisiones del dueño (2026-12-14): $250.000 en total, tope de pérdida $130.000.

Uso: python3 herramientas/caja.py [--planilla ensayos/caja_pruebas.csv] [--total 250000] [--tope 130000]
Una fila por prueba (o por gasto de partida: chip, contador, etc. en "otros_gastos_clp").
cobrado_neto_clp = lo que llegó a la billetera de Dropi por pedidos entregados (ya descontados flete, comisión y rechazos).
"""
import argparse, csv
p = argparse.ArgumentParser()
p.add_argument("--planilla", default="ensayos/caja_pruebas.csv")
p.add_argument("--total", type=float, default=250000)
p.add_argument("--tope", type=float, default=130000)
a = p.parse_args()
F = lambda x: ("-$" if x < 0 else "$") + f"{abs(x):,.0f}".replace(",", ".")
n = lambda r, k: float((r.get(k) or "0").replace(".", "").replace("$", "") or 0)
filas = [r for r in csv.DictReader(open(a.planilla, encoding="utf-8")) if any(r.values())]
gasto = sum(n(r, "gasto_anuncios_clp") + n(r, "muestras_clp") + n(r, "otros_gastos_clp") for r in filas)
cobrado = sum(n(r, "cobrado_neto_clp") for r in filas)
res = cobrado - gasto
perdida = max(0, -res)
print(f"Pruebas y gastos anotados: {len(filas)}")
for r in filas:
    g = n(r, "gasto_anuncios_clp") + n(r, "muestras_clp") + n(r, "otros_gastos_clp")
    print(f"  - {r.get('prueba','')} {r.get('producto','')}: gastado {F(g)}, cobrado {F(n(r,'cobrado_neto_clp'))}, resultado {F(n(r,'cobrado_neto_clp')-g)}")
print(f"Gastado en total: {F(gasto)} · Cobrado: {F(cobrado)} · Resultado: {F(res)}")
print(f"Plata disponible del total: {F(a.total + res)} de {F(a.total)}")
if perdida >= a.tope:
    print(f"\n>>> PARAR TODO: la pérdida ({F(perdida)}) llegó al tope de {F(a.tope)}. Se decide con calma en una semana (guía 11).")
elif a.tope - perdida < 60000:
    print(f"\n>>> NO ALCANZA OTRA PRUEBA: quedan {F(a.tope - perdida)} antes del tope y una prueba usa ~$60.000. Parar y revisar (guía 11).")
elif perdida >= 0.5 * a.tope:
    print(f"\n>>> CUIDADO: pérdida {F(perdida)}, quedan {F(a.tope - perdida)} antes del tope: alcanza para una prueba más; solo si la ficha es muy buena.")
else:
    print(f"\n>>> OK: pérdida {F(perdida)}; quedan {F(a.tope - perdida)} antes del tope de {F(a.tope)}.")
