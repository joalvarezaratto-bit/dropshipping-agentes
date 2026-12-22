#!/usr/bin/env python3
"""Mayoristas de Chile con precio público (desde 2026-12-22; solo lectura, sin sesión).

  python3 herramientas/mayoristas.py bajar [--segundos 55]   → lee un rato (cada vez sigue donde quedó; lo más viejo primero)
  python3 herramientas/mayoristas.py buscar "mochila viaje" [--max 16700]  → quién lo vende por mayor, costo CON IVA y mínimo
  python3 herramientas/mayoristas.py estado                → cuántos productos hay por mayorista

El catálogo queda en datos/local/mayoristas.json (solo en este computador). Los precios se guardan CON IVA.
Solo entran sitios cuyo robots.txt lo permite. NO agregar meiggsstore.cl ni espacioimportaciones.cl: lo prohíben.
Ojo: el mínimo son varias unidades que hay que guardar y despachar uno mismo. No es dropshipping.
"""
import argparse, datetime as dt, html, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from dropi_catalogo import palabras, PROHIBIDO

ARCH = os.path.join(RAIZ, "datos", "local", "mayoristas.json")
HOY = dt.date.today().isoformat()
PAUSA = 0.7      # segundos entre páginas del mismo sitio: no bajar
IVA = 1.19
NO_CAT = re.compile(r"ropa|polera|pantalon|zapat|calcet|lenceria|vestido|jeans|cosmet|maquilla|crema|alimento|snack|dulce|golosina|bebida|antiparasit|pipeta|farmac|navidad|halloween|fiestas-patrias|"
                    r"cuenta|carro|login|registro|contact|politic|termino|blog|marca|sucursal|ayuda|mayorista|ofertas|vendidos|como-", re.I)


def pide(url):
    r = urllib.request.Request(url, headers={"User-Agent": "catalogo-precios/1.0"})
    with urllib.request.urlopen(r, timeout=20) as x:
        return x.read().decode("utf-8", "ignore")


num = lambda s: int(re.sub(r"\D", "", s or "") or 0)
limpio = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def fila(url, n, costo, minimo, img, extra=""):
    return {"url": url, "n": limpio(n)[:120], "c": round(costo), "min": minimo, "img": img, "x": limpio(extra)[:200]}


def woo(dom, con_iva, minimo):
    def paginas():
        return [f"https://{dom}/wp-json/wc/store/v1/products?per_page=100&page={i}" for i in range(1, 16)]

    def leer(t):
        out = []
        for p in json.loads(t):
            c = num(p["prices"]["price"]) * (1 if con_iva else IVA)
            if p.get("is_in_stock", True) and c:
                out.append(fila(p["permalink"], p["name"], c, (p.get("add_to_cart") or {}).get("minimum") or minimo, (p.get("images") or [{}])[0].get("src", ""), p.get("short_description") or p.get("description")))
        return out
    return paginas, leer


def solo_pag():
    return [u for u in re.findall(r"<loc>([^<]+)", pide("https://solomayorista.cl/sitemap.xml")) if re.search(r"/catalogo/\d+$", u)]


