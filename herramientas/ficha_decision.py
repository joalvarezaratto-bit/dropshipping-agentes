#!/usr/bin/env python3
"""Ficha de decisión: cuánta plata poner, cuánto se gana y cuánto se puede perder como máximo.

Vende con anuncios (Meta) y pago contra entrega en Chile. Dos formas de conseguir el producto:

  Dropi (stock en Chile, sin comprar antes):
    python3 herramientas/ficha_decision.py --precio 39990 --dropi 6300

  Importar stock (AliExpress, CJ, Alibaba...):
    python3 herramientas/ficha_decision.py --precio 39990 --usd 2.10 --envio_usd 18 --unidades 30 --dolar 950

Opciones: --cpa 6000 (anuncio por pedido) --presupuesto 60000 (anuncios de la prueba)
          --flete 7300 --rechazo 0.20 --recaudo 0 --muestra_clp (si no se da: 1 unidad + envío)
          --agente_aduana 120000 (solo si la compra supera US$500)

Reglas de impuestos (verificadas 2026-12-11, Aduana/SII):
- Compras al extranjero de hasta US$500: solo IVA 19%, sin arancel (https://www.aduana.cl/compras-online-internacionales-iva-se-pagara-en-las-plataformas-y/aduana/2025-10-06/100335.html).
  La exención bajo US$41 ya no existe desde el 25-oct-2025.
- Sobre US$500: importación formal: arancel 6% (0% desde China con certificado de origen, TLC) + IVA 19% + agente de aduana (ESTIMADO).
Flete: cotizado en Dropi el 2026-12-22 (Santiago desde $5.712; regiones $8.002–8.918); $7.300 = promedio país ESTIMADO. Antes $5.000.
  Si --flete es mayor que 7300 (producto pesado), la diferencia se suma también a los 3 escenarios.
Comisión por recaudar: 0. Soporte de Dropi respondió al dueño (2026-12-22): el valor cotizado para contra entrega no lleva otra comisión. El pesimista conserva 5% como colchón. También dijo que un rechazo "generalmente" cobra ida y vuelta (ya se contaba así).
Todo lo demás (rechazo 20%, CPA $6.000) es ESTIMADO hasta tener datos propios.
Oferta "llevas 2": el mismo anuncio y el mismo envío llevan 2 unidades, así que deja más por pedido.
  La ficha la calcula siempre (--precio2, --toman2). "pasa_con_oferta2" = el pack de 2 solo pasa la regla
  Y el pedido promedio (mezcla 1 y 2) deja >= $3.000 y >= 20% del ticket promedio.
Escenarios: además calcula optimista / medio / pesimista (ver ESC abajo). "no_pierde_en_pesimista" = pierde como máximo
  $3.000 por venta (desde 2026-12-17; antes $0) aunque todo salga mal (anuncio $12.000, 30% rechazo, flete $8.900, comisión 5%, sin factura).
REGLA (desde 2026-12-14, decidida por el dueño): "pasa" = precio entre $45.000 y $60.000, gana >= 20% y >= $3.000
  en el escenario MEDIO, y en el PESIMISTA pierde como máximo $3.000 por venta (ajuste del dueño 2026-12-17). (La regla antigua, CPA $6.000, queda en "pasa_regla_antigua".)
"""
import argparse, json

FLETE = 7300  # contra entrega, promedio país ESTIMADO (40% Santiago, 60% regiones) sobre cotizaciones reales de Dropi 2026-12-22: datos/envios_dropi.json

p = argparse.ArgumentParser()
p.add_argument("--precio", type=float, required=True)
p.add_argument("--dropi", type=float, help="costo unitario Dropi CLP (con factura)")
p.add_argument("--usd", type=float, help="precio unitario en USD (normal, no oferta de nuevo comprador)")
p.add_argument("--envio_usd", type=float, default=0, help="envío total del pedido a Chile en USD")
p.add_argument("--unidades", type=int, default=30)
p.add_argument("--dolar", type=float, default=950, help="CLP por USD (ESTIMADO si no se da)")
p.add_argument("--con_certificado_origen", action="store_true")
p.add_argument("--agente_aduana", type=float, default=120000)
p.add_argument("--cpa", type=float, default=6000)
p.add_argument("--presupuesto", type=float, default=60000)
p.add_argument("--flete", type=float, default=FLETE)
p.add_argument("--rechazo", type=float, default=0.20)
p.add_argument("--recaudo", type=float, default=0.0)
p.add_argument("--muestra_clp", type=float)
p.add_argument("--precio2", type=float, help="precio de la oferta 'llevas 2' (si no se da: ~1,35x el precio, terminado en 990)")
p.add_argument("--sin_factura", action="store_true", help="el proveedor NO da factura: no se descuenta el IVA de la compra")
p.add_argument("--toman2", type=float, default=0.30, help="parte de los pedidos que eligen 2 unidades (ESTIMADO 30%%)")
a = p.parse_args()
if (a.dropi is None) == (a.usd is None):
    p.error("usa --dropi o --usd (uno de los dos)")

