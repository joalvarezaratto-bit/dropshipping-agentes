#!/usr/bin/env python3
"""Cacería desde MercadoLibre (canal principal desde 2026-12-23, pedido del dueño).

Parte de lo que YA se vende en MercadoLibre y busca quién lo vende más barato AFUERA de MercadoLibre
(mayoristas de Chile y Dropi al instante; AliExpress y Alibaba los mira el Cazador) para publicarlo mejor presentado.

  python3 herramientas/ml_caza.py arbol                → (una vez al mes) categorías de MercadoLibre desde su API pública oficial
  python3 herramientas/ml_caza.py siguiente 8          → las páginas de "más vendidos" que tocan (máximo 10 por ronda)
  python3 herramientas/ml_caza.py anotar <<'FIN'       → pega lo que devolvió ml_top.js en esas páginas
  python3 herramientas/ml_caza.py cruzar               → busca cada más vendido en los catálogos guardados de mayoristas y Dropi
  python3 herramientas/ml_caza.py abiertos [-n 15]     → pistas por revisar: producto, hasta cuánto puede costar y quién lo tendría
  python3 herramientas/ml_caza.py piso <id> <precio> "<link de la búsqueda>"   → el parecido más barato que ya vende 100+ (lo da ml_rapido.js): ese es nuestro precio.
                                                         Si a ese precio ningún proveedor guardado sirve, lo cierra sola o lo deja "para buscar afuera".
  python3 herramientas/ml_caza.py afuera [-n 5]        → lo que hay que mirar en AliExpress / Alibaba: se vende, tiene precio piso y ningún proveedor de Chile da
  python3 herramientas/ml_caza.py cerrar <id> "M-007" | "nada: <por qué>" [--costo <lo que cuesta afuera, puesto en Chile>]
  python3 herramientas/ml_caza.py resumen
  python3 herramientas/ml_caza.py cupo                 → cuántas páginas de MercadoLibre quedan hoy (tope diario entre todos los agentes)
  python3 herramientas/ml_caza.py conto busquedas 6    → anota páginas de MercadoLibre abiertas sin pasar por una herramienta (reseñas, precios sueltos)

Estados: visto (guardado) → pista (hay proveedor guardado bajo el costo máximo) → afuera (falta mirar AliExpress/Alibaba) → cerrado ("M-00N" o "nada: …").
OJO con el precio de la lista de más vendidos: es el del vendedor que hoy gana la ficha, no el más barato. Nuestro precio es el PISO:
el parecido más barato que ya vendió 100 o más. Sin piso no se hace ninguna cuenta.

La cuenta es la de formula_ml.py (comisión de la categoría, envío por peso, publicidad, devoluciones, IVA).
El cruce con proveedores es por palabras del nombre: da PISTAS, no pruebas. Antes de anotar nada se abre la foto del proveedor
y la ficha de MercadoLibre, y se comparan material, medidas y qué trae (manuales/detalles_que_deciden.md).
MercadoLibre se mira como una persona: pocas páginas por ronda, sin descargas masivas, y si pide captcha o verificación se deja.
La herramienta lleva la cuenta de las páginas abiertas cada día (TOPE_DIA) y deja de entregar categorías cuando se llega al tope.
Datos: datos/ml_caza.json (todo) y datos/ml_resumen.json (lo que muestra la página del dueño).
"""
import argparse, datetime as dt, json, os, re, sys, time, unicodedata, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import formula_ml as fm

ARCH = os.path.join(RAIZ, "datos", "ml_caza.json")
RESUMEN = os.path.join(RAIZ, "datos", "ml_resumen.json")
HOY = dt.date.today().isoformat()
MAX_PAGINAS = 10            # páginas de "más vendidos" por ronda
# Tope por día entre TODOS los agentes y herramientas que abren MercadoLibre (esta, piso_ml.py, filtro_ml.py): se mira como una persona, no como un robot.
TOPE_DIA = {"paginas": 20, "busquedas": 40}   # "paginas" = listas de más vendidos · "busquedas" = páginas de búsqueda o de un producto
NICHO = (3000, 150000)      # avisos que tiene una categoría "nicho": con venta, pero sin los miles de vendedores de las grandes
MIN_TECHO_AFUERA = 3000     # bajo esto ni AliExpress alcanza: el envío y el IVA se comen el margen
RAICES = {"MLC1574": "Hogar y Muebles", "MLC178483": "Herramientas", "MLC1747": "Accesorios para Vehículos", "MLC1276": "Deportes y Fitness",
          "MLC1071": "Mascotas", "MLC1384": "Bebés", "MLC1132": "Juegos y Juguetes", "MLC1000": "Electrónica, Audio y Video",
          "MLC1648": "Computación", "MLC1051": "Celulares y Telefonía", "MLC1039": "Cámaras y Accesorios", "MLC5726": "Electrodomésticos",
          "MLC1500": "Construcción", "MLC1499": "Industrias y Oficinas", "MLC1368": "Arte, Librería y Cordonería",
          "MLC1246": "Belleza y Cuidado Personal", "MLC435280": "Souvenirs, Cotillón y Fiestas", "MLC1182": "Instrumentos Musicales"}
