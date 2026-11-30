#!/usr/bin/env python3
"""Agente del Excel: arma Panel_Agencia.xlsx con todo lo que hace el equipo.

Lee los JSON de datos/ (solo lectura) y escribe un Excel con:
Dónde estamos · Productos activos · Costos encontrados · Catálogo Dropi ·
TikTok · Turnos · Descartados · Mejoras · Glosario.

Uso:  python3 herramientas/panel_excel.py [--pull] [--out RUTA]
"""
import json, os, subprocess, sys, tempfile, datetime as dt
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
SALIDA = RAIZ / "Panel_Agencia.xlsx"

ETAPAS = {  # estado -> (nombre simple, orden, color)
    "TEST": ("Listo para probar (gastar)", 0, "C6EFCE"),
    "juez": ("Con el Juez", 1, "DDEBF7"),
    "finanzas": ("Calculando números", 2, "DDEBF7"),
    "proveedores": ("Buscando proveedor", 3, "FFF2CC"),
    "espera_costo": ("Esperando costo real", 4, "FFF2CC"),
    "espera_ml": ("Esperando precio de MercadoLibre", 5, "FFF2CC"),
    "HOLD": ("En pausa (revisar más adelante)", 6, "FCE4D6"),
    "filtrado": ("Pasó Legal, falta analizar", 7, "EDEDED"),
    "cola": ("Idea nueva", 8, "EDEDED"),
    "KILL": ("Rechazado por el Juez", 9, "F4CCCC"),
    "descartado": ("Descartado", 10, "F4CCCC"),
}
GLOSARIO = [
    ("Idea nueva", "El Cazador (o el equipo TikTok, o el catálogo de Dropi) propuso el producto."),
    ("Pasó Legal, falta analizar", "No tiene problemas legales ni de marcas; falta ver demanda y precios."),
    ("Esperando precio de MercadoLibre", "Falta leer en MercadoLibre a cuánto se vende de verdad. Lo hace /ml en tu Mac a las 11:00 y 19:00."),
    ("Buscando proveedor", "El equipo busca quién lo vende (Dropi, mayoristas chilenos, AliExpress)."),
    ("Esperando costo real", "Falta un costo de proveedor real que quede bajo el techo. Lo busca el Comprador en tu Mac a las 11:00 y 19:00. Si en 10 días no aparece, se descarta solo."),
    ("Techo de costo", "Lo máximo que podemos pagarle al proveedor: 40% del precio al que de verdad se vende en MercadoLibre (publicaciones con ventas). Igual que en la página."),
    ("Calculando números", "Finanzas calcula margen, envío, comisiones e IVA con costo real."),
    ("Con el Juez", "El Juez decide: TEST (probar), HOLD (esperar) o KILL (no)."),
    ("Listo para probar (gastar)", "Aquí entras tú: decides si pones plata para la prueba."),
    ("En pausa", "Tiene algo bueno pero falta un dato o una fecha. Se revisa en la fecha indicada."),
    ("Mentor", "Bot que razona como un tutor real (ej. Cannobbio). Opina, no decide."),
    ("Ratio", "Precio en MercadoLibre ÷ costo del proveedor. Sobre 2,5 es prometedor."),
]

AZUL = PatternFill("solid", fgColor="1F4E78")
BLANCO_NEGRITA = Font(bold=True, color="FFFFFF")
PESOS = '"$"#,##0'


def cargar(nombre, defecto=None):
    try:
        return json.load(open(DATOS / nombre, encoding="utf-8"))
    except Exception:
        return defecto if defecto is not None else {}


def num(v):
    if isinstance(v, (int, float)):
        return v
    try:
        return float(str(v).replace("$", "").replace(".", "").replace(",", ".").strip())
    except Exception:
        return None


