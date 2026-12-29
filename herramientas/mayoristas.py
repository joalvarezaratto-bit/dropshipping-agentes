#!/usr/bin/env python3
"""Mayoristas de Chile con precio público (desde 2026-12-22; solo lectura, sin sesión).

  python3 herramientas/mayoristas.py bajar [--segundos 55]   → lee un rato (cada vez sigue donde quedó; lo más viejo primero)
  python3 herramientas/mayoristas.py buscar "mochila viaje" [--max 16700]  → quién lo vende por mayor, costo CON IVA y mínimo
  python3 herramientas/mayoristas.py estado                → cuántos productos hay por mayorista
  python3 herramientas/mayoristas.py al_reves [n]          → CACERÍA AL REVÉS (2026-12-24): n tipos de producto livianos y baratos por mayor,
                                                             con su lote real + despacho y el precio desde el cual pasan en MercadoLibre
  python3 herramientas/mayoristas.py medido "<clave>" <precio de tienda> "<link>" "<qué comparaste>"  → anota y dice si sigue vivo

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
    with urllib.request.urlopen(r, timeout=30) as x:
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
                # La ficha dice "se vende desde N unidades": hasta el 2026-12-24 se guardaba 1 y era falso (hay de 10, 50 y 60).
                mi = re.search(r'minCompra\\*"\s*:\s*(\d+)', t) or re.search(r"se vende desde (?:<!-- -->)?(\d+)", t)
                if c and "OutOfStock" not in str(o.get("availability")):
                    return [fila(o.get("url") or x.get("url") or "", x["name"], c, int(mi[1]) if mi else 1, im[0] if isinstance(im, list) and im else im or "", x.get("description"))]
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


def bm_pag():
    """Barrio Meiggs por Mayor: la misma empresa y casi el mismo catálogo que Chilemayoristas, cerca de 14 % más barato
    (182 productos comparados el 2026-12-29). Precio con IVA; despacho gratis desde $99.990 según su pie de página."""
    t = pide("https://barriomeiggspormayor.cl/")
    return [u for u in sorted({html.unescape(u) for u in re.findall(r'href="(https://barriomeiggspormayor\.cl/product\?id=[^"]+)"', t)}) if not NO_CAT.search(u.split('.cl/', 1)[1])]


def bm_leer(t):
    out, img = [], ""
    for b in re.split(r'(?=<div class="img-product-card-container)', t)[1:]:
        n, pr, sku = re.search(r"<h3[^>]*>(.*?)</h3>", b, re.S), re.search(r"\$([\d.]+)\s*c/(\w+), mínimo (\d+)", limpio(b)), re.search(r"SKU: (\w+)", b)
        im = re.search(r'src="(https://barriomeiggspormayor\.cl/images/[^"]+)"', b)
        if n and pr and sku:
            ex = (re.search(r'description-product-card" title="([^"]*)', b) or ["", ""])[1]
            out.append(fila(f"https://barriomeiggspormayor.cl/#{sku[1]}", n[1], num(pr[1]), int(pr[3]), im[1] if im else "", ("" if pr[2] == "Und" else f"(precio por {pr[2]}) ") + html.unescape(ex)))
    return out


def comp_pag():
    t = pide("https://comprasaqui.cl/")
    return [u for u in sorted(set(re.findall(r'href="(https://comprasaqui\.cl/[a-z0-9-]+/[a-z0-9-]+)"', t))) if not NO_CAT.search(u.split('.cl/', 1)[1])]


def comp_leer(t):
    out = []
    for b in t.split('class="cp-title"')[1:]:
        a, pr, mi = re.search(r'<a href="([^"]+)">(.*?)</a>', b, re.S), re.search(r'cp-price-amount">\$([\d.]+)', b), re.search(r"mín\. (\d+)", limpio(b[:4000]))
        if a and pr:
            c, m, x = num(pr[1]), int(mi[1]) if mi else 1, (re.search(r'cp-size">(.*?)</span>', b, re.S) or ["", ""])[1]
            # Ojo (2026-12-29): algunos precios son por PAQUETE ("cada paquete de 12 un."). Se guarda el precio de cada unidad.
            pq = re.search(r'cp-price-unit">\s*cada [^<]*?de (\d+) un', b[:4000])
            if pq and int(pq[1]) > 1:
                c, m, x = c / int(pq[1]), m * int(pq[1]), x + f" · se vende en paquete de {pq[1]} a ${c:,}"
            out.append(fila(a[1], a[2], c, m, "", x))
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
            pq = re.search(r"(\d+)", p.get("ribbon") or "")   # "pte de 12 unidades": el paquete no siempre es de 6
            out.append(fila("https://www.colorina.cl/product-page/" + p["urlPart"], p["name"], p["price"] * IVA, int(pq[1]) if pq else 6, im if im.startswith("http") else "https://static.wixstatic.com/media/" + im))
    return out


def shopify(dom, minimo):
    """Tiendas de importadores con catálogo público (precio con IVA). Venden desde 1: `minimo` es lo que pide el precio."""
    def leer(t):
        out = []
        for p in json.loads(t)["products"]:
            v = next((v for v in p["variants"] if v.get("available")), None)
            if v and float(v["price"]):
                im = (p.get("images") or [{}])[0].get("src", "")
                out.append(fila(f"https://{dom}/products/{p['handle']}", p["title"], float(v["price"]), minimo, im, (f"peso {v['grams'] / 1000:g} kg. " if v.get("grams") else "") + (p.get("body_html") or "")))
        return out
    return (lambda: [f"https://{dom}/products.json?limit=250&page={i}" for i in range(1, 13)]), leer


def eol_pag():
    return [u for u in re.findall(r"<loc>([^<]+)", pide("https://eolandmayorista.cl/sitemap.xml")) if "/productos/" in u]


def eol_leer(t):
    """Eoland Mayorista: catálogo sin compra en línea (se pide por WhatsApp o correo). "Precios válidos desde 3 y 6 unidades,
    según el producto"; no dice si incluyen IVA ni cuánto cuesta el despacho (leído el 2026-12-29): confirmar antes de un plan."""
    for m in re.finditer(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', t, re.S):
        try:
            d = json.loads(m[1], strict=False)
        except ValueError:
            continue
        if d.get("@type") == "Product":
            o = d.get("offers") or {}
            c = float(o.get("price") or 0)
            if c and "OutOfStock" not in str(o.get("availability")):
                kg = (d.get("weight") or {}).get("value")
                return [fila(o.get("url") or d["mainEntityOfPage"]["@id"], d["name"], c, 6, d.get("image") or "", (f"peso {kg} kg. " if kg else "") + (d.get("description") or ""))]
    return []


SITIOS = {
    "barriomeiggspormayor.cl": (bm_pag, bm_leer),
    "eolandmayorista.cl": (eol_pag, eol_leer),
    "gaccoa.cl": shopify("gaccoa.cl", 6),
    "norplat.cl": shopify("norplat.cl", 1),
    "eoland.cl": shopify("eoland.cl", 1),
    "brooklyn.cl": shopify("brooklyn.cl", 1),
    "vidabuenas.cl": woo("vidabuenas.cl", True, 1),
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
            if not its and ("wp-json" in u or "products.json" in u):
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
    sitios = [s for s in SITIOS if not a.sitio or s in a.sitio]
    with ThreadPoolExecutor(len(sitios)) as e:      # un hilo por sitio: nunca dos páginas a la vez del mismo
        for nombre, n in e.map(lambda s: un_sitio(s, d.setdefault(s, {}), hasta), sitios):
            x = d[nombre]
            print(f"{nombre}: {n} leídos, {len(x.get('productos', {}))} guardados, páginas {len(x.get('paginas', {}))}/{x.get('total_paginas', '?')} {x.get('error', '')}")
    d = {**cargar(), **{s: d[s] for s in sitios}}   # si otra bajada terminó mientras tanto, no se pisa lo suyo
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


REVES = os.path.join(RAIZ, "datos", "al_reves.json")
DESPACHO = 5000          # ESTIMADO cuando el mayorista no lo publica (Solo Mayorista cobra $4.900 en la Región Metropolitana)
GRATIS = {"comprasaqui.cl": 49990}   # despacho gratis sobre este monto, publicado en su ficha (leído el 2026-12-24)
MINIMO = {"chilemayoristas.cl": 29990, "barriomeiggspormayor.cl": 29990}   # compra mínima en plata, publicada en su página (leído el 2026-12-25; ahí mismo dice despacho gratis desde $49.990 y desde $99.990: se cobra igual hasta confirmarlo; Barrio Meiggs es la misma empresa y no publica el suyo: se supone el mismo)
COMISION_REVES = 17      # la más alta: moda y accesorios no están en datos/ml_comisiones.json
REPLICA = re.compile(r"labubu|stitch|hello kitty|disney|pokemon|marvel|kipling|capibara|kuromi|sanrio|nike|adidas|gucci|baofeng|d'addario|ernie|apple|samsung|zapat|sandalia|polera|gorro|pantal|calza|falda|chaleco|chala|crock|vestido|blusa|short|calcet|media|bikini|agua|inflable|playero|flotador|depil|masaj|medic|fetal|leche|pulso|"
                     r"trofeo|medalla|copa |galvano|llavero|anzuelo|jersey|equipo de f|navid|cepillo de dientes|cinta de embalaje", re.I)


def clave(n):
    return " ".join(w for w in re.sub(r"[^a-záéíóúñ ]", " ", re.sub(r"[A-Z]{2,4}\d+\S*|\b\d+\w*", " ", n).lower()).split() if len(w) > 2 and w not in ("para", "con", "carlo", "set", "los", "las", "por"))[:60].split(" ")[:3]


def nombre(x):
    """Chilemayoristas pone "LINTERNA" y el detalle va en la descripción: con una sola palabra se suma."""
    return x["n"] if len(clave(x["n"])) > 1 else x["n"] + " " + x["x"]


def cantidad(x):
    """Unidades de la compra de prueba: el primer múltiplo del mínimo que llegue a 10, si cabe en el tope.
    Con 3 o 4 unidades el despacho se come la cuenta y un producto barato parece caro. Si con hasta 24
    unidades se alcanza el despacho gratis publicado del mayorista, se compra eso."""
    from formula_ml import TOPE_PRUEBA
    m = max(int(x["min"] or 1), 1)
    q = m * max(1, -(-10 // m))
    while q > m and x["c"] * q + DESPACHO > TOPE_PRUEBA:
        q -= m
    if x["m"] in GRATIS and x["c"] * q <= GRATIS[x["m"]]:
        g = m * -(-(GRATIS[x["m"]] + 1) // (x["c"] * m))
        if g <= 24 and x["c"] * g <= TOPE_PRUEBA:
            q = g
    falta = MINIMO.get(x["m"], 0)
    while x["c"] * q < falta:  # no venden menos que esto
        q += m
    return q


def lote(x):
    """Lo que hay que pagar de verdad por la compra de prueba, con despacho, y a cuánto queda cada unidad."""
    q = cantidad(x)
    t = x["c"] * q + (0 if x["c"] * q > GRATIS.get(x["m"], 1e9) else DESPACHO)
    return t, round(t / q)


# Cuánto del precio de Falabella, Ripley o Paris queda en MercadoLibre. Medido el 2026-12-25 en 6 planes con el mismo tipo de
# producto y 100+ vendidos: 0,24 · 0,32 · 0,37 · 0,38 · 0,45 · 0,54. Se usa el MEJOR de los seis: si ni así llega, no vale una búsqueda.
FRACCION_ML = 0.54


def pasa_desde(costo, peso=0.3):
    """Precio más bajo (de $4.990 a $60.000) desde el que pasa la regla de MercadoLibre sin factura."""
    import formula_ml as fm
    return next((p for p in range(4990, 60001, 100) if fm.cuenta(p, costo, False, comision=COMISION_REVES, peso=peso)["pasa"]), None)


def reves_cargar():
    if os.path.exists(REVES):
        with open(REVES, encoding="utf-8") as f:
            return json.load(f)
    return {"nota": "Cacería al revés (mayoristas.py al_reves): tipos de producto medidos desde el mayorista. 'tienda' es el precio más bajo visto en otra tienda: es una pista, el piso de MercadoLibre manda.", "medidos": []}


def al_reves(a):
    import formula_ml as fm
    ya, tipos = {m["clave"] for m in reves_cargar()["medidos"]}, {}
    for x in todos():
        if x["m"] in ("imblasco.cl", "sumeximportadora.cl") and int(x["min"] or 1) == 1:
            continue                                   # su compra mínima no está publicada: no se puede calcular el lote
        k = " ".join(clave(nombre(x)))
        t, u = lote(x)
        if not k or k in ya or int(x["min"] or 1) < 3 or t > fm.TOPE_PRUEBA or not 1200 <= u <= 6500 or PROHIBIDO.search(x["n"] + " " + x["x"]) or REPLICA.search(x["n"] + " " + x["x"]):
            continue
        g = tipos.setdefault(k, dict(x, k=k, t=t, u=u, veces=0))
        g["veces"] += 1
        if u < g["u"]:
            tipos[k] = dict(x, k=k, t=t, u=u, veces=g["veces"])
    # de a uno por mayorista, primero los que tienen más variantes de lo mismo (lo que más mueve)
    porm = {}
    for x in sorted(tipos.values(), key=lambda x: -x["veces"]):
        porm.setdefault(x["m"], []).append(x)
    fila_ = [x for i in range(max(map(len, porm.values()), default=0)) for l in porm.values() for x in l[i:i + 1]]
    for x in fila_[:a.n]:
        print(f"[{x['k']}] {nombre(x)[:75]}{'' if x['img'] else ' (foto: abrir el mayorista)'} · {x['m']} · ${x['c']:,} × {cantidad(x)} con despacho = ${x['t']:,} (${x['u']:,} c/u) · pasa desde ${pasa_desde(x['u']):,} · {x['url']}")
    print(f"{len(tipos)} tipos sin medir, {len(ya)} medidos. Mira primero foto, medida y marca en el mayorista; después el precio en otra tienda, y anótalo con `medido`.")


def medido(a):
    d, x = reves_cargar(), next((x for x in sorted(todos(), key=lambda x: lote(x)[1]) if " ".join(clave(nombre(x))) == a.clave and int(x["min"] or 1) >= 3), None)
    if not x:
        sys.exit("no hay un producto con esa clave: cópiala entre corchetes de `al_reves`")
    if a.costo_url:
        x = next((y for y in todos() if y["url"] == a.costo_url), None) or sys.exit("ese link no está en el catálogo")
    t, u = lote(x)
    p = pasa_desde(u)
    de_ml = "mercadolibre." in a.url  # un precio de MercadoLibre se compara directo; el de otra tienda se baja primero
    esperado = a.precio if de_ml else round(a.precio * FRACCION_ML)
    vive = bool(p and esperado >= p)
    d["medidos"] = [m for m in d["medidos"] if m["clave"] != a.clave]
    d["medidos"].append({"clave": a.clave, "n": nombre(x)[:90], "mayorista": x["m"], "url": x["url"], "img": x["img"], "c": x["c"], "min": x["min"], "cant": cantidad(x), "lote": t, "unidad": u, "pasa_desde": p,
                         "tienda": a.precio, "esperado_ml": esperado, "tienda_url": a.url, "nota": a.nota, "vive": vive, "f": HOY})
    with open(REVES, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("SIGUE: falta su piso en MercadoLibre (espera.py agregar … --motivo \"falta el piso en MercadoLibre …\")" if vive else ("NO" if a.precio < (p or 0) or de_ml else "NO: pista débil"), f"· {'MercadoLibre' if de_ml else 'tienda'} ${a.precio:,}{'' if de_ml else f' (en MercadoLibre se espera ${esperado:,} o menos)'}, pasa desde ${p or 0:,}, cada uno ${u:,}, lote ${t:,}")


def estado(a):
    for m, d in cargar().items():
        print(m, len(d.get("productos", {})), f"páginas {len(d.get('paginas', {}))}/{d.get('total_paginas')}", d.get("error", ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("bajar"); b.add_argument("--segundos", type=int, default=55, help="segundos que lee"); b.add_argument("--sitio", action="append", help="solo este mayorista (se puede repetir)"); b.set_defaults(f=bajar)
    b = sp.add_parser("buscar"); b.add_argument("texto"); b.add_argument("--max", type=float, default=1e9); b.set_defaults(f=buscar)
    b = sp.add_parser("al_reves"); b.add_argument("n", type=int, nargs="?", default=12); b.set_defaults(f=al_reves)
    b = sp.add_parser("medido"); b.add_argument("clave"); b.add_argument("precio", type=int); b.add_argument("url"); b.add_argument("nota"); b.add_argument("--costo_url", help="link del modelo exacto comparado, si no es el más barato del tipo"); b.set_defaults(f=medido)
    b = sp.add_parser("estado"); b.set_defaults(f=estado)
    a = ap.parse_args()
    a.f(a)
