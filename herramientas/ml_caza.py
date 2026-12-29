#!/usr/bin/env python3
"""Cacería desde MercadoLibre (canal principal desde 2026-12-23, pedido del dueño).

Parte de lo que YA se vende en MercadoLibre y busca quién lo vende más barato AFUERA de MercadoLibre
(mayoristas de Chile y Dropi al instante; AliExpress y Alibaba los mira el Cazador) para publicarlo mejor presentado.

  python3 herramientas/ml_caza.py arbol                → (una vez al mes) categorías de MercadoLibre desde su API pública oficial
  python3 herramientas/ml_caza.py arbol --hondas       → solo las ramas de repuestos y accesorios de electrodomésticos chicos (niveles 4 a 6)
  python3 herramientas/ml_caza.py primero [<id> "<motivo con el dato>" | <id> --quitar]
                                                       → categorías que se leen antes que el resto (3 de cada 4 páginas de la ronda); sin
                                                         argumentos las lista. La marca se borra sola cuando la categoría se lee.
  python3 herramientas/ml_caza.py siguiente 8          → las páginas de "más vendidos" que tocan (máximo 10 por ronda)
  python3 herramientas/ml_caza.py anotar <<'FIN'       → pega lo que devolvió ml_top.js en esas páginas
  python3 herramientas/ml_caza.py cruzar               → busca cada más vendido en los catálogos guardados de mayoristas y Dropi
  python3 herramientas/ml_caza.py abiertos [-n 15]     → pistas por revisar: producto, hasta cuánto puede costar y quién lo tendría
  python3 herramientas/ml_caza.py pista <id> <n|todas> igual|distinto "<qué se vio>"   → después de abrir la foto y la ficha del proveedor n.
                                                         "distinto" bota la PISTA, no el producto: el producto sigue su camino.
  python3 herramientas/ml_caza.py piso <id> "<línea de ml_rapido.js>" "<link de la búsqueda>" --igual si|mejor|duda|no --nota "<qué se comparó>"
                                                       → el MISMO producto más barato que ya vende 100+ (mismas piezas, medida y material): ese es
                                                         nuestro precio. Queda anotado con cuál aviso se comparó. --igual mejor: no es el mismo pero
                                                         es más grande o trae más y cuesta menos (nadie paga más por menos): también manda el precio.
                                                         --igual no: ese aviso era otra cosa, más chica o más simple (se anota y no cambia el precio).
                                                         Sin --igual es "duda": no cierra nada hasta abrir las fichas.
                                                         Con --igual si o mejor, si a ese precio ningún proveedor sirve, cierra sola o deja "para buscar afuera".
  python3 herramientas/ml_caza.py reabrir <id> "<por qué>" [--sin_piso | --duda]   → reabre un cerrado que se comparó mal
  python3 herramientas/ml_caza.py fuera [-n 8]          → lo que el filtro de palabras dejó fuera sin mirarlo, con la palabra que lo botó
  python3 herramientas/ml_caza.py afuera [-n 5]        → lo que hay que mirar en AliExpress / Alibaba: lo que tiene piso y ningún proveedor de Chile da,
                                                         y lo muy vendido que todavía no tiene piso (mirar afuera no gasta páginas de MercadoLibre)
  python3 herramientas/ml_caza.py costo <id> <pesos por unidad, puesto en Chile con IVA> "<link>" --nota "<piezas, medida y material del de afuera>"
                                                       → anota lo que cuesta traer el mismo producto. Sirve con o sin piso: si ni al precio del más
                                                         vendido da, lo cierra sin gastar una búsqueda; si da, lo deja primero en la fila del piso.
                                                         Con --estrellas 4.8 --resenas 159 --vendidos 1000 --quejas "<la queja que más se repite en 1 a 3
                                                         estrellas>" queda anotada la calidad del aviso de afuera (sin eso no va a la mira).
                                                         Con --parecido es un VISTAZO: lo más parecido que trae lo mismo o menos (de eso, el más barato). Si ni ese
                                                         da (1,3 veces el costo máximo o más) lo cierra; si no, lo deja para mirarlo a fondo.
  python3 herramientas/ml_caza.py cerrar <id> "M-007" | "nada: <por qué>" [--costo <lo que cuesta afuera, puesto en Chile>]
  python3 herramientas/ml_caza.py mapa                 → lo medido por categoría: calientes, tibias, con pocos datos y frías (las frías descansan 60 días)
  python3 herramientas/ml_caza.py criterios            → con qué eligen hoy los cazadores (precio y ventas mínimas, orden de la fila, calidad)
  python3 herramientas/ml_caza.py resumen
  python3 herramientas/ml_caza.py cupo                 → cuántas páginas de MercadoLibre quedan hoy (tope diario entre todos los agentes)
  python3 herramientas/ml_caza.py conto busquedas 6    → anota páginas de MercadoLibre abiertas sin pasar por una herramienta (reseñas, precios sueltos)

Estados: visto (guardado) → pista (hay proveedor guardado bajo el costo máximo) → afuera (falta mirar AliExpress/Alibaba) → cerrado ("M-00N" o "nada: …").
         duda = tiene piso pero no se sabe si ese aviso es el mismo producto: hay que abrir las dos fichas antes de cerrar.
OJO con el precio de la lista de más vendidos: es el del vendedor que hoy gana la ficha, no el más barato. Nuestro precio es el PISO:
el MISMO producto más barato que ya vendió 100 o más. Sin piso no se hace ninguna cuenta.
Mismo producto = mismas piezas, misma medida y mismo material. El 2026-12-23 se revisaron los 28 pisos del primer día y 5 estaban
comparados con otra cosa (8 bolsas contra 15, poliéster contra ecocuero, bandas planas contra un set de tubos, 1 matriz contra 3,
una máscara con guantes contra la máscara sola). Por eso el piso se guarda con el aviso rival y con lo que se comparó.

La cuenta es la de formula_ml.py (comisión de la categoría, envío por peso, publicidad, devoluciones, IVA).
El cruce con proveedores es por palabras del nombre: da PISTAS, no pruebas. Antes de anotar nada se abre la foto del proveedor
y la ficha de MercadoLibre, y se comparan material, medidas y qué trae (manuales/detalles_que_deciden.md).
MercadoLibre se mira como una persona: pocas páginas por ronda, sin descargas masivas, y si pide captcha o verificación se deja.
La herramienta lleva la cuenta de las páginas abiertas cada día (TOPE_DIA) y deja de entregar categorías cuando se llega al tope.
Pausa (2026-12-24): si MercadoLibre pide verificación, captcha o dice "actividad inusual", nadie la resuelve: se corre
`bloqueo "<qué salió>"` y desde ese momento ninguna herramienta entrega MercadoLibre a ningún agente por 24 horas (72 si se repite
dentro de la semana siguiente). Terminada la pausa, por 7 días el tope es la mitad. `cupo` dice si hay pausa.
Esa cuenta vive en datos/local/ml_uso.json (solo en este computador): así el Analista y el Buscador pueden sumar sus páginas con
`conto` sin tocar los archivos que van a GitHub (antes ensuciaban ml_caza.json y a los demás agentes les fallaba el `git pull`).
Repuestos (2026-12-23): las ramas "Repuestos y Accesorios" de electrodomésticos chicos sí se leen (SI_CAT); el resto de los repuestos
(autos, motos, celulares, línea blanca) sigue vetado. Un producto de esas ramas queda con "rep": true: ahí la marca del título nombra
el aparato ("filtro para Dyson V8") y no bota el producto, salvo que diga que es el original. Mismo producto = mismos modelos
compatibles + mismas piezas + mismo material.
Criterios (2026-12-24, pedido del dueño): lo medido manda a quién se mira. Cada producto con su costo anotado queda a "N veces el costo
máximo" (1 o menos pasa). Una categoría con 3 medidos y todos a más de 2 veces es FRÍA: descansa 60 días y sus otros productos duermen.
Si uno queda a 1,5 veces o menos, su categoría es TIBIA (o CALIENTE si pasa con el piso confirmado) y sus vecinas se leen antes.
La fila de "mirar afuera" parte por uno de cada categoría sin medir. Se guarda desde $7.990 y se mira afuera desde 500 vendidos.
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
# Pausa de MercadoLibre. El 2026-12-24 a las 00:34 pidió verificación en la primera búsqueda del día, después de un día con 23 páginas y
# 42 búsquedas. Los agentes no resuelven verificaciones; "dejarlo por hoy" dependía de que cada agente se acordara y las herramientas
# seguían entregando direcciones. Ahora la pausa vive en el contador local y la respetan todas las herramientas.
PAUSA_HORAS = 24            # horas sin abrir MercadoLibre después de una verificación
PAUSA_REPITE = 72           # si vuelve a pedirla durante la semana lenta, la pausa dura 3 días
LENTO_DIAS = 7              # los 7 días que siguen a una pausa se abre la mitad: 10 páginas de más vendidos y 20 búsquedas
NICHO = (3000, 150000)      # avisos que tiene una categoría "nicho": con venta, pero sin los miles de vendedores de las grandes
MIN_TECHO_AFUERA = 2000     # bajo esto ni AliExpress alcanza. Era $3.000; el 2026-12-24 bajó a $2.000: comprando 10 unidades (pedido sobre
                            # $9.000, envío gratis) lo más chico llega a unos $1.200–1.500 por unidad con IVA, y la cuenta ya acepta $2.000 por venta
# ── Parámetros con que los cazadores ELIGEN (revisados el 2026-12-24, pedido del dueño: "necesito mejorar los parámetros con los cuales
# estás eligiendo los productos, sobre todo lo de los cazadores"). Ninguno es una regla de plata del dueño: esas viven en formula_ml.py
# (20%, $2.000 por venta, costo ≤ 40%, compra ≤ $75.000, tope $60.000) y aquí no se tocan. Lo medido hasta el 2026-12-23: 19 más vendidos
# de las 22 categorías más grandes con su costo (de afuera o de un proveedor revisado) cuestan entre 2,0 y 9,2 veces lo que la cuenta
# aguanta; ninguno quedó ni cerca. Por eso cambia A QUIÉN se mira y EN QUÉ ORDEN, no la vara.
PRECIO_MIN = 7990           # precio de lista mínimo para guardar un más vendido. Era $9.990, de cuando el mínimo por venta era $3.000 ("bajo
                            # $9.990 la cuenta no alcanza a dejar $3.000"); con $2.000, a $7.990 todavía puede costar ~$2.000 (MIN_TECHO_AFUERA)
                            # y a $6.990 solo ~$1.500. Con $9.990 se botaba sin mirar el 44% de lo más vendido (193 de 440 leídos).
VENTAS_AFUERA = 500         # ventas mínimas del más vendido para mirarlo afuera. Era 1.000: en las categorías chicas y de repuestos (las que se
                            # leen primero desde el 2026-12-23) lo más vendido rara vez llega a 1.000 y quedaba guardado sin que nadie lo mirara.
                            # Bajo 500 la compra de prueba (10 unidades) tardaría meses en venderse (estimado, no medido).
VENTAS_TOPE = 1000          # sobre esto, vender más NO adelanta en la fila: lo más vendido es lo que más vendedores copian
CERCA, LEJOS = 1.5, 2.0     # veces que cuesta lo que la cuenta aguanta: hasta 1,5 quedó CERCA (vale insistir en su rama); sobre 2, LEJOS
FRIA_CON = 3                # con 3 medidos y el mejor LEJOS, la categoría es FRÍA: descansa FRIA_DIAS y sus otros productos no gastan búsquedas
FRIA_DIAS = 60              # lo medido vale 60 días: después la categoría se vuelve a leer y a medir
HOLGURA_PARECIDO = 1.3      # un vistazo (`costo --parecido`) cierra solo si el parecido más barato cuesta más de 1,3 veces el costo máximo
VISTAZOS = 8                # vistazos afuera por ronda (antes: 3 productos por ronda, todos a fondo)
GRANDES_CADA = 8            # 1 de cada 8 páginas de más vendidos va a una categoría grande (antes 1 de cada 4). En las 22 más grandes se
                            # midieron 26 productos: 25 lejos (el mejor, a 1,9 veces) y 1 abierto; con 20 páginas al día rinden más las chicas.
                            # No se dejan en cero: lo masivo se sigue muestreando por si cambia.
CALIDAD_AFUERA = {"estrellas": 4.5, "resenas": 30, "vendidos": 100}   # el aviso de afuera que se anota como costo: nota, reseñas y vendidos mínimos
PISO_TIPICO = 0.6           # el mismo producto más barato suele estar al 60% del precio del más vendido (mediana de 12 comparaciones confirmadas, 2026-12-23)
# ¿El aviso barato sirve para poner nuestro precio? si = mismas piezas, medida y material · mejor = más grande o más completo y aun así más barato
# (también manda el precio) · duda = no se pudo ver · no = es otra cosa (más chico, menos piezas, material más barato)
IGUALES = ("si", "mejor", "duda", "no")
BOTADAS = {"medida": 0}     # pistas de proveedor que no entraron porque su nombre o su descripción dicen otra medida
USO = os.path.join(RAIZ, "datos", "local", "ml_uso.json")   # contador de páginas del día: solo en este computador, no va a GitHub
RAICES = {"MLC1574": "Hogar y Muebles", "MLC178483": "Herramientas", "MLC1747": "Accesorios para Vehículos", "MLC1276": "Deportes y Fitness",
          "MLC1071": "Mascotas", "MLC1384": "Bebés", "MLC1132": "Juegos y Juguetes", "MLC1000": "Electrónica, Audio y Video",
          "MLC1648": "Computación", "MLC1051": "Celulares y Telefonía", "MLC1039": "Cámaras y Accesorios", "MLC5726": "Electrodomésticos",
          "MLC1500": "Construcción", "MLC1499": "Industrias y Oficinas", "MLC1368": "Arte, Librería y Cordonería",
          "MLC1246": "Belleza y Cuidado Personal", "MLC435280": "Souvenirs, Cotillón y Fiestas", "MLC1182": "Instrumentos Musicales"}
# Categorías que no se miran: prohibidas por regla del dueño, con tallas, de marca o que no caben en una caja chica.
NO_CAT = re.compile(r"(?<!contenedores de )aliment|comida|bebida|golosina|snack|suplement|farmacia|\bm[ée]dic[oa]s?\b|medicament|salud|"
                    r"cuidado de la piel|cuidado del cabello|perfume|maquillaje|"
                    r"higiene|vestuario|\bropa\b(?<!de ropa)(?<!para ropa)|calzado|zapatilla|lubricante|\baceites?\b|neum[áa]ticos\b|llanta|repuesto|"
                    r"servicio|gift card|software|videojuego|"
                    r"consola|celulares y smartphones|notebook|televisor|tablet|pc de escritorio|criptomoneda|adultos|fumador|\barmas\b|\bcaza$|"
                    r"cuchillos|navajas|rifles|ballestas|motos y cuatrimotos > cascos|ox[ií]geno|"
                    r"mascotas > (?:perros|gatos)$|"      # esas dos listas generales son casi pura comida, arena y remedios; sus subrubros se leen aparte

                    r"tiro deportivo|paintball|animales|caballos|\bpeces\b|\baves\b|reptiles|insectos|roedores|conejos|\bmotos$|refrigeraci|lavado|climatizaci|"
                    r"hornos y cocinas|camas, colchones|muebles para|aberturas|materiales de obra|maquinaria|gnc|n[áa]utic|l[ií]nea pesada|"
                    r"tratamientos de belleza|depilaci|esoterismo|tatuaje|disfraces|instalaciones|suscripci|coberturas|componentes de pc|"
                    r"impresi[óo]n|monitores|drones|instrumentos de (?:cuerda|viento|percusi)|teclados y pianos|bater[ií]as y percusi|"
                    # nichos que no sirven (2026-12-23): tallas, químicos, pirotecnia, seguridad de bebés, bultos grandes, marcas
                    r"indumentaria|trajes de ba|productos de limpieza|productos de lavander|control de plagas|(?<!porta )esmaltes|u[ñn]as acr|tratamientos|"
                    r"shampoo|\bceras\b|desengrasantes|anticorrosivos|limpia radiadores|limpiadores de cuero|selladores|post afeitar|bengalas|"
                    r"cervecer|tratamiento de la carne|cartas coleccionables|merchandising|> pinturas$|anilinas|generadores|motobombas|"
                    r"motosierras|cortadoras de pasto|desbrozadoras|muebles de terraza|camas el[áa]sticas|kayaks|> bicicletas$|tablas de stand|"
                    r"m[áa]quinas cardiovasculares|m[áa]quinas de musculaci|sanitarios|tanques|escaleras|carretillas|mesas, sillas|"
                    r"contra incendios|ganz[úu]as|protecci[óo]n y defensa|chupetes|mordedores|sillas y alzadores|coches de beb|cunas y mois|"
                    r"\bandadores|purificadores de agua|mesa de dulces|> motores$", re.I)
# Ramas con "repuesto" en el nombre que SÍ se miran (2026-12-23). La palabra está vetada por los repuestos de autos, motos y celulares (van
# por modelo exacto, pesan o los devuelven mucho). Los consumibles de electrodomésticos chicos son otra cosa: filtros, cepillos y bolsas de
# aspiradora, piezas de cafetera, freidora y licuadora son livianos y se recompran todo el año. Medido el 2026-12-23: 17 "más vendidos"
# de categorías grandes costaban en AliExpress entre 0,56 y 3,3 veces su precio de MercadoLibre (mediana 1,1; la cuenta aguanta 0,3 a
# 0,4), y un kit de filtros Dyson V7/V8 salió $4.864 puesto en Chile comprando 10, contra $13.500 a $17.700 vistos en MercadoLibre
# (esos precios son de un buscador web, sin fecha: falta confirmarlos con el piso).
SI_CAT = re.compile(r"peque[ñn]os electrodom[ée]sticos > para (?:hogar|cocina) > repuestos y accesorios", re.I)
# Subrubros cuyos repuestos están más abajo que el nivel 3 del árbol: `arbol` baja por ahí hasta el nivel NIVEL_HONDO.
RAMAS_HONDAS = re.compile(r"peque[ñn]os electrodom[ée]sticos > para (?:hogar|cocina)$", re.I)
NIVEL_HONDO = 6
ORIGINAL = re.compile(r"\b(?:original(?:es)?|genuin[oa]s?|oficial(?:es)?|leg[ií]tim[oa]s?)\b", re.I)


def vetada(n):
    """¿La categoría queda fuera? Una rama de SI_CAT se salva del veto de la palabra "repuesto"; los demás vetos siguen valiendo."""
    if SI_CAT.search(n or ""):
        n = re.sub(r"repuesto", "", n, flags=re.I)
    return bool(NO_CAT.search(n or ""))
# Corregido el 2026-12-23: iban sin borde de palabra y dejaban fuera categorías buenas ("Herramientas de Medición" por "médic",
# "Controles Remotos" por "motos", "Llaves" por "aves", "Alarmas" por "armas", "Camping, Caza y Pesca" entero, "Cocción y Horneado").
MARCAS = re.compile(r"\b(dewalt|ingco|bosch|black ?\+? ?(and|&)? ?decker|makita|einhell|stanley|milwaukee|philips|oster|xiaomi|redmi|samsung|apple|sony|"
                    r"jbl|logitech|catit|nike|adidas|lego|tefal|tramontina|braun|oral-b|ninja|dyson|roborock|dreame|irobot|roomba|ecovacs|eufy|bissell|hoover|electrolux|"
                    r"de ?'?longhi|nutribullet|kitchenaid|moulinex|bialetti|cosori|instant ?pot|fantuzzi|ilko|marmicoc|singer|janome|midea|karcher|k[aä]rcher|siegen|thomas|ursus|mademsa|sindelen|"
                    r"somela|anker|soundcore|master-?g|blik|redragon|onikuma|baofeng|starlink|motorola|huawei|lenovo|(?<!\d )hp|epson|canon|nikon|gopro|"
                    r"mattel|hasbro|barbie|hot wheels|fisher|playmobil|nerf|funko|disney|marvel|pokemon|stitch|labubu|bubba|infanti|chicco|"
                    r"raid|ariel|omo|abolengo|favorita|virginia|clorox|cif|lysoform|poett|glade|"
                    r"bic|faber|pilot|artel|truper|bauker|ubermann|redline|wurth|karson|irwin|skil|dremel|uyustools|tolsen|"
                    r"wahl|babyliss|remington|revlon|conair|imusa|oxo|pyrex|rosen|cic|drimkip|shimano|trek|bianchi|"
                    r"wilson|spalding|molten|penalty|puma|under armour|reebok|columbia|lippi|doite|north face|coleman|intex|bestway|halux|vivion|"
                    r"house safe|enel|schneider|bticino|legrand|osram|ledvance|cannon|indura|redbo|grand prix|gooloo|"
                    # electrónica de marca que no dice la marca grande en el título, y comida de mascotas que no dice "alimento" (2026-12-23)
                    r"1hora|maxell|wh-ch\d+\w*|wf-c\d+\w*|philco|aiwa|lhotse|mlab|microlab|fiddler|tecnolab|ugreen|baseus|tp-?link|kingston|sandisk|"
                    r"skullcandy|haylou|qcy|bose|hyperx|razer|panasonic|pioneer|klip ?xtreme|belkin|"
                    r"bravery|fit formula|cremi|n[óo]made|champion (?:dog|cat)|master (?:dog|cat)|pro ?plan|royal canin|cannes|doko|pedigree|whiskas|"
                    r"purina|(?:dog|cat) chow|acana|orijen|taste of the wild|eukanuba|belcando|brit care|naturalistic|easy clean|nexgard|simparica|"
                    r"bravecto|revolution plus)\b", re.I)
# Marcas que también son una palabra corriente o una medida ("cable de 3m", "tela oxford", "alta gama", "ventilador torre", "asiento confort"):
# NO botan el producto; solo avisan, para que quien abra la ficha mire si es de marca.
MARCA_DUDA = re.compile(r"\b(total|gamma|gama|elite|nova|confort|torre|3m|flex|spring|oxford)\b", re.I)
# Lo que queda fuera sin mirarlo. Tres clases: reglas del dueño (comida, suplementos, cosméticos para la piel, remedios, EMS/TENS), cosas que
# MercadoLibre o el despacho restringen (armas, cuchillos, vapeadores, venenos, gas) y cosas que no caben en una prueba chica (ropa y cama
# con tallas, electrodomésticos, bicicletas, consumibles de marca). Las palabras van con borde (\b): el 2026-12-23 "recarga" botó un compresor
# recargable, "comprimido" unas bolsas al vacío y "café" unas cortinas color café. Lo que se bota queda anotado: `ml_caza.py fuera`.
PROHIBIDO = re.compile(
    r"suplement|c[áa]psula|adelgaz|s[ée]rum|col[áa]geno|vitamina|"
    # crema de cosmética (al inicio, con apellido o con contenido en ml/g); "color crema" o "cortina crema" no
    r"^\W*cremas?\b|(?<!color )\bcremas? (?:hidratante|facial|corporal|humectante|reductora|depilatoria|dental|solar|aclarante|blanqueadora|"
    r"exfoliante|antiarrugas|anti ?edad|para|de)\b|\bcremas?\b(?=.*\b\d+ ?(?:ml|g|gr|grs|oz)\b)|"
    r"(?<! de )(?<! para )\bté\b|\bt[eé] (?:verde|negro|rojo|blanco|matcha|chai|helado|en hojas|de hierbas?)\b|bolsitas de t[eé]\b|"
    r"\bcaf[ée] (?:en granos?|de grano|molido|instant[áa]neo|soluble|tostado|descafeinado|liofilizado)|granos? de caf[ée]|"
    r"\bcaf[ée]\b(?=.*\b\d+ ?(?:g|gr|grs|kg|gramos)\b)|"
    r"\bcomidas?\b|\balimentos?\b|\bsnacks?\b|\bems\b|\btens\b|"
    r"electroest|ortop[ée]dic|\bm[ée]dic[oa]s?\b|medicament|medicinal|terap[ée]ut|pesta[ñn]|perfume|shampoo|champ[úu]|\barmas?\b|cuchill(?!as?\b(?=.*\b(?:jugueras?|licuadoras?|aspas|acople|oster|procesador(?:a|as|es)?|minipimer|batidoras?)\b))|navaja|"
    r"vape|cigarr|sexual|er[óo]tic|vibrador|\baceites?\b|detergente|papel higi|toalla de papel|"
    r"\bpa[ñn]al(?:es)?\b|sabanilla|mascarilla|\bjab[óo]n(?:es)?\b|desodorante|"
    r"antiparasit|pipeta|pastilla|gomitas|prote[ií]na|creatina|zapatillas?\b(?! el[ée]ctric)|polera|pantal[óo]n|calcet|chaqueta|\bvestidos?\b|"
    r"\btintas?\b|\bt[óo]ner\b|filamento|cartucho|licencia|\brecargas?\b|arena (?:sanitaria|aglutinante|para gato)|insecticid|plaguicid|veneno|"
    r"raticida|churu|antipulga|\bcomprimidos\b|\d ?comprimidos?\b|bicicleta|trotadora|s[áa]banas|cubrecama|\bcolch[óo]n(?:es)?\b|jengibre|\bhelio\b|"
    r"freidora|licuadora|hervidor|sandwichera|cafeteras?\b(?!.*\b(?:italiana|moka|francesa|prensa|manual|[ée]mbolo)\b)|microondas|refrigerador|"
    r"\blavadoras?\b|mosquito|repelente|ahuyenta|"
    r"\bcloro\b|desinfectante|pegamento|adhesivo instant|encendedor|fuegos artificiales|bengala", re.I)
# Estas palabras nombran una cosa o un contenido. Si ANTES viene un accesorio o un mueble ("funda de lavadora", "dispensador de jabón",
# "casco de bicicleta", "selladora de alimentos", "estante para el microondas"), lo que se vende es el accesorio y no se bota.
# Las de cosméticos, suplementos y remedios no están aquí: esas botan siempre.
COSA = r"bicicleta|trotadora|colch[óo]n|freidora|licuadora|hervidor|sandwichera|cafetera|microondas|refrigerador|lavadora|zapatilla"
EXIMIBLE = re.compile(r"comida|alimento|aceite|jab[óo]n|shampoo|champ[úu]|detergente|cloro|perfume|c[áa]psula|pa[ñn]al|tinta|cuchill|caf[ée]|pastilla|" + COSA, re.I)
ACCESORIO = re.compile(r"\b(?:dispensador|dosificador|contenedor|comedero|alimentador|bebedero|plato|lonchera|termo|porta\w*|organizador|estante|"
                       r"repisa|mueble|mesa|carro|soporte|funda|cobertor|cubre\w*|protector|tapa|filtro|molinillo|moledor|colador|infusor|tetera|taza|"
                       r"jabonera|aceitera|atomizador|rociador|pulverizador|cambiador|basurero|mochila|bolso|casco|candado|luz|luces|bomb[ií]n|"
                       r"inflador|sill[ií]n|asiento|guardabarro|timbre|rack|afilador|taco|estuche|selladora|envasadora|balanza|term[óo]metro|"
                       r"rallador|cortador|molde|bandeja|espejo|canasto|parrilla|base|botella|frasco|envase|spray|pastillero)(?:a|as|es|s)?\b", re.I)
# "... para freidora", "... de bicicleta", "... para la lavadora": también es un accesorio de la cosa, no la cosa. No vale si lo de antes
# es solo un pack ("par de zapatillas", "set de 2 bicicletas").
PARA_LA_COSA = re.compile(r"(\w+)\s+(?:de|del|para|pa)(?:\s+(?:el|la|los|las|tu|su))?\s+$", re.I)
SOLO_PACK = {"pack", "par", "pares", "set", "kit", "juego", "caja", "lote", "combo", "tipo", "estilo", "modelo"}


def prohibido(t, rep=False):
    """La palabra por la que un título queda fuera sin mirarlo ("" si sigue). Un accesorio antes de la palabra lo salva (ver EXIMIBLE).
    rep = el producto salió de una rama de repuestos (SI_CAT): ahí "licuadora" o "cafetera" nombran el aparato al que le sirve la pieza,
    y una cápsula reutilizable (vacía, para rellenar) es un accesorio y no comida."""
    t = t or ""
    for m in PROHIBIDO.finditer(t):
        w, antes = m.group(0), t[:m.start()]
        if rep and (re.match(COSA, w, re.I) or (re.match(r"c[áa]psula", w, re.I) and re.search(r"reutilizable|recargable|rellenable|\bvac[ií]as?\b", t, re.I))):
            continue
        if EXIMIBLE.search(w) and ACCESORIO.search(antes):
            continue
        para = PARA_LA_COSA.search(antes)
        if para and re.match(COSA, w, re.I) and para.group(1).lower() not in SOLO_PACK and not para.group(1).isdigit():
            continue
        return w.strip().lower()
    return ""


def fuera_por(t, rep=False):
    """Motivo para dejar un título fuera sin mirarlo, con la palabra exacta (para poder revisar el filtro), o "" si sigue.
    rep = salió de una rama de repuestos (SI_CAT): "filtro para Dyson V8" nombra la aspiradora, no la marca del filtro, y se queda;
    solo se bota si además dice que es el original de la marca (ese no se consigue afuera)."""
    w = prohibido(t, rep)
    if w:
        return f"no permitido o no sirve para una prueba chica (por la palabra «{w}» del título)"
    m = MARCAS.search(t or "")
    if m and rep:
        o = ORIGINAL.search(t)
        return f"marca conocida («{m.group(0)}») y dice «{o.group(0).lower()}»: es el repuesto de la marca, no un compatible" if o else ""
    return f"marca conocida («{m.group(0)}»)" if m else ""


# Pesado o voluminoso: no se bota, pero va al final de la lista "afuera" (traerlo o despacharlo cuesta más de lo que deja).
PESADO = re.compile(r"mancuerna|\bpesas?\b|kettlebell|\d+ ?kg\b|secaplato|escurridor|zapater|perchero|toldo|carpa|manguera|caballete|\bgata\b|"
                    r"tornillo de banco|malet[ií]n|llaves punta|estructura|\barco\b|silla|\bmesa\b|estante|repisa|\brack\b|mueble|colchoneta|"
                    r"alfombra|piso de goma|ollas|bater[ií]a (de )?cocina|roller|cortina|canasto|caja organizadora|\d{2,3} ?litros|l[áa]mparas? de sal|"
                    r"porta ?bicicletas?", re.I)
# De temporada (el dueño prefiere lo que se vende todo el año) y eléctricos de 220 V (para venderlos hace falta el certificado SEC): también al final.
TEMPORADA = re.compile(r"navidad|navide[ñn]|pascua|halloween|a[ñn]o nuevo|fiestas patrias|18 de septiembre|piscina|inflable|bronceador|quitasol|"
                       r"calefactor|estufa|guatero|ventilador|enfriador", re.I)
ELECTRICO = re.compile(r"220 ?v|alargador|zapatilla el[ée]ctrica|enchufe|temporizador|limpiadora a vapor|taladro|esmeril|soldadora|hidrolavadora|"
                       r"secador de pelo|plancha|aspiradora", re.I)
TALLAS = re.compile(r"\b(?:\d(?:[.,]5)? ?plazas?|king|queen|tallas?|xl|xxl)\b", re.I)   # viene en varias medidas: más unidades distintas que comprar


# En un repuesto el nombre del aparato dice para qué sirve la pieza y no la vuelve eléctrica; lo que sí pesa es que la pieza misma lo sea.
APARATO = re.compile(r"aspiradoras?|planchas?|hidrolavadoras?|limpiadoras? a vapor|secador(?:es)? de pelo|taladros?|esmeril(?:es)?|soldadoras?", re.I)
PIEZA_ELECTRICA = re.compile(r"\bcargador|\badaptador|fuente de poder|\bbater[ií]as?\b|\bmotor(?:es)?\b|\bresistencias?\b|transformador|"
                             r"cable de (?:poder|corriente)|\bplaca (?:electr[óo]nica|madre)", re.I)


def peros(t, rep=False):
    """Motivos para dejar un producto al final de la lista de 'buscar afuera' (no se bota: se mira después de los fáciles).
    rep = repuesto (SI_CAT): "filtro para aspiradora" no es un aparato eléctrico; un cargador o una batería para ella sí pesa."""
    out = [n for r, n in ((PESADO, "pesado o voluminoso"), (TEMPORADA, "de temporada")) if r.search(t)]
    if not rep:
        return out + (["eléctrico de 220 V: pide certificado SEC"] if ELECTRICO.search(t) else [])
    if PIEZA_ELECTRICA.search(t) or ELECTRICO.search(APARATO.sub("", t)):
        out.append("pieza eléctrica o batería: lo de 220 V pide certificado SEC y las baterías de litio tienen restricción de despacho")
    return out


def avisos(p):
    """Todo lo que tiene que saber quien abra la ficha: pesado, temporada, eléctrico, una palabra que puede ser marca y la nota baja.
    CLAUDE.md pide nota 4,5 o más para llamar ganador a un producto: bajo eso no se bota, pero hay que leer de qué se quejan."""
    a = peros(p["t"], p.get("rep"))
    if p.get("rep"):
        m = MARCAS.search(p["t"])
        a.append("es un repuesto: anota para qué modelos sirve y qué piezas trae; el de afuera tiene que servir para los mismos modelos y traer lo mismo"
                 + (f". Nombra «{m.group(0)}»: confirma en la ficha que es un compatible y no el original de la marca" if m else ""))
    m = MARCA_DUDA.search(p["t"])
    if m:
        a.append(f"«{m.group(0)}» puede ser una marca: mirar la ficha")
    if TALLAS.search(p["t"]):
        a.append("viene en varias medidas o tallas: se parte con una sola")
    if p.get("nota") and p["nota"] < 4.5:
        a.append(f"nota {str(p['nota']).replace('.', ',')} (bajo 4,5): leer las quejas antes de seguir")
    return a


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


# Cuántas UNIDADES IGUALES trae la publicación. No cuenta medidas ("70 x 140"), modelos ("X9", "Ipx7"), "5 en 1" ni las piezas de un juego
# ("9 piezas", "150 pcs", "10 ampolletas"): eso es de qué está hecho UN producto y lo compara medidas() / choque().
CUANTOS = re.compile(r"(?:pack|set|kit|juego|caja)\s*(?:de\s*|x\s*)?(\d{1,3})\b(?!\s*(?:en\s*1\b|piezas?|pzas?|pcs|plazas?|cm|mm|mts?\b|m\b|kg|w\b|v\b|l\b|ml|x\s*\d))|"
                     r"^\W*x\s?(\d{1,3})\b(?!\s?(?:cm|mm|mts?\b|m\b|kg|w\b|v\b|l\b|ml))|"
                     r"(?<![\dxX])\b(\d{1,3})\s?(?:unidades|unidad|unid|und|uds|un\b|pares|rollos|bolsas|focos|toallas)", re.I)


def unidades(t):
    """Cuántas unidades trae la publicación según su título ("pack x12", "10 unidades", "set de 4"). 1 si no dice."""
    m = CUANTOS.search(t or "")
    n = int(next(g for g in m.groups() if g)) if m else 1
    return n if 2 <= n <= 200 else 1


MEDIDA = re.compile(r"(?<![\d.,])(\d{1,5}(?:[.,]\d+)?)\s?(cm|mm|mts?\b|metros?\b|m\b|kg\b|kilos?\b|gramos\b|gr?\b|litros?\b|lts?\b|l\b|ml\b|"
                    r"watts?\b|w\b|leds?\b|pulgadas?\b|pulg\b|\"|piezas?\b|pzas?\b|pcs\b|niveles\b|nivel\b|colores\b|puntadas\b|ampolletas\b|"
                    r"tomas\b|plazas?\b|mah\b|psi\b|hilos\b|cajones\b|repisas\b|ganchos\b|compartimentos\b|personas\b|velocidades\b|programas\b)", re.I)
UNIDAD = {"mt": "m", "mts": "m", "metro": "m", "metros": "m", "kilo": "kg", "kilos": "kg", "gr": "g", "gramos": "g", "litro": "l", "litros": "l",
          "lt": "l", "lts": "l", "watt": "w", "watts": "w", "leds": "led", "pulgada": "pulg", "pulgadas": "pulg", '"': "pulg",
          "pieza": "piezas", "pza": "piezas", "pzas": "piezas", "pcs": "piezas", "nivel": "niveles", "plaza": "plazas"}
# Materiales que se nombran en los títulos. Sirve solo para AVISAR cuando dos textos nombran materiales distintos; no bota nada.
MATERIALES = (("cuero o ecocuero", r"eco ?cuero|\bcuero|cuerina|polipiel|\bpu\b"), ("poliéster", r"poli[ée]ster"), ("algodón", r"algod[óo]n"),
              ("microfibra", r"microfibra"), ("acero", r"\bacero|inox"), ("aluminio", r"aluminio"), ("plástico", r"pl[áa]stic|\bpvc\b|\babs\b|polipropileno"),
              ("acrílico", r"acr[íi]lic"), ("vidrio", r"\bvidrio|cristal"), ("madera", r"\bmadera|bamb[úu]|\bmdf\b"), ("silicona", r"silicona"),
              ("tela waffle", r"waffle"), ("peva", r"\bpeva\b"), ("felpa", r"felpa"), ("metal", r"\bmetal|met[áa]lic|\bfierro|\bhierro"))
LADOS = re.compile(r"(?<![\w.,])\d{1,4}(?:[.,]\d+)?(?:\s?[x×*]\s?\d{1,4}(?:[.,]\d+)?){1,2}", re.I)   # 40x30, 2 x 3, 63*28*110


def medidas(t):
    """Lo que un texto dice de medidas y piezas: "Pelota 75 cm" → {"cm": {75.0}}; "Pizarra 40x30cm" → {"lados": {(30.0, 40.0)}};
    "Set 9 piezas" → {"piezas": {9.0}}; "Pack x12" → {"unidades": {12.0}}. Los números sueltos sin unidad no cuentan."""
    out = {}

    def lados(m):
        out.setdefault("lados", set()).add(tuple(sorted(float(n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", m[0]))))
        return " "
    for n, u in MEDIDA.findall(LADOS.sub(lados, t or "")):
        out.setdefault(UNIDAD.get(u.lower(), u.lower()), set()).add(float(n.replace(",", ".")))
    n = unidades(t)
    if n > 1:
        out["unidades"] = {float(n)}
    return out


def choque(a, b, u=True):
    """Lo que NO calza entre dos textos (misma unidad y ningún número en común): ["75 cm ≠ 55 cm"], ["40x30 ≠ 30x20"], ["15 piezas ≠ 8 piezas"].
    Vacío si calzan o si no se puede saber. Con u=False no mira las unidades del pack (eso lo resuelve la cuenta de unidades).
    Sirve para botar pistas de proveedor de otro tamaño y para avisar al anotar un piso; no prueba que dos productos sean iguales."""
    A, B = medidas(a), medidas(b)
    uno = lambda x: "x".join(f"{y:g}" for y in sorted(x, reverse=True)) if isinstance(x, tuple) else f"{x:g}"
    lista = lambda s, k: "/".join(uno(x) for x in sorted(s)) + ("" if k == "lados" else " " + k)
    return [f"{lista(A[k], k)} ≠ {lista(B[k], k)}" for k in A if k in B and not (A[k] & B[k]) and (u or k != "unidades")]


def materiales(t):
    m = {n for n, r in MATERIALES if re.search(r, t or "", re.I)}
    return m | {"metal"} if m & {"acero", "aluminio"} else m


def ojo_material(a, b):
    """Aviso si dos textos nombran materiales y ninguno coincide ("ecocuero" contra "poliéster"). "" si no hay nada que avisar."""
    A, B = materiales(a), materiales(b)
    return f"material: {'/'.join(sorted(A))} ≠ {'/'.join(sorted(B))}" if A and B and not (A & B) else ""


def cargar():
    if os.path.exists(ARCH):
        with open(ARCH, encoding="utf-8") as f:
            return json.load(f)
    return {"nota": "Cacería desde MercadoLibre (ml_caza.py): lo más vendido por categoría y quién lo vende más barato afuera. Las pistas no son productos aprobados.",
            "categorias": {}, "productos": []}


def _uso_leer(d):
    """El contador del día. La primera vez (archivo local todavía sin crear) parte de lo que traía ml_caza.json."""
    try:
        with open(USO, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        base = (d or {}).get("uso")
        if base is None:
            try:
                with open(ARCH, encoding="utf-8") as f:
                    base = json.load(f).get("uso")
            except (OSError, ValueError):
                base = None
        return json.loads(json.dumps(base or {}))


def AHORA():
    return dt.datetime.now()


def _uso_escribir(u):
    for k in sorted(u)[:-14]:
        del u[k]
    try:
        os.makedirs(os.path.dirname(USO), exist_ok=True)
        with open(USO + ".tmp", "w", encoding="utf-8") as f:
            json.dump(u, f, ensure_ascii=False, indent=1)
        os.replace(USO + ".tmp", USO)
        return True
    except OSError:
        return False


def _pausas(u, k="pausa"):
    """Las pausas anotadas en el contador: k="pausa" las de MercadoLibre, k="pausa_ali" las de AliExpress."""
    return [v[k] for v in u.values() if isinstance(v, dict) and isinstance(v.get(k), dict) and v[k].get("desde") and v[k].get("hasta")]


def pausa_de(u, ahora=None):
    """El freno de MercadoLibre según el contador: (pausa vigente o None, tope de páginas de ese día).
    La pausa nace cuando un agente ve verificación, captcha o "actividad inusual" y corre `bloqueo`: PAUSA_HORAS sin MercadoLibre
    (PAUSA_REPITE si ya venía de otra pausa). Terminada, por LENTO_DIAS días se abre la mitad."""
    ahora = ahora or AHORA()
    ps = sorted(_pausas(u), key=lambda x: x["hasta"])
    if not ps:
        return None, dict(TOPE_DIA)
    ult = ps[-1]
    if ahora.isoformat(timespec="minutes") < ult["hasta"]:
        return ult, {k: 0 for k in TOPE_DIA}
    if (ahora.date() - dt.date.fromisoformat(ult["hasta"][:10])).days < LENTO_DIAS:
        return None, {k: v // 2 for k, v in TOPE_DIA.items()}
    return None, dict(TOPE_DIA)


def bloquear(que, cuando=None):
    """MercadoLibre pidió verificación: desde `cuando` (ahora, si no se dice) ninguna herramienta lo entrega hasta que termine la pausa.
    Escribe solo el archivo local, igual que `contar`: lo puede llamar cualquier agente sin ensuciar el repositorio. Devuelve la pausa.
    Si ya hay una pausa corriendo es el mismo episodio: no se alarga ni se acorta, solo queda anotado que se vio otra vez."""
    u = _uso_leer(None)
    ahora = cuando or AHORA()
    act, tope = pausa_de(u, ahora)
    if act:
        act["otra_vez"] = (act.get("otra_vez") or [])[-4:] + [ahora.isoformat(timespec="minutes")]
    else:
        horas = PAUSA_REPITE if tope["paginas"] < TOPE_DIA["paginas"] else PAUSA_HORAS      # todavía en la semana lenta de otra pausa: se repitió
        act = {"desde": ahora.isoformat(timespec="minutes"), "hasta": (ahora + dt.timedelta(hours=horas)).isoformat(timespec="minutes"),
               "que": " ".join(str(que).split())[:160] or "verificación", "horas": horas}
        u.setdefault(ahora.date().isoformat(), {"paginas": 0, "busquedas": 0})["pausa"] = act
    _uso_escribir(u)
    return act


_RONDA_VISTA = []


def _pausa_de_la_ronda(u):
    """Red de seguridad: si una de las últimas rondas del Cazador anotó "mercadolibre":"bloqueado" (o "aliexpress":"bloqueado") y nadie
    corrió `bloqueo`, la pausa se anota sola con la hora de esa ronda. Así no depende de que el agente se acuerde de la orden.
    Se mira una vez por corrida."""
    if _RONDA_VISTA:
        return
    _RONDA_VISTA.append(1)
    try:
        with open(os.path.join(RAIZ, "datos", "caza.json"), encoding="utf-8") as f:
            rondas = json.load(f).get("rondas", [])[-3:]
    except (OSError, ValueError, AttributeError):
        return
    ahora = AHORA()
    for campo, llave, anota in (("mercadolibre", "pausa", bloquear), ("aliexpress", "pausa_ali", bloquear_ali)):
        for r in rondas:
            try:
                if r.get(campo) != "bloqueado":
                    continue
                t = dt.datetime.fromisoformat(f"{r['fecha']}T{(r.get('hora') or '00:00')[:5]}")
            except (ValueError, KeyError, AttributeError, TypeError):
                continue
            ti = t.isoformat(timespec="minutes")
            if t > ahora or (ahora - t).total_seconds() >= PAUSA_REPITE * 3600:
                continue                                   # del futuro (reloj raro) o tan vieja que ni la pausa larga seguiría
            if any(p["desde"] >= ti or p["desde"] <= ti < p["hasta"] for p in _pausas(u, llave)):
                continue                                   # esa ronda ya tiene su pausa, o corrió con el sitio ya en pausa
            que = next((x.split(":", 1)[-1].strip() for x in r.get("fuentes") or [] if isinstance(x, str) and x.lower().startswith(campo)), "")
            nueva = anota((que or "verificación o captcha") + f" [ronda del Cazador de las {ti[11:]}]", cuando=t)
            u.setdefault(t.date().isoformat(), {"paginas": 0, "busquedas": 0})[llave] = nueva


def freno(d=None):
    """(pausa vigente o None, tope de hoy). Para los mensajes y para la página."""
    u = _uso_leer(d)
    try:
        _pausa_de_la_ronda(u)
    except Exception:
        pass
    return pausa_de(u)


def texto_pausa(p):
    h = dt.datetime.fromisoformat(p["hasta"])
    return (f"MercadoLibre está EN PAUSA hasta el {h:%d-%m} a las {h:%H:%M} porque pidió una verificación. Lo anotado: «{p['que']}». "
            "No lo abras: ni más vendidos, ni búsquedas, ni fichas. Nadie resuelve la verificación.")


# ── AliExpress también pide verificación (2026-12-24, 03:55: «Necesitamos comprobar que no eres un robot» al abrir un aviso, veinte minutos
# después de una ronda que leyó 11 búsquedas y varios avisos en 4 minutos). La misma regla que con MercadoLibre, y la llevan las herramientas:
# PAUSA_HORAS sin abrirlo (PAUSA_REPITE si se repite en la semana que sigue) y después LENTO_DIAS días a la mitad (VISTAZOS // 2 por ronda).
def pausa_ali(u=None, ahora=None):
    """(pausa vigente de AliExpress o None, lento: está en la semana a la mitad que sigue a una pausa)."""
    u = _uso_leer(None) if u is None else u
    ahora = ahora or AHORA()
    ps = sorted(_pausas(u, "pausa_ali"), key=lambda x: x["hasta"])
    if not ps:
        return None, False
    ult = ps[-1]
    if ahora.isoformat(timespec="minutes") < ult["hasta"]:
        return ult, False
    return None, (ahora.date() - dt.date.fromisoformat(ult["hasta"][:10])).days < LENTO_DIAS


def bloquear_ali(que, cuando=None):
    """AliExpress pidió verificación: nadie lo abre hasta que termine la pausa. Escribe solo el archivo local, igual que `bloquear`.
    Si ya hay una pausa corriendo es el mismo episodio: solo queda anotado que se vio otra vez."""
    u = _uso_leer(None)
    ahora = cuando or AHORA()
    act, lento = pausa_ali(u, ahora)
    if act:
        act["otra_vez"] = (act.get("otra_vez") or [])[-4:] + [ahora.isoformat(timespec="minutes")]
    else:
        horas = PAUSA_REPITE if lento else PAUSA_HORAS         # todavía en la semana lenta de otra pausa: se repitió
        act = {"desde": ahora.isoformat(timespec="minutes"), "hasta": (ahora + dt.timedelta(hours=horas)).isoformat(timespec="minutes"),
               "que": " ".join(str(que).split())[:160] or "verificación", "horas": horas}
        u.setdefault(ahora.date().isoformat(), {"paginas": 0, "busquedas": 0})["pausa_ali"] = act
    _uso_escribir(u)
    return act


def texto_pausa_ali(p):
    h = dt.datetime.fromisoformat(p["hasta"])
    return (f"AliExpress está EN PAUSA hasta el {h:%d-%m} a las {h:%H:%M} porque pidió una verificación. Lo anotado: «{p['que']}». "
            "No lo abras: ni búsquedas ni avisos. Nadie resuelve la verificación.")


def uso(d, que=None, n=1, url=""):
    """Suma páginas de MercadoLibre abiertas hoy ("paginas" de más vendidos, "busquedas") y devuelve cuántas quedan para hoy.
    Una misma dirección de búsqueda se cuenta una sola vez al día, aunque sirva para anotar el piso de varios productos.
    Deja en d["uso"] una copia para el resumen de la página; el archivo que manda es el local (USO).
    Con MercadoLibre en pausa (`bloqueo`) quedan 0 y 0; en la semana lenta que sigue, la mitad del tope."""
    u = _uso_leer(d)
    try:
        _pausa_de_la_ronda(u)
    except Exception:
        pass
    hoy = u.setdefault(HOY, {"paginas": 0, "busquedas": 0})
    if que and n > 0 and not (url and url in hoy.get("urls", [])):
        hoy[que] = hoy.get(que, 0) + n
        if url:
            hoy.setdefault("urls", []).append(url)
        _uso_escribir(u)
    tope = pausa_de(u)[1]
    if isinstance(d, dict):
        d["uso"] = {k: dict({"paginas": v.get("paginas", 0), "busquedas": v.get("busquedas", 0)}, **({"pausa": v["pausa"]} if v.get("pausa") else {}),
                            **({"pausa_ali": v["pausa_ali"]} if v.get("pausa_ali") else {}))
                    for k, v in sorted(u.items())[-14:]}
    return {k: max(0, tope[k] - hoy.get(k, 0)) for k in TOPE_DIA}


def piso_tipico(d):
    """Cuánto baja el precio cuando aparece el mismo producto más barato: mediana de piso / precio del más vendido en las comparaciones
    confirmadas (con menos de 10 se usa PISO_TIPICO)."""
    r = sorted(p["piso"] / p["p"] for p in d["productos"] if p.get("piso") and p.get("igual") in ("si", "mejor") and p.get("p"))
    return round((r[len(r) // 2] + r[(len(r) - 1) // 2]) / 2, 2) if len(r) >= 10 else PISO_TIPICO


def topes_sin_piso(p, r):
    """Sin piso todavía: hasta cuánto puede costar puesto en Chile (sin factura) vendiéndolo al precio del más vendido, y si el piso sale
    como el típico. Con eso se puede mirar afuera ANTES de gastar una búsqueda de MercadoLibre."""
    com = p.get("com", fm.COMISION)
    return fm.techo(p["p"], False, comision=com), fm.techo(round(p["p"] * r), False, comision=com)


def medida_de(p):
    """Qué tan lejos quedó un producto de pasar: cuántas VECES cuesta lo que la cuenta aguanta (1 o menos = la cuenta de una venta pasa).
    None si nadie midió su costo. El precio es su piso confirmado y, si no lo tiene, el del más vendido (lo más favorable).
    clase "igual" = costo del MISMO producto (traído de afuera, sin factura; o de un proveedor de Chile revisado, con factura).
    clase "parecido" = un vistazo (`costo --parecido`): el parecido más barato que trae lo mismo o menos; el igual cuesta eso o más."""
    com = p.get("com", fm.COMISION)
    conf = bool(p.get("piso")) and p.get("igual") in ("si", "mejor")
    ref = min(p["p"], p["piso"]) if conf else p["p"]
    af, par = p.get("afuera_costo") or {}, p.get("afuera_parecido") or {}
    if af.get("c"):
        c, clase, f, tope = af["c"], "igual", af.get("f"), fm.techo(ref, False, comision=com)
    elif p.get("costo_visto"):
        c, clase, f, tope = p["costo_visto"], "igual", p.get("cerrado"), fm.techo(ref, True, comision=com)
    elif par.get("c"):
        c, clase, f, tope = par["c"], "parecido", par.get("f"), fm.techo(ref, False, comision=com)
    else:
        return None
    return {"veces": round(c / tope, 2) if tope else 99.0, "costo": c, "tope": tope, "ref": ref, "piso": conf, "clase": clase,
            "f": f or p.get("cerrado") or p.get("f") or HOY}


def estado_de(ms):
    """Estado de una categoría según sus productos medidos: caliente (uno pasa la cuenta de una venta con su piso confirmado),
    tibia (el MISMO producto de uno quedó CERCA), fria (FRIA_CON o más medidos y todos LEJOS) o "pocos datos".
    Un vistazo (clase "parecido") solo sirve para probar que algo está lejos: el parecido trae lo mismo o MENOS, así que el igual cuesta
    eso o más. Que un parecido más chico salga barato no prueba nada (12 lápices cuestan menos que 96): nunca hace tibia a una categoría."""
    if any(m["veces"] <= 1 and m["piso"] and m["clase"] == "igual" for m in ms):
        return "caliente"
    if any(m["veces"] <= CERCA and m["clase"] == "igual" for m in ms):
        return "tibia"
    return "fria" if len(ms) >= FRIA_CON and min(m["veces"] for m in ms) > LEJOS else "pocos datos"


def no_mide(p):
    """Lo que el filtro bota (marca conocida, palabra no permitida) no mide a su categoría: su precio es el de la marca, no el de un genérico.
    El 2026-12-24 una olla a presión Fantuzzi de $56.990 dejaba a "Cocina y Menaje" a 0,58 veces con un genérico de $12.138.
    Vale también para lo que alguien cerró a mano con ese motivo (una marca que la lista todavía no conoce)."""
    return bool(fuera_por(p["t"], p.get("rep"))) or str(p.get("resultado", "")).lower().startswith(("nada: marca conocida", "nada: no permitido"))


def mapa(d):
    """Lo medido en los últimos FRIA_DIAS días, por categoría:
    {id: {"estado", "n": cuántos medidos, "mejor": la medida del que quedó más cerca, con su id y su título}}."""
    desde = (dt.date.today() - dt.timedelta(days=FRIA_DIAS)).isoformat()
    por = {}
    for p in d["productos"]:
        m = medida_de(p)
        if m and m["f"] >= desde and not no_mide(p):
            # abierto = el producto sigue en la fila: si su medida es un vistazo, todavía falta el costo del mismo producto
            por.setdefault(p["cat"], []).append(dict(m, id=p["id"], t=p["t"], abierto=p["estado"] != "cerrado"))
    return {i: {"estado": estado_de(ms), "n": len(ms), "mejor": min(ms, key=lambda m: m["veces"])} for i, ms in por.items()}


def pariente(ruta, buenas):
    """¿Esta categoría es vecina de una donde algo ya quedó caliente o tibio? buenas = [(ruta, estado)] de las categorías medidas así.
    Vecina = cuelga del mismo subrubro (comparten al menos los dos primeros niveles) y no es una de sus categorías madre, que son listas
    más anchas y ya traen lo mismo mezclado. Las buenas noticias adelantan a las vecinas; las malas no las atrasan: que lo más vendido
    de una categoría grande esté lejos no dice nada de sus subcategorías chicas.
    Devuelve (0 caliente | 1 tibia | 2 nada, distancia en el árbol: 0 ella misma, 1 una hija, 2 una hermana, 4 una prima…, ruta de la buena)."""
    x = (ruta or "").split(" > ")
    mejor = (2, 0, "")
    for rb, estado in buenas:
        m = rb.split(" > ")
        k = 0
        while k < min(len(x), len(m)) and x[k] == m[k]:
            k += 1
        if k >= 2 and not (k == len(x) and len(x) < len(m)):
            mejor = min(mejor, (0 if estado == "caliente" else 1, len(x) + len(m) - 2 * k, rb))
    return mejor


def fila_afuera(d):
    """La fila de "mirar afuera" con su grupo: [(grupo, producto)]. Son los vendidos (VENTAS_AFUERA o más) que ningún proveedor guardado
    tiene y a los que les falta el precio piso.
      0 = ya tienen anotado un costo de afuera que da: solo les falta el piso
      1 = el vistazo no los descartó: toca mirarlos a fondo (mismas piezas, medida y material)
      2 = EXPLORAR: uno por cada categoría que todavía no tiene nada medido (así se sabe pronto qué categorías sirven); tiene que ser
          un producto sin peros (liviano, de todo el año, nota 4,5 o más, bajo el tope del dueño y con espacio para un costo de afuera)
      3 = el resto
      9 = DUERMEN: su categoría está fría (FRIA_CON medidos y el mejor a más de LEJOS veces el costo máximo); no gastan más búsquedas
    Dentro de cada grupo: bajo el tope del dueño, sin peros (liviano, de todo el año, nota 4,5 o más), con venta suficiente (sobre
    VENTAS_TOPE más ventas no adelantan: lo más vendido es lo más copiado) y el que deja más espacio para el costo como parte de su precio
    (entre $19.990 y $22.500 el envío gratis obligatorio deja menos; bajo $8.000 manda el mínimo por venta)."""
    r = piso_tipico(d)
    cats = mapa(d)

    def fila(p):
        t = topes_sin_piso(p, r)[1]             # costo máximo si su piso sale como el típico; "espacio" = qué parte de ese precio es
        return (p["p"] > fm.TOPE_PRECIO_DUENO, len(peros(p["t"], p.get("rep"))) + ((p.get("nota") or 5) < 4.5),
                0 if t >= MIN_TECHO_AFUERA else 1, -min(p.get("v") or 0, VENTAS_TOPE), -round(t / max(1, p["p"] * r), 3))
    todos = sorted((p for p in d["productos"] if p["estado"] == "visto" and (p.get("v") or 0) >= VENTAS_AFUERA and not p.get("piso")), key=fila)
    out, medidas = [], set(cats)
    for p in todos:
        if (p.get("afuera_costo") or {}).get("c"):
            g = 0
        elif (p.get("afuera_parecido") or {}).get("c"):
            g = 1
        elif cats.get(p["cat"], {}).get("estado") == "fria":
            g = 9
        elif p["cat"] not in medidas and fila(p)[:3] == (False, 0, 0):
            g = 2                               # explora solo con un producto sin peros: uno pesado o de temporada no dice nada de su categoría
            medidas.add(p["cat"])
        else:
            g = 3
        out.append((g, p))
    tibia = lambda p: 0 if cats.get(p["cat"], {}).get("estado") in ("caliente", "tibia") else 1
    return sorted(out, key=lambda x: (x[0], tibia(x[1])))       # sorted es estable: dentro de cada grupo queda el orden de `fila`


def sin_piso(d, dormidos=False):
    """Los de la fila de "mirar afuera", en orden (ver fila_afuera). Los que duermen (categoría fría) solo salen con dormidos=True."""
    return [p for g, p in fila_afuera(d) if (g == 9) == dormidos]


def calidad_de(x):
    """¿El aviso de afuera que se anotó como costo sirve como prueba de calidad? "ok", "baja: …" o "sin confirmar: …" (CALIDAD_AFUERA).
    La nota y las ventas son del aviso de afuera; la queja es la que más se repite en sus reseñas de 1 a 3 estrellas."""
    faltan = [n for k, n in (("estrellas", "la nota"), ("resenas", "cuántas reseñas tiene"), ("vendidos", "cuántos vendió")) if x.get(k) is None]
    if not (x.get("quejas") or "").strip():
        faltan.append("la queja que más se repite en las reseñas de 1 a 3 estrellas")
    if x.get("estrellas") is not None and x["estrellas"] < CALIDAD_AFUERA["estrellas"]:
        return f"baja: nota {str(x['estrellas']).replace('.', ',')} (se pide {str(CALIDAD_AFUERA['estrellas']).replace('.', ',')} o más): busca otro vendedor de afuera"
    if faltan:
        return "sin confirmar: falta " + ", ".join(faltan)
    if x["resenas"] < CALIDAD_AFUERA["resenas"]:
        return f"sin confirmar: solo {x['resenas']} reseñas (se piden {CALIDAD_AFUERA['resenas']} o más)"
    if x["vendidos"] < CALIDAD_AFUERA["vendidos"]:
        return f"sin confirmar: solo {x['vendidos']} vendidos (se piden {CALIDAD_AFUERA['vendidos']} o más)"
    return "ok"


def criterios():
    """Con qué eligen hoy los cazadores, en palabras simples (lo muestra la página del dueño y lo imprime `ml_caza.py criterios`)."""
    return [
        {"que": "Precio mínimo para guardar un producto", "valor": F(PRECIO_MIN), "antes": "$9.990",
         "por": f"Con el mínimo de {F(fm.MIN_GANANCIA)} por venta, a {F(PRECIO_MIN)} todavía puede costar unos {F(MIN_TECHO_AFUERA)}. "
                "Antes se botaba sin mirar casi la mitad de lo más vendido."},
        {"que": "Ventas mínimas para buscarlo afuera", "valor": f"+{VENTAS_AFUERA}", "antes": "+1.000",
         "por": "En las categorías chicas lo más vendido rara vez llega a 1.000 y quedaba guardado sin que nadie lo mirara."},
        {"que": "A quién se mira primero", "valor": "al que deja más espacio para el costo", "antes": "al más vendido",
         "por": f"Sobre {VENTAS_TOPE:,}".replace(",", ".") + " ventas, vender más no adelanta: lo más vendido es lo que más vendedores copian."},
        {"que": "Categoría nueva", "valor": "se mide 1 producto de cada una antes de seguir", "antes": "se medían varios de la misma",
         "por": "Así se sabe pronto qué categorías sirven y cuáles no."},
        {"que": "Categorías grandes", "valor": f"1 de cada {GRANDES_CADA} páginas", "antes": "1 de cada 4",
         "por": "Al 24-dic, de 26 productos medidos en las 22 más grandes, 25 quedaron lejos y 1 sigue abierto. Las 20 páginas del día rinden más en categorías chicas y repuestos."},
        {"que": "Categoría fría", "valor": f"descansa {FRIA_DIAS} días", "antes": "se seguía mirando",
         "por": f"Con {FRIA_CON} productos medidos y todos a más de {LEJOS:g} veces el costo máximo, sus otros productos no gastan más búsquedas."},
        {"que": "Categoría vecina de una buena", "valor": "se lee antes que el resto", "antes": "orden fijo por tamaño",
         "por": f"Si un producto queda cerca de pasar (hasta {str(CERCA).replace('.', ',')} veces el costo máximo), lo más probable es que sus vecinas también."},
        {"que": "Mirar afuera", "valor": f"vistazo a {VISTAZOS} por ronda; a fondo solo los que el vistazo no descarta", "antes": "3 por ronda, todos a fondo",
         "por": "Si ni el parecido más barato de afuera da, se cierra sin revisar opción por opción."},
        {"que": "Calidad del proveedor de afuera", "antes": "una nota escrita a mano",
         "valor": f"nota {str(CALIDAD_AFUERA['estrellas']).replace('.', ',')} o más, {CALIDAD_AFUERA['resenas']}+ reseñas, {CALIDAD_AFUERA['vendidos']}+ vendidos y la queja más repetida leída",
         "por": "Sin eso un producto no llega a tu página como candidato, aunque la cuenta dé."},
    ]


def contar(que, n=1, url=""):
    """Para las otras herramientas y agentes que abren MercadoLibre: suma n páginas al contador del día. Escribe solo el archivo local
    (no toca ml_caza.json ni ml_resumen.json, que son del Cazador). Nunca hace fallar a quien la llama."""
    try:
        return uso({}, que, n, url)
    except Exception:
        return None


def cupo():
    """Para anunciantes.py ronda y piso_ml.py: ¿queda trabajo de MercadoLibre para hoy sin pasarse del tope diario?
    Una ronda de MercadoLibre necesita búsquedas: leer más listas sin poder ponerles precio solo junta productos sin revisar."""
    d = cargar()
    q = uso(d)
    afu = sum(1 for p in d["productos"] if p["estado"] == "afuera")
    sin = sin_piso(d)
    pend = sum(1 for p in d["productos"] if (p["estado"] == "pista" and not p.get("piso")) or p["estado"] == "duda") + len(sin)
    mirar = sum(1 for p in sin if not p.get("afuera_costo"))      # se pueden mirar afuera sin abrir MercadoLibre
    pali, lento_ali = pausa_ali(_uso_leer(d))
    # con AliExpress en pausa, lo de "mirar afuera" no es trabajo para una ronda de MercadoLibre
    r = dict(q, afuera=afu, sin_piso=pend, mirar_afuera=mirar,
             alcanza=(q["busquedas"] >= 5 and (pend > 0 or q["paginas"] >= 4)) or ((afu > 0 or mirar > 0) and not pali))
    if pali:
        r["ali_pausa"] = f"hasta {pali['hasta'].replace('T', ' ')}: {pali['que']}"
    elif lento_ali:
        r["ali_lento"] = f"semana a la mitad después de una verificación: {VISTAZOS // 2} vistazos y 2 revisiones a fondo por ronda"
    pausa, tope = freno(d)
    if pausa:                 # MercadoLibre pidió verificación: no se abre; `alcanza` solo queda en true si hay algo que mirar AFUERA
        r["pausa"] = f"hasta {pausa['hasta'].replace('T', ' ')}: {pausa['que']}"
    elif tope != TOPE_DIA:
        r["lento"] = f"semana a la mitad después de una verificación: hoy el tope es {tope['paginas']} páginas y {tope['busquedas']} búsquedas"
    return r


def guardar(d):
    P = d["productos"]
    uso(d)
    d["resumen"] = {"fecha": HOY, "categorias": len(d["categorias"]), "categorias_leidas": sum(1 for c in d["categorias"].values() if c.get("leida")),
                    "productos_guardados": len(P), "con_piso": sum(1 for p in P if p.get("piso")),
                    "piso_confirmado": sum(1 for p in P if p.get("piso") and p.get("igual") in ("si", "mejor")),
                    "en_duda": sum(1 for p in P if p["estado"] == "duda"),
                    "pistas_abiertas": sum(1 for p in P if p["estado"] == "pista"),
                    "para_buscar_afuera": sum(1 for p in P if p["estado"] == "afuera"),
                    "cerrados": sum(1 for p in P if p["estado"] == "cerrado"),
                    "a_la_mira": sum(1 for p in P if str(p.get("resultado", "")).startswith("M-")),
                    "fuera_por_palabra": len(d.get("fuera", []))}
    with open(ARCH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    # Resumen chico para la página del dueño (fichas.html → Productos → MercadoLibre)
    def lejos(p):               # cuántos pesos le faltaron: el costo que se tiene (revisado o pista) menos lo que podría costar; sin costo, al final
        c = p.get("costo_visto") or (p.get("costo_pista") or {}).get("c")
        return c - (p.get("techo") or 0) if c else 9e9
    cer = sorted((p for p in P if p["estado"] == "cerrado" and (p.get("piso") or p.get("distinto")) and str(p.get("resultado", "")).startswith("nada:")),
                 key=lambda p: (lejos(p), -(p.get("v") or 0)))
    pen = [p for p in P if p["estado"] in ("duda", "pista", "afuera")] + sin_piso(d)
    pri = sorted((c for c in d["categorias"].values() if c.get("primero")), key=lambda c: -c.get("total", 0))
    cats = mapa(d)
    corta = lambda i: " > ".join(d["categorias"].get(i, {}).get("n", i).split(" > ")[-2:])
    medidas = sorted(cats.items(), key=lambda x: x[1]["mejor"]["veces"])
    pausa, tope_hoy = freno(d)
    ultima = max(_pausas(_uso_leer(d)), key=lambda x: x["hasta"], default=None)       # la última, aunque ya haya terminado
    pali = pausa_ali(_uso_leer(d))[0]
    ult_ali = max(_pausas(_uso_leer(d), "pausa_ali"), key=lambda x: x["hasta"], default=None)
    chico = dict(d["resumen"], uso_hoy={k: d["uso"][HOY].get(k, 0) for k in TOPE_DIA}, tope_dia=tope_hoy,
                 # freno de MercadoLibre (2026-12-24): pausa vigente por una verificación, o la semana a la mitad que le sigue
                 freno={"pausa": {k: pausa.get(k) for k in ("desde", "hasta", "que", "horas")} if pausa else None,
                        "ultima": {k: ultima.get(k) for k in ("desde", "hasta", "que", "horas")} if ultima else None,
                        "lento": not pausa and tope_hoy != TOPE_DIA, "lento_dias": LENTO_DIAS, "normal": TOPE_DIA},
                 # lo mismo para AliExpress (2026-12-24): pausa vigente, o la última para la semana a la mitad
                 freno_ali={"pausa": {k: pali.get(k) for k in ("desde", "hasta", "que", "horas")} if pali else None,
                            "ultima": {k: ult_ali.get(k) for k in ("desde", "hasta", "que", "horas")} if ult_ali else None,
                            "lento_dias": LENTO_DIAS, "vistazos": VISTAZOS},
                 # mapa de lo medido (2026-12-24): cuántas categorías tienen algo medido y cómo quedó cada una; "veces" = cuántas veces cuesta
                 # lo que la cuenta aguanta (1 o menos pasa). Las más cercanas van primero.
                 mapa={"productos_medidos": sum(x["n"] for x in cats.values()),
                       "estados": {e: sum(1 for x in cats.values() if x["estado"] == e) for e in ("caliente", "tibia", "pocos datos", "fria")},
                       "duermen": len(sin_piso(d, dormidos=True)),
                       "cats": [{"n": corta(i), "estado": x["estado"], "medidos": x["n"], "veces": x["mejor"]["veces"], "t": x["mejor"]["t"][:60],
                                 "costo": x["mejor"]["costo"], "tope": x["mejor"]["tope"], "clase": x["mejor"]["clase"],
                                 # falta = el más cercano es un vistazo que no descartó y sigue abierto: no está "cerca", falta el costo del mismo producto
                                 "falta": x["mejor"]["clase"] == "parecido" and bool(x["mejor"].get("abierto"))} for i, x in medidas[:14]]},
                 criterios=criterios(),
                 # lo que los cazadores leen antes que el resto (`ml_caza.py primero`): cuántas categorías, las 3 más grandes y el motivo de la primera
                 proximo={"n": len(pri), "cuales": [" > ".join(c["n"].split(" > ")[-2:]) for c in pri[:3]], "por": pri[0]["primero"].get("por", "")} if pri else None,
                 nota="De cada producto muy vendido se busca el mismo producto más barato que ya vende en MercadoLibre (ese sería nuestro precio) "
                      f"y cuánto cuesta conseguirlo afuera. Pasa si deja 20% y al menos {F(fm.MIN_GANANCIA)} por venta, cuesta 40% del precio o menos y la compra "
                      "de prueba cabe en $75.000. Sobre $60.000 se te pregunta antes.",
                 pendientes=[{"id": p["id"], "t": p["t"][:80], "p": p["p"], "piso": p.get("piso"), "v": p.get("v"), "estado": p["estado"], "url": link(p["id"])} for p in pen[:8]],
                 # los que quedaron más cerca de pasar van primero. "costo" solo si alguien revisó que el proveedor tiene el MISMO producto;
                 # "pista" es un proveedor sin revisar; "rival" es el aviso con que se comparó el precio; "distinto", uno más barato que era otra cosa.
                 ultimos=[{"id": p["id"], "t": p["t"][:80], "lista": p["p"], "piso": p.get("piso"), "v": p.get("v"), "techo": p.get("techo"),
                           "costo": p.get("costo_visto"), "pista": p.get("costo_pista"), "rival": (p.get("rival") or {}).get("t"), "igual": p.get("igual"),
                           "por": (p.get("rival") or {}).get("por"), "rival_p": (p.get("rival") or {}).get("p"),
                           "distinto": {k: p["distinto"].get(k) for k in ("p", "t", "nota")} if p.get("distinto") else None,
                           "por_que": p["resultado"][5:].strip(), "f": p.get("cerrado"), "url": link(p["id"])} for p in cer[:15]])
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


def _baja(C, i, ruta, nivel):
    """Hijas de una rama honda (RAMAS_HONDAS): guarda solo las que caen en SI_CAT y sigue bajando hasta NIVEL_HONDO. Las hojas nuevas
    con NICHO[0] avisos o más quedan marcadas para leerse primero (`primero`), con la razón. Devuelve cuántas guardó."""
    time.sleep(0.5)
    try:
        hijos = api(i)["children_categories"]
    except Exception:
        return 0
    n = 0
    for h in hijos:
        r = f"{ruta} > {h['name']}"
        # un "Otros" chico es un cajón de sastre; uno grande (128.000 avisos en aspiradoras) es donde van los kits de varias piezas
        if not SI_CAT.search(r) or vetada(r) or (h["name"].lower().startswith("otr") and h.get("total_items_in_this_category", 0) < NICHO[0]):
            continue
        nueva = h["id"] not in C
        C.setdefault(h["id"], {}).update(n=r, nivel=nivel, total=h.get("total_items_in_this_category", 0))
        n += 1
        abajo = _baja(C, h["id"], r, nivel + 1) if nivel < NIVEL_HONDO else 0
        n += abajo
        # se marca para leer primero solo la hoja nueva con al menos NICHO[0] avisos: en una de 300 avisos casi nada llega a 100 ventas
        if nueva and not abajo and h.get("total_items_in_this_category", 0) >= NICHO[0]:
            C[h["id"]]["primero"] = {"f": HOY, "por": "rama de repuestos de electrodomésticos chicos: en los de aspiradora el costo afuera fue 1/3 del precio visto (2026-12-23); aquí falta medirlo"}
    return n


def arbol(a):
    """Baja rubros (nivel 2) y subrubros (nivel 3) con la API pública de MercadoLibre, de a una consulta y con pausa. Con --hondas baja
    solo por las ramas de RAMAS_HONDAS (sus repuestos y accesorios están hasta el nivel 6) sin volver a pedir todo el árbol."""
    d = cargar()
    C, n = d["categorias"], 0
    if getattr(a, "hondas", False):
        for i, c in list(C.items()):
            if c.get("nivel") == 3 and RAMAS_HONDAS.search(c["n"]):
                k = _baja(C, i, c["n"], 4)
                n += k
                print(c["n"], "→", k, "categorías de repuestos y accesorios")
        guardar(d)
        print(n, "guardadas ·", len(C), "categorías en total. `ml_caza.py primero` lista las que se leen primero.")
        return
    for raiz, nombre in RAICES.items():
        try:
            hijos = api(raiz)["children_categories"]
        except Exception as e:
            print(nombre, "no respondió:", type(e).__name__)
            continue
        for h in hijos:
            n2 = f"{nombre} > {h['name']}"
            if vetada(n2) or h["name"].lower().startswith("otr"):
                continue
            C.setdefault(h["id"], {}).update(n=n2, nivel=2, total=h.get("total_items_in_this_category", 0))
            time.sleep(0.25)
            try:
                nietos = api(h["id"])["children_categories"]
            except Exception:
                continue
            for g in nietos:
                if vetada(f"{n2} > {g['name']}") or g["name"].lower().startswith("otr"):
                    continue
                C.setdefault(g["id"], {}).update(n=f"{n2} > {g['name']}", nivel=3, total=g.get("total_items_in_this_category", 0))
                n += 1
                if RAMAS_HONDAS.search(f"{n2} > {g['name']}"):
                    n += _baja(C, g["id"], f"{n2} > {g['name']}", 4)
        print(nombre, "listo")
        guardar(d)
    print(len(C), "categorías guardadas")


def siguiente(a):
    d = cargar()
    if not d["categorias"]:
        sys.exit("primero corre: python3 herramientas/ml_caza.py arbol")
    n = min(a.n, MAX_PAGINAS, uso(d)["paginas"])
    pausa, tope = freno(d)
    if n <= 0:
        if pausa:
            print(texto_pausa(pausa) + " Esta ronda es de mirar AFUERA: `ml_caza.py afuera -n 8` (los vistazos en AliExpress no gastan MercadoLibre; "
                  "si AliExpress también está en pausa, `afuera` lo dice).")
        else:
            print(f"Hoy ya se abrieron {d['uso'][HOY]['paginas']} páginas de más vendidos (tope de hoy {tope['paginas']}). No abras más hoy: "
                  "sigue con `ml_caza.py afuera` y `ml_caza.py abiertos`.")
        return
    if tope != TOPE_DIA:
        print(f"Semana a la mitad: MercadoLibre pidió verificación hace poco. Hoy el tope es {tope['paginas']} páginas de más vendidos y "
              f"{tope['busquedas']} búsquedas. Si vuelve a pedirla: `ml_caza.py bloqueo \"<qué salió>\"` y no se abre más.")
    falta = len(sin_piso(d)) + sum(1 for p in d["productos"] if p["estado"] in ("duda", "pista"))
    if falta >= 30 and n > 4:
        print(f"Hay {falta} productos guardados sin precio confirmado: esta ronda van solo 4 páginas nuevas. Las búsquedas son para ellos "
              "(`ml_caza.py abiertos` y `ml_caza.py afuera`).")
        n = 4
    hace30 = (dt.date.today() - dt.timedelta(days=30)).isoformat()
    hace14 = (dt.date.today() - dt.timedelta(days=14)).isoformat()
    # Una categoría entregada en 2 días distintos sin que nadie la anotara no tiene lista de más vendidos (o manda a otra página): descansa
    # 14 días y se vuelve a ofrecer. Antes se perdía para siempre, también cuando la ronda se había cortado o alguien corría esto para mirar.
    for c in d["categorias"].values():
        if c.get("ofrecidas", 0) >= 2 and c.get("ofrecida", "") < hace14:
            c.pop("ofrecidas", None)
    # 2026-12-24: una categoría FRÍA (FRIA_CON medidos y todos lejos) descansa FRIA_DIAS en vez de 30; las vecinas de una categoría donde
    # algo quedó caliente o tibio (sus hijas, hermanas y primas) se leen antes que el resto, las más cercanas primero (`ml_caza.py mapa`).
    cats = mapa(d)
    medida = {d["categorias"][i]["n"]: x for i, x in cats.items() if i in d["categorias"]}
    buenas = [(n, x["estado"]) for n, x in medida.items() if x["estado"] in ("caliente", "tibia")]
    hace_fria = (dt.date.today() - dt.timedelta(days=FRIA_DIAS)).isoformat()
    cand = [(i, c) for i, c in d["categorias"].items()
            if c.get("leida", "") < (hace_fria if cats.get(i, {}).get("estado") == "fria" else hace30) and not vetada(c["n"]) and c.get("ofrecidas", 0) < 2]
    par = {i: pariente(c["n"], buenas) for i, c in cand}
    vecina = lambda i, c: par[i][0] <= 1 and c.get("total", 0) >= NICHO[0]
    # Desde 2026-12-23: primero los NICHOS (nivel 3 con NICHO[0] a NICHO[1] avisos, del más grande al más chico). El primer día se
    # leyeron las 22 categorías más grandes (hasta 9 millones de avisos) y de 122 más vendidos no pasó ninguno: ahí está lo que
    # más vendedores copian. 1 de cada GRANDES_CADA páginas sigue siendo de las grandes, para no dejar de mirar lo masivo (hasta el
    # 2026-12-24 era 1 de cada 4: se midieron 26 productos de las grandes y ninguno quedó cerca).
    # `primero` (2026-12-23) = categoría marcada para leerse antes que el resto, con su razón (`ml_caza.py primero`). Va como nicho aunque
    # pase de NICHO[1] avisos, y entre todas ocupan la ronda menos la página de cada 4 que va a las grandes (3 de 4): están marcadas
    # con un dato medido y conviene leerlas pronto. La marca se borra sola al leerla (`anotar`).
    antes = lambda i, c: bool(c.get("primero")) or vecina(i, c)
    es_nicho = lambda i, c: antes(i, c) or (c["nivel"] >= 3 and NICHO[0] <= c.get("total", 0) <= NICHO[1])
    nichos = sorted((x for x in cand if es_nicho(*x)),
                    key=lambda x: (0 if x[1].get("primero") else 1 + par[x[0]][0] if vecina(*x) else 3, par[x[0]][1] if vecina(*x) else 0,
                                   x[1].get("leida", ""), -x[1].get("total", 0)))
    resto = sorted((x for x in cand if not es_nicho(*x)), key=lambda x: (x[1].get("leida", ""), x[1]["nivel"], -x[1].get("total", 0)))
    por_rubro, sal = {}, []

    def saca(lista):
        for k, (i, c) in enumerate(lista):
            r = "primero" if antes(i, c) else c["n"].split(" > ")[0]
            if por_rubro.get(r, 0) < (max(1, n - max(1, n // 4)) if r == "primero" else max(1, n // 4)):
                por_rubro[r] = por_rubro.get(r, 0) + 1
                return lista.pop(k)

    while len(sal) < n:
        x = saca(resto if len(sal) % GRANDES_CADA == GRANDES_CADA - 1 else nichos) or saca(nichos) or saca(resto)
        if not x:
            break
        sal.append(x)
    for i, c in sal:
        if c.get("ofrecida") != HOY:
            c["ofrecida"], c["ofrecidas"] = HOY, c.get("ofrecidas", 0) + 1
        cuantos = f"{c.get('total', 0):,}".replace(",", ".")
        cerca = medida[par[i][2]] if vecina(i, c) and not c.get("primero") else None
        print(f"{c['n']}  ({'PRIMERO' if c.get('primero') else 'VECINA DE UNA ' + cerca['estado'].upper() if cerca else 'nicho' if es_nicho(i, c) else 'grande'}, "
              f"{cuantos} avisos)\n  https://www.mercadolibre.cl/mas-vendidos/{i}"
              + (f"\n  se lee primero porque: {c['primero'].get('por', '')}" if c.get("primero") else "")
              + (f"\n  se lee antes porque en «{par[i][2]}» un producto quedó a {str(cerca['mejor']['veces']).replace('.', ',')} veces el costo máximo "
                 f"({cerca['mejor']['t'][:50]}: cuesta {F(cerca['mejor']['costo'])} y aguanta {F(cerca['mejor']['tope'])})" if cerca else ""))
    if not sal:
        print("todas las categorías se leyeron hace menos de 30 días")
    else:
        guardar(d)


def anotar(a):
    d = cargar()
    porid = {p["id"]: p for p in d["productos"]}
    cat = cid = None
    rep = False
    tot = {"paginas": 0, "nuevos": 0, "ya_estaban": 0, "marca": 0, "prohibido": 0, "poca_venta": 0}
    utiles, botados = 0, []
    for l in sys.stdin.read().splitlines():
        x = l.strip().strip('",').replace('\\"', '"').split("|")
        if x[0] == "TOP" and len(x) >= 4:
            if cid and cid in d["categorias"]:
                d["categorias"][cid]["utiles"] = utiles
            cat, cid, utiles = x[1].strip(), x[2].strip() or None, 0
            c = d["categorias"].setdefault(cid, {"n": cat, "nivel": 0, "total": 0}) if cid else None
            if c is None or c.get("leida") != HOY:      # pegar dos veces la misma página no la cuenta dos veces
                tot["paginas"] += 1
            if c is not None:
                c.update(leida=HOY, leidos=int(x[3] or 0), fuera_por_precio=int(x[4]) if len(x) > 4 and x[4].isdigit() else 0)
                c.pop("ofrecidas", None)
                c.pop("primero", None)
            rep = bool(c and SI_CAT.search(c.get("n", "")))
            continue
        # sin categoría (la página mandó a otra parte) no se guarda nada: no se sabría su comisión
        if x[0] == "SUB" or len(x) < 6 or not x[1].isdigit() or cid is None:
            continue
        pos, precio, vend, nota, i = x[0], int(x[1]), int(x[2]) if x[2].isdigit() else 0, x[3], x[4]
        t = "|".join(x[5:]).strip().rstrip("\\").strip()
        if not i or precio < PRECIO_MIN:
            continue
        por = fuera_por(t, rep)
        if por:
            tot["marca" if por.startswith("marca") else "prohibido"] += 1
            botados.append({"id": i, "t": t[:80], "p": precio, "v": vend, "por": por, "f": HOY})
        elif 0 < vend < 100:
            tot["poca_venta"] += 1
        elif i in porid:
            porid[i].update(p=precio, v=max(vend, porid[i].get("v", 0)), f=HOY)
            tot["ya_estaban"] += 1
            utiles += 1
        else:
            ruta = d["categorias"].get(cid, {}).get("n") or cat
            p = {"id": i, "t": t, "p": precio, "v": vend, "nota": float(nota) if re.fullmatch(r"\d(?:\.\d+)?", nota.strip()) else None,
                 "pos": int(pos) if pos.isdigit() else None,
                 "cat": cid, "com": comision(ruta), "f": HOY, "estado": "visto", **({"rep": True} if rep else {})}
            d["productos"].append(p)
            porid[i] = p
            tot["nuevos"] += 1
            utiles += 1
    if cid and cid in d["categorias"]:
        d["categorias"][cid]["utiles"] = utiles
    # Lo que el filtro de palabras dejó fuera queda anotado (los últimos 300) para poder revisarlo: `ml_caza.py fuera`
    botados = list({b["id"]: b for b in botados}.values())        # el mismo producto sale en varias listas: se anota una sola vez
    ya = {b["id"] for b in botados}
    d["fuera"] = ([b for b in d.get("fuera", []) if b["id"] not in ya] + botados)[-300:]
    q = uso(d, "paginas", tot["paginas"])
    guardar(d)
    print(tot, "· páginas de más vendidos que quedan para hoy:", q["paginas"])
    pausa, tope = freno(d)
    if pausa:
        print("OJO: " + texto_pausa(pausa))
    elif d["uso"][HOY]["paginas"] > tope["paginas"]:
        print(f"OJO: hoy van {d['uso'][HOY]['paginas']} páginas de más vendidos y el tope de hoy es {tope['paginas']}. No abras más hoy.")
    gordos = sorted((b for b in botados if b["v"] >= 1000), key=lambda b: -b["v"])
    if gordos:
        print("Quedaron fuera sin mirar (revisa que la palabra no esté botando algo que sí se puede vender; todos: `ml_caza.py fuera`):")
        for b in gordos[:12]:
            print(f"   +{b['v']} · {F(b['p'])} · {b['t'][:60]} → {b['por']}")


def catalogos():
    """Proveedores de fuera guardados en este computador: mayoristas de Chile y la última foto de Dropi."""
    out = []
    try:
        import mayoristas
        for x in mayoristas.todos():
            out.append({"de": x["m"], "n": x["n"], "c": x["c"], "min": x.get("min") or 1, "url": x["url"], "img": x.get("img", ""), "x": x.get("x", "")})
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
    """Proveedores cuyo nombre calza con el título de MercadoLibre y cuestan bajo el techo. Solo pistas: falta abrir su foto y su ficha.
    No trae los que ya se miraron y eran otra cosa (prov_no) ni los que dicen otra medida (pelota de 75 cm contra una de 55 cm)."""
    T = orden(p["t"])
    S, numsT, out, nml, no = set(T), {w for w in T if w[0].isdigit()}, [], unidades(p["t"]), p.get("prov_no") or {}
    for k, w in enumerate(T[:3]):                # el nombre del proveedor tiene que partir con una de las 3 primeras palabras del título
        for s in indice.get(w, ()):
            # Barrio Meiggs y Chilemayoristas comparten catálogo: mismo número y mismo nombre es lo mismo que ya se miró
            gemela = no.get(s["url"].replace("https://barriomeiggspormayor.cl/#BM", "https://chilemayoristas.cl/#CMA"), "")
            if prohibido(s["n"], p.get("rep")) or s["url"] in no or s["n"].lower() in gemela.lower() and gemela:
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
            no_calza = choque(p["t"], s["n"] + " " + s.get("x", ""), u=False)
            if no_calza:
                BOTADAS["medida"] += 1
                BOTADAS.setdefault("lista", []).append(f"{s['n'][:50]} ({s['de']}, {F(costo)}): {'; '.join(no_calza)[:60]}")
                continue
            numsN = {y for y in N if y[0].isdigit()}
            pts = len(com) / len(N) + 0.1 * len(com) - 0.1 * k - (0.3 if numsN and numsT and not (numsN & numsT) else 0)
            out.append((pts, costo, x, s))
    out.sort(key=lambda z: (-z[0], z[1]))
    vistos, sal = set(), []
    for pts, costo, x, s in out:
        if s["url"] not in vistos:
            vistos.add(s["url"])
            una = {"de": s["de"], "n": s["n"][:80], "c": costo, "unitario": s["c"], "por": round(x, 1), "min": s["min"], "url": s["url"], "img": s["img"], "pts": round(pts, 2)}
            if s.get("x"):
                una["x"] = s["x"][:140]          # lo que dice el mayorista del producto: ahí suelen estar la medida y las piezas
            if s.get("stock"):
                una["stock"] = s["stock"]
            sal.append(una)
    return sal[:4]


def va_afuera(p):
    """¿Queda para buscar en AliExpress / Alibaba? Precio confirmado, se vende (VENTAS_AFUERA o más) y el costo máximo SIN factura
    (importar es sin factura) da para traerlo."""
    return bool(p.get("piso")) and p.get("igual", "si") != "duda" and (p.get("v") or 0) >= VENTAS_AFUERA and (p.get("techo_sin_factura") or 0) >= MIN_TECHO_AFUERA


def techos(p):
    """Rehace a cuánto se vendería y hasta cuánto puede costar. Devuelve el tope para mirar pistas de proveedor: con el piso EN DUDA
    es el del precio del más vendido (lo más favorable), porque todavía no se sabe si el aviso barato es el mismo producto."""
    com = p.get("com", fm.COMISION)
    p["venta"] = min(p["p"], p.get("piso") or p["p"])
    p["techo"] = fm.techo(p["venta"], True, comision=com)
    p["techo_sin_factura"] = fm.techo(p["venta"], False, comision=com)
    return fm.techo(p["p"], True, comision=com) if p.get("igual") == "duda" else p["techo"]


def cierra(p, antes, motivo):
    """Cierra con su motivo. El costo queda como VISTO solo si alguien abrió la foto y la ficha del proveedor y era el mismo producto;
    si no, queda como pista sin revisar (la página no la muestra como "cuesta conseguirlo")."""
    ok = [s for s in antes if s.get("visto") == "igual"]
    p.pop("costo_visto", None)
    p.pop("costo_pista", None)
    if ok:
        p["costo_visto"] = min(s["c"] for s in ok)
        motivo += f"; el proveedor revisado más barato cuesta {F(p['costo_visto'])}"
    elif antes:
        b = min(antes, key=lambda s: s["c"])
        p["costo_pista"] = {"c": b["c"], "de": b["de"], "n": b["n"][:60]}
        motivo += f"; la pista de proveedor más barata cuesta {F(b['c'])} ({b['de']}) y nadie revisó si es el mismo producto"
    p.update(estado="cerrado", cerrado=HOY, prov=[], resultado=motivo)


def sin_pistas(p):
    """Un producto que se quedó sin pistas de proveedor vuelve a la fila que le toca. Botar pistas nunca lo cierra, salvo que ya tenga
    precio y ese precio no dé para traerlo de afuera. Devuelve en una frase qué pasó."""
    mucho = (p.get("v") or 0) >= VENTAS_AFUERA
    otra = "; ".join(list((p.get("prov_no") or {}).values())[:2])
    if not p.get("piso"):
        p.update(estado="visto", prov=[])
        return "sin pistas y sin piso: " + ("vuelve a los vendidos sin piso (`ml_caza.py afuera`)" if mucho else f"queda guardado (vende menos de {VENTAS_AFUERA})")
    tope = techos(p)
    if p.get("igual") == "duda" and mucho and fm.techo(p["p"], False, comision=p.get("com", fm.COMISION)) >= MIN_TECHO_AFUERA:
        p.update(estado="duda", prov=[])
        return "sin pistas: sigue EN DUDA hasta comparar las fichas"
    if va_afuera(p):
        p.update(estado="afuera", prov=[])
        return "sin pistas: queda PARA BUSCAR AFUERA (AliExpress / Alibaba)"
    poco = "" if mucho else f"; además vende poco (+{p.get('v') or 0}) para buscarlo afuera"
    if p.get("igual") == "duda":
        donde = f"al precio del más vendido ({F(p['p'])}) podría costar hasta {F(tope)}; el parecido más barato está a {F(p['piso'])}, sin confirmar que sea el mismo"
    else:
        donde = f"a {F(p['venta'])}, que es a lo que ya se vende, puede costar hasta {F(p['techo'])}"
    quien = f"ningún proveedor guardado tiene el mismo producto (los que se miraron eran otra cosa: {otra})" if otra else "ningún proveedor guardado lo tiene"
    cierra(p, [], f"nada: {donde}; {quien}{poco}")
    return "CERRADO: " + p["resultado"]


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
        por = fuera_por(p["t"], p.get("rep"))
        if por:
            p.update(estado="cerrado", cerrado=HOY, prov=[], resultado="nada: " + por)
            continue
        tope = techos(p)
        BOTADAS.pop("lista", None)
        m = parecidos(p, indice, tope) if tope else []
        p.pop("no_calzan", None)
        if BOTADAS.get("lista"):                 # pistas que no entraron por medida o piezas: a la vista, por si la herramienta leyó mal
            p["no_calzan"] = BOTADAS["lista"][:3]
        ya = {s["url"]: s for s in p.get("prov") or [] if s.get("visto")}
        for s in m:                              # lo que ya se miró (foto y ficha) no se pierde al volver a cruzar
            if s["url"] in ya:
                s.update({k: ya[s["url"]][k] for k in ("visto", "visto_nota") if k in ya[s["url"]]})
        if m:
            p.update(estado="duda" if p.get("igual") == "duda" else "pista", prov=m, cruzado=HOY)
            n += 1
        elif p["estado"] in ("pista", "duda") or p.get("piso"):
            sin_pistas(p)                        # vuelve a su fila (sin piso, en duda, afuera) o se cierra con su motivo si su precio ya no da
    guardar(d)
    print(f"{len(cat)} productos de proveedores revisados · {n} más vendidos con algún proveedor bajo el costo máximo (pistas)"
          + (f" · {BOTADAS['medida']} pistas no entraron porque dicen otra medida" if BOTADAS["medida"] else ""))


def F(x):
    return "$" + f"{x:,.0f}".replace(",", ".")


_VOCAB = None


def _vocabulario():
    """Palabras que usan los proveedores guardados en sus nombres. Una palabra del título que ninguno usa suele ser la marca o el modelo."""
    global _VOCAB
    if _VOCAB is None:
        _VOCAB = set()
        try:
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()):
                cat = catalogos()
            for s in cat:
                _VOCAB.update(orden(s["n"]))
        except Exception:
            pass
    return _VOCAB


def busqueda(t, rep=False):
    """Dirección para empezar a buscar el piso: las primeras palabras del título, enteras (no "apliqu", "lapic"), sin colores y sin la
    marca del vendedor. Es un punto de partida: la búsqueda buena lleva lo que DEFINE al producto (tipo + piezas + medida + material).
    rep = repuesto (SI_CAT): ahí la marca y el modelo del aparato ("dyson v8", "s10") SON lo que define al producto y se quedan."""
    voc = _vocabulario()
    plano = unicodedata.normalize("NFKD", (t or "").lower()).encode("ascii", "ignore").decode()
    out = []
    for w in re.findall(r"[a-z]+\d+[a-z0-9]*|[a-z]{3,}|\d+[a-z]*" if rep else r"[a-z]{3,}|\d+[a-z]*", plano):
        if rep and (MARCAS.search(w) or re.fullmatch(r"[a-z]+\d+[a-z0-9]*", w)):
            if w not in out:
                out.append(w)
            continue
        raiz = orden(w)
        if not raiz or w in out or MARCAS.search(w) or MARCA_DUDA.fullmatch(w):
            continue
        if w[0].isdigit():
            if len(re.match(r"\d+", w).group(0)) > 4:      # códigos de modelo ("492226")
                continue
        elif out and len(voc) > 500 and raiz[0] not in voc:   # la primera palabra es el nombre del producto: va siempre
            continue
        out.append(w)
    return "https://listado.mercadolibre.cl/" + "-".join(out[:6 if rep else 4] or orden(t)[:4])


def ojo(p):
    """Recordatorio de una comparación que ya se hizo mal o que se descartó: se imprime cada vez que el producto aparece en una lista."""
    x = p.get("distinto")
    return f"\n   OJO, ya se vio: el de {F(x['p'])} ({x.get('t', '')[:50]}) NO es el mismo producto: {x.get('nota', '')}" if x else ""


def abiertos(a):
    d = cargar()
    pausa = freno(d)[0]
    if pausa:
        print(texto_pausa(pausa) + " Hoy no se confirman pisos: de esta lista mira solo la foto y la ficha de cada PROVEEDOR.\n")
    ab = [p for p in d["productos"] if p["estado"] in ("pista", "duda")]
    # primero los que tienen más holgura (el proveedor más barato frente al costo máximo) y ya vendieron harto; las dudas van al final
    hol = lambda p: min((s["c"] for s in p.get("prov") or []), default=0) / max(1, p["techo"])
    ab.sort(key=lambda p: (p["estado"] == "duda", bool(p.get("piso")) is False, hol(p) > 0.7, -(p.get("v") or 0), hol(p)))
    for p in ab[:a.n]:
        ruta = d["categorias"].get(p["cat"], {}).get("n", "")
        com = p.get("com", fm.COMISION)
        hasta = (f"si el piso vale puede costar hasta {F(p['techo'])}; si no vale (precio del más vendido), hasta {F(fm.techo(p['p'], True, comision=com))}"
                 if p["estado"] == "duda" else f"puede costar hasta {F(p['techo'])} con factura / {F(p['techo_sin_factura'])} sin")
        print(f"{p['id']} · {F(p['p'])}" + (f" (piso {F(p['piso'])})" if p.get("piso") else " (FALTA EL PISO)") + f" · +{p.get('v') or '?'} vendidos · {p['t'][:70]}\n"
              f"   {ruta} · comisión {p.get('com')}% · {hasta} · {link(p['id'])}" + "".join("\n   OJO: " + x for x in avisos(p)) + ojo(p))
        if p["estado"] == "duda":
            riv = p.get("rival") or {}
            print(f"   EN DUDA: el piso de {F(p['piso'])} salió de «{riv.get('t') or 'un aviso que no quedó anotado'}»" + (f" ({link(riv['id'])})" if riv.get("id") else "")
                  + f" y no se sabe si es el mismo producto{': ' + p['igual_nota'] if p.get('igual_nota') else ''}. Abre esa ficha y la del más vendido"
                  f" (piezas, medidas, material); después: piso {p['id']} \"<línea>\" \"<link>\" --igual si|no --nota \"<qué viste>\"")
        elif not p.get("piso"):
            print(f"   piso: {busqueda(p['t'], p.get('rep'))}")
        for x in p.get("no_calzan") or []:
            print(f"   (no entró por medida o piezas: {x})")
        for k, s in enumerate(p.get("prov", []), 1):
            pack = f" (son {s['por']:g} × {F(s['unitario'])})" if s.get("por", 1) != 1 else ""
            print(f"   {k}. {'✔ igual' if s.get('visto') == 'igual' else 'sin revisar'} · {F(s['c'])}{pack} · compra mínima {max(s['min'], round(s.get('por', 1) + 0.49))} ({F(s.get('unitario', s['c']) * max(s['min'], s.get('por', 1)))}) · {s['de']} · {s['n'][:60]}"
                  + (f" — «{s['x'][:90]}»" if s.get("x") else "") + (f" · stock {s['stock']}" if s.get("stock") else "") + f" · {s['url']}"
                  + (f"\n      foto: {s['img']}" if s.get("img") else "") + (f"\n      visto: {s['visto_nota']}" if s.get("visto_nota") else "")
                  + (f"\n      OJO {ojo_material(p['t'], s['n'] + ' ' + s.get('x', ''))}" if ojo_material(p["t"], s["n"] + " " + s.get("x", "")) else ""))
    print(len(ab), "abiertos ·", sum(1 for p in ab if p["estado"] == "duda"), "en duda ·", sum(1 for p in ab if not p.get("piso")), "sin piso")
    print("ORDEN: 1º lo gratis: abre la foto y la ficha de cada proveedor y márcala con `ml_caza.py pista <id> <n> igual|distinto \"<qué viste>\"` "
          "(no gasta páginas de MercadoLibre). 2º el piso, solo de lo que quedó con una pista igual o sin pistas.")
    print("Los precios de Dropi son por unidad SIN el envío hasta la casa del dueño; los mayoristas piden compra mínima (va entre paréntesis).")


def rival_de(texto, rival=""):
    """El aviso con que se compara. `texto` es el precio solo ("6590") o la línea entera de ml_rapido.js ("6590|1000|título|MLC123|CHILE")."""
    x = [y.strip() for y in str(texto).strip().strip('",').split("|")]
    if len(x) == 1 and re.match(r"\s*\$?[\d.]+\s*\|.*\|", rival or ""):       # pegaron la línea entera en --rival: se lee igual
        x, rival = [x[0]] + [y.strip() for y in rival.strip().strip('",').split("|")][1:], ""
    r = {"p": int(re.sub(r"\D", "", x[0]) or 0), "t": rival.strip()}
    if len(x) > 1:
        r["v"] = int(re.sub(r"\D", "", x[1]) or 0)
        resto = x[2:]
        if resto and resto[-1] in ("CHILE", "INT"):
            r["origen"] = resto.pop()
        if resto and re.fullmatch(r"ML[A-Z]{1,3}-?\d{5,}", resto[-1]):
            r["id"] = resto.pop()
        r["t"] = "|".join(resto).strip() or r["t"]
    return r


def busca(d, i):
    for p in d["productos"]:
        if p["id"] == i:
            return p
    sys.exit("no existe " + i)


def piso(a):
    d = cargar()
    p = busca(d, a.id)
    if str(p.get("resultado", "")).startswith("M-"):
        sys.exit(f"{a.id} ya está a la mira ({p['resultado']}): su precio no se cambia aquí. Si la comparación estaba mala: reabrir {a.id} \"<por qué>\".")
    r = rival_de(a.precio, a.rival)
    igual, nota, por = a.igual or "duda", (a.nota or "").strip(), max(1, a.por or 1)
    if r["p"] < 500 or str(a.precio).strip().startswith("-"):
        sys.exit('falta el precio (en pesos, sin signo): piso <id> "<línea de ml_rapido.js o precio>" "<link de la búsqueda>" --igual si|mejor|duda|no --nota "<qué se comparó>"')
    if igual != "duda" and not nota:
        sys.exit('con --igual si, mejor o no hay que decir qué se comparó: --nota "15 bolsas y bomba eléctrica los dos", '
                 '--nota "es de 40×60, más grande, y cuesta menos" o --nota "trae 8 bolsas, no 15"')
    q = uso(d, "busquedas", 1, a.url)        # una misma búsqueda se cuenta una sola vez al día, aunque sirva para varios productos
    precio = r["p"] * por
    aviso = (f"{por} × " if por > 1 else "") + F(r["p"]) + (f" ({r['t'][:50]})" if r.get("t") else "")
    # lo que la herramienta ve sola en los dos títulos: medidas, piezas o material que no calzan
    falla = (choque(p["t"], r.get("t", ""), u=(por == 1)) + [ojo_material(p["t"], r.get("t", ""))]) if r.get("t") else []
    falla = [x for x in falla if x]
    if falla and igual == "mejor":
        falla = []                                # con "mejor" ya se sabe que no calzan: la nota dice en qué es más grande o más completo
    if falla and igual != "no":
        print(f"OJO: los dos títulos no calzan en: {'; '.join(falla)}. Quedó anotado; si de verdad es el mismo producto, la nota tiene que decir por qué"
              + (" (si el aviso trae menos unidades, usa --por N para multiplicar su precio)." if any("unidades" in x for x in falla) else "."))
    if igual == "no":
        p["distinto"] = {"p": r["p"], "t": r.get("t", "")[:110], "id": r.get("id", ""), "nota": nota, "url": a.url, "f": HOY}
        print(f"{a.id}: anotado que el de {aviso} NO es el mismo producto: {nota}. El precio no cambia.\n"
              "   Sigue en la misma lista: el más barato con 100+ vendidos que tenga las MISMAS piezas, medida y material → piso … --igual si "
              "(o uno más grande o más completo que cueste menos → --igual mejor). "
              "Si no hay ninguno, el piso es el precio del propio más vendido (--igual si --nota \"no hay otro igual con 100+ vendidos\").")
    else:
        riv = {k: (r[k][:110] if k == "t" else r[k]) for k in ("id", "t", "v", "origen") if r.get(k)}
        if por > 1:
            riv.update(p=r["p"], por=por)
        if falla:
            riv["ojo"] = "; ".join(falla)[:160]
        if precio > p["p"]:                       # el igual más barato es más caro que el más vendido: el piso es el más vendido
            riv["p"] = r["p"]
        p.update(piso=min(precio, p["p"]), piso_url=a.url, piso_fecha=HOY, igual=igual, igual_nota=nota, rival=riv)
        for k in ("resultado", "cerrado"):       # si estaba cerrado, este precio lo vuelve a evaluar desde cero
            p.pop(k, None)
        tope = techos(p)
        antes = p.get("prov") or []
        quedan = [s for s in antes if s["c"] <= tope]
        mucho = (p.get("v") or 0) >= VENTAS_AFUERA
        tope_sf = fm.techo(p["p"], False, comision=p.get("com", fm.COMISION))     # lo más que podría costar trayéndolo, al precio del más vendido
        base = f"{a.id}: se vendería a {F(p['venta'])} → puede costar hasta {F(p['techo'])} con factura / {F(p['techo_sin_factura'])} sin. "
        if precio > p["p"]:
            base += f"(El aviso anotado, {F(precio)}, es más caro que el más vendido: el precio que vale es el del más vendido, {F(p['p'])}.) "
        if igual == "duda" and (quedan or (mucho and tope_sf >= MIN_TECHO_AFUERA)):
            p.update(estado="duda", prov=quedan)
            print(base + f"PERO no está confirmado que el de {aviso} sea el mismo producto: queda EN DUDA y no se cierra.\n"
                  f"   Abre su ficha{' (' + link(r['id']) + ')' if r.get('id') else ''} y la del más vendido ({link(a.id)}): piezas, medidas y material "
                  "(son 2 páginas: `ml_caza.py conto busquedas 2`). Después: piso … --igual si|no --nota \"<qué viste>\".")
        elif igual == "duda":
            por_que = (f"ni vendiéndolo al precio del más vendido ({F(p['p'])}) da: podría costar hasta {F(tope)}, y con envío e IVA eso no alcanza ni trayéndolo de afuera"
                       if tope_sf < MIN_TECHO_AFUERA else
                       f"vende poco (+{p.get('v') or 0}) y ningún proveedor guardado lo tiene bajo {F(tope)}, que es lo que podría costar vendiéndolo al precio del más vendido")
            cierra(p, antes, f"nada: {por_que}. El parecido más barato está a {aviso}, sin confirmar que sea el mismo")
            print(base + "CERRADO: " + p["resultado"])
        elif quedan:
            p.update(estado="pista", prov=quedan)
            falta = sum(1 for s in quedan if s.get("visto") != "igual")
            print(base + f"Siguen sirviendo {len(quedan)} pistas de proveedor" + (f"; {falta} sin revisar: abre su foto y su ficha y márcalas con `ml_caza.py pista`." if falta else ", ya revisadas: haz la cuenta con formula_ml.py."))
        elif va_afuera(p):
            p.update(estado="afuera", prov=[])
            if antes:
                p["local"] = f"la pista de proveedor más barata cuesta {F(min(s['c'] for s in antes))}"
            print(base + "Ningún proveedor guardado sirve: queda PARA BUSCAR AFUERA (AliExpress / Alibaba).")
        else:
            motivo = (f"nada: en MercadoLibre {'ya se vende uno más grande o más completo a' if igual == 'mejor' else 'el mismo producto más barato que ya vende está a'} "
                      f"{aviso}; a ese precio puede costar hasta {F(p['techo'])}")
            if precio > p["p"]:
                motivo = f"nada: no hay un aviso igual más barato que el más vendido ({F(p['p'])}); a ese precio puede costar hasta {F(p['techo'])}"
            if (p.get("techo_sin_factura") or 0) >= MIN_TECHO_AFUERA and not mucho:
                motivo += f"; ningún proveedor guardado lo tiene y vende poco (+{p.get('v') or 0}) para buscarlo afuera"
            cierra(p, antes, motivo)
            print(base + "CERRADO: " + p["resultado"])
    c = (p.get("afuera_costo") or {}).get("c")
    if c and igual in ("si", "mejor"):            # ya se sabía cuánto cuesta afuera: con el piso confirmado se decide solo
        if c <= (p.get("techo_sin_factura") or 0):
            if p["estado"] == "cerrado":          # la regla lo había cerrado (vende poco, sin pistas), pero afuera da: se sigue
                for k in ("resultado", "cerrado", "costo_visto", "costo_pista"):
                    p.pop(k, None)
            if p["estado"] != "pista":
                p["estado"] = "afuera"
            print(f"   Con el costo de afuera ya anotado ({F(c)}) LA CUENTA DE UNA VENTA PASA a {F(p['venta'])}. Falta la compra completa: "
                  f"python3 herramientas/formula_ml.py {p['venta']} {c} --comision {p.get('com', fm.COMISION)} --peso <kg con caja> --unidades <n>; "
                  "si `pasa_todo` es true (o le falta poco), a la mira (paso 8).")
        elif p["estado"] == "afuera":
            cierra(p, [], f"nada: {'ya se vende uno más grande o más completo a' if igual == 'mejor' else 'el mismo producto ya se vende a'} {aviso}; "
                          f"a ese precio puede costar hasta {F(p['techo_sin_factura'])} y traerlo de afuera cuesta {F(c)}")
            p["costo_visto"] = c
            print("   CERRADO con el costo de afuera que ya estaba anotado: " + p["resultado"])
        elif p["estado"] == "cerrado":            # lo cerró la regla por su precio: se deja dicho también cuánto cuesta afuera
            p["costo_visto"] = c
            p["resultado"] += f"; traerlo de afuera cuesta {F(c)}"
    guardar(d)
    if q["busquedas"] <= 0:
        fp, ft = freno(d)
        print("OJO: " + texto_pausa(fp) if fp else
              f"Tope de búsquedas en MercadoLibre alcanzado (hoy {ft['busquedas']}): no abras más búsquedas hoy.")


def pista(a):
    """Lo que se vio al abrir la foto y la ficha de una pista de proveedor: igual o distinto. Botar una pista nunca cierra el producto por sí
    solo: si no queda ninguna, el producto vuelve a su fila (falta el piso, buscar afuera) y solo se cierra si su precio ya no da."""
    d = cargar()
    p = busca(d, a.id)
    prov = p.get("prov") or []
    cuales = list(range(len(prov))) if a.n == "todas" else [int(a.n) - 1] if a.n.isdigit() else []
    if not cuales or any(not 0 <= i < len(prov) for i in cuales):
        sys.exit(f"{a.id} tiene {len(prov)} pistas: di cuál (1 a {len(prov)}) o 'todas'. Se ven con `ml_caza.py abiertos`.")
    nota = a.nota.strip()
    if a.que == "igual":
        for i in cuales:
            prov[i].update(visto="igual", visto_nota=nota)
        print(f"{a.id}: {len(cuales)} pista(s) marcadas como el MISMO producto ({nota}). Lo que no se pudo ver (material, peso) se escribe 'sin confirmar' en la nota.")
    else:
        no = p.setdefault("prov_no", {})
        for i in sorted(cuales, reverse=True):
            s = prov.pop(i)
            no[s["url"]] = f"{s['n'][:50]}: {nota}"[:160]
        p["prov"] = prov
        print(f"{a.id}: {len(cuales)} pista(s) botadas (eran otra cosa: {nota}). " + (sin_pistas(p) if not prov else f"Quedan {len(prov)}."))
    guardar(d)


def reabrir(a):
    """Reabre un producto cerrado con una comparación mala. --sin_piso: el aviso barato era otro producto (queda anotado como 'distinto' y el
    piso se saca de nuevo). --duda: no se sabe si era el mismo. Sin ninguna: el piso estaba bien y se cerró por una pista de proveedor falsa."""
    d = cargar()
    p = busca(d, a.id)
    motivo = a.motivo.strip()
    if a.sin_piso and p.get("piso"):
        riv = p.get("rival") or {}
        p["distinto"] = {"p": p["piso"], "t": riv.get("t", ""), "id": riv.get("id", ""), "nota": motivo, "url": p.get("piso_url", ""), "f": HOY}
        for k in ("piso", "piso_url", "piso_fecha", "igual", "igual_nota", "rival"):
            p.pop(k, None)
    elif a.duda and p.get("piso"):
        p.update(igual="duda", igual_nota=motivo)
    for k in ("resultado", "cerrado", "costo_visto", "costo_pista", "local"):
        p.pop(k, None)
    p.update(reabierto={"f": HOY, "por": motivo}, prov=[])
    techos(p)
    p["estado"] = "visto" if not p.get("piso") else "duda" if p.get("igual") == "duda" else "afuera" if va_afuera(p) else "visto"
    guardar(d)
    print(f"{a.id} reabierto → {p['estado']}. Corre `ml_caza.py cruzar` para volver a traer sus pistas de proveedor."
          + ("" if p["estado"] != "visto" or not p.get("piso") else " OJO: con ese piso no da para buscar afuera; si no aparece una pista, ciérralo de nuevo."))


def afuera(a):
    """Lo que falta mirar en AliExpress / Alibaba: tiene precio piso, se vende harto y ningún proveedor de Chile guardado da la cuenta."""
    d = cargar()
    pausa = freno(d)[0]
    pali, lento_ali = pausa_ali(_uso_leer(d))
    if pausa:
        print(texto_pausa(pausa) + ("" if pali else f" Mirar afuera sí se puede: los vistazos en AliExpress no gastan MercadoLibre ({VISTAZOS} por ronda, no más).")
              + " Los links de `piso` y de las fichas de MercadoLibre que salen abajo NO se abren hasta que termine la pausa.\n")
    if pali:
        print(texto_pausa_ali(pali) + " Hoy no hay vistazos ni revisiones a fondo en AliExpress: la lista no se muestra hasta que termine. "
              "Sigue lo que no lo necesita: Biblioteca de anuncios de Meta, tiendas (espía), catálogos guardados (`cruzar`), Dropi y Alibaba.\n")
        a.n = 0
    elif lento_ali:
        a.n = min(a.n, VISTAZOS // 2)
        print(f"AliExpress va a la mitad por una semana porque pidió una verificación: {VISTAZOS // 2} vistazos y 2 revisiones a fondo por ronda, "
              "y sin abrir páginas en ráfaga. Si la vuelve a pedir: `ml_caza.py bloqueo \"<qué salió>\" --sitio aliexpress`.\n")
    # primero los livianos y de todo el año; dentro de eso, los que venden lo suficiente (sobre VENTAS_TOPE da igual) y dejan más espacio para el costo
    ab = sorted((p for p in d["productos"] if p["estado"] == "afuera"),
                key=lambda p: (len(peros(p["t"], p.get("rep"))), -min(p.get("v") or 0, VENTAS_TOPE), -round((p.get("techo_sin_factura") or 0) / max(1, p.get("venta") or p["p"]), 3)))
    for p in ab[:a.n]:
        ruta = d["categorias"].get(p["cat"], {}).get("n", "")
        riv = p.get("rival") or {}
        print(f"{p['id']} · piso {F(p['piso'])} · +{p.get('v') or '?'} vendidos · {p['t'][:70]}\n"
              f"   {ruta} · comisión {p.get('com')}% · puesto en Chile con IVA puede costar hasta {F(p['techo_sin_factura'])} (sin factura) · {link(p['id'])}"
              + (f"\n   el piso salió de: {str(riv.get('por')) + ' × ' if riv.get('por') else ''}«{riv['t']}»" + (f" — {p['igual_nota']}" if p.get("igual_nota") else "") if riv.get("t") else "")
              + "".join("\n   OJO: " + x for x in avisos(p))
              + (f"\n   en Chile: {p['local']}" if p.get("local") else "") + ojo(p))
    fila = fila_afuera(d)
    sin = [p for g, p in fila if g != 9]
    grupo = {p["id"]: g for g, p in fila}
    duermen = sum(1 for g, p in fila if g == 9)
    r = piso_tipico(d)
    con = [p for p in sin if p.get("afuera_costo")]
    mirar = [p for p in sin if not p.get("afuera_costo")]
    print(len(ab), "para buscar afuera con el piso confirmado ·", len(mirar), "vendidos sin piso que también se miran afuera " + ("cuando termine la pausa de AliExpress ·" if pali else "YA (no gasta MercadoLibre) ·"),
          len(con), "con costo de afuera anotado, esperando su piso ·", duermen, "duermen (su categoría está fría: `ml_caza.py mapa`) · "
          "búsquedas de MercadoLibre que quedan hoy:", uso(d)["busquedas"])
    for p in con[:a.n]:
        print(f"   FALTA SOLO EL PISO (primero estos): {p['id']} · {F(p['p'])} · +{p['v']} · {p['t'][:60]} · afuera cuesta {F(p['afuera_costo']['c'])} · piso: {busqueda(p['t'], p.get('rep'))}")
    if mirar and not pali:
        print(f"Sin piso todavía, para mirar afuera (el mismo producto más barato suele estar al {round(r * 100)}% del precio del más vendido).\n"
              f"VISTAZO primero ({VISTAZOS // 2 if lento_ali else VISTAZOS} por ronda): una búsqueda afuera; anota LO MÁS PARECIDO que traiga lo mismo o MENOS (nunca más) y, de eso, el aviso más barato → "
              "`costo <id> <pesos> \"<link>\" --parecido --nota \"<qué trae ese>\"`. Si ni ese da, se cierra solo; si no queda descartado, se mira a fondo.")
    for p in mirar[:a.n]:
        t1, t2 = topes_sin_piso(p, r)
        par = p.get("afuera_parecido") or {}
        print(f"   {p['id']} · {F(p['p'])} · +{p['v']} · {p['t'][:60]} · puesto en Chile puede costar hasta {F(t1)} al precio del más vendido y {F(t2)} con el piso típico"
              + (f" · A FONDO: el vistazo no lo descartó (el parecido más barato cuesta {F(par['c'])}: {par.get('nota', '')[:60]})" if par.get("c") else "")
              + (" · EXPLORAR: es el primero de una categoría sin nada medido" if grupo.get(p["id"]) == 2 else "")
              + (" · OJO: sobre $60.000, el tope del dueño" if p["p"] > fm.TOPE_PRECIO_DUENO else "")
              + "".join(" · OJO: " + x for x in avisos(p)) + f" · {link(p['id'])} · piso: {busqueda(p['t'], p.get('rep'))}" + ojo(p)
              + "".join(f"\n      (no entró por medida o piezas: {x})" for x in p.get("no_calzan") or []))
    print("Cuenta de importar: python3 herramientas/formula_ml.py <piso> --clp <precio en pesos> --envio_clp <envío de todo el pedido> --unidades <n> --comision <%>"
          "   (si el precio está en dólares: --usd, --envio_usd y --dolar)\n"
          "Anota lo que cuesta afuera, con o sin piso: python3 herramientas/ml_caza.py costo <id> <pesos por unidad, puesto en Chile con IVA> \"<link>\" "
          "--nota \"<piezas, medida y material del de afuera>\"")


def costo(a):
    """Lo que cuesta traer el MISMO producto de afuera, por unidad, puesto en Chile con IVA. Se anota con o sin piso: las búsquedas de
    MercadoLibre son pocas (40 al día) y mirar afuera no gasta ninguna, así que el piso se busca solo para lo que afuera sí da."""
    nota = (a.nota or "").strip()
    if a.clp < 100:
        sys.exit("costo: van los pesos por unidad, puesto en Chile con IVA (el `costo_clp` que imprime formula_ml.py con --clp o --usd)")
    if not re.match(r"https?://", a.url) or re.search(r"mercadoli[bv]re\.", a.url):
        sys.exit("costo: falta el link del proveedor de afuera (AliExpress, Alibaba u otro). Un aviso de MercadoLibre no sirve como costo.")
    if len(nota) < 15:
        sys.exit('costo: en --nota va qué trae el de afuera, para saber que es el mismo producto: piezas, medida y material '
                 '("12 bolsas 50×60 de PA+PE con bomba manual; precio para 20 unidades con envío")')
    d = cargar()
    p = busca(d, a.id)
    if p["estado"] == "cerrado":
        sys.exit(f"{a.id} está cerrado ({str(p.get('resultado', ''))[:90]}). Si hay que mirarlo de nuevo: reabrir {a.id} \"<por qué>\".")
    com = p.get("com", fm.COMISION)
    if a.parecido:
        # Vistazo: lo más parecido que trae lo mismo o MENOS (de eso, el más barato). No prueba que el producto dé (para eso hay que encontrar el igual);
        # sirve para cerrar rápido lo que está lejos: si ni el parecido más simple da con holgura, el igual tampoco.
        conf = bool(p.get("piso")) and p.get("igual") in ("si", "mejor")
        ref = min(p["p"], p["piso"]) if conf else p["p"]
        tope = fm.techo(ref, False, comision=com)
        donde = f"a {F(ref)}, que es a lo que ya se vende," if conf else f"al precio del más vendido ({F(ref)})"
        p["afuera_parecido"] = {"c": a.clp, "url": a.url, "nota": nota[:200], "f": HOY}
        if a.clp > HOLGURA_PARECIDO * tope:
            cierra(p, [], f"nada: ni el parecido más barato de afuera da: cuesta {F(a.clp)} por unidad puesto en Chile ({nota[:90]}) y {donde} "
                          f"podría costar hasta {F(tope)}; el mismo producto cuesta eso o más")
            print(f"{a.id}: CERRADO con un vistazo, sin gastar una búsqueda de MercadoLibre: {p['resultado']}")
        else:
            print(f"{a.id}: el parecido más barato de afuera cuesta {F(a.clp)} y {donde} puede costar hasta {F(tope)}: NO QUEDA DESCARTADO "
                  "(eso no prueba que dé: el parecido trae lo mismo o menos). Si en la búsqueda había uno MÁS parecido que también trae lo mismo o menos "
                  "(más piezas sin pasarse, la medida justa, el mismo material), anótalo en vez de este con --parecido: mientras más se parece, más cierra. "
                  "Si no lo hay, a fondo: encuentra el MISMO producto (mismas piezas, medida y material), lee sus reseñas de 1 a 3 estrellas y anótalo con "
                  "`costo` sin --parecido, con --estrellas, --resenas, --vendidos y --quejas.")
        guardar(d)
        return
    p.pop("afuera_parecido", None)                # el costo del mismo producto reemplaza al vistazo
    cal = {k: getattr(a, k) for k in ("estrellas", "resenas", "vendidos") if getattr(a, k) is not None}
    if (a.quejas or "").strip():
        cal["quejas"] = a.quejas.strip()[:200]
    p["afuera_costo"] = dict({"c": a.clp, "url": a.url, "nota": nota[:200], "f": HOY}, **({"unidades": a.unidades} if a.unidades else {}), **cal)
    p["afuera_costo"]["calidad"] = calidad_de(p["afuera_costo"])
    de = f"traerlo de afuera cuesta {F(a.clp)} por unidad puesto en Chile ({nota[:90]})"
    if p.get("piso") and p.get("igual") in ("si", "mejor"):
        techos(p)
        tope = p.get("techo_sin_factura") or 0
        if a.clp <= tope:
            print(f"{a.id}: {de}. A {F(p['venta'])}, que es a lo que ya se vende, puede costar hasta {F(tope)}: LA CUENTA DE UNA VENTA PASA.\n"
                  f"   Falta la compra completa: python3 herramientas/formula_ml.py {p['venta']} {a.clp} --comision {com} --peso <kg con caja> --unidades <n>. "
                  "Si `pasa_todo` es true (o le falta poco), anótalo a la mira (paso 8).")
        else:
            cierra(p, [], f"nada: {de} y a {F(p['venta'])}, que es a lo que ya se vende, podría costar hasta {F(tope)}")
            p["costo_visto"] = a.clp
            print(f"{a.id}: CERRADO: {p['resultado']}")
    else:
        tope = fm.techo(p["p"], False, comision=com)
        tip = fm.techo(round(p["p"] * piso_tipico(d)), False, comision=com)
        if a.clp > tope:
            cierra(p, [], f"nada: {de} y ni vendiéndolo al precio del más vendido ({F(p['p'])}) da: podría costar hasta {F(tope)}")
            p["costo_visto"] = a.clp
            print(f"{a.id}: CERRADO sin gastar una búsqueda de MercadoLibre: {p['resultado']}")
        else:
            print(f"{a.id}: {de}. Al precio del más vendido ({F(p['p'])}) da: puede costar hasta {F(tope)}"
                  + (f"; con el piso típico solo hasta {F(tip)}, así que depende de su piso" if a.clp > tip else "; y da también con el piso típico") + ".\n"
                  + ("   Su piso está EN DUDA: abre las dos fichas y confírmalo (`ml_caza.py abiertos`)." if p.get("piso") else f"   Falta su piso y queda PRIMERO en la fila: {busqueda(p['t'], p.get('rep'))}"))
    if p["estado"] != "cerrado":                  # sigue vivo: la calidad del aviso de afuera es parte de la prueba
        cq = p["afuera_costo"]["calidad"]
        print("   CALIDAD del aviso de afuera: " + cq + ("" if cq == "ok" else
              f". Un producto no va a la mira sin esto: nota {str(CALIDAD_AFUERA['estrellas']).replace('.', ',')} o más, {CALIDAD_AFUERA['resenas']}+ reseñas, "
              f"{CALIDAD_AFUERA['vendidos']}+ vendidos y la queja más repetida (--estrellas --resenas --vendidos --quejas)."))
    guardar(d)


def cerrar(a):
    """Dos formas de terminar: "M-00N" (quedó a la mira con ese número) o "nada: <por qué, con precios>"."""
    if not re.match(r"M-\d{3}\b|nada: \S", a.resultado):
        sys.exit('el resultado tiene que ser "M-00N" (quedó a la mira) o empezar con "nada: " y decir por qué, con precios. Ejemplo: '
                 'cerrar MLC123 "nada: el mismo se vende a $6.590 y en Dropi cuesta $7.500" --costo 7500')
    d = cargar()
    p = busca(d, a.id)
    p.update(estado="cerrado", resultado=a.resultado, cerrado=HOY, prov=[])
    if a.costo:                              # solo si se abrió la foto y la ficha de ese proveedor y es el mismo producto
        p["costo_visto"] = a.costo
        p.pop("costo_pista", None)
    guardar(d)
    print(a.id, "cerrado")


def fuera(a):
    """Lo que el filtro de palabras dejó fuera sin mirarlo, agrupado por el motivo. Es para revisar el filtro, no para trabajar productos."""
    d = cargar()
    g = {}
    for b in d.get("fuera", []):
        g.setdefault(b["por"], []).append(b)
    for por, bs in sorted(g.items(), key=lambda kv: -sum(b["v"] for b in kv[1])):
        print(f"{len(bs)} × {por}")
        for b in sorted(bs, key=lambda b: -b["v"])[:a.n]:
            print(f"   +{b['v']} · {F(b['p'])} · {b['t'][:70]} · {link(b['id'])}")
    print(len(d.get("fuera", [])), "títulos fuera sin mirar. Si una palabra botó algo que sí se puede vender: corrige PROHIBIDO o MARCAS en ml_caza.py "
          "(con borde \\b) y vuelve a leer esa categoría.")


def primero(a):
    """Marca una categoría para leerse antes que el resto (o le quita la marca). Sin argumentos lista las marcadas."""
    d = cargar()
    C = d["categorias"]
    if not a.id:
        marcadas = [(i, c) for i, c in C.items() if c.get("primero")]
        for i, c in sorted(marcadas, key=lambda x: -x[1].get("total", 0)):
            print(f"{i} · {c['n']} · {c.get('total', 0):,} avisos".replace(",", ".") + f" · desde {c['primero'].get('f', '')} · {c['primero'].get('por', '')}")
        print(len(marcadas), "categorías se leen primero (3 de cada 4 páginas de la ronda). Se desmarcan solas al leerlas.")
        return
    if a.id not in C:
        sys.exit(f"{a.id} no está en el árbol. Las categorías se ven en datos/ml_caza.json → categorias (`ml_caza.py arbol` las baja).")
    if a.quitar:
        C[a.id].pop("primero", None)
        print(f"{C[a.id]['n']}: ya no va primero")
    else:
        if vetada(C[a.id]["n"]):
            sys.exit(f"{C[a.id]['n']} está vetada (regla del dueño o no sirve para una prueba chica): no se puede poner primero.")
        if len((a.motivo or "").strip()) < 15:
            sys.exit('primero: falta el motivo, con el dato que lo respalda ("afuera cuesta 1/4: kit X $4.800 contra $15.000 en MercadoLibre")')
        C[a.id]["primero"] = {"f": HOY, "por": a.motivo.strip()[:200]}
        print(f"{C[a.id]['n']}: se lee primero ({a.motivo.strip()[:80]})")
    guardar(d)


def ver_mapa(a):
    """Lo medido, por categoría: cuántos productos tienen su costo, cuál quedó más cerca y en qué estado quedó la categoría."""
    d = cargar()
    cats = mapa(d)
    C = d["categorias"]
    veces = lambda m: str(m["veces"]).replace(".", ",")
    for i, x in sorted(cats.items(), key=lambda kv: kv[1]["mejor"]["veces"]):
        m = x["mejor"]
        print(f"{x['estado'].upper():11} · {C.get(i, {}).get('n', i)} · {x['n']} medido{'s' if x['n'] != 1 else ''} · el más cerca: {veces(m)} veces el costo máximo "
              f"({m['t'][:50]}: cuesta {F(m['costo'])}{' o más (vistazo)' if m['clase'] == 'parecido' else ''} y aguanta {F(m['tope'])} "
              f"{'a su piso' if m['piso'] else 'al precio del más vendido'})"
              + (" · OJO: es un vistazo que no descartó; falta el costo del mismo producto, todavía no está cerca" if m["clase"] == "parecido" and m.get("abierto") else ""))
    n = {e: sum(1 for x in cats.values() if x["estado"] == e) for e in ("caliente", "tibia", "pocos datos", "fria")}
    print(f"{len(cats)} categorías con algo medido: {n['caliente']} calientes (uno pasa la cuenta de una venta) · {n['tibia']} tibias (uno quedó a "
          f"{str(CERCA).replace('.', ',')} veces o menos) · {n['pocos datos']} con pocos datos · {n['fria']} frías ({FRIA_CON}+ medidos y todos a más de {LEJOS:g} veces). "
          f"Duermen {len(sin_piso(d, dormidos=True))} productos de categorías frías. Lo medido vale {FRIA_DIAS} días.")
    for i, x in sorted(cats.items(), key=lambda kv: (kv[1]["estado"] != "caliente", kv[1]["mejor"]["veces"])):
        if x["estado"] in ("caliente", "tibia"):
            print(f"   {x['estado']}: {C.get(i, {}).get('n', i)} → sus hijas, hermanas y primas se leen antes que el resto (`ml_caza.py siguiente`)")


def ver_criterios(a):
    for c in criterios():
        print(f"- {c['que']}: {c['valor']} (antes: {c['antes']}). {c['por']}")
    print(f"Reglas de plata del dueño (no cambian aquí): gana 20% y al menos {F(fm.MIN_GANANCIA)} por venta, cuesta 40% del precio o menos, "
          f"la compra de prueba cabe en {F(fm.TOPE_PRUEBA)} y sobre {F(fm.TOPE_PRECIO_DUENO)} se le pregunta.")


def ver_bloqueo(a):
    """`bloqueo "<qué salió>"`: MercadoLibre pidió verificación, captcha o dijo "actividad inusual". Deja la pausa anotada para todos."""
    if len(a.que.strip()) < 4:
        sys.exit('bloqueo: escribe qué salió, por ejemplo: bloqueo "captcha en la primera búsqueda"')
    if getattr(a, "sitio", "mercadolibre") == "aliexpress":
        p = bloquear_ali(a.que)
        print(texto_pausa_ali(p))
        print("Anota en la ronda `\"aliexpress\":\"bloqueado\"` (solo en la ronda en que apareció) y dilo en la primera línea de tu resumen. "
              "Sigue con lo que no necesita AliExpress: Biblioteca de anuncios de Meta, tiendas (espía), catálogos guardados (`cruzar`), Dropi y Alibaba.")
        return
    p = bloquear(a.que)
    print(texto_pausa(p))
    print("Anota en la ronda `\"mercadolibre\":\"bloqueado\"` (solo en la ronda en que apareció) y dilo en tu resumen: el dueño tiene que saberlo, "
          "el Chrome tiene abierta su cuenta. Sigue con lo que no necesita MercadoLibre: `ml_caza.py afuera -n 8` (vistazos en AliExpress), "
          "tiendas y Biblioteca de Meta.")


def resumen(a):
    d = cargar()
    guardar(d)
    print(json.dumps(dict(d["resumen"], quedan_hoy=uso(d)), ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("arbol"); b.add_argument("--hondas", action="store_true"); b.set_defaults(f=arbol)
    b = sp.add_parser("primero"); b.add_argument("id", nargs="?", default=""); b.add_argument("motivo", nargs="?", default="")
    b.add_argument("--quitar", action="store_true"); b.set_defaults(f=primero)
    b = sp.add_parser("siguiente"); b.add_argument("n", type=int, nargs="?", default=8); b.set_defaults(f=siguiente)
    sp.add_parser("anotar").set_defaults(f=anotar)
    sp.add_parser("cruzar").set_defaults(f=cruzar)
    b = sp.add_parser("abiertos"); b.add_argument("-n", type=int, default=15); b.set_defaults(f=abiertos)
    b = sp.add_parser("piso"); b.add_argument("id"); b.add_argument("precio"); b.add_argument("url", nargs="?", default="")
    b.add_argument("--igual", choices=IGUALES); b.add_argument("--nota", default=""); b.add_argument("--rival", default="")
    b.add_argument("--por", type=int, default=1, help="el aviso trae 1 y este producto trae N: el precio del aviso se multiplica por N")
    b.set_defaults(f=piso)
    b = sp.add_parser("fuera"); b.add_argument("-n", type=int, default=8); b.set_defaults(f=fuera)
    b = sp.add_parser("pista"); b.add_argument("id"); b.add_argument("n"); b.add_argument("que", choices=("igual", "distinto")); b.add_argument("nota"); b.set_defaults(f=pista)
    b = sp.add_parser("reabrir"); b.add_argument("id"); b.add_argument("motivo"); b.add_argument("--sin_piso", action="store_true"); b.add_argument("--duda", action="store_true")
    b.set_defaults(f=reabrir)
    b = sp.add_parser("afuera"); b.add_argument("-n", type=int, default=5); b.set_defaults(f=afuera)
    b = sp.add_parser("costo"); b.add_argument("id"); b.add_argument("clp", type=int); b.add_argument("url"); b.add_argument("--nota", default="")
    b.add_argument("--unidades", type=int)
    b.add_argument("--parecido", action="store_true", help="vistazo: lo más parecido que trae lo mismo o menos, y de eso el más barato (no el mismo producto)")
    b.add_argument("--estrellas", type=float, help="nota del aviso de afuera (4.8)"); b.add_argument("--resenas", type=int, help="cuántas reseñas tiene")
    b.add_argument("--vendidos", type=int, help="cuántos vendió ese aviso"); b.add_argument("--quejas", default="", help="la queja que más se repite en 1 a 3 estrellas")
    b.set_defaults(f=costo)
    sp.add_parser("mapa").set_defaults(f=ver_mapa)
    sp.add_parser("criterios").set_defaults(f=ver_criterios)
    b = sp.add_parser("cerrar"); b.add_argument("id"); b.add_argument("resultado"); b.add_argument("--costo", type=int); b.set_defaults(f=cerrar)
    sp.add_parser("resumen").set_defaults(f=resumen)
    sp.add_parser("cupo").set_defaults(f=lambda a: print(json.dumps(cupo(), ensure_ascii=False)))
    b = sp.add_parser("conto"); b.add_argument("que", choices=list(TOPE_DIA)); b.add_argument("n", type=int)
    b.set_defaults(f=lambda a: print("quedan hoy:", contar(a.que, a.n)) if a.n > 0 else sys.exit("conto: el número de páginas tiene que ser 1 o más"))
    b = sp.add_parser("bloqueo"); b.add_argument("que"); b.add_argument("--sitio", choices=["mercadolibre", "aliexpress"], default="mercadolibre")
    b.set_defaults(f=ver_bloqueo)
    a = ap.parse_args()
    a.f(a)
