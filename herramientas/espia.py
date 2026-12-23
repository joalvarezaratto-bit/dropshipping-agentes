#!/usr/bin/env python3
"""Espía de tiendas seguidas (2026-12-17).

Recibe lo que junta herramientas/espia_tienda.js en Chrome (JSON) y:
  1. lo guarda en datos/espia/<tienda>.json con historial (cuándo apareció cada
     producto, precios y puesto en "más vendidos" por fecha);
  2. lo compara con la vez anterior y saca SEÑALES:
     - ESTABLE: lleva 30+ días en la tienda, sigue disponible, está en el top de
       más vendidos y su precio (o un pack) cae en $45.000–60.000 → candidato fuerte;
     - SUBE: subió 3+ puestos en más vendidos desde la última vez;
     - NUEVO: la tienda lo agregó desde la última vez (lo está probando: vigilar);
     - SACADO: ya no está (la tienda lo probó y lo bajó: probablemente perdió plata);
     - REBAJA: bajó el precio (competencia o liquidación).

Uso:
  python3 herramientas/espia.py archivo.json          (o pegar el JSON por stdin: -)
  python3 herramientas/espia.py --resumen             (señales de todas las tiendas guardadas)
"""
import json, os, sys, glob, datetime as dt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA = os.path.join(RAIZ, "datos", "espia")
PMIN, PMAX = 45000, 60000
TOP = 10
# Palabras que dejan fuera un producto por las reglas del dueño (CLAUDE.md): se marca, no se borra
import re
# 2026-12-23: "te", "café", "comida", "alimento" y "cuchill" botaban cosas que sí se pueden vender (el pronombre "te", el color café, una taza,
# una lonchera, un procesador de alimentos, un afilador). Ahora botan solo el producto mismo, no su accesorio.
PROHIBIDO = re.compile(r"suplement|c[áa]psula|adelgaz|slim|crema|s[ée]rum|col[áa]geno|vitamina|lipoico|melatonina|magnesi|probi[óo]tic|creatin|prote[ií]na|omega ?3|feromon|\boler\b|"
                       r"\bté\b|\bte (?:verde|negro|rojo|matcha|chai|blanco|chino|reductor|detox|adelgaz\w*|quemador|laxante|herbal)\b|"
                       r"\bcaf[ée] (?:molido|en grano|instant[áa]neo|soluble|tostado|org[áa]nico|verde|descafeinado)\b|\bcaf[ée]\b[^|]{0,20}\b\d+ ?(?:g|gr|kg)\b|"
                       r"(?<!de )(?<!para )(?<!porta )comida(?! de juguete)|(?<!de )(?<!para )(?<!porta )(?<!los )alimentos?|(?:saco|bolsa|\bkg|kilos?) de alimento|snack|"
                       r"\bems\b|tens\b|electroest|ortop[ée]dic|m[ée]dic|terap[ée]ut|crece|cabello|pesta[ñn]|perfume|"
                       r"\barmas\b|arma blanca|(?<!afilador de )(?<!afilador para )(?<!porta )(?<!soporte de )(?<!soporte para )(?<!bloque de )(?<!bloque para )(?<!organizador de )cuchill|vape|cigarr|sexual|er[óo]tic", re.I)
F = lambda x: "$" + f"{x:,.0f}".replace(",", ".")


def dias(a, b):
    try:
        return (dt.date.fromisoformat(b[:10]) - dt.date.fromisoformat(a[:10])).days
    except Exception:
        return 0


def precio_ok(p):
    if PMIN <= p <= PMAX:
        return "solo"
    for n in (2, 3):
        if PMIN <= p * n * 0.85 <= PMAX:  # pack con ~15% de descuento
            return f"pack x{n}"
    return ""


