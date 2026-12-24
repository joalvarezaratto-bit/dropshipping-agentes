#!/usr/bin/env python3
"""Filtro de MercadoLibre (desde 2026-12-22, aprobado por el dueño).

El Cazador mira MercadoLibre Chile ANTES de buscar costos o anotar un candidato. Casi todos los
productos se caían al final porque el mismo modelo estaba mucho más barato ahí.

  python3 herramientas/filtro_ml.py buscar "cargador batería"     → ¿ya se revisó? (vale 30 días)
  python3 herramientas/filtro_ml.py revisar "<nombre>" --nuestro 54990 [--unidades 2] \
        --ml "si|35798|2|https://..."  --ml "parecido|28791|1|https://..."
        (cada --ml = mismo modelo si/parecido | precio total CON impuestos si los muestra | unidades que trae | link)
  python3 herramientas/filtro_ml.py revisar "<nombre>" --nuestro 54990 --no_hay "https://listado.mercadolibre.cl/..."
  python3 herramientas/filtro_ml.py revisar "<nombre>" --nuestro 54990 --bloqueado "captcha"
  Cuenta 1 página de MercadoLibre por revisión (tope diario, ml_caza.py cupo). Si abriste más (la búsqueda y 2 fichas): --paginas 3.

Excepción "tienda comprobada" (dueño, 2026-12-22): agrega
        --tienda "Bizoni|69990|1|2026-08-17|28|https://..."
        (nombre | precio | unidades que trae | anuncio activo más antiguo DE ESE PRODUCTO | anuncios activos DE ESE PRODUCTO | link)
  Si esa tienda chilena vende lo mismo o algo parecido a nuestro precio o más, con 60+ días de anuncios y 5+ activos,
  un NO pasa a RIESGO con "excepcion". No aprueba nada: solo deja que el producto se estudie.

Compara por unidad. Resultado:
  NO            el MISMO modelo está más barato y a ese precio quedamos bajo $45.000 → no se anota
  AJUSTAR       el mismo modelo está más barato, pero igualándolo seguimos en rango → rehacer la cuenta a ese precio
  RIESGO        solo hay PARECIDOS más baratos → se puede anotar, con alerta (la regla del dueño es "mismo modelo")
  OK            nadie más barato
  SIN_REVISAR   MercadoLibre no abrió → se puede anotar con alerta; lo revisa el Buscador
Guarda en datos/filtro_ml.json.
"""
import argparse, datetime as dt, json, os, sys

ARCH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datos", "filtro_ml.json")
MIN = 45000
TIENDA_DIAS, TIENDA_ANUNCIOS = 60, 5
HOY = dt.date.today()


def cargar():
    if os.path.exists(ARCH):
        with open(ARCH, encoding="utf-8") as f:
            return json.load(f)
    return {"nota": "Revisión de MercadoLibre antes de anotar candidatos (filtro_ml.py).", "revisados": []}


def leer_ml(s):
    x = s.split("|", 3)
    if len(x) != 4 or x[0] not in ("si", "parecido") or not x[1].isdigit() or not x[2].isdigit() \
            or int(x[1]) <= 0 or int(x[2]) < 1 or not x[3].startswith("http"):
        sys.exit(f'--ml mal escrito: "{s}". Va "si|35798|2|https://..." (precio sin puntos)')
    return {"mismo_modelo": x[0], "precio": int(x[1]), "unidades": int(x[2]), "url": x[3]}


def evaluar(nuestro, unidades, ml):
    """Devuelve (resultado, precio máximo nuestro sin quedar sobre el rival, rival que manda)."""
    def equivalente(m):
        return round(m["precio"] / m["unidades"] * unidades)
    baratos = sorted((m for m in ml if equivalente(m) < nuestro), key=equivalente)
    iguales = [m for m in baratos if m["mismo_modelo"] == "si"]
    if iguales:
        tope = equivalente(iguales[0])
        return ("AJUSTAR" if tope >= MIN else "NO"), tope, iguales[0]
    if baratos:
        return "RIESGO", equivalente(baratos[0]), baratos[0]
    return "OK", None, None


def leer_tienda(s):
    x = s.split("|", 5)
    try:
        t = {"tienda": x[0].strip(), "precio": int(x[1]), "unidades": int(x[2]), "desde": dt.date.fromisoformat(x[3]).isoformat(),
             "anuncios": int(x[4]), "url": x[5]}
        assert t["tienda"] and t["precio"] > 0 and t["unidades"] > 0 and t["url"].startswith("http")
    except (IndexError, ValueError, AssertionError):
        sys.exit(f'--tienda mal escrito: "{s}". Va "Bizoni|69990|1|2026-08-17|28|https://..."')
    return t