notas = []
if a.sin_factura:
    notas.append("Sin factura del proveedor: el IVA de la compra no se descuenta.")
if a.dropi is not None:
    modo = "dropi"
    unit = a.dropi
    iva_credito = 0 if a.sin_factura else unit * 0.19 / 1.19   # Dropi con factura: el IVA de la compra se descuenta
    stock_clp = 0
    unidades = 0
    muestra = a.muestra_clp if a.muestra_clp is not None else unit + a.flete
    notas.append("Dropi: no se compra stock; cada pedido se paga cuando se vende.")
else:
    modo = "importar"
    unidades = a.unidades
    fob_usd = a.usd * unidades
    cif_usd = fob_usd + a.envio_usd
    cif_clp = cif_usd * a.dolar
    if cif_usd <= 500:
        arancel = 0
        extra = 0
        notas.append(f"Compra de US${cif_usd:.0f} (≤ US$500): solo IVA 19%, sin arancel.")
    else:
        arancel = 0 if a.con_certificado_origen else cif_clp * 0.06
        extra = a.agente_aduana
        notas.append(f"Compra de US${cif_usd:.0f} (> US$500): importación formal; arancel {'0% con certificado de origen' if a.con_certificado_origen else '6%'} + agente de aduana ~${a.agente_aduana:,.0f} (ESTIMADO).")
    iva_imp = (cif_clp + arancel) * 0.19
    stock_clp = cif_clp + arancel + iva_imp + extra
    unit = stock_clp / unidades
    iva_credito = iva_imp / unidades          # el IVA de importación es crédito si hay inicio de actividades
    muestra = a.muestra_clp if a.muestra_clp is not None else (a.usd + min(a.envio_usd, 15)) * a.dolar * 1.19
    notas.append(f"Dólar ${a.dolar:,.0f} (verificar el día de la compra). Hay que comprar {unidades} unidades antes de vender.")
    notas.append("Contra entrega con stock propio: hay que guardar el stock y despachar con un servicio que cobre al recibir (verificar costo real).")


def ganancia(cpa, P=None, n=1):
    P = a.precio if P is None else P
    ent = 1 - a.rechazo
    anuncio = cpa / ent
    rechazos = a.rechazo / ent * 2 * a.flete
    iva = P * 0.19 / 1.19 - n * iva_credito
    g = P - n * unit - a.flete - a.recaudo * P - rechazos - anuncio - iva
    return g, {"costo_unitario": round(unit), "flete": round(a.flete), "recaudo": round(a.recaudo * P),
               "rechazos": round(rechazos), "anuncio": round(anuncio), "iva_neto": round(iva)}

g6, det = ganancia(a.cpa)
# CPA máximo para quedar en 0 y para ganar 20%
def cpa_para(objetivo):
    lo, hi = 0, a.precio
    for _ in range(60):
        mid = (lo + hi) / 2
        if ganancia(mid)[0] >= objetivo: lo = mid
        else: hi = mid
    return round(lo)

P2 = a.precio2 if a.precio2 else max(round(a.precio * 1.35 / 1000) * 1000 - 10, a.precio + 4990)
g2, _ = ganancia(a.cpa, P2, 2)
ticket = (1 - a.toman2) * a.precio + a.toman2 * P2
g_mix = (1 - a.toman2) * g6 + a.toman2 * g2
pasa2 = g2 >= 0.20 * P2 and g2 >= 3000 and g_mix >= 3000 and g_mix >= 0.20 * ticket
oferta2 = {
    "precio_2_unidades_clp": round(P2),
    "ganancia_pack_2_clp": round(g2),
    "margen_pack_2_pct": round(100 * g2 / P2, 1),
    "parte_que_toma_2": a.toman2,
    "ganancia_pedido_promedio_clp": round(g_mix),
    "margen_pedido_promedio_pct": round(100 * g_mix / ticket, 1),
    "pasa_con_oferta2": pasa2,
    "dato": "precio de pack sugerido y % que elige 2 son ESTIMADOS",
}

