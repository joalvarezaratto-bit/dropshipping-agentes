#!/usr/bin/env python3
"""Banco de búsquedas del Cazador (2026-12-17).

En vez de improvisar frases, el Cazador recorre una lista fija de productos
(por categoría) en cada país, empezando por los que hace más tiempo no busca,
y anota cuántas tiendas distintas los anuncian. Con eso sale el MAPA:
productos con muchas tiendas afuera (MX/CO/PE/EC/ES) y pocas en Chile =
oportunidad que todavía no llega (o llega recién) a Chile.

Uso:
  python3 herramientas/banco.py siguiente CL 4        → 4 búsquedas que tocan en Chile
  python3 herramientas/banco.py anotar "inflador de neumáticos" CL 7 [30d=3]
        (7 tiendas distintas anunciando; 30d=3: cuántas llevan 30+ días)
  python3 herramientas/banco.py mapa                  → oportunidades afuera > Chile
  python3 herramientas/banco.py agregar auto "gata hidráulica"
"""
import json, os, sys, datetime as dt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(RAIZ, "datos", "banco_busquedas.json")
HOY = dt.date.today().isoformat()
PAISES = ["CL", "MX", "CO", "PE", "EC", "ES"]

SEMILLA = {
    "auto": ["inflador de neumáticos", "aspiradora para auto", "cámara de retroceso", "partidor de batería", "cargador reparador de baterías",
             "pulidora para auto", "removedor de rayones", "organizador de maletero", "soporte celular auto", "adaptador carplay inalámbrico",
             "chupón sacar abolladuras", "compresor de aire portátil"],
    "herramientas": ["taladro inalámbrico", "atornillador eléctrico", "máscara de soldar automática", "pistola de calor", "esmeril angular inalámbrico",
                     "sierra caladora", "kit de herramientas", "pistola de silicona eléctrica", "medidor láser", "nivel láser", "soldadora inverter",
                     "hidrolavadora inalámbrica", "motosierra inalámbrica", "sopladora inalámbrica"],
    "hogar": ["malla mosquitera magnética", "cortina antimosquitos", "clóset armable", "organizador de zapatos", "aspiradora robot",
              "trapeador giratorio", "selladora de bolsas", "dispensador de jabón automático", "repisa sin perforar", "lámpara solar exterior",
              "luz solar con sensor", "cámara de seguridad wifi", "timbre con cámara", "purificador de aire", "deshumidificador"],
    "cocina": ["freidora de aire", "olla acero inoxidable", "set de cuchillos", "picadora eléctrica", "mini procesador", "sartén antiadherente",
               "organizador de especias", "dispensador de agua eléctrico", "selladora al vacío", "molinillo eléctrico"],
    "tecnologia": ["proyector portátil", "parlante bluetooth", "audífonos conducción ósea", "reloj inteligente", "cámara deportiva",
                   "estabilizador para celular", "anillo de luz", "micrófono inalámbrico", "power bank", "lámpara de escritorio led"],
    "personal": ["afeitadora eléctrica", "cortapelo inalámbrico", "depiladora eléctrica", "secador de pelo", "plancha de pelo",
                 "masajeador de pies", "pistola masajeadora", "cepillo eléctrico limpieza"],
    "mascotas": ["bebedero para mascotas", "cortapelo para mascotas", "cepillo quitapelo", "comedero automático", "cama para perro",
                 "rastreador gps mascota"],
    "deporte": ["rueda abdominal", "bandas elásticas", "máquina de abdominales", "banco de pesas plegable", "bicicleta estática plegable",
                "colchoneta yoga", "barra de dominadas"],
    "regalo": ["set de regalo hombre", "caja de regalo rosa eterna", "lámpara luna 3d", "reloj táctico", "billetera inteligente",
               "set de herramientas regalo"],
}


def cargar():
    if os.path.exists(RUTA):
        return json.load(open(RUTA, encoding="utf-8"))
    b = {"nota": "Banco del Cazador: cada búsqueda por país con su última fecha y cuántas tiendas distintas la anuncian. Lo maneja herramientas/banco.py.",
         "terminos": []}
    for cat, ts in SEMILLA.items():
        for t in ts:
            b["terminos"].append({"t": t, "cat": cat, "paises": {}})
    return b


def guardar(b):
    b["actualizado"] = HOY
    with open(RUTA, "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=1)
        f.write("\n")


def buscar(b, t):
    for x in b["terminos"]:
        if x["t"].lower() == t.lower():
            return x
    return None


if __name__ == "__main__":
    a = sys.argv[1:]
    b = cargar()
    if not a or a[0] == "siguiente":
        pais = (a[1] if len(a) > 1 else "CL").upper()
        n = int(a[2]) if len(a) > 2 else 4
        orden = sorted(b["terminos"], key=lambda x: (x["paises"].get(pais, {}).get("fecha", ""), x["cat"]))
        # una por categoría para variar, después el resto
        vistas, salida = set(), []
        for x in orden:
            if x["cat"] not in vistas:
                salida.append(x); vistas.add(x["cat"])
            if len(salida) == n:
                break
        for x in salida:
            ult = x["paises"].get(pais, {}).get("fecha", "nunca")
            print(f"{x['t']}  ({x['cat']}, última vez en {pais}: {ult})")
        guardar(b)
    elif a[0] == "anotar":
        t, pais, n = a[1], a[2].upper(), int(a[3])
        x = buscar(b, t)
        if not x:
            x = {"t": t, "cat": "nuevo", "paises": {}}
            b["terminos"].append(x)
        reg = {"fecha": HOY, "tiendas": n}
        for extra in a[4:]:
            if extra.startswith("30d="):
                reg["con_30_dias"] = int(extra[4:])
        x["paises"][pais] = reg
        guardar(b)
        print(f"anotado: {t} {pais} = {n} tiendas")
    elif a[0] == "agregar":
        cat, t = a[1], a[2]
        if not buscar(b, t):
            b["terminos"].append({"t": t, "cat": cat, "paises": {}})
        guardar(b)
        print(f"agregado: {t} ({cat})")
    elif a[0] == "mapa":
        filas = []
        for x in b["terminos"]:
            ps = x["paises"]
            afuera = max((v.get("tiendas", 0) for k, v in ps.items() if k != "CL"), default=0)
            cl = ps.get("CL", {}).get("tiendas")
            if afuera >= 4 and cl is not None and cl <= afuera / 3:
                filas.append((afuera - cl, x["t"], afuera, cl))
            elif afuera >= 4 and cl is None:
                filas.append((afuera, x["t"] + "  (falta buscarlo en CL)", afuera, "?"))
        if not filas:
            print("Todavía sin oportunidades: faltan búsquedas anotadas en varios países.")
        for _, t, af, cl in sorted(filas, reverse=True):
            print(f"{t}: afuera {af} tiendas · Chile {cl}")
    else:
        print(__doc__)
