#!/usr/bin/env python3
"""Cacería por anunciantes (desde 2026-12-23; idea de los mentores: Mark, Ben Heath, St-Germain, Harry Coleman, Seoane).

Parte de QUIÉN está pagando muchos anuncios de UN producto hace meses, no de una categoría. Dos tipos de búsqueda en la
Biblioteca de anuncios de Meta: frases de PROBLEMA ("cansado de…") y el dominio de una TIENDA (muestra su producto estrella).

  python3 herramientas/anunciantes.py ronda                      → qué tipo de ronda toca (2 de cada 3: mercadolibre, mientras quede cupo del día; la otra alterna anunciantes y barrido)
  python3 herramientas/anunciantes.py siguiente 10 [--pais CL]   → las direcciones que tocan (mitad frases, mitad tiendas)
  python3 herramientas/anunciantes.py leer <<'FIN'               → pega lo que devolvió herramientas/meta_anunciantes.js (varias páginas juntas)
  python3 herramientas/anunciantes.py abiertos                   → lo que falta revisar, el más fuerte primero
  python3 herramientas/anunciantes.py cerrar <n> "C-044"         (o "nada: <por qué>")

FUERTE = 5+ anuncios activos del mismo producto en la misma tienda y el más antiguo con 60+ días.
SUBE   = 5+ anuncios, 30 a 59 días.   MIRAR = 60+ días con 3 o 4 anuncios.
Los anuncios contados son un MÍNIMO (la página no siempre muestra todos). Anuncios no son ventas: es la mejor señal pública que hay.
Datos: datos/anunciantes.json.
"""
import argparse, concurrent.futures as cf, datetime as dt, functools, json, os, re, sys, urllib.request
from urllib.parse import quote, unquote

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from packs import costo_max as _costo_max
from espia import PROHIBIDO
from piso_ml import palabras

costo_max = functools.lru_cache(None)(_costo_max)
ARCH = os.path.join(RAIZ, "datos", "anunciantes.json")
HOY = dt.date.today()
MIN, MAX = 45000, 60000
FUERA = re.compile(r"gotas|shampoo|champ[uú]|b[áa]lsamo|omega|probi[óo]tic|colageno|creatina|pastillas?\b|semillas?\b|anti-?canas|arrugas|foods?\b|"
                   r"faja|camiseta|calz[óo]n|zapatill|cerveza|libro|curso|menstrual|detox|drenaje|anti-?ronquid|tensi[óo]metro|virgen|natural-?care|"
                   r"magnesio|glucora|liver|lentes-?de-?contacto", re.I)
FRASES = ["cansado de envío gratis chile", "olvídate de envío gratis", "\"deja de\" envío gratis todo chile", "\"sin instalación\" garantía envío",
          "nunca más auto envío gratis", "harto de limpiar", "ahorra tiempo cocina envío gratis", "sin esfuerzo garantía envío gratis",
          "sin cables envío gratis paga al recibir", "maleta viaje espacio envío gratis", "tu perro problema envío", "tu gato problema envío",
          "te pasa que envío gratis", "30 días de garantía devolución envío gratis", "regalo perfecto garantía envío gratis chile",
          "yo antes gastaba envío gratis", "pensé que era estafa", "no compres otro", "antes de comprar en aliexpress", "así de fácil envío gratis casa",
          "miedo a que te roben envío gratis", "se te corta la luz", "calor en tu pieza envío gratis", "frío en tu casa envío gratis", "patio jardín fácil envío gratis",
          "herramienta que todo hombre necesita", "ordena tu clóset envío gratis", "baño siempre limpio envío gratis", "parrilla asado envío gratis",
          "trabajas sentado envío gratis", "niños sin pantallas envío gratis", "tu auto como nuevo envío gratis",
          # agregadas el 2026-12-29: las 32 de arriba ya se habían buscado todas en Chile en la semana
          "sin taladrar envío gratis pagas al recibir", "se acabó el desorden envío gratis", "pelos de tu mascota envío gratis",
          "tu terraza envío gratis pagas al recibir", "neumático desinflado envío gratis", "sin wifi cámara solar envío gratis",
          "cine en casa envío gratis pagas al recibir", "lavar el auto en casa envío gratis",
          # agregadas el 2026-12-29 (15:30): la lista quedó sin direcciones en la ronda de las 12:32
          "dolor de espalda alivio en casa envío gratis", "tu celular sin batería envío gratis", "duerme mejor envío gratis pagas al recibir",
          "camping sin luz envío gratis", "malos olores envío gratis pagas al recibir", "se te pierde envío gratis pagas al recibir",
          "estacionar sin miedo cámara envío gratis", "regar plantas vacaciones envío gratis", "hongos humedad en casa envío gratis",
          "kit completo herramientas envío gratis pagas al recibir",
          # agregadas el 2026-12-29 (21:30): la lista volvió a quedar sin direcciones
          "taladro inalámbrico maletín envío gratis pagas al recibir", "hidrolavadora inalámbrica envío gratis", "proyector portátil envío gratis pagas al recibir",
          "aspiradora inalámbrica auto envío gratis pagas al recibir", "foco solar sensor movimiento envío gratis pagas al recibir", "organizador cocina envío gratis pagas al recibir",
          "bebedero fuente gato envío gratis", "compresor de aire portátil envío gratis", "masajeador calor cuello envío gratis pagas al recibir",
          "parlante bluetooth karaoke envío gratis pagas al recibir"]