# Categorías que no se miran: prohibidas por regla del dueño, con tallas, de marca o que no caben en una caja chica.
NO_CAT = re.compile(r"aliment|comida|bebida|golosina|snack|suplement|farmacia|m[ée]dic|salud|cuidado de la piel|cuidado del cabello|perfume|maquillaje|"
                    r"higiene|vestuario|ropa|calzado|zapatilla|lubricante|aceite|neum[áa]tico|llanta|repuesto|servicio|gift card|software|videojuego|"
                    r"consola|celulares y smartphones|notebook|televisor|tablet|pc de escritorio|criptomoneda|adultos|fumador|armas|caza y pesca|"
                    r"tiro deportivo|paintball|animales|caballos|peces|aves|reptiles|insectos|roedores|conejos|motos$|refrigeraci|lavado|climatizaci|"
                    r"hornos y cocinas|camas, colchones|muebles para|aberturas|materiales de obra|maquinaria|gnc|n[áa]utic|l[ií]nea pesada|"
                    r"tratamientos de belleza|depilaci|esoterismo|tatuaje|disfraces|instalaciones|suscripci|coberturas|componentes de pc|"
                    r"impresi[óo]n|monitores|proyectores|drones|instrumentos de|teclados y pianos|bater[ií]as y percusi|"
                    # nichos que no sirven (2026-12-23): tallas, químicos, pirotecnia, seguridad de bebés, bultos grandes, marcas
                    r"indumentaria|trajes de ba|productos de limpieza|productos de lavander|control de plagas|esmaltes|u[ñn]as acr|tratamientos|"
                    r"shampoo|\bceras\b|desengrasantes|anticorrosivos|limpia radiadores|limpiadores de cuero|selladores|post afeitar|bengalas|"
                    r"cervecer|tratamiento de la carne|cartas coleccionables|merchandising|> pinturas$|anilinas|generadores|motobombas|"
                    r"motosierras|cortadoras de pasto|desbrozadoras|muebles de terraza|camas el[áa]sticas|kayaks|> bicicletas$|tablas de stand|"
                    r"m[áa]quinas cardiovasculares|m[áa]quinas de musculaci|sanitarios|tanques|escaleras|carretillas|mesas, sillas|"
                    r"contra incendios|ganz[úu]as|protecci[óo]n y defensa|chupetes|mordedores|sillas y alzadores|coches de beb|cunas y mois|"
                    r"andadores|purificadores de agua|cocci[óo]n|mesa de dulces", re.I)
MARCAS = re.compile(r"\b(dewalt|ingco|bosch|black ?\+? ?(and|&)? ?decker|makita|einhell|stanley|milwaukee|total|philips|oster|xiaomi|redmi|samsung|apple|sony|"
                    r"jbl|logitech|catit|nike|adidas|lego|tefal|tramontina|braun|oral-b|gamma|ninja|karcher|k[aä]rcher|siegen|thomas|ursus|mademsa|sindelen|"
                    r"somela|anker|soundcore|master-?g|blik|redragon|onikuma|baofeng|starlink|motorola|huawei|lenovo|hp|epson|canon|nikon|gopro|"
                    r"mattel|hasbro|barbie|hot wheels|fisher|playmobil|nerf|funko|disney|marvel|pokemon|stitch|labubu|bubba|infanti|chicco|"
                    r"raid|ariel|omo|elite|nova|abolengo|favorita|confort|virginia|clorox|cif|lysoform|poett|glade|"
                    r"bic|faber|pilot|artel|torre|3m|truper|bauker|ubermann|redline|wurth|karson|irwin|skil|dremel|uyustools|tolsen|"
                    r"wahl|babyliss|remington|gama|revlon|conair|imusa|oxo|pyrex|rosen|cic|flex|drimkip|spring|shimano|trek|oxford|bianchi|"
                    r"wilson|spalding|molten|penalty|puma|under armour|reebok|columbia|lippi|doite|north face|coleman|intex|bestway|halux|vivion|"
                    r"house safe|enel|schneider|bticino|legrand|osram|ledvance)\b", re.I)
