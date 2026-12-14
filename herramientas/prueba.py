#!/usr/bin/env python3
"""¿Sigo o apago? Lee la planilla diaria de una prueba y aplica la regla de corte (manuales/bases/6_dia_a_dia.md, sección 4).

Uso:
  python3 herramientas/prueba.py --planilla ensayos/planilla_prueba.csv --cpa_max 15000 --tope 60000
  --cpa_max = "cpa_maximo_sin_perder_clp" de la ficha (lo máximo que se puede pagar de anuncio por pedido ENTREGADO sin perder).
  --entrega = % de entrega supuesto mientras no haya entregas reales (por defecto 0.75).

Regla:
  1. Gasto >= 2 x cpa_max y 0 pedidos confirmados  -> APAGAR (no esperar).
  2. Gasto >= tope                                  -> TERMINA la prueba (no se sube sin decidirlo).
  3. Desde el día 3: costo por pedido entregado (real o estimado) > cpa_max -> APAGAR;
     entre 75% y 100% de cpa_max -> SEGUIR con cuidado (probar otro video); <= 75% -> FUNCIONA.
  4. Antes del día 3 con pedidos -> SEGUIR sin tocar nada.
"""
import argparse, csv

p = argparse.ArgumentParser()
p.add_argument("--planilla", required=True)
p.add_argument("--cpa_max", type=float, required=True)
p.add_argument("--tope", type=float, default=60000)
p.add_argument("--entrega", type=float, default=0.75)
a = p.parse_args()
F = lambda x: "$" + f"{x:,.0f}".replace(",", ".")

filas = [r for r in csv.DictReader(open(a.planilla, encoding="utf-8")) if r.get("fecha")]
n = lambda r, k: float((r.get(k) or "0").replace(".", "").replace("$", "") or 0)
dias = len(filas)
gasto = sum(n(r, "gasto_anuncios_clp") for r in filas)
conv = sum(n(r, "conversaciones") for r in filas)
conf = sum(n(r, "pedidos_confirmados") for r in filas)
desp = sum(n(r, "despachados") for r in filas)
ent = sum(n(r, "entregados") for r in filas)
rech = sum(n(r, "rechazados") for r in filas)
cerrados = ent + rech
tasa = ent / cerrados if cerrados >= 5 else a.entrega
tasa_txt = f"{tasa:.0%} real ({int(ent)} de {int(cerrados)})" if cerrados >= 5 else f"{tasa:.0%} estimada (aún hay menos de 5 pedidos cerrados)"
cpa_conf = gasto / conf if conf else None
cpa_ent = gasto / (conf * tasa) if conf else None

if conf == 0 and gasto >= 2 * a.cpa_max:
    dec, por = "APAGAR", f"se gastaron {F(gasto)} (2 veces el máximo de {F(a.cpa_max)}) sin ningún pedido confirmado"
elif gasto >= a.tope:
    dec, por = "TERMINA LA PRUEBA", f"se llegó al tope de {F(a.tope)}; seguir o subir se decide aparte"
elif dias < 3:
    dec, por = "SEGUIR SIN TOCAR", f"día {dias}: los primeros días no dicen mucho"
elif cpa_ent is None:
    dec, por = "SEGUIR", "aún sin pedidos, pero no se ha gastado 2 veces el máximo"
elif cpa_ent > a.cpa_max:
    dec, por = "APAGAR", f"cada pedido entregado cuesta ~{F(cpa_ent)} de anuncio y el máximo es {F(a.cpa_max)}"
elif cpa_ent > 0.75 * a.cpa_max:
    dec, por = "SEGUIR CON CUIDADO", f"~{F(cpa_ent)} por pedido entregado, cerca del máximo ({F(a.cpa_max)}): probar otro video"
else:
    dec, por = "FUNCIONA", f"~{F(cpa_ent)} por pedido entregado, bajo el 75% del máximo ({F(a.cpa_max)})"

print(f"Días: {dias} · Gasto: {F(gasto)} de {F(a.tope)}")
print(f"Conversaciones: {int(conv)} · Confirmados: {int(conf)} · Despachados: {int(desp)} · Entregados: {int(ent)} · Rechazados: {int(rech)}")
if conv: print(f"De cada 10 conversaciones, {10*conf/conv:.1f} confirman")
if cpa_conf: print(f"Anuncio por pedido confirmado: {F(cpa_conf)}")
print(f"Entrega: {tasa_txt}")
print(f"\n>>> {dec}: {por}")
