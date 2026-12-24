#!/usr/bin/env python3
"""Revisor de salud del equipo (2026-12-17).

Mira los datos que escriben los agentes y avisa si algo está roto o trabado:
JSON inválidos, ids repetidos, productos atascados en un estado, candidatos
sin revisar, evidencia sin link, agentes que dejaron de correr y tiendas
seguidas sin revisar. Escribe datos/salud.json (lo muestra fichas.html) e
imprime un resumen.

Uso:  python3 herramientas/revisar_datos.py          (desde la carpeta del proyecto)
      python3 herramientas/revisar_datos.py --no-guardar
"""
import collections, json, os, sys, glob, datetime as dt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(RAIZ, "datos", *p)
AHORA = (dt.datetime.fromisoformat(os.environ["REVISAR_AHORA"]) if os.environ.get("REVISAR_AHORA")
         else dt.datetime.now(dt.timezone.utc))  # REVISAR_AHORA solo para pruebas
HOY = (AHORA - dt.timedelta(hours=3)).date()  # Chile (aprox., UTC-3 en verano)

ESTADOS = {"busca_proveedor", "falta", "lista", "descartado", "en_prueba", "pausado"}
VEREDICTOS = {"LISTO", "FALTA", "DESCARTAR"}

problemas = []  # {"nivel":"grave|aviso","quien","que","arreglo"}


def p(nivel, quien, que, arreglo=""):
    problemas.append({"nivel": nivel, "quien": quien, "que": que, "arreglo": arreglo})