PROHIBIDO = re.compile(r"suplement|c[áa]psula|adelgaz|crema|s[ée]rum|col[áa]geno|vitamina|\bt[ée]\b|\bcaf[ée]\b|comida|alimento|snack|\bems\b|\btens\b|"
                       r"electroest|ortop[ée]dic|m[ée]dic|terap[ée]ut|pesta[ñn]|perfume|shampoo|champ[úu]|\barmas?\b|cuchill|navaja|vape|cigarr|sexual|"
                       r"er[óo]tic|vibrador|aceite|detergente|papel higi|toalla de papel|pañal|pa[ñn]ales|mascarilla|jab[óo]n|desodorante|"
                       r"antiparasit|pipeta|pastilla|gomitas|prote[ií]na|creatina|zapatilla|polera|pantal[óo]n|calcet|chaqueta|vestido|"
                       r"tinta|toner|filamento|cartucho|licencia|recarga|arena (sanitaria|aglutinante|para gato)|insecticid|plaguicid|veneno|raticida|"
                       r"sabanilla|churu|antipulga|comprimido|bicicleta|trotadora|s[áa]banas|cubrecama|colch[óo]n|jengibre|helio|"
                       r"freidora|licuadora|hervidor|sandwichera|cafetera|microondas|refrigerador|lavadora|mosquito|repelente|ahuyenta|"
                       r"cloro|desinfectante|pegamento|adhesivo instant|encendedor|fuegos artificiales|bengala", re.I)
# Pesado o voluminoso: no se bota, pero va al final de la lista "afuera" (traerlo o despacharlo cuesta más de lo que deja).
PESADO = re.compile(r"mancuerna|\bpesas?\b|kettlebell|\d+ ?kg\b|secaplato|escurridor|zapater|perchero|toldo|carpa|manguera|caballete|\bgata\b|"
                    r"tornillo de banco|malet[ií]n|llaves punta|estructura|\barco\b|silla|\bmesa\b|estante|repisa|\brack\b|mueble|colchoneta|"
                    r"alfombra|piso de goma|ollas|bater[ií]a (de )?cocina|roller|cortina|canasto|caja organizadora|\d{2,3} ?litros", re.I)
# De temporada (el dueño prefiere lo que se vende todo el año) y eléctricos de 220 V (para venderlos hace falta el certificado SEC): también al final.
TEMPORADA = re.compile(r"navidad|navide[ñn]|pascua|halloween|a[ñn]o nuevo|fiestas patrias|18 de septiembre|piscina|inflable|bronceador|quitasol|"
                       r"calefactor|estufa|guatero|ventilador|enfriador", re.I)
ELECTRICO = re.compile(r"220 ?v|alargador|zapatilla el[ée]ctrica|enchufe|temporizador|limpiadora a vapor|taladro|esmeril|soldadora|hidrolavadora|"
                       r"secador de pelo|plancha|aspiradora", re.I)


def peros(t):
    """Motivos para dejar un producto al final de la lista de 'buscar afuera' (no se bota: se mira después de los fáciles)."""
    return [n for r, n in ((PESADO, "pesado o voluminoso"), (TEMPORADA, "de temporada"), (ELECTRICO, "eléctrico de 220 V: pide certificado SEC")) if r.search(t)]


VACIAS = set("para con sin por los las del una uno que color negro negra blanco blanca rojo roja verde azul gris rosado rosa amarillo cafe beige "
             "dorado plateado transparente set kit pack juego unidad unidade und pcs pieza grande pequeno pequena mediano mini nuevo nueva original "
             "premium profesional portatil multiuso multifuncional hogar casa calidad alta resistente moderno diseno modelo tipo estilo regalo "
             "navidad oferta envio gratis incluye tamano medida".split())


def orden(s):
    """Palabras útiles del nombre, en orden y sin plurales."""
    s = unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode()
    out = []
    for w in re.findall(r"[a-z]{3,}|\d+[a-z]*", s):
        w = w[:-2] if w.endswith("es") and len(w) > 6 else w[:-1] if w.endswith("s") and len(w) > 4 else w
        if w not in VACIAS and w not in out:
            out.append(w)
    return out


CUANTOS = re.compile(r"(?:pack|set|kit|juego|caja)\s*(?:de\s*|x\s*)?(\d{1,3})\b|(?<![\dx])x\s?(\d{1,3})\b(?!\s?(?:cm|mm|mt|m\b|kg|w\b|v\b|l\b|ml))|"
                     r"\b(\d{1,3})\s?(?:unidades|unidad|unid|und|uds|un\b|pcs|pzas?|piezas?|pares|rollos|bolsas|ampolletas|focos|toallas)", re.I)


def unidades(t):
    """Cuántas unidades trae la publicación según su título ("pack x12", "10 unidades", "set de 4"). 1 si no dice."""
    m = CUANTOS.search(t or "")
    n = int(next(g for g in m.groups() if g)) if m else 1
    return n if 2 <= n <= 200 else 1


def cargar():
    if os.path.exists(ARCH):
        with open(ARCH, encoding="utf-8") as f:
            return json.load(f)
    return {"nota": "Cacería desde MercadoLibre (ml_caza.py): lo más vendido por categoría y quién lo vende más barato afuera. Las pistas no son productos aprobados.",
            "categorias": {}, "productos": []}