def hoja(wb, titulo, encabezados, filas, anchos=None, monedas=(), color_col=None, primera=False):
    ws = wb.active if primera else wb.create_sheet()
    ws.title = titulo
    ws.append(encabezados)
    for c in ws[1]:
        c.font, c.fill = BLANCO_NEGRITA, AZUL
        c.alignment = Alignment(vertical="center", wrap_text=True)
    for f in filas:
        ws.append(list(f))
    for i, _ in enumerate(encabezados, 1):
        ws.column_dimensions[get_column_letter(i)].width = (anchos or {}).get(i, 16)
    for fila in ws.iter_rows(min_row=2):
        for c in fila:
            c.alignment = Alignment(vertical="top", wrap_text=True)
            if c.column in monedas and isinstance(c.value, (int, float)):
                c.number_format = PESOS
        if color_col:
            color = color_col(fila)
            if color:
                for c in fila:
                    c.fill = PatternFill("solid", fgColor=color)
    ws.freeze_panes = "A2"
    if filas:
        ws.auto_filter.ref = ws.dimensions
    return ws


def ultima_fecha(p):
    h = p.get("historial") or []
    return (h[-1].get("fecha") if h else None) or p.get("creado")


def dias_desde(fecha):
    try:
        return (dt.date.today() - dt.date.fromisoformat(str(fecha)[:10])).days
    except Exception:
        return None