def ingerir(snap):
    os.makedirs(CARPETA, exist_ok=True)
    tienda = snap["tienda"]
    hoy = snap.get("fecha") or dt.date.today().isoformat()
    ruta = os.path.join(CARPETA, tienda.replace("/", "_") + ".json")
    hist = json.load(open(ruta, encoding="utf-8")) if os.path.exists(ruta) else {"tienda": tienda, "lecturas": [], "productos": {}}
    hist["lecturas"] = [l for l in hist["lecturas"] if l["fecha"] != hoy]  # una lectura por día
    previa = hist["lecturas"][-1]["fecha"] if hist["lecturas"] else None
    # Arreglo 2026-12-19: lecturas viejas guardaron el handle recortado (34-45 letras).
    # Si un handle nuevo empieza con una clave vieja recortada, se renombra la clave (no es producto nuevo ni sacado).
    todos = [p["h"] for p in snap.get("productos", [])] + list(snap.get("en_rango", [])) + list(snap.get("mas_vendidos", []))
    for h in todos:
        if h in hist["productos"]:
            continue
        viejas = [k for k in hist["productos"] if len(k) >= 20 and len(k) < len(h) and h.startswith(k.rstrip("-"))]
        if len(viejas) == 1:
            hist["productos"][h] = hist["productos"].pop(viejas[0])
            if hist["productos"][h].get("estado") == "sacado":
                hist["productos"][h]["estado"] = "activo"
                hist["productos"][h].pop("sacado", None)
    rank = {h: i + 1 for i, h in enumerate(snap.get("mas_vendidos", []))}
    res = snap.get("resenas") or {}
    actuales = set()
    senales = []
    for p in snap.get("productos", []):
        if not p.get("precio"):
            continue
        h = p["h"]
        actuales.add(h)
        e = hist["productos"].get(h)
        nuevo = e is None
        if nuevo:
            e = hist["productos"][h] = {"t": p["t"], "creado": p.get("creado"), "visto_desde": hoy, "precios": {}, "puestos": {}, "estado": "activo"}
        ant_precio = list(e["precios"].values())[-1] if e["precios"] else None
        ant_puesto = list(e["puestos"].values())[-1] if e["puestos"] else None
        e.update({"t": p["t"], "estado": "activo" if p.get("disponible", True) else "agotado", "tachado": p.get("tachado", 0)})
        e["precios"][hoy] = p["precio"]
        if h in rank:
            e["puestos"][hoy] = rank[h]
        if res.get(h):
            e["resenas"] = res[h]
        edad = dias(e.get("creado") or e["visto_desde"], hoy)
        po = precio_ok(p["precio"])
        base = {"tienda": tienda, "producto": p["t"], "url": f"https://{tienda}/products/{h}", "precio": p["precio"], "creado": e.get("creado"), "dias": edad, "puesto": rank.get(h)}
        if PROHIBIDO.search(p["t"]):
            base["prohibido"] = PROHIBIDO.search(p["t"]).group(0).strip()
        if edad >= 30 and rank.get(h, 99) <= TOP and po and e["estado"] == "activo":
            senales.append({**base, "senal": "ESTABLE", "como_venderlo": po})
        if ant_puesto and rank.get(h) and ant_puesto - rank[h] >= 3:
            senales.append({**base, "senal": "SUBE", "antes": ant_puesto})
        if nuevo and previa:
            senales.append({**base, "senal": "NUEVO"})
        if ant_precio and p["precio"] < ant_precio * 0.95:
            senales.append({**base, "senal": "REBAJA", "antes": ant_precio})
    actuales |= set(snap.get("en_rango", []))
    for h in snap.get("en_rango", []):
        if h in hist["productos"] and hist["productos"][h]["estado"] == "sacado":
            hist["productos"][h]["estado"] = "activo"
    if previa:
        for h, e in hist["productos"].items():
            if e["estado"] != "sacado" and h not in actuales:
                e["estado"] = "sacado"
                e["sacado"] = hoy
                senales.append({"tienda": tienda, "producto": e["t"], "senal": "SACADO", "dias": dias(e.get("creado") or e["visto_desde"], hoy)})
    hist["lecturas"].append({"fecha": hoy, "productos": len(actuales), "mas_vendidos": snap.get("mas_vendidos", [])[:20], "senales": len(senales), "error": snap.get("error", "")})
    hist["ultimas_senales"] = senales
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return senales


def mostrar(senales):
    orden = {"ESTABLE": 0, "SUBE": 1, "NUEVO": 2, "REBAJA": 3, "SACADO": 4}
    for s in sorted(senales, key=lambda s: (orden[s["senal"]], s.get("puesto") or 99)):
        if s.get("prohibido"):
            print(f"(fuera)  {s['tienda']}: {s['producto'][:60]} · prohibido por regla ('{s['prohibido']}')")
            continue
        extra = {"ESTABLE": f"puesto {s.get('puesto')} · {s.get('dias')} días · venderlo {s.get('como_venderlo')}",
                 "SUBE": f"del puesto {s.get('antes')} al {s.get('puesto')}",
                 "NUEVO": "recién agregado: vigilar si dura 30 días",
                 "REBAJA": f"antes {F(s.get('antes', 0))}",
                 "SACADO": f"lo bajaron tras {s.get('dias')} días: no perseguir"}[s["senal"]]
        precio = F(s["precio"]) if s.get("precio") else ""
        print(f"{s['senal']:8} {s['tienda']}: {s['producto'][:60]} {precio} · {extra}" + (f" · {s['url']}" if s.get("url") and s["senal"] != "SACADO" else ""))


if __name__ == "__main__":
    if "--resumen" in sys.argv:
        todas = []
        for r in sorted(glob.glob(os.path.join(CARPETA, "*.json"))):
            todas += json.load(open(r, encoding="utf-8")).get("ultimas_senales", [])
        mostrar(todas)
        sys.exit()
    src = sys.argv[1] if len(sys.argv) > 1 else "-"
    txt = sys.stdin.read() if src == "-" else open(src, encoding="utf-8").read()
    snap = json.loads(txt)
    s = ingerir(snap)
    print(f"{snap['tienda']}: {len(snap.get('productos', []))} productos, {len(s)} señales")
    mostrar(s)