def uso(d, que=None, n=1):
    """Suma páginas de MercadoLibre abiertas hoy ("paginas" de más vendidos, "busquedas") y devuelve cuántas quedan para hoy."""
    u = d.setdefault("uso", {})
    hoy = u.setdefault(HOY, {"paginas": 0, "busquedas": 0})
    if que:
        hoy[que] = hoy.get(que, 0) + n
    for k in sorted(u)[:-14]:
        del u[k]
    return {k: max(0, TOPE_DIA[k] - hoy.get(k, 0)) for k in TOPE_DIA}


def sin_piso(d):
    """Muy vendidos que ningún proveedor guardado tiene y a los que les falta el precio piso; primero los livianos."""
    return sorted((p for p in d["productos"] if p["estado"] == "visto" and (p.get("v") or 0) >= 1000 and not p.get("piso")),
                  key=lambda p: (len(peros(p["t"])), -(p.get("v") or 0)))


def contar(que, n=1):
    """Para las otras herramientas que abren MercadoLibre: suma n páginas al contador del día. Nunca hace fallar a quien la llama."""
    try:
        d = cargar()
        q = uso(d, que, n)
        guardar(d)
        return q
    except Exception:
        return None


def cupo():
    """Para anunciantes.py ronda y piso_ml.py: ¿queda trabajo de MercadoLibre para hoy sin pasarse del tope diario?"""
    d = cargar()
    q = uso(d)
    afu = sum(1 for p in d["productos"] if p["estado"] == "afuera")
    pend = sum(1 for p in d["productos"] if p["estado"] == "pista" and not p.get("piso")) + len(sin_piso(d))
    return dict(q, afuera=afu, sin_piso=pend, alcanza=q["paginas"] >= 4 or (q["busquedas"] >= 5 and pend > 0) or afu > 0)