def leer(nombre):
    try:
        with open(D(nombre), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except Exception as e:
        p("grave", "todos", f"{nombre} no es JSON válido: {e}", "corregir el archivo antes del próximo turno")
        return None


def fecha(s):
    if not s:
        return None
    s = str(s)
    try:
        if "T" in s:
            return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt.datetime.fromisoformat(s[:10]).replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


def horas_desde(d):
    return (AHORA - d).total_seconds() / 3600 if d else None


# 1. Todos los JSON se pueden leer
for ruta in sorted(glob.glob(D("*.json"))):
    leer(os.path.basename(ruta))

gan = (leer("ganadores.json") or {}).get("productos", [])
caza = leer("caza.json") or {}
cand = caza.get("candidatos", [])
fichas = (leer("fichas.json") or {}).get("fichas", [])
prov = (leer("proveedores_global.json") or {}).get("lecturas", [])
reg = (leer("registro.json") or {}).get("turnos", [])

# 2. Ids repetidos
for lista, nombre in ((gan, "ganadores"), (cand, "candidatos")):
    ids = [x.get("id") for x in lista]
    rep = sorted({i for i in ids if ids.count(i) > 1})
    if rep:
        p("grave", "Director", f"ids repetidos en {nombre}: {', '.join(rep)}", "renumerar el más nuevo")

# 3. Ganadores: estado válido y atascados
lect_por = {}
for l in prov:
    lect_por.setdefault(l.get("ganador"), []).append(l.get("fecha", ""))
ficha_por = {f.get("id"): f for f in fichas}
for g in gan:
    e = g.get("estado")
    if e not in ESTADOS:
        p("grave", "Director", f"{g.get('id')} tiene estado desconocido '{e}'", f"usar uno de {sorted(ESTADOS)}")
    creado = fecha(g.get("creado"))
    ultima = max([fecha(h.get("fecha")) for h in g.get("historial", []) if fecha(h.get("fecha"))] or [creado], default=creado)
    if e == "busca_proveedor":
        if not lect_por.get(g.get("id")) and horas_desde(ultima) and horas_desde(ultima) > 72:
            p("aviso", "Buscador de proveedores (Mac)", f"{g['id']} {g.get('nombre','')[:50]} lleva más de 3 días esperando proveedor",
              "revisar que la tarea ml-desde-chrome esté corriendo")
    if e == "falta":
        f = ficha_por.get(g.get("id"))
        if f and horas_desde(fecha(f.get("fecha"))) and horas_desde(fecha(f.get("fecha"))) > 72:
            p("aviso", "Juez", f"{g['id']} lleva más de 48 h en FALTA", "el turno debe cerrarla (LISTO o DESCARTAR)")
    if e == "lista" and g.get("id") not in ficha_por:
        p("grave", "Director", f"{g['id']} está 'lista' pero no tiene ficha", "escribir la ficha o volver el estado")

# 3b. Ganadores vivos sin análisis del Analista (reseñas + anuncios)
ana = {a.get("id") for a in (leer("analisis.json") or {}).get("productos", [])}
for g in gan:
    if g.get("estado") in ("busca_proveedor", "falta", "lista") and g.get("id") not in ana and g.get("caza_id") not in ana:
        h = horas_desde(fecha(g.get("creado")))
        if h and h > 48:
            p("aviso", "Analista de producto (Mac)", f"{g['id']} sin análisis de reseñas y anuncios hace más de 2 días", "revisar la tarea analista-producto")

# 4. Fichas
for f in fichas:
    if f.get("veredicto") not in VEREDICTOS:
        p("grave", "Juez", f"ficha {f.get('id')} con veredicto '{f.get('veredicto')}'", "usar LISTO, FALTA o DESCARTAR")
    if f.get("veredicto") == "LISTO" and not f.get("contactos"):
        p("grave", "Juez", f"ficha {f.get('id')} LISTA sin contactos de proveedor", "regla 8 del Juez")

# 5. Candidatos sin revisar y evidencia sin link
en_gan = {g.get("caza_id") for g in gan}
for c in cand:
    h = horas_desde(fecha(c.get("fecha")))
    if c.get("id") not in en_gan and h is not None and h > 36:
        p("aviso", "Turno (nube)", f"candidato {c['id']} {c.get('nombre','')[:50]} sin revisar hace más de 1 día",
          "el turno lo toma en el paso 2")
    if c.get("id") not in en_gan:
        sin = [e for e in c.get("evidencia", []) if e.get("fuente") == "meta" and not e.get("url")]
        if sin:
            p("aviso", "Cazador", f"candidato {c['id']}: {len(sin)} evidencia(s) de anuncios sin link",
              "sin link y fecha el Juez no lo aprueba")

# 6. Pistas sin atender
pistas = (leer("pistas.json") or {}).get("pistas", [])
for pi in pistas:
    if pi.get("estado", "pendiente") == "pendiente" and (horas_desde(fecha(pi.get("fecha"))) or 0) > 72:
        p("aviso", "Cazador", f"pista '{pi.get('buscar','')[:50]}' pendiente hace más de 3 días", "el Cazador la toma en el paso 3a")

# 6b. Lista de espera vencida y packs sin cuenta
espera = (leer("en_espera.json") or {}).get("productos", [])
hoy_s = AHORA.strftime("%Y-%m-%d")
for e in espera:
    if e.get("estado") == "esperando" and e.get("revisar", "9999") <= hoy_s and (horas_desde(fecha(e["revisar"])) or 0) > 72:
        p("aviso", "Cazador", f"{e['id']} '{e['nombre'][:40]}' tocaba revisarlo el {e['revisar']}", "espera.py vencidos (paso 3a de cazar.md)")
packs = (leer("packs.json") or {}).get("packs", [])

# 6c. Candidatos nuevos sin pasar por MercadoLibre
for c in cand:
    if str(c.get("fecha", "")) >= "2026-12-23" and not (c.get("filtro_ml") or {}).get("resultado"):
        p("aviso", "Cazador", f"{c.get('id')} anotado sin pasar el filtro de MercadoLibre", "sección 'Filtro de MercadoLibre' de cazar.md")

# 6d. Detalles y calidad (manuales/detalles_que_deciden.md): nadie se salta su parte
DESDE = "2026-12-23"
G = "manuales/detalles_que_deciden.md"
for c in cand:
    if str(c.get("fecha", "")) >= DESDE and not (c.get("detalles") or {}).get("por_que_caro"):
        p("aviso", "Cazador", f"{c.get('id')} anotado sin detalles (material, qué trae, por qué el caro cobra más)", G)
for l in prov:
    if str(l.get("fecha", "")) >= DESDE:
        sin = [x for x in l.get("proveedores", []) if not (x.get("calidad") or {}).get("igual_que_el_caro")]
        if sin:
            p("aviso", "Buscador de proveedores (Mac)", f"{l.get('ganador')}: {len(sin)} proveedor(es) sin revisar calidad", G)
for a in (leer("analisis.json") or {}).get("productos", []):
    if str(a.get("fecha", "")) >= DESDE and not (a.get("comparacion") or {}).get("mejor_de_verdad"):
        p("aviso", "Analista de producto (Mac)", f"{a.get('id')} sin comparar el caro con el barato", G)
for f in fichas:
    if str(f.get("fecha", "")) >= DESDE and f.get("veredicto") in ("LISTO", "FALTA") and not (f.get("calidad") or {}).get("igual_que_el_caro"):
        p("grave" if f["veredicto"] == "LISTO" else "aviso", "Juez", f"ficha {f.get('id')} {f['veredicto']} sin revisar calidad", G)

# 7. ¿Los agentes están corriendo?
rondas = caza.get("rondas", [])
if rondas:
    r = rondas[-1]
    try:
        ult = dt.datetime.fromisoformat(f"{r['fecha']}T{r.get('hora','00:00')}:00-03:00")
    except Exception:
        ult = fecha(r.get("fecha"))
    h = horas_desde(ult)
    if h and h > 9:
        p("grave", "Cazador (Mac)", f"última búsqueda hace {h:.0f} h (debería ser cada 3 h)",
          "el Mac estaba apagado o la tarea dropi-equipo-grande falló")
    vacias = 0
    for r in reversed(rondas):
        m = r.get("mercadolibre")          # ronda de MercadoLibre (desde 2026-12-23): encontrar = dejar algo "a la mira"
        if not isinstance(m, dict):        # en pausa o bloqueado la ronda dice "en pausa"/"bloqueado" y el detalle va en mercadolibre_detalle
            m = r.get("mercadolibre_detalle")
        if r.get("candidatos") or (isinstance(m, dict) and m.get("a_la_mira")):
            break
        vacias += 1
    freno_ml = None
    try:                                   # la pausa la lleva ml_caza.py (`bloqueo`, 2026-12-24): manda sobre lo que digan las rondas
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import ml_caza
        freno_ml = ml_caza.freno()
    except Exception:
        pass
    if freno_ml and freno_ml[0]:
        p("grave", "Cazador", "MercadoLibre pidió verificación: en pausa hasta el " + freno_ml[0]["hasta"].replace("T", " a las "),
          "nadie la resuelve ni lo abre hasta esa hora; avisarle al dueño (el Chrome tiene abierta su cuenta de MercadoLibre; él decidió dejarla abierta el 2026-12-24: se le avisa, no se le vuelve a preguntar)")
    elif freno_ml and freno_ml[1] != ml_caza.TOPE_DIA:
        p("aviso", "Cazador", f"MercadoLibre va a la mitad del ritmo por una semana porque pidió verificación: hoy el tope es {freno_ml[1]['paginas']} "
          f"páginas y {freno_ml[1]['busquedas']} búsquedas", "si vuelve a pedirla: `ml_caza.py bloqueo \"<qué salió>\"` y descansa 3 días")
    elif freno_ml is None and any(r.get("mercadolibre") == "bloqueado" for r in rondas[-3:]):
        p("grave", "Cazador", "MercadoLibre pidió verificación o captcha: los agentes dejaron de abrirlo",
          "no insistir; avisarle al dueño (el Chrome tiene abierta su cuenta de MercadoLibre; él decidió dejarla abierta el 2026-12-24: se le avisa, no se le vuelve a preguntar)")
    try:                                   # AliExpress también pide verificación (2026-12-24): la misma regla, la lleva ml_caza.py
        pali, lento_ali = ml_caza.pausa_ali()
        if pali:
            p("aviso", "Cazador", "AliExpress pidió verificación: en pausa hasta el " + pali["hasta"].replace("T", " a las "),
              "nadie la resuelve ni lo abre hasta esa hora; los costos de afuera esperan o se buscan en Dropi, mayoristas y Alibaba")
        elif lento_ali:
            p("aviso", "Cazador", f"AliExpress va a la mitad del ritmo por una semana porque pidió verificación: {ml_caza.VISTAZOS // 2} vistazos por ronda",
              "si vuelve a pedirla: `ml_caza.py bloqueo \"<qué salió>\" --sitio aliexpress` y descansa 3 días")
    except Exception:
        pass
    ml = leer("ml_caza.json") or {}
    hoy_ml = (ml.get("uso") or {}).get(dt.date.today().isoformat(), {})
    try:                                   # el contador que manda vive solo en este computador (ml_caza.py: USO); en la nube no existe
        with open(D("local", "ml_uso.json"), encoding="utf-8") as f:
            hoy_ml = json.load(f).get(dt.date.today().isoformat(), hoy_ml)
    except (OSError, ValueError):
        pass
    tope_ml = freno_ml[1] if freno_ml else {"paginas": 20, "busquedas": 40}      # en la semana lenta el tope es la mitad
    pasado = [] if freno_ml and freno_ml[0] else [                                # en pausa ya salió el aviso grave de arriba
        f"{hoy_ml.get(k, 0)} {n} (tope {tope_ml[k]})" for k, n in (("paginas", "listas de más vendidos"), ("busquedas", "búsquedas")) if hoy_ml.get(k, 0) > tope_ml[k]]
    if pasado:
        p("aviso", "Cazador", "hoy se pasó el tope diario de páginas de MercadoLibre: " + " y ".join(pasado),
          "no abrir más MercadoLibre hoy; mirar `ml_caza.py cupo` ANTES de abrir cada página y anotar con `conto` lo que se abra sin herramienta")
    fuera = collections.Counter(x.get("por", "") for x in ml.get("fuera", []) if (x.get("v") or 0) >= 1000)
    for por, n in fuera.items():           # una palabra del filtro que bota muchos muy vendidos puede estar botando productos buenos
        if n >= 8 and "marca" not in por:
            p("aviso", "Cazador", f"el filtro de palabras dejó fuera {n} muy vendidos de MercadoLibre: {por}",
              "mirarlos con `ml_caza.py fuera`; si alguno sí se puede vender, corregir la palabra en ml_caza.py")
    viejas = [x for x in ml.get("productos", []) if x.get("estado") == "duda" and (fecha(x.get("piso_fecha")) or AHORA) < AHORA - dt.timedelta(days=3)]
    if viejas:
        p("aviso", "Cazador", f"{len(viejas)} productos de MercadoLibre llevan más de 3 días con el precio en duda",
          "abrir las dos fichas y anotar `ml_caza.py piso … --igual si|no` (son 2 páginas por producto)")
    if vacias >= 6:
        p("aviso", "Cazador", f"{vacias} búsquedas seguidas sin candidatos", "cambiar de método (tiendas seguidas, pistas, otra categoría)")
if reg:
    h = horas_desde(fecha(reg[-1].get("fin") or reg[-1].get("inicio")))
    if h and h > 10:
        p("grave", "Turno (nube)", f"último turno hace {h:.0f} h (debería ser cada 4 h)", "revisar la rutina en claude.ai/code/routines")
    fallas = [x for t in reg[-6:] for x in t.get("fallas", [])]
    if len(fallas) >= 4:
        p("aviso", "Turno (nube)", f"{len(fallas)} tropiezos en los últimos 6 turnos", "mirar registro.json → fallas")

# 8. Tiendas seguidas
ts = caza.get("tiendas_seguidas", [])
sin_rev = [t for t in ts if not t.get("revisada")]
viejas = [t for t in ts if t.get("revisada") and (horas_desde(fecha(t["revisada"])) or 0) > 24 * 10]
if ts and len(sin_rev) == len(ts) and rondas and rondas[-1].get("fecha", "") > "2026-12-17":
    p("aviso", "Cazador", "ninguna tienda seguida revisada todavía", "paso 3c de cazar.md")
if viejas:
    p("aviso", "Cazador", f"{len(viejas)} tiendas seguidas sin revisar hace más de 10 días", "paso 3c")

graves = sum(1 for x in problemas if x["nivel"] == "grave")
salud = {
    "fecha": AHORA.strftime("%Y-%m-%dT%H:%M:%SZ"),
    "estado": "mal" if graves else ("ojo" if problemas else "bien"),
    "graves": graves,
    "avisos": len(problemas) - graves,
    "problemas": problemas,
    "conteo": {
        "candidatos": len(cand),
        "ganadores": len(gan),
        "en_busca_proveedor": sum(1 for g in gan if g.get("estado") == "busca_proveedor"),
        "fichas_listas": sum(1 for f in fichas if f.get("veredicto") == "LISTO"),
        "tiendas_seguidas": len(ts),
        "tiendas_revisadas": len(ts) - len(sin_rev),
        "senales_espia": sum(1 for r in glob.glob(D("espia", "*.json")) for s in json.load(open(r, encoding="utf-8")).get("ultimas_senales", []) if s.get("senal") == "ESTABLE" and not s.get("prohibido")),
        "en_espera": sum(1 for e in espera if e.get("estado") == "esperando"),
        "packs_probados": len(packs),
        "packs_que_pasan": sum(1 for x in packs if x.get("pasa")),
        "pistas_pendientes": sum(1 for pi in pistas if pi.get("estado", "pendiente") == "pendiente"),
    },
}

if "--no-guardar" not in sys.argv:
    with open(D("salud.json"), "w", encoding="utf-8") as f:
        json.dump(salud, f, ensure_ascii=False, indent=1)
        f.write("\n")

print(f"Salud: {salud['estado'].upper()} ({graves} graves, {salud['avisos']} avisos)")
for x in problemas:
    print(f"- [{x['nivel']}] {x['quien']}: {x['que']}" + (f" → {x['arreglo']}" if x["arreglo"] else ""))