# Tres escenarios (2026-12-14): los supuestos de arriba son UN escenario; la realidad puede ser peor.
# Flete real cotizado en Dropi 2026-12-22 (dueño lo aprobó): optimista = Santiago, medio = promedio país, pesimista = norte.
# Rangos de la investigación de bases (manuales/bases/4_numeros.md): rechazo 10-40%, CPA 5.000-20.000.
ESC = {"optimista": dict(cpa=5000, rechazo=0.15, flete=5700, recaudo=0.0, factura=True),
       "medio":     dict(cpa=8000, rechazo=0.20, flete=7300, recaudo=0.0, factura=True),
       "pesimista": dict(cpa=12000, rechazo=0.30, flete=8900, recaudo=0.05, factura=False)}
for _e in ESC.values():
    _e["flete"] += max(0, a.flete - FLETE)  # producto pesado: el envío más caro pesa en los 3 escenarios
def ganancia_esc(e, P=None, n=1):
    P = a.precio if P is None else P
    ent = 1 - e["rechazo"]
    cred = iva_credito if e["factura"] and not a.sin_factura else 0
    g = P - n * unit - e["flete"] - e["recaudo"] * P - e["rechazo"] / ent * 2 * e["flete"] - e["cpa"] / ent - (P * 0.19 / 1.19 - n * cred)
    return g
escenarios = {}
for k, e in ESC.items():
    g1 = ganancia_esc(e); gp = ganancia_esc(e, P2, 2); gm = (1 - a.toman2) * g1 + a.toman2 * gp
    escenarios[k] = {"supuestos": e, "ganancia_1_clp": round(g1), "margen_1_pct": round(100 * g1 / a.precio, 1),
                     "ganancia_pedido_promedio_con_oferta2_clp": round(gm)}
PERDIDA_MAX_PESIMISTA = 3000  # dueño 2026-12-17 (antes 0)
aguanta = escenarios["pesimista"]["ganancia_1_clp"] >= -PERDIDA_MAX_PESIMISTA
pasa_medio = escenarios["medio"]["ganancia_1_clp"] >= max(3000, 0.20 * a.precio)

pedidos_bajo = int(a.presupuesto / 8000)
pedidos_alto = int(a.presupuesto / 4000)
entregas_esp = int(a.presupuesto / a.cpa * (1 - a.rechazo))
plata_necesaria = muestra + stock_clp + a.presupuesto
perdida_maxima = muestra + stock_clp + a.presupuesto   # peor caso: no se vende nada y el stock no se recupera
pasa_regla_antigua = g6 >= 0.20 * a.precio and g6 >= 3000
# Regla nueva (dueño, 2026-12-14): precio $45.000–60.000, gana >= 20% y >= $3.000 en el escenario MEDIO y no pierde en el PESIMISTA.
en_rango = 45000 <= a.precio <= 60000
pasa = pasa_medio and aguanta and en_rango

print(json.dumps({
    "modo": modo,
    "precio_venta_clp": round(a.precio),
    "costo_unitario_puesto_clp": round(unit),
    "ganancia_por_venta_clp": round(g6),
    "margen_pct": round(100 * g6 / a.precio, 1),
    "pasa": pasa,
    "precio_en_rango_45_60k": en_rango,
    "pasa_regla_antigua": pasa_regla_antigua,
    "detalle_por_venta": det,
    "oferta_llevas_2": oferta2,
    "escenarios": escenarios,
    "pasa_escenario_medio": pasa_medio,
    "no_pierde_en_pesimista": aguanta,
    "perdida_max_pesimista_clp": PERDIDA_MAX_PESIMISTA,
    "cpa_maximo_sin_perder_clp": cpa_para(0),
    "cpa_maximo_para_20pct_clp": cpa_para(0.20 * a.precio),
    "plata": {
        "muestra_clp": round(muestra),
        "stock_clp": round(stock_clp),
        "unidades_stock": unidades,
        "anuncios_prueba_clp": round(a.presupuesto),
        "total_a_poner_clp": round(plata_necesaria),
        "perdida_maxima_clp": round(perdida_maxima),
    },
    "si_funciona": {
        "pedidos_con_el_presupuesto": f"{pedidos_bajo}-{pedidos_alto} (si cada pedido cuesta $4.000-8.000 en anuncios)",
        "ventas_entregadas_esperadas": entregas_esp,
        "ganancia_esperada_prueba_clp": round(entregas_esp * g6),
    },
    "supuestos": {"cpa": a.cpa, "flete": a.flete, "rechazo": a.rechazo, "recaudo": a.recaudo, "dato": "estimado hasta tener ventas propias"},
    "notas": notas,
}, ensure_ascii=False, indent=1))