def guardar(d):
    P = d["productos"]
    uso(d)
    d["resumen"] = {"fecha": HOY, "categorias": len(d["categorias"]), "categorias_leidas": sum(1 for c in d["categorias"].values() if c.get("leida")),
                    "productos_guardados": len(P), "con_piso": sum(1 for p in P if p.get("piso")),
                    "pistas_abiertas": sum(1 for p in P if p["estado"] == "pista"),
                    "para_buscar_afuera": sum(1 for p in P if p["estado"] == "afuera"),
                    "cerrados": sum(1 for p in P if p["estado"] == "cerrado"),
                    "a_la_mira": sum(1 for p in P if str(p.get("resultado", "")).startswith("M-"))}
    with open(ARCH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    # Resumen chico para la página del dueño (fichas.html → Productos → MercadoLibre)
    cer = sorted((p for p in P if p["estado"] == "cerrado" and p.get("piso") and str(p.get("resultado", "")).startswith("nada:")),
                 key=lambda p: (p.get("cerrado", ""), bool(p.get("costo_visto")), p.get("v") or 0), reverse=True)
    pen = [p for p in P if p["estado"] in ("pista", "afuera")] + sin_piso(d)
    chico = dict(d["resumen"], uso_hoy=d["uso"][HOY], tope_dia=TOPE_DIA,
                 nota="De cada producto muy vendido se busca el más barato que ya vende en MercadoLibre (ese sería nuestro precio) y cuánto cuesta "
                      "conseguirlo afuera. Pasa si deja 20% y al menos $3.000 por venta, a cualquier precio: en MercadoLibre ya no corre el mínimo "
                      "de $45.000 (lo decidiste el 23 de diciembre).",
                 pendientes=[{"id": p["id"], "t": p["t"][:80], "p": p["p"], "piso": p.get("piso"), "v": p.get("v"), "estado": p["estado"], "url": link(p["id"])} for p in pen[:8]],
                 ultimos=[{"id": p["id"], "t": p["t"][:80], "lista": p["p"], "piso": p["piso"], "v": p.get("v"), "techo": p.get("techo"),
                           "costo": p.get("costo_visto"), "por_que": p["resultado"][5:].strip(), "f": p.get("cerrado"), "url": link(p["id"])} for p in cer[:15]])
    with open(RESUMEN, "w", encoding="utf-8") as f:
        json.dump(chico, f, ensure_ascii=False, indent=1)
        f.write("\n")


def link(i):
    if "-" in i:
        return f"https://articulo.mercadolibre.cl/{i}-_JM"
    return f"https://www.mercadolibre.cl/{'up' if i.startswith('MLCU') else 'p'}/{i}"


def comision(cat):
    """% de la publicación clásica para 'Rubro > Subrubro > ...' según datos/ml_comisiones.json; 17 si no está."""
    try:
        with open(fm.COMISIONES, encoding="utf-8") as f:
            tabla = {fm._plano(c["categoria"]): c["clasica_pct"] for c in json.load(f)["categorias"]}
    except (OSError, ValueError):
        return fm.COMISION
    p = [x.strip() for x in cat.split(">")]
    for k in (" - ".join(p[:2]), " - ".join(p[:1] + p[2:3])):
        if fm._plano(k) in tabla:
            return float(tabla[fm._plano(k)])
    return fm.COMISION


def api(i):
    r = urllib.request.Request("https://api.mercadolibre.com/categories/" + i, headers={"User-Agent": "catalogo-precios/1.0"})
    with urllib.request.urlopen(r, timeout=20) as x:
        return json.load(x)


def arbol(a):
    """Baja rubros (nivel 2) y subrubros (nivel 3) con la API pública de MercadoLibre, de a una consulta y con pausa."""
    d = cargar()
    C, n = d["categorias"], 0
    for raiz, nombre in RAICES.items():
        try:
            hijos = api(raiz)["children_categories"]
        except Exception as e:
            print(nombre, "no respondió:", type(e).__name__)
            continue
        for h in hijos:
            n2 = f"{nombre} > {h['name']}"
            if NO_CAT.search(h["name"]) or h["name"].lower().startswith("otr"):
                continue
            C.setdefault(h["id"], {}).update(n=n2, nivel=2, total=h.get("total_items_in_this_category", 0))
            time.sleep(0.25)
            try:
                nietos = api(h["id"])["children_categories"]
            except Exception:
                continue
            for g in nietos:
                if NO_CAT.search(g["name"]) or g["name"].lower().startswith("otr"):
                    continue
                C.setdefault(g["id"], {}).update(n=f"{n2} > {g['name']}", nivel=3, total=g.get("total_items_in_this_category", 0))
                n += 1
        print(nombre, "listo")
        guardar(d)
    print(len(C), "categorías guardadas")


def siguiente(a):
    d = cargar()
    if not d["categorias"]:
        sys.exit("primero corre: python3 herramientas/ml_caza.py arbol")
    n = min(a.n, MAX_PAGINAS, uso(d)["paginas"])
    if n <= 0:
        print(f"Hoy ya se abrieron {d['uso'][HOY]['paginas']} páginas de más vendidos (tope diario {TOPE_DIA['paginas']}). No abras más hoy: "
              "sigue con `ml_caza.py afuera` y `ml_caza.py abiertos`.")
        return
    hace30 = (dt.date.today() - dt.timedelta(days=30)).isoformat()
    # Una categoría entregada en 2 días distintos sin que nadie la anotara no tiene lista de más vendidos (o manda a otra página): no se ofrece más.
    cand = [(i, c) for i, c in d["categorias"].items()
            if c.get("leida", "") < hace30 and not NO_CAT.search(c["n"]) and c.get("ofrecidas", 0) < 2]
    # Desde 2026-12-23: primero los NICHOS (nivel 3 con NICHO[0] a NICHO[1] avisos, del más grande al más chico). El primer día se
    # leyeron las 22 categorías más grandes (hasta 9 millones de avisos) y de 122 más vendidos no pasó ninguno: ahí está lo que
    # más vendedores copian. 1 de cada 4 páginas sigue siendo de las grandes, para no dejar de mirar lo masivo.
    es_nicho = lambda c: c["nivel"] >= 3 and NICHO[0] <= c.get("total", 0) <= NICHO[1]
    nichos = sorted((x for x in cand if es_nicho(x[1])), key=lambda x: (x[1].get("leida", ""), -x[1].get("total", 0)))
    resto = sorted((x for x in cand if not es_nicho(x[1])), key=lambda x: (x[1].get("leida", ""), x[1]["nivel"], -x[1].get("total", 0)))
    por_rubro, sal = {}, []

    def saca(lista):
        for k, (i, c) in enumerate(lista):
            r = c["n"].split(" > ")[0]
            if por_rubro.get(r, 0) < max(1, n // 4):
                por_rubro[r] = por_rubro.get(r, 0) + 1
                return lista.pop(k)

    while len(sal) < n:
        x = saca(resto if len(sal) % 4 == 3 else nichos) or saca(nichos) or saca(resto)
        if not x:
            break
        sal.append(x)
    for i, c in sal:
        if c.get("ofrecida") != HOY:
            c["ofrecida"], c["ofrecidas"] = HOY, c.get("ofrecidas", 0) + 1
        avisos = f"{c.get('total', 0):,}".replace(",", ".")
        print(f"{c['n']}  ({'nicho' if es_nicho(c) else 'grande'}, {avisos} avisos)\n  https://www.mercadolibre.cl/mas-vendidos/{i}")
    if not sal:
        print("todas las categorías se leyeron hace menos de 30 días")
    else:
        guardar(d)


def anotar(a):
    d = cargar()
    porid = {p["id"]: p for p in d["productos"]}
    cat = cid = None
    tot = {"paginas": 0, "nuevos": 0, "ya_estaban": 0, "marca": 0, "prohibido": 0, "poca_venta": 0}
    utiles = 0
    for l in sys.stdin.read().splitlines():
        x = l.strip().strip('",').replace('\\"', '"').split("|")
        if x[0] == "TOP" and len(x) >= 4:
            if cid and cid in d["categorias"]:
                d["categorias"][cid]["utiles"] = utiles
            cat, cid, utiles = x[1].strip(), x[2].strip(), 0
            tot["paginas"] += 1
            c = d["categorias"].setdefault(cid, {"n": cat, "nivel": 0, "total": 0}) if cid else None
            if c is not None:
                c.update(leida=HOY, leidos=int(x[3] or 0), fuera_por_precio=int(x[4]) if len(x) > 4 and x[4].isdigit() else 0)
                c.pop("ofrecidas", None)
            continue
        if x[0] == "SUB" or len(x) < 6 or not x[1].isdigit() or cid is None:
            continue
        pos, precio, vend, nota, i, t = x[0], int(x[1]), int(x[2] or 0), x[3], x[4], "|".join(x[5:]).strip()
        if not i or precio < 9990:
            continue
        if PROHIBIDO.search(t):
            tot["prohibido"] += 1
        elif MARCAS.search(t):
            tot["marca"] += 1
        elif 0 < vend < 100:
            tot["poca_venta"] += 1
        elif i in porid:
            porid[i].update(p=precio, v=max(vend, porid[i].get("v", 0)), f=HOY)
            tot["ya_estaban"] += 1
            utiles += 1
        else:
            ruta = d["categorias"].get(cid, {}).get("n") or cat
            p = {"id": i, "t": t, "p": precio, "v": vend, "nota": float(nota) if nota else None, "pos": int(pos) if pos.isdigit() else None,
                 "cat": cid, "com": comision(ruta), "f": HOY, "estado": "visto"}
            d["productos"].append(p)
            porid[i] = p
            tot["nuevos"] += 1
            utiles += 1
    if cid and cid in d["categorias"]:
        d["categorias"][cid]["utiles"] = utiles
    q = uso(d, "paginas", tot["paginas"])
    guardar(d)
    print(tot, "· páginas de más vendidos que quedan para hoy:", q["paginas"])


def catalogos():
    """Proveedores de fuera guardados en este computador: mayoristas de Chile y la última foto de Dropi."""
    out = []
    try:
        import mayoristas
        for x in mayoristas.todos():
            out.append({"de": x["m"], "n": x["n"], "c": x["c"], "min": x.get("min") or 1, "url": x["url"], "img": x.get("img", "")})
    except Exception as e:
        print("mayoristas: sin catálogo (", type(e).__name__, ")")
    try:
        import dropi_catalogo
        for x in dropi_catalogo.ultima()["items"]:
            if x["st"] > 0 and x["c"]:
                out.append({"de": "Dropi", "n": x["n"], "c": round(x["c"]), "min": 1, "url": f"dropi:{x['id']}", "img": x.get("img", ""), "stock": x["st"]})
    except (Exception, SystemExit) as e:
        print("Dropi: sin foto (", type(e).__name__, ")")
    return out


def parecidos(p, indice, techo):
    """Proveedores cuyo nombre calza con el título de MercadoLibre y cuestan bajo el techo. Solo pistas."""
    T = orden(p["t"])
    S, numsT, out, nml = set(T), {w for w in T if w[0].isdigit()}, [], unidades(p["t"])
    for k, w in enumerate(T[:3]):                # el nombre del proveedor tiene que partir con una de las 3 primeras palabras del título
        for s in indice.get(w, ()):
            if PROHIBIDO.search(s["n"]):
                continue
            N = s["tok"]
            com = [x for x in N if x in S]
            # dos palabras en común (los números no cuentan) y casi todo el nombre del proveedor dentro del título
            if len([x for x in com if not x[0].isdigit()]) < 2 or len(com) / len(N) < (0.75 if len(N) >= 3 else 1):
                continue
            # si MercadoLibre vende un pack de N y el proveedor vende de a 1, el costo que vale es el de las N unidades
            nsup = unidades(s["n"])
            x = nml / nsup if nml > 1 and nsup != nml else 1
            costo = round(s["c"] * x)
            if not (p["venta"] * 0.10 <= costo <= techo) or s["c"] * max(s["min"], x) > fm.TOPE_PRUEBA:
                continue
            numsN = {y for y in N if y[0].isdigit()}
            pts = len(com) / len(N) + 0.1 * len(com) - 0.1 * k - (0.3 if numsN and numsT and not (numsN & numsT) else 0)
            out.append((pts, costo, x, s))
    out.sort(key=lambda z: (-z[0], z[1]))
    vistos, sal = set(), []
    for pts, costo, x, s in out:
        if s["url"] not in vistos:
            vistos.add(s["url"])
            sal.append({"de": s["de"], "n": s["n"][:80], "c": costo, "unitario": s["c"], "por": round(x, 1), "min": s["min"], "url": s["url"], "img": s["img"], "pts": round(pts, 2)})
    return sal[:4]


def cruzar(a):
    d = cargar()
    cat = catalogos()
    indice = {}
    for s in cat:
        s["tok"] = orden(s["n"])
        if len(s["tok"]) >= 2:
            indice.setdefault(s["tok"][0], []).append(s)
    n = 0
    for p in d["productos"]:
        if p["estado"] == "cerrado":
            continue
        if PROHIBIDO.search(p["t"]) or MARCAS.search(p["t"]):
            p.update(estado="cerrado", cerrado=HOY, prov=[], resultado="nada: no permitido, de marca conocida, con tallas o demasiado grande para despachar desde la casa")
            continue
        p["venta"] = min(p["p"], p.get("piso") or p["p"])
        p["techo"] = fm.techo(p["venta"], True, comision=p.get("com", fm.COMISION))
        p["techo_sin_factura"] = fm.techo(p["venta"], False, comision=p.get("com", fm.COMISION))
        m = parecidos(p, indice, p["techo"]) if p["techo"] else []
        if m:
            p.update(estado="pista", prov=m, cruzado=HOY)
            n += 1
        elif p["estado"] == "pista":
            p.update(estado="afuera" if p.get("piso") and p["techo"] >= MIN_TECHO_AFUERA else "visto", prov=[])
    guardar(d)
    print(f"{len(cat)} productos de proveedores revisados · {n} más vendidos con algún proveedor bajo el costo máximo (pistas)")


def F(x):
    return "$" + f"{x:,.0f}".replace(",", ".")


def busqueda(t):
    return "https://listado.mercadolibre.cl/" + "-".join(orden(t)[:4])


def abiertos(a):
    d = cargar()
    ab = [p for p in d["productos"] if p["estado"] == "pista"]
    # primero los que tienen más holgura (el proveedor más barato frente al costo máximo) y ya vendieron harto
    hol = lambda p: min(s["c"] for s in p["prov"]) / max(1, p["techo"])
    ab.sort(key=lambda p: (bool(p.get("piso")) is False, hol(p) > 0.7, -(p.get("v") or 0), hol(p)))
    for p in ab[:a.n]:
        ruta = d["categorias"].get(p["cat"], {}).get("n", "")
        print(f"{p['id']} · {F(p['p'])}" + (f" (piso {F(p['piso'])})" if p.get("piso") else " (FALTA EL PISO)") + f" · +{p.get('v') or '?'} vendidos · {p['t'][:70]}\n"
              f"   {ruta} · comisión {p.get('com')}% · puede costar hasta {F(p['techo'])} con factura / {F(p['techo_sin_factura'])} sin · {link(p['id'])}")
        if not p.get("piso"):
            print(f"   piso: {busqueda(p['t'])}")
        for s in p.get("prov", []):
            pack = f" (son {s['por']:g} × {F(s['unitario'])})" if s.get("por", 1) != 1 else ""
            print(f"   → {F(s['c'])}{pack} · compra mínima {max(s['min'], round(s.get('por', 1) + 0.49))} ({F(s.get('unitario', s['c']) * max(s['min'], s.get('por', 1)))}) · {s['de']} · {s['n'][:60]} · {s['url']}")
    print(len(ab), "pistas abiertas ·", sum(1 for p in ab if not p.get("piso")), "sin piso")
    print("Los precios de Dropi son por unidad SIN el envío hasta la casa del dueño; los mayoristas piden compra mínima (va entre paréntesis).")


def piso(a):
    d = cargar()
    for p in d["productos"]:
        if p["id"] == a.id:
            q = uso(d, "busquedas")
            p.update(piso=a.precio, piso_url=a.url, piso_fecha=HOY)
            p["venta"] = min(p["p"], a.precio)
            p["techo"] = fm.techo(p["venta"], True, comision=p.get("com", fm.COMISION))
            p["techo_sin_factura"] = fm.techo(p["venta"], False, comision=p.get("com", fm.COMISION))
            antes = p.get("prov", [])
            quedan = [s for s in antes if s["c"] <= p["techo"]]
            base = f"{a.id}: se vendería a {F(p['venta'])} → puede costar hasta {F(p['techo'])} con factura / {F(p['techo_sin_factura'])} sin. "
            if quedan:
                p.update(estado="pista", prov=quedan)
                print(base + f"Siguen sirviendo {len(quedan)} proveedores: abre su foto y compara material, medidas y qué trae.")
            elif p["techo"] >= MIN_TECHO_AFUERA and (p.get("v") or 0) >= 1000:
                p.update(estado="afuera", prov=[])
                if antes:
                    p["local"] = f"el proveedor guardado más barato cuesta {F(min(s['c'] for s in antes))}"
                print(base + "Ningún proveedor guardado sirve: queda PARA BUSCAR AFUERA (AliExpress / Alibaba).")
            else:
                mas = f" y el proveedor guardado más barato cuesta {F(min(s['c'] for s in antes))}" if antes else ""
                if antes:
                    p["costo_visto"] = min(s["c"] for s in antes)
                p.update(estado="cerrado", cerrado=HOY, prov=[],
                         resultado=f"nada: en MercadoLibre el parecido más barato que ya vende está a {F(a.precio)}; a ese precio puede costar hasta {F(p['techo'])}{mas}")
                print(base + "CERRADO: " + p["resultado"])
            guardar(d)
            if q["busquedas"] <= 0:
                print(f"Tope diario de búsquedas en MercadoLibre alcanzado ({TOPE_DIA['busquedas']}): no abras más búsquedas hoy.")
            return
    sys.exit("no existe " + a.id)


def afuera(a):
    """Lo que falta mirar en AliExpress / Alibaba: tiene precio piso, se vende harto y ningún proveedor de Chile guardado da la cuenta."""
    d = cargar()
    ab = sorted((p for p in d["productos"] if p["estado"] == "afuera"), key=lambda p: -(p.get("v") or 0))
    for p in ab[:a.n]:
        ruta = d["categorias"].get(p["cat"], {}).get("n", "")
        print(f"{p['id']} · piso {F(p['piso'])} · +{p.get('v') or '?'} vendidos · {p['t'][:70]}\n"
              f"   {ruta} · comisión {p.get('com')}% · puesto en Chile con IVA puede costar hasta {F(p['techo_sin_factura'])} (sin factura) · {link(p['id'])}"
              + (f"\n   en Chile: {p['local']}" if p.get("local") else ""))
    sin = sin_piso(d)
    print(len(ab), "para buscar afuera ·", len(sin), "muy vendidos sin proveedor guardado y sin piso todavía · búsquedas que quedan hoy:", uso(d)["busquedas"], "· Primero los livianos:")
    for p in sin[:a.n]:
        print(f"   {p['id']} · {F(p['p'])} · +{p['v']} · {p['t'][:60]}" + "".join(" · OJO: " + x for x in peros(p["t"])) + f" · piso: {busqueda(p['t'])}")
    print("Cuenta de importar: python3 herramientas/formula_ml.py <piso> --clp <precio en pesos> --envio_clp <envío de todo el pedido> --unidades <n> --comision <%>"
          "   (si el precio está en dólares: --usd, --envio_usd y --dolar)")


def cerrar(a):
    d = cargar()
    for p in d["productos"]:
        if p["id"] == a.id:
            p.update(estado="cerrado", resultado=a.resultado, cerrado=HOY, prov=[])
            if a.costo:
                p["costo_visto"] = a.costo
            guardar(d)
            print(a.id, "cerrado")
            return
    sys.exit("no existe " + a.id)


def resumen(a):
    d = cargar()
    guardar(d)
    print(json.dumps(dict(d["resumen"], quedan_hoy=uso(d)), ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("arbol").set_defaults(f=arbol)
    b = sp.add_parser("siguiente"); b.add_argument("n", type=int, nargs="?", default=8); b.set_defaults(f=siguiente)
    sp.add_parser("anotar").set_defaults(f=anotar)
    sp.add_parser("cruzar").set_defaults(f=cruzar)
    b = sp.add_parser("abiertos"); b.add_argument("-n", type=int, default=15); b.set_defaults(f=abiertos)
    b = sp.add_parser("piso"); b.add_argument("id"); b.add_argument("precio", type=int); b.add_argument("url", nargs="?", default=""); b.set_defaults(f=piso)
    b = sp.add_parser("afuera"); b.add_argument("-n", type=int, default=5); b.set_defaults(f=afuera)
    b = sp.add_parser("cerrar"); b.add_argument("id"); b.add_argument("resultado"); b.add_argument("--costo", type=int); b.set_defaults(f=cerrar)
    sp.add_parser("resumen").set_defaults(f=resumen)
    sp.add_parser("cupo").set_defaults(f=lambda a: print(json.dumps(cupo(), ensure_ascii=False)))
    b = sp.add_parser("conto"); b.add_argument("que", choices=list(TOPE_DIA)); b.add_argument("n", type=int)
    b.set_defaults(f=lambda a: print("quedan hoy:", contar(a.que, a.n)))
    a = ap.parse_args()
    a.f(a)