def construir(salida):
    tablero = cargar("tablero.json", {"productos": []})
    prods = tablero.get("productos", []) if isinstance(tablero, dict) else tablero
    director = cargar("director.json")
    registro = cargar("registro.json", {"turnos": []}).get("turnos", [])
    caja = cargar("caja.json")
    ml = cargar("ml_chrome.json").get("productos", {}) or {}
    dropi = cargar("dropi_chrome.json")
    ali = cargar("ali_chrome.json").get("cotizaciones", [])
    may = cargar("mayoristas_chrome.json").get("lecturas", [])
    tend = cargar("tendencias_chrome.json").get("productos", [])
    cambios = cargar("cambios_sugeridos.json").get("cambios", [])

    # ---- costos reales por producto
    costos = {}  # id -> lista de (costo, fuente, detalle)
    filas_costos = []
    for l in dropi.get("lecturas", []):
        c = num(l.get("precio_proveedor_clp"))
        filas_costos.append([l.get("producto"), "Dropi", l.get("nombre") or l.get("nota"), l.get("proveedor"), c,
                             l.get("stock"), l.get("parecido"), l.get("fecha") or dropi.get("actualizado"), l.get("url")])
        if c and str(l.get("parecido", "")).lower().startswith(("alto", "medio")):
            costos.setdefault(l.get("producto"), []).append((c, "Dropi", l.get("nombre") or ""))
    for a in ali:
        c = num(a.get("costo_puesto_min_clp"))
        filas_costos.append([a.get("producto"), "AliExpress", a.get("titulo"), a.get("vendedor"), c,
                             a.get("entrega"), a.get("parecido"), a.get("fecha"), a.get("url")])
        if c and str(a.get("parecido", "")).lower().startswith(("alto", "medio")):
            costos.setdefault(a.get("producto"), []).append((c, "AliExpress", a.get("titulo") or ""))
    for m in may:
        c = num(m.get("precio_proveedor_clp"))
        filas_costos.append([m.get("producto"), "Mayorista Chile", m.get("nombre") or m.get("modelo"),
                             m.get("empresa") or m.get("proveedor"), c, m.get("pedido_minimo"),
                             m.get("parecido"), m.get("fecha"), m.get("url")])
        if c and str(m.get("parecido", "")).lower().startswith(("alto", "medio")):
            costos.setdefault(m.get("producto"), []).append((c, "Mayorista", (m.get("empresa") or "") + " " + (m.get("nombre") or m.get("modelo") or "")))

    # ---- resultados de Meiggs (los anota el dueño): también son costo real
    meiggs = {o.get("id"): o for o in (cargar("lista_meiggs.json").get("items") or [])}
    for o in meiggs.values():
        r = o.get("resultado")
        c = num((r.get("costo_clp") or r.get("precio_clp")) if isinstance(r, dict) else r)
        if c:
            costos.setdefault(o.get("id"), []).append((c, "Meiggs", ""))
    # igual que la página: si la lista Meiggs dice qué tamaño buscamos, solo cuentan los costos de ese tamaño
    import re as _re
    for pid, o in meiggs.items():
        if o.get("medida_regex") and pid in costos:
            rx = _re.compile(o["medida_regex"], _re.I)
            costos[pid] = [x for x in costos[pid] if x[1] == "Meiggs" or rx.search(x[2] or "")]
    costos = {k: [(x[0], x[1]) for x in v] for k, v in costos.items()}

    def precio_y_techo(p):
        """Igual que la página (index.html): precio al que de verdad se vende en ML
        (primero el de la lista Meiggs, revisada a mano con la competencia; si no, la mediana de publicaciones con ventas; si no, la mediana general)
        y costo máximo = 40% de ese precio. Si no hay lectura de ML, se usa el techo guardado."""
        lm = ml.get(p.get("id"), {}) if isinstance(ml, dict) else {}
        mi = meiggs.get(p.get("id"), {})
        precio = (num(mi.get("precio_ml_clp")) or num(lm.get("precio_mediana_con_ventas_clp"))
                  or num(lm.get("precio_mediana_clp")))
        guardado = num(p.get("techo_costo_clp"))
        if precio and num(mi.get("precio_maximo_clp")):
            return precio, num(mi.get("precio_maximo_clp"))
        if precio:
            return precio, round(precio * 0.4)
        return (round(guardado / 0.4) if guardado else None), guardado

    # ---- productos activos
    activos, descartados = [], []
    for p in prods:
        est = p.get("estado", "")
        nombre_etapa, orden, _ = ETAPAS.get(est, (est, 99, None))
        if est in ("descartado", "KILL"):
            motivo = p.get("motivo_descarte") or ((p.get("juez") or {}).get("razones") or [""])[0]
            descartados.append([p.get("id"), p.get("nombre"), nombre_etapa, motivo, ultima_fecha(p)])
            continue
        precio_ml, techo = precio_y_techo(p)
        mejor = min(costos.get(p.get("id"), []), default=None)
        costo = mejor[0] if mejor else None
        ratio = round(precio_ml / costo, 2) if precio_ml and costo else None
        sirve = ("Sí" if costo <= techo else "No") if (costo and techo) else ""
        cann = next((m for m in (p.get("mentores") or []) if m.get("mentor") == "cannobbio"), {})
        juez = p.get("juez") or {}
        activos.append([orden, p.get("id"), p.get("nombre"), nombre_etapa, precio_ml, techo, costo,
                        mejor[1] if mejor else "", ratio, sirve, dias_desde(ultima_fecha(p)),
                        juez.get("decision", ""), juez.get("revisar_en", ""),
                        (f"{cann.get('veredicto')} ({cann.get('nota_0_10')}/10)" + (" ★" if cann.get("top") else "")) if cann else "",
                        p.get("falta") or ((p.get("historial") or [{}])[-1].get("nota", ""))])
    activos.sort(key=lambda r: (r[0], -(r[8] or 0)))
    activos = [r[1:] for r in activos]

    # ---- embudo
    cuenta = {}
    for p in prods:
        cuenta[p.get("estado")] = cuenta.get(p.get("estado"), 0) + 1

    wb = Workbook()
    ws = wb.active
    ws.title = "Dónde estamos"
    ahora = dt.datetime.now().strftime("%d-%m-%Y %H:%M")
    filas = [
        ["PANEL DE LA AGENCIA DE DROPSHIPPING", ""],
        [f"Actualizado: {ahora} (se actualiza solo cada 15 minutos)", ""],
        ["", ""],
        ["EN UNA FRASE", ""],
    ]
    n_test = cuenta.get("TEST", 0)
    if n_test:
        frase = f"Hay {n_test} producto(s) listos para probar: te toca decidir si pones plata."
    else:
        frase = ("Todavía no hay ningún producto listo para probar. El equipo está consiguiendo costos reales "
                 f"para {cuenta.get('espera_costo', 0)} productos; tú no tienes que hacer nada salvo dejar el Mac "
                 "encendido con Chrome y Dropi abiertos a las 11:00 y 19:00.")
    foco = cargar("config.json").get("foco") or {}
    if foco.get("activo") and not n_test:
        frase = ("Estamos en el plan de la primera venta. El equipo dejó de buscar ideas nuevas y se concentra en "
                 f"{len(foco.get('productos', []))} candidatos: está consiguiendo su costo real para elegir 1. "
                 "Tú: deja el Mac encendido con Chrome y la sesión de Dropi abierta a las 11:00 y 19:00, y avanza en los 3 pendientes de abajo.")
    filas += [[frase, ""]]
    if foco.get("activo"):
        hoy = dt.date.today().isoformat()
        semana = next((s for s in foco.get("semanas", []) if hoy <= s.get("hasta", "")), (foco.get("semanas") or [{}])[-1])
        filas += [["", ""], [f"PLAN: {foco.get('nombre', '').upper()}", ""],
                  [f"Semana {semana.get('n')} (hasta {semana.get('hasta')})", semana.get("meta", "")],
                  ["Tope de plata del plan", foco.get("tope_plata_clp")],
                  ["Producto elegido", foco.get("elegido") or "Todavía ninguno: el Comprador está consiguiendo costos reales"],
                  ["", ""], ["CANDIDATOS (producto · cómo va)", ""]]
        por_id = {p.get("id"): p for p in prods}
        for pid in foco.get("productos", []):
            p = por_id.get(pid, {})
            techo = precio_y_techo(p)[1]
            mejor = min(costos.get(pid, []), default=None)
            if mejor and techo:
                estado = (f"Costo real ${mejor[0]:,.0f} en {mejor[1]} — " +
                          ("SIRVE (bajo el techo de ${:,.0f})".format(techo) if mejor[0] <= techo else "no sirve (techo ${:,.0f})".format(techo))).replace(",", ".")
            else:
                estado = "Sin costo real todavía" + (f" (techo ${techo:,.0f})".replace(",", ".") if techo else "")
            filas.append([f"{pid} · {p.get('nombre', '')}", f"{ETAPAS.get(p.get('estado'), (p.get('estado'),))[0]} · {estado}"])
        filas += [["", ""], ["LO QUE TE TOCA HACER A TI (sin gastar)", ""]]
        for x in foco.get("pendientes_dueno", []):
            filas.append(["☐ " + x, ""])
        filas += [["", ""], ["SEMANAS DEL PLAN", ""]]
        for s in foco.get("semanas", []):
            filas.append([f"Semana {s.get('n')} (hasta {s.get('hasta')})", s.get("meta", "") + (f" · plata: ${s['plata_clp']:,.0f}".replace(",", ".") if s.get("plata_clp") else "")])
    filas += [["", ""], ["CAJA", ""],
              ["Capital disponible", caja.get("capital_disponible_clp")],
              ["Gastado en pruebas", 0 if not n_test else "ver caja.json"],
              ["", ""], ["DECISIONES DE PLATA QUE TE TOCAN", ""]]
    decs = director.get("decisiones_pendientes", [])
    if decs:
        for d in decs:
            filas.append([f"{d.get('id')} · {d.get('tema')}", f"{d.get('pregunta')}  → Recomendación: {d.get('recomendacion')}"])
    else:
        filas.append(["Ninguna por ahora", ""])
    filas += [["", ""], ["EMBUDO (cuántos productos hay en cada etapa)", ""]]
    for est, (nom, orden, _) in sorted(ETAPAS.items(), key=lambda x: x[1][1]):
        if cuenta.get(est):
            filas.append([nom, cuenta[est]])
    filas.append(["Total revisados", len(prods)])
    inf = director.get("informe", {})
    filas += [["", ""], ["ÚLTIMO INFORME DEL DIRECTOR", ""],
              [inf.get("titulo", ""), ""], [inf.get("resumen", ""), ""]]
    for x in inf.get("destacados", [])[:5]:
        filas.append(["• " + x, ""])
    filas += [["", ""], ["HORARIOS DEL EQUIPO (hora de Chile)", ""],
              ["Turnos en la nube", "2 al día: 12:00 y 20:00 (mientras dure el plan)"],
              ["Juez", "20:00 (en el turno de la noche)"],
              ["Tu Mac (MercadoLibre + Comprador + TikTok)", "11:00 y 19:00 — Mac encendido, Chrome abierto, sesión de Dropi iniciada"],
              ["Este Excel", "Cada 15 minutos"]]
    nota = dropi.get("nota_sesion")
    if nota:
        filas += [["", ""], ["⚠ LO ÚNICO QUE NECESITA DE TI", ""], [f"Dropi: {nota}. Inicia sesión en Dropi en Chrome antes de las 11:00.", ""]]
    for f in filas:
        ws.append(f)
    ws.column_dimensions["A"].width = 70
    ws.column_dimensions["B"].width = 70
    for fila in ws.iter_rows():
        for c in fila:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.column == 2 and isinstance(c.value, int) and c.value > 1000:
                c.number_format = PESOS
        a = fila[0].value or ""
        if isinstance(a, str) and a and (a.isupper() or a.startswith("PLAN:")):
            fila[0].font = Font(bold=True, size=12, color="1F4E78")
    ws["A1"].font = Font(bold=True, size=16, color="1F4E78")

    colores = {v[0]: v[2] for v in ETAPAS.values()}
    hoja(wb, "Productos activos",
         ["ID", "Producto", "Etapa", "Precio MercadoLibre", "Techo de costo", "Mejor costo real", "Fuente del costo",
          "Ratio", "¿Costo bajo el techo?", "Días sin moverse", "Juez", "Juez revisa el", "Mentor Cannobbio", "Qué falta / última nota"],
         activos, anchos={1: 8, 2: 40, 3: 24, 7: 12, 8: 8, 13: 22, 14: 60}, monedas=(4, 5, 6),
         color_col=lambda f: colores.get(f[2].value))
    hoja(wb, "Costos encontrados",
         ["ID", "Fuente", "Producto del proveedor", "Proveedor / vendedor", "Costo (CLP)", "Stock / entrega / mínimo", "Parecido", "Fecha", "Link"],
         filas_costos, anchos={3: 40, 4: 24, 6: 24, 7: 30, 9: 40}, monedas=(5,))
    cat = dropi.get("catalogo", [])
    hoja(wb, "Catálogo Dropi",
         ["Fecha", "Palabra", "Producto", "Proveedor", "Stock", "Costo Dropi", "Precio sugerido", "Precio ML", "Ratio", "Prometedor", "Link"],
         [[c.get("fecha"), c.get("palabra"), c.get("nombre"), c.get("proveedor"), c.get("stock"), c.get("precio_proveedor_clp"),
           c.get("precio_sugerido_clp"), (c.get("ml") or {}).get("precio_mediana_con_ventas_clp"), c.get("ratio"),
           "Sí" if c.get("prometedor") else "No", c.get("url")] for c in cat],
         anchos={3: 40, 11: 40}, monedas=(6, 7, 8),
         color_col=lambda f: "C6EFCE" if f[9].value == "Sí" else None)
    hoja(wb, "TikTok",
         ["Fecha", "Producto", "Likes", "Costo Dropi", "Precio ML", "Ratio", "Prometedor", "Video"],
         [[t.get("fecha"), t.get("nombre"), t.get("likes"), (t.get("dropi") or {}).get("precio_proveedor_clp") if isinstance(t.get("dropi"), dict) else t.get("dropi"),
           (t.get("ml") or {}).get("precio_mediana_con_ventas_clp") if isinstance(t.get("ml"), dict) else None,
           t.get("ratio"), "Sí" if t.get("prometedor") else "No", t.get("video") or t.get("url")] for t in tend],
         anchos={2: 40, 8: 40}, monedas=(4, 5))
    turnos = sorted(registro, key=lambda r: r.get("inicio", ""), reverse=True)
    hoja(wb, "Turnos",
         ["Inicio (UTC)", "Qué se hizo", "Fallas"],
         [[r.get("inicio"), "\n".join(r.get("acciones", [])), "\n".join(r.get("fallas", []))] for r in turnos],
         anchos={1: 20, 2: 80, 3: 60})
    hoja(wb, "Descartados", ["ID", "Producto", "Etapa", "Motivo", "Fecha"], descartados,
         anchos={2: 40, 3: 22, 4: 80, 5: 12})
    hoja(wb, "Mejoras al equipo", ["ID", "Fecha", "Agente", "Mejora", "Por qué", "Estado"],
         [[c.get("id"), c.get("fecha"), c.get("agente"), c.get("titulo"), c.get("por_que"), c.get("estado")] for c in cambios],
         anchos={3: 24, 4: 50, 5: 60})
    lm = cargar("lista_meiggs.json")
    if lm.get("items"):
        hoja(wb, "Lista Meiggs",
             ["ID", "Qué buscar", "Se vende en ML a", "Máximo a pagar", "Ideal", "Demanda todo el año", "Nota", "Resultado de la visita"],
             [[o.get("id"), o.get("buscar"), o.get("precio_ml_clp"), o.get("precio_maximo_clp"), o.get("precio_ideal_clp"),
               o.get("demanda_constante"), o.get("nota"), o.get("resultado") or ""] for o in lm["items"]],
             anchos={2: 50, 7: 50, 8: 30}, monedas=(3, 4, 5))
    hoja(wb, "Glosario", ["Palabra", "Qué significa"], GLOSARIO, anchos={1: 34, 2: 100})

    # escribir de forma segura (archivo temporal y reemplazo)
    fd, tmp = tempfile.mkstemp(suffix=".xlsx", dir=str(Path(salida).parent))
    os.close(fd)
    wb.save(tmp)
    os.replace(tmp, salida)
    return len(activos)


