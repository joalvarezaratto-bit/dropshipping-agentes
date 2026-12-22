#!/usr/bin/env python3
"""Puntaje de ganador 0–100 (2026-12-17).

Mide QUÉ TAN FUERTE es la prueba de que un producto se vende, con números en vez
de "sí/no". Lo usan el Cazador (para elegir qué anotar y en qué orden) y el
turno (para revisar primero los más fuertes). No reemplaza a la calculadora ni
al Juez: un producto puede tener puntaje alto y no pasar la cuenta.

Partes (máximo):
  tiempo   25  días desde el anuncio más antiguo (30 d = 10, 60 d = 18, 90+ d = 25)
  tiendas  20  tiendas distintas que lo anuncian/venden (1 = 5, 2 = 12, 3+ = 20)
  paises   10  países distintos (2 = 6, 3+ = 10)
  escala   10  anuncios activos en total (5+ = 5, 15+ = 10): la tienda está escalando
  ranking  15  puesto en "más vendidos" de una tienda seguida (espía): top 3 = 15, top 10 = 9
  ventas   10  AliExpress/Amazon: 1.000+ vendidos = 6, 5.000+ = 10
               vendido en MercadoLibre Chile (evidencia fuente "mercadolibre", 2026-12-22): 1.000+ = 25, 5.000+ = 28, 10.000+ = 30
  cuenta   10  calculadora: pasa = 10, medio ≥ 10% = 5
  castigos     muchos vendedores en Chile (8+): −10 · más barato en tienda grande: −25 · sin links: −15
               temporada pura (verano, invierno, Navidad, escolar): −10 (regla del dueño: primero productos de todo el año)
               reseñas (Analista): riesgo de devolución alto −15, medio −5, bajo +5
               otra tienda chilena lo vende 10%+ más barato que nuestro precio: −5 y aviso (revisar si es el mismo modelo; el cliente compara)

Uso:
  python3 herramientas/puntaje_ganador.py                 (todos los candidatos de caza.json, ordenados)
  python3 herramientas/puntaje_ganador.py C-036 C-035     (solo esos)
  python3 herramientas/puntaje_ganador.py --json C-036    (salida JSON con el desglose)
"""
import json, os, re, sys, glob, datetime as dt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOY = dt.date.today()


def num(x):
    if isinstance(x, (int, float)):
        return x
    m = re.search(r"(\d[\d.,]*)\s*(k|mil)?", str(x or ""), re.I)
    if not m:
        return 0
    n = float(m.group(1).replace(".", "").replace(",", "."))
    return n * 1000 if m.group(2) else n


def fecha(s):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", str(s or ""))
    try:
        return dt.date.fromisoformat(m.group(1)) if m else None
    except ValueError:
        return None


TEMPORADAS = {
    "verano": r"mosquit|zancud|piscina|inflable|ventilador|climatizador|aire acondicionado|enfriador|parasol|bloqueador|protector solar|riego|playa|toldo|cooler|nevera port|abanico",
    "invierno": r"calefactor|estufa|guatero|bolsa de agua caliente|manta el[ée]ctrica|calienta ?pi[ée]s|calentador|t[ée]rmic[oa] para|parka|bufanda|deshumidificador",
    "navidad": r"navidad|navide[ñn]|[áa]rbol de navidad|guirnalda|pesebre|viejo pascuero|adorno",
    "escolar": r"\bescolar|[úu]tiles escolares|cuaderno",
}


def temporada(texto):
    for t, rx in TEMPORADAS.items():
        if re.search(rx, texto, re.I):
            return t
    return "todo el año"


def fuente(c):
    if c.get("fuente"):
        return c["fuente"]
    t = (json.dumps(c, ensure_ascii=False)).lower()
    for f, rx in (("pista", r"pista"), ("espia", r"esp[ií]a|m[áa]s vendidos de la tienda"), ("rescate", r"rescat"), ("dropdata", r"dropdata"),
                  ("tienda_seguida", r"tienda seguida|products\.json"), ("aliexpress", r"aliexpress m[áa]s vendidos|fuente b")):
        if re.search(rx, t):
            return f
    return "meta_frase"


def analisis_index():
    r = os.path.join(RAIZ, "datos", "analisis.json")
    if not os.path.exists(r):
        return {}
    return {a.get("id"): a for a in json.load(open(r, encoding="utf-8")).get("productos", [])}


def espia_index():
    idx = {}
    for r in glob.glob(os.path.join(RAIZ, "datos", "espia", "*.json")):
        h = json.load(open(r, encoding="utf-8"))
        for handle, e in h.get("productos", {}).items():
            puestos = list(e.get("puestos", {}).values())
            if puestos:
                idx[f"{h['tienda']}/products/{handle}"] = min(puestos)
    return idx