def comprobada(t, nuestro, unidades, hoy=None):
    """Lista de lo que le falta a la tienda para valer como excepción (vacía = vale)."""
    falta = []
    if t["precio"] / t["unidades"] * unidades < nuestro:
        falta.append("vende más barato que nosotros")
    if ((hoy or HOY) - dt.date.fromisoformat(t["desde"])).days < TIENDA_DIAS:
        falta.append(f"menos de {TIENDA_DIAS} días de anuncios")
    if t["anuncios"] < TIENDA_ANUNCIOS:
        falta.append(f"menos de {TIENDA_ANUNCIOS} anuncios activos")
    return falta


def revisar(a):
    if bool(a.ml) + bool(a.no_hay) + bool(a.bloqueado) != 1:
        sys.exit("usa --ml (uno o más), --no_hay o --bloqueado")
    ml = [leer_ml(s) for s in a.ml or []]
    res, tope, rival = ("SIN_REVISAR", None, None) if a.bloqueado else evaluar(a.nuestro, a.unidades, ml)
    r = {"nombre": a.nombre, "fecha": HOY.isoformat(), "nuestro_precio": a.nuestro, "unidades": a.unidades,
         "resultado": res, "rival_equivalente_clp": tope, "rival": rival, "ml": ml}
    tiendas = [leer_tienda(s) for s in a.tienda or []]
    for t in tiendas:
        t["falta"] = comprobada(t, a.nuestro, a.unidades)
    if tiendas:
        r["tiendas"] = tiendas
    vale = [t for t in tiendas if not t["falta"]]
    if res == "NO" and vale:
        r["resultado"], r["excepcion"] = "RIESGO", f"tienda comprobada: {vale[0]['tienda']}"
    if a.no_hay:
        r["no_hay"] = a.no_hay
    if a.bloqueado:
        r["bloqueado"] = a.bloqueado
    d = cargar()
    d["revisados"] = [x for x in d["revisados"] if x["nombre"].lower() != a.nombre.lower()] + [r]
    try:                               # tope diario de páginas de MercadoLibre, compartido (ml_caza.py cupo)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import ml_caza
        # sin cupo no se abrió nada (0); si se abrieron varias páginas (la búsqueda + fichas), se dice con --paginas
        motivo = (a.bloqueado or "").lower()
        nada = any(x in motivo for x in ("cupo", "pausa"))          # no se abrió MercadoLibre: no cuenta páginas ni es una verificación nueva
        n = a.paginas if a.paginas is not None else 0 if nada else 1
        ml_caza.contar("busquedas", n)
        if motivo and not nada and any(x in motivo for x in ("captcha", "verific", "inusual", "robot", "iniciar sesi", "login")):
            print(ml_caza.texto_pausa(ml_caza.bloquear(a.bloqueado)))     # pausa para todos los agentes (ml_caza.py: PAUSA_HORAS)
    except Exception:
        pass
    with open(ARCH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps(r, ensure_ascii=False, indent=1))


def buscar(a):
    palabras = a.texto.lower().split()
    n = 0
    for x in cargar()["revisados"]:
        if all(p in x["nombre"].lower() for p in palabras):
            dias = (HOY - dt.date.fromisoformat(x["fecha"])).days
            vale = "vigente" if dias <= 30 and x["resultado"] != "SIN_REVISAR" else "revisar de nuevo"
            if x["resultado"] == "NO" and not x.get("tiendas"):
                vale += "; sin tienda comprobada: si encontraste una, vuelve a revisarlo con --tienda"
            print(f"{x['resultado']} ({vale}, {x['fecha']}) {x['nombre']}: nosotros ${x['nuestro_precio']} x{x['unidades']}, rival equivalente ${x['rival_equivalente_clp']}")
            n += 1
    if not n:
        print("sin revisar")
    try:                               # con MercadoLibre en pausa no se abre la búsqueda: se anota --bloqueado "pausa"
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import ml_caza
        pausa = ml_caza.freno()[0]
        if pausa:
            print(ml_caza.texto_pausa(pausa) + ' Lo que no esté "vigente" se anota con --bloqueado "pausa" y queda SIN_REVISAR.')
    except Exception:
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("revisar")
    r.add_argument("nombre")
    r.add_argument("--nuestro", type=int, required=True, help="nuestro precio de venta total")
    r.add_argument("--unidades", type=int, default=1, help="unidades que lleva nuestro pack")
    r.add_argument("--ml", action="append")
    r.add_argument("--tienda", action="append", help="tienda chilena que ya lo vende caro (excepción del dueño)")
    r.add_argument("--no_hay", help="link de la búsqueda donde no salió nada parecido")
    r.add_argument("--bloqueado", help="por qué no se pudo leer")
    r.add_argument("--paginas", type=int, help="páginas de MercadoLibre abiertas para esta revisión (si no se dice: 1; con --bloqueado \"sin cupo\": 0)")
    b = sp.add_parser("buscar")
    b.add_argument("texto")
    a = ap.parse_args()
    if a.cmd == "revisar" and a.unidades < 1:
        sys.exit("--unidades debe ser 1 o más")
    {"revisar": revisar, "buscar": buscar}[a.cmd](a)