def solo_leer(t):
    m = re.search(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', t, re.S)
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', t, re.S):
        try:
            d = json.loads(m[1])
        except ValueError:
            continue
        for x in d if isinstance(d, list) else [d]:
            if x.get("@type") == "Product":
                o = x.get("offers") or {}
                o = o[0] if isinstance(o, list) else o
                c = float(o.get("price") or o.get("highPrice") or 0)
                im = x.get("image")
                if c and "OutOfStock" not in str(o.get("availability")):
                    return [fila(o.get("url") or x.get("url") or "", x["name"], c, 1, im[0] if isinstance(im, list) and im else im or "", x.get("description"))]
    return []


def cmay_pag():
    t = pide("https://chilemayoristas.cl/")
    return [u for u in sorted({html.unescape(u) for u in re.findall(r'href="(https://chilemayoristas\.cl/product\?id=[^"]+)"', t)}) if not NO_CAT.search(u.split('.cl/', 1)[1])]


def cmay_leer(t):
    out = []
    for b in re.split(r'(?=<h3[^>]*product)', t)[1:]:
        n, pr = re.search(r"<h3[^>]*>(.*?)</h3>", b, re.S), re.search(r"\$([\d.]+)\s*c/Und, mínimo (\d+)", limpio(b))
        sku = re.search(r"SKU: (\w+)", b)
        if n and pr:
            out.append(fila(f"https://chilemayoristas.cl/#{sku[1] if sku else ''}", n[1], num(pr[1]), int(pr[2]), "", (re.search(r'description-product-card" title="([^"]*)', b) or ["", ""])[1]))
    return out


def comp_pag():
    t = pide("https://comprasaqui.cl/")
    return [u for u in sorted(set(re.findall(r'href="(https://comprasaqui\.cl/[a-z0-9-]+/[a-z0-9-]+)"', t))) if not NO_CAT.search(u.split('.cl/', 1)[1])]


def comp_leer(t):
    out = []
    for b in t.split('class="cp-title"')[1:]:
        a, pr, mi = re.search(r'<a href="([^"]+)">(.*?)</a>', b, re.S), re.search(r'cp-price-amount">\$([\d.]+)', b), re.search(r"mín\. (\d+)", limpio(b[:4000]))
        if a and pr:
            out.append(fila(a[1], a[2], num(pr[1]), int(mi[1]) if mi else 1, "", (re.search(r'cp-size">(.*?)</span>', b, re.S) or ["", ""])[1]))
    return out


def colo_pag():
    t = pide("https://www.colorina.cl/")
    return [urllib.parse.quote(u, safe=":/%") for u in dict.fromkeys(re.findall(r'href="(https://www\.colorina\.cl/[^"/]+)"', t))
            if not re.search(r"contact|ayuda|devoluc|nuestra|cart|blog|copia-de-puffer", u)]


def colo_leer(t):
    i = t.find('"productsWithMetaData"')
    j = t.find('"list":[', i)
    if i < 0 or j < 0:
        return []
    L, _ = json.JSONDecoder().raw_decode(t[j + 7:])
    out = []
    for p in L:
        if p.get("isInStock") and p.get("price"):
            im = (p.get("media") or [{}])[0].get("url", "")
            out.append(fila("https://www.colorina.cl/product-page/" + p["urlPart"], p["name"], p["price"] * IVA, 6, im if im.startswith("http") else "https://static.wixstatic.com/media/" + im))
    return out


SITIOS = {
    "solomayorista.cl": (solo_pag, solo_leer),
    "chilemayoristas.cl": (cmay_pag, cmay_leer),
    "comprasaqui.cl": (comp_pag, comp_leer),
    "colorina.cl": (colo_pag, colo_leer),
    "imblasco.cl": woo("imblasco.cl", False, 1),
    "sumeximportadora.cl": woo("sumeximportadora.cl", True, 1),
    "ventasmp.cl": woo("ventasmp.cl", False, 6),
}


def cargar():
    if os.path.exists(ARCH):
        with open(ARCH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def un_sitio(nombre, d, hasta):
    paginas, leer = SITIOS[nombre]
    hechas, prod = d.setdefault("paginas", {}), d.setdefault("productos", {})
    n = fallas = 0
    try:
        urls = paginas()
    except Exception as e:
        d["error"] = f"{HOY}: {type(e).__name__}"
        return nombre, 0
    d["total_paginas"] = len(urls)
    for u in sorted(urls, key=lambda u: hechas.get(u, "")):
        if time.time() > hasta or fallas >= 4 or hechas.get(u) == HOY:
            break
        try:
            its = leer(pide(u))
            for x in its:
                if not x["url"]:
                    x["url"] = u
                k = x["url"] or x["n"]
                x["f"] = HOY
                prod[k] = x
            hechas[u] = HOY
            n += len(its)
            fallas = 0
            if not its and "wp-json" in u:
                for v in urls[urls.index(u):]:
                    hechas[v] = HOY
                break
        except Exception:
            fallas += 1
        time.sleep(PAUSA)
    return nombre, n


def bajar(a):
    d = cargar()
    hasta = time.time() + a.segundos
    with ThreadPoolExecutor(len(SITIOS)) as e:      # un hilo por sitio: nunca dos páginas a la vez del mismo
        for nombre, n in e.map(lambda s: un_sitio(s, d.setdefault(s, {}), hasta), list(SITIOS)):
            x = d[nombre]
            print(f"{nombre}: {n} leídos, {len(x.get('productos', {}))} guardados, páginas {len(x.get('paginas', {}))}/{x.get('total_paginas', '?')} {x.get('error', '')}")
    os.makedirs(os.path.dirname(ARCH), exist_ok=True)
    with open(ARCH + ".tmp", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(ARCH + ".tmp", ARCH)


def todos():
    return [dict(x, m=m) for m, d in cargar().items() for x in d.get("productos", {}).values()]


def buscar(a):
    q = palabras(a.texto)
    hay = sorted((x for x in todos() if q <= palabras(x["n"] + " " + x["x"]) and x["c"] <= a.max), key=lambda x: x["c"])
    for x in hay[:30]:
        print(f"${x['c']:,} c/u con IVA · mín. {x['min']} · {x['m']} · {x['n'][:70]} · {x['url']} ({x['f']})")
    print(len(hay), "por mayor")


def estado(a):
    for m, d in cargar().items():
        print(m, len(d.get("productos", {})), f"páginas {len(d.get('paginas', {}))}/{d.get('total_paginas')}", d.get("error", ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("bajar"); b.add_argument("--segundos", type=int, default=55, help="segundos que lee"); b.set_defaults(f=bajar)
    b = sp.add_parser("buscar"); b.add_argument("texto"); b.add_argument("--max", type=float, default=1e9); b.set_defaults(f=buscar)
    b = sp.add_parser("estado"); b.set_defaults(f=estado)
    a = ap.parse_args()
    a.f(a)