def puntaje(c, ganador=None, espia=None, analisis=None):
    ev = c.get("evidencia") or []
    if isinstance(ev, str):
        ev = [{"fuente": "otra", "url": "", "desde": ev}]
    d = {}
    fechas = [fecha(e.get("desde")) for e in ev if e.get("fuente") in ("meta", "otra", "tiktok")]
    fechas = [f for f in fechas if f]
    dias = max(((HOY - f).days for f in fechas), default=0)
    d["tiempo"] = 25 if dias >= 90 else 18 if dias >= 60 else 10 if dias >= 30 else 0
    tiendas = {str(e.get("tienda", "")).split("(")[0].strip().lower() for e in ev if e.get("tienda") and e.get("fuente") != "aliexpress"}
    d["tiendas"] = {0: 0, 1: 5, 2: 12}.get(len(tiendas), 20)
    paises = {str(e.get("pais", "")).split()[0].upper() for e in ev if e.get("pais")}
    paises.discard("ALL")
    d["paises"] = 10 if len(paises) >= 3 else 6 if len(paises) == 2 else 0
    anuncios = sum(num(e.get("anuncios")) for e in ev if e.get("fuente") == "meta")
    d["escala"] = 10 if anuncios >= 15 else 5 if anuncios >= 5 else 0
    mejor = 99
    for e in ev:
        u = re.sub(r"^https?://(www\.)?", "", str(e.get("url", ""))).split("?")[0].rstrip("/")
        for k, v in (espia or {}).items():
            if u and (u == k or u.endswith(k.split("/products/")[1]) and k.split("/")[0] in u):
                mejor = min(mejor, v)
    d["ranking"] = 15 if mejor <= 3 else 9 if mejor <= 10 else 0
    ali = c.get("aliexpress") or (ganador or {}).get("aliexpress") or {}
    vend = num(ali.get("vendidos")) if isinstance(ali, dict) else 0
    vend = max([vend] + [num(e.get("vendidos")) for e in ev])
    d["ventas"] = 10 if vend >= 5000 else 6 if vend >= 1000 else 0
    vcl = max([num(e.get("vendidos")) for e in ev if e.get("fuente") == "mercadolibre" and str(e.get("pais", "")).upper().startswith("CL")], default=0)
    d["ventas"] = max(d["ventas"], 30 if vcl >= 10000 else 28 if vcl >= 5000 else 25 if vcl >= 1000 else 0)
    cr = (ganador or {}).get("cuenta_rapida") or c.get("cuenta_rapida") or {}
    if cr.get("pasa"):
        d["cuenta"] = 10
    elif cr.get("ganancia_medio") and cr.get("precio") and cr["ganancia_medio"] / cr["precio"] >= 0.10:
        d["cuenta"] = 5
    else:
        d["cuenta"] = 0
    castigos = []
    cl = {str(e.get("tienda", "")).lower() for e in ev if str(e.get("pais", "")).upper().startswith("CL")}
    if len(cl) >= 8:
        d["saturado"] = -10
        castigos.append("8+ vendedores en Chile")
    texto = json.dumps(ganador or {}, ensure_ascii=False).lower()
    if re.search(r"más barato en (falabella|sodimac|paris|ripley|líder|easy|mercadolibre)", texto):
        d["tienda_grande"] = -25
        castigos.append("más barato en tienda grande")
    if ev and not any(e.get("url") for e in ev):
        d["sin_links"] = -15
        castigos.append("evidencia sin links")
    temp = temporada(c.get("nombre", ""))
    if temp != "todo el año":
        d["temporada"] = -10
        castigos.append(f"temporada: {temp}")
    precio = c.get("precio_venta_chile_clp") or (c.get("pack") or {}).get("precio_pack_sugerido") or 0
    unidades = (c.get("pack") or {}).get("unidades") or 1
    rivales = []
    for e in ev:
        if str(e.get("pais", "")).upper().startswith("CL"):
            m = re.search(r"\$\s?(\d{2,3}[.]\d{3})", str(e.get("precio_local", "")))
            if m:
                rivales.append((int(m.group(1).replace(".", "")), e.get("tienda", "")))
    barato = min(rivales, default=None)
    if barato and precio and unidades == 1 and barato[0] < precio * 0.9:
        d["competencia"] = -5
        castigos.append(f"{barato[1]} lo vende a ${barato[0]:,}".replace(",", ".") + " (más barato: revisar si es el mismo modelo)")
    an = (analisis or {}).get(c.get("id")) or (analisis or {}).get((ganador or {}).get("id"))
    rd = ((an or {}).get("resenas") or {}).get("riesgo_devolucion")
    if rd:
        d["resenas"] = {"alto": -15, "medio": -5, "bajo": 5}.get(rd, 0)
        if rd == "alto":
            castigos.append("reseñas: riesgo de devolución alto")
    total = max(0, min(100, sum(d.values())))
    nivel = "fuerte" if total >= 60 else "medio" if total >= 40 else "débil"
    return {"id": c.get("id"), "nombre": c.get("nombre", "")[:70], "puntaje": total, "nivel": nivel, "desglose": d,
            "temporada": temp, "fuente": fuente(c), "rival_mas_barato": {"precio": barato[0], "tienda": barato[1]} if barato else None,
            "datos": {"dias": dias, "tiendas": len(tiendas), "paises": sorted(paises), "anuncios": int(anuncios), "vendidos": int(vend), "puesto_espia": None if mejor == 99 else mejor},
            "castigos": castigos}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    caza = json.load(open(os.path.join(RAIZ, "datos", "caza.json"), encoding="utf-8"))
    gan = {g.get("caza_id"): g for g in json.load(open(os.path.join(RAIZ, "datos", "ganadores.json"), encoding="utf-8")).get("productos", [])}
    esp = espia_index()
    ana = analisis_index()
    cs = [c for c in caza.get("candidatos", []) if not args or c.get("id") in args]
    res = sorted((puntaje(c, gan.get(c.get("id")), esp, ana) for c in cs), key=lambda r: -r["puntaje"])
    if "--json" in sys.argv:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for r in res:
            dd = r["datos"]
            print(f"{r['puntaje']:3d} {r['nivel']:6} {r['id']} {r['nombre'][:55]:55} · {dd['dias']} d · {dd['tiendas']} tiendas · {len(dd['paises'])} países · {dd['anuncios']} anuncios · {dd['vendidos']} vend." + (f" · CASTIGO: {', '.join(r['castigos'])}" if r["castigos"] else ""))