def cargar():
    if os.path.exists(ARCH):
        with open(ARCH, encoding="utf-8") as f:
            return json.load(f)
    return {"nota": "Cacería por anunciantes (anunciantes.py): anuncios activos por producto y tienda.", "busquedas": {}, "productos": []}


def guardar(d):
    with open(ARCH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")


def dias(desde):
    try:
        return (HOY - dt.date.fromisoformat(desde)).days
    except ValueError:
        return 0


def precio(link):
    """Precio público de la tienda (Shopify .json). None si no se puede leer."""
    m = re.match(r"([^/]+)/.*?(products/[^/?#]+)$", link)
    if not m:
        return None
    try:
        r = urllib.request.Request("https://" + m[1] + "/" + quote(unquote(m[2])) + ".json", headers={"User-Agent": "Mozilla/5.0"})
        v = [float(x["price"]) for x in json.load(urllib.request.urlopen(r, timeout=15))["product"]["variants"]]
        return int(min(v)) if min(v) >= 1000 else None   # menos de 1.000 = otra moneda
    except Exception:
        return None


def tiendas():
    """Dominios: los seguidos por el espía + los que aparecieron con un producto fuerte."""
    c = json.load(open(os.path.join(RAIZ, "datos", "caza.json"), encoding="utf-8"))
    s = [re.sub(r"^https?://(www\.)?|/.*$", "", t.get("url") or "") for t in c.get("tiendas_seguidas", [])]
    s += [p["link"].split("/")[0] for p in cargar()["productos"] if p["senal"] != "MIRAR"]
    return [x for x in dict.fromkeys(s) if x and "myshopify" not in x]


def siguiente(n, pais):
    d = cargar()
    # `leer` guarda la frase sin la comilla inicial ('deja de" envío…'): sin mirar también esa clave, las frases con comillas
    # salían en todas las rondas como si nunca se hubieran buscado (2026-12-29: 4 rondas seguidas con las mismas 2).
    clave = lambda q: max(d["busquedas"].get(k + "|" + pais, {}).get("fecha", "") for k in (q, q.lstrip('"'), q.strip('"')))
    lim = (HOY - dt.timedelta(days=7)).isoformat()
    f = sorted([q for q in FRASES if clave(q) <= lim], key=clave)
    t = sorted([q for q in tiendas() if clave(q) <= lim], key=clave) if pais == "CL" else []
    k = n - min(len(t), n // 2)
    for q in f[:k] + t[:n - min(len(f), k)]:
        print(f"https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country={pais}&q={quote(q)}&search_type=keyword_unordered&media_type=all")
    if not f and not t:
        print("todo se buscó hace menos de 7 días: cambia de país o agrega frases a FRASES")


def ronda():
    """Qué tipo de ronda toca. Desde 2026-12-23 el canal principal es MercadoLibre (dueño): 2 de cada 3 rondas parten de lo más vendido ahí;
    la tercera se alterna entre anunciantes y barrido (el camino de anuncios + contra entrega sigue, pero en segundo lugar)."""
    r = json.load(open(os.path.join(RAIZ, "datos", "caza.json"), encoding="utf-8"))["rondas"]
    tipos = [x.get("tipo") for x in r]
    try:                           # MercadoLibre tiene tope diario de páginas (ml_caza.TOPE_DIA): sin cupo, toca otra ronda
        import ml_caza
        cup = ml_caza.cupo()
    except Exception:
        cup = {"alcanza": True, "busquedas": 999}
    def aviso():
        if cup.get("pausa"):
            print(f"(MercadoLibre en pausa, {cup['pausa']}. No se abre: haz lo que no lo necesita"
                  + (".)" if cup.get("ali_pausa") else ", y los vistazos afuera de 3M punto 7.)"))
        if cup.get("ali_pausa"):       # AliExpress también pide verificación (2026-12-24)
            print(f"(AliExpress en pausa, {cup['ali_pausa']}. No se abre: sin vistazos ni revisiones a fondo; los costos se buscan en Dropi, "
                  "mayoristas de Chile o Alibaba.)")
    if tipos[-2:] != ["mercadolibre", "mercadolibre"]:
        if cup["alcanza"]:
            print("mercadolibre")
            aviso()
            return
    otras = [t for t in tipos if t in ("anunciantes", "barrido")]
    # el barrido abre 12 páginas de búsqueda de MercadoLibre: sin cupo, anunciantes
    print("barrido" if otras and otras[-1] == "anunciantes" and cup["busquedas"] >= 12 else "anunciantes")
    aviso()


def leer():
    d, act, filas, bus = cargar(), None, [], 0
    for l in sys.stdin.read().splitlines():
        x = l.strip().strip('",').replace('\\"', '"').split("|")
        if len(x) == 4 and re.search(r"resultado|\?", x[3]):
            act = (x[0], x[1]); bus += 1
            d["busquedas"][x[0] + "|" + x[1]] = {"fecha": HOY.isoformat(), "leidos": int(x[2] or 0), "total": x[3], "fuertes": 0}
        elif len(x) >= 7 and x[0].isdigit() and act:
            filas.append({"n": int(x[0]), "desde": x[1], "precios": x[2], "tienda": x[3], "link": unquote(x[4]).lower(), "ad": x[5].replace("_", ""), "texto": "|".join(x[6:]), "q": act})
    if not bus:
        sys.exit("ERROR: no viene ninguna línea 'BUSQUEDA|país|leídos|total': pega lo que devolvió meta_anunciantes.js tal cual")
    g = {}   # mismo producto en varias páginas de la misma tienda: se suman las páginas, y entre búsquedas se toma la mayor
    for f in filas:
        if not re.search(r"/product[os]*/", f["link"]):
            continue
        k = f["link"].split("/")[0] + "/" + f["link"].split("/")[-1]
        e = g.setdefault(k, {"link": f["link"], "tienda": f["tienda"], "por_q": {}, "desde": f["desde"], "ad": f["ad"], "texto": f["texto"], "pais": f["q"][1], "qs": set()})
        e["por_q"][f["q"]] = e["por_q"].get(f["q"], 0) + f["n"]
        e["qs"].add(f["q"])
        if f["desde"] and f["desde"] < e["desde"]:
            e["desde"], e["ad"] = f["desde"], f["ad"]
    nuevos, fuera, debil = [], 0, 0
    for k, e in g.items():
        n, di = max(e["por_q"].values()), dias(e["desde"])
        senal = "FUERTE" if n >= 5 and di >= 60 else "SUBE" if n >= 5 and di >= 30 else "MIRAR" if n >= 3 and di >= 60 else ""
        if not senal:
            debil += 1
            continue
        if PROHIBIDO.search(e["link"].replace("-", " ")) or FUERA.search(e["link"]):
            fuera += 1
            continue
        viejo = next((p for p in d["productos"] if p["clave"] == k), None)
        if viejo:
            # el mismo día se guarda la cuenta más alta (cada búsqueda muestra solo una parte); otro día manda la de hoy
            n = max(n, viejo["anuncios"]) if viejo["visto"] == HOY.isoformat() else n
            desde = min(viejo["desde"], e["desde"])
            di = dias(desde)
            viejo.update(anuncios=n, dias=di, desde=desde, visto=HOY.isoformat(),
                         senal="FUERTE" if n >= 5 and di >= 60 else "SUBE" if n >= 5 else "MIRAR")
            continue
        nuevos.append({"clave": k, "tienda": e["tienda"], "link": e["link"], "pais": e["pais"], "anuncios": n, "desde": e["desde"], "dias": di, "senal": senal,
                       "anuncio": "https://www.facebook.com/ads/library/?id=" + e["ad"] if e["ad"].isdigit() else "", "texto": e["texto"][:90],
                       "visto": HOY.isoformat(), "estado": "abierto"})
        for q in e["qs"]:
            d["busquedas"]["|".join(q)]["fuertes"] += senal == "FUERTE"
    with cf.ThreadPoolExecutor(8) as ex:
        for p, v in zip(nuevos, ex.map(lambda p: precio(p["link"]), nuevos)):
            p["precio"] = v
    num = max([p["n"] for p in d["productos"]] or [0])
    for p in nuevos:
        num += 1
        p["n"] = num
    d["productos"] += nuevos
    guardar(d)
    print(f"{bus} búsquedas · {len(filas)} grupos leídos · {len(nuevos)} nuevos con señal · {fuera} prohibidos o con tallas · {debil} débiles")
    abiertos()


def vistos():
    v = json.load(open(os.path.join(RAIZ, "datos", "vistos.json"), encoding="utf-8"))
    out = []
    def baja(x):
        if isinstance(x, str) and len(x) > 6:
            out.append(x)
        elif isinstance(x, dict):
            [baja(y) for y in x.values()]
        elif isinstance(x, list):
            [baja(y) for y in x]
    baja(v)
    return out


def camino(p):
    v = p.get("precio")
    if not v:
        return "precio no leído: ábrelo"
    if MIN <= v <= MAX:
        ex = (f" · excepción lista: --tienda \"{p['tienda']}|{v}|1|{p['desde']}|{p['anuncios']}|https://{p['link']}\"" if p["senal"] == "FUERTE" and p["pais"] == "CL" else "")
        return f"solo: debe costar ≤ ${costo_max(v, 1):,}".replace(",", ".") + ex
    if v > MAX:
        return f"sobre $60.000: vender a $59.990 si cuesta ≤ ${costo_max(59990, 1):,}".replace(",", ".")
    for n in (2, 3):
        t = int(min(v * n * .9, 59990) // 1000 * 1000 + 990)
        t = t if t <= 59990 else 59990
        if t >= MIN and costo_max(t, n):
            return f"pack x{n} a ${t:,} si cuesta ≤ ${costo_max(t, n):,} c/u".replace(",", ".")
    return "muy barato, ni en pack de 3"


def abiertos():
    ps = sorted([p for p in cargar()["productos"] if p["estado"] == "abierto"], key=lambda p: ({"FUERTE": 0, "SUBE": 1, "MIRAR": 2}[p["senal"]], -p["anuncios"]))
    vs = [(t, palabras(t)) for t in vistos()]
    for p in ps:
        w = palabras(p["link"].split("/")[-1].replace("-", " "))
        ya = next((t for t, x in vs if len(w & x) >= 2 and len(w & x) >= .5 * min(len(w), len(x))), "")
        print(f"[{p['n']}] {p['senal']} {p['anuncios']}+ anuncios · {p['dias']} días · " + (f"${p['precio']:,}".replace(",", ".") if p.get("precio") else "$?") +
              f" · {p['tienda']} · https://{p['link'][:100]}\n     {camino(p)}" + (f"\n     visto antes como: {ya[:140]}" if ya else ""))
    print(f"{len(ps)} abiertos")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="c", required=True)
    x = s.add_parser("siguiente"); x.add_argument("n", type=int, nargs="?", default=10); x.add_argument("--pais", default="CL")
    s.add_parser("ronda"); s.add_parser("leer"); s.add_parser("abiertos")
    x = s.add_parser("cerrar"); x.add_argument("n", type=int); x.add_argument("resultado")
    z = a.parse_args()
    if z.c == "siguiente":
        siguiente(z.n, z.pais.upper())
    elif z.c == "ronda":
        ronda()
    elif z.c == "leer":
        leer()
    elif z.c == "abiertos":
        abiertos()
    else:
        d = cargar()
        p = next((p for p in d["productos"] if p["n"] == z.n), None) or sys.exit(f"ERROR: no existe {z.n}")
        if not re.match(r"C-\d+|nada: .{5,}|espera: .{5,}", z.resultado):
            sys.exit('ERROR: escribe "C-NNN", "nada: <por qué>" o "espera: <qué falta>"')
        p.update(estado="cerrado", resultado=z.resultado, cerrado=HOY.isoformat())
        guardar(d)
        print("cerrado", z.n)