def refrescar_numbers(salida):
    """Si el panel está abierto en Numbers, lo cierra sin guardar y lo vuelve a abrir
    en segundo plano para que muestre los datos nuevos. Si no está abierto, no hace nada."""
    nombre = Path(salida).stem
    guion = f'''
    if application "Numbers" is running then
        tell application "Numbers"
            set abiertos to (every document whose name is "{nombre}")
            if (count of abiertos) > 0 then
                close (item 1 of abiertos) saving no
                return "reabrir"
            end if
        end tell
    end if
    return "no"
    '''
    try:
        r = subprocess.run(["osascript", "-e", guion], capture_output=True, text=True, timeout=60)
        if r.stdout.strip() == "reabrir":
            subprocess.run(["open", "-g", "-a", "Numbers", str(salida)], timeout=60)
    except Exception as e:
        print("No se pudo refrescar Numbers:", e)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--pull" in args:
        subprocess.run(["git", "-C", str(RAIZ), "pull", "-q", "--rebase"], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    salida = Path(args[args.index("--out") + 1]) if "--out" in args else SALIDA
    n = construir(salida)
    if "--refrescar-numbers" in args:
        refrescar_numbers(salida)
    print(f"{dt.datetime.now():%Y-%m-%d %H:%M} Panel actualizado: {n} productos activos → {salida}")
