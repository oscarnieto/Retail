"""Genera la página de una ciudad (<slug>.html) y sus reglas CSS a partir
de los datos exportados de Figma.

Uso (desde la raíz del proyecto):
    python3 -I .claude/herramientas/generar_ciudad.py madrid

Lee:
  .claude/herramientas/datos/<slug>.json           bloques de operaciones (Figma)
  .claude/herramientas/datos/<slug>-apertura.json  textos de la apertura
Escribe:
  <slug>.html
  css/estilos.css  (sustituye el bloque entre los marcadores de la ciudad)

Las fotos deben estar en img/<slug>/NN.avif + NN.jpg (recorte de Figma a 2x)
y la apertura en img/<slug>/fondo.* y recorte.*.
"""
import html
import json
import os
import re
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Espacio entre grupos de operaciones en escritorio (px de Figma a 1440),
# igual para todos (pedido expresamente). Tras reducirlo en Figma (8-12-2026)
# quedó entre 52 y 216 (mediana 107): se usa 104. Antes del primer grupo y
# tras el último se mantiene Figma.
ENTRE_GRUPOS = 104

# Efectos de ScrollKit en las fotos (valores de la demo del kit, pedidos
# expresamente): E16 data-image-move="25", E17 data-zoom="1.35", E18 cortina.
E16_MOVE = "25"
E17_ZOOM = "1.35"
E18_RETRASO = "0.2"  # segunda foto de una misma fila

# Efectos de la portada de cada ciudad (pedidos expresamente, 9-12-2026):
# la cabecera baja desde arriba (E13 «up» con recorrido negativo), textos y
# cifras suben escalonados (E13 «up») y la foto lleva parallax suave (E16) y
# zoom al hacer scroll (E17 de 1 a HERO_ZOOM desde arriba del todo, para que
# al cargar la foto se vea a su tamaño, como en Figma).
CABECERA_BAJA = "-60"
HERO_MOVE = "12"
HERO_ZOOM = "1.1"
# data-start="top bottom": todo lo de la portada está a la vista al cargar, y
# lo que queda por debajo del 85 % de la pantalla no entraría hasta hacer scroll
def sube(retraso):
    return f' data-reveal="up" data-delay="{retraso}" data-start="top bottom"'
def foto_hero(clase, picture, sangria=6):
    """Capas de la foto de portada: zoom (E17) › parallax (E16) › picture."""
    s = " " * sangria
    picture = "\n".join(s + "    " + l.strip() if i in (0, 3) else s + "      " + l.strip()
                         for i, l in enumerate(picture.strip().splitlines()))
    return (f'<div class="{clase}" data-zoom="1" data-to="{HERO_ZOOM}" data-start="top top">\n'
            f'{s}  <div class="{clase.split("__")[0]}__mueve" data-media data-image-move="{HERO_MOVE}">\n'
            f'{picture}\n'
            f'{s}  </div>\n'
            f'{s}</div>')
slug = sys.argv[1]
datos = json.load(open(os.path.join(RAIZ, ".claude/herramientas/datos", f"{slug}.json"), encoding="utf-8"))
ap = json.load(open(os.path.join(RAIZ, ".claude/herramientas/datos", f"{slug}-apertura.json"), encoding="utf-8"))

e = lambda s: html.escape(s, quote=True)


def num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s


def S(v):
    return f"calc({num(v)} * var(--s))"


# Versión de caché de estilos.css (la misma que en index.html)
index = open(os.path.join(RAIZ, "index.html"), encoding="utf-8").read()
ver_css = re.search(r"estilos\.css\?v=(\d+)", index).group(1)
ver_js = re.search(r"main\.js\?v=(\d+)", index).group(1)

# ---------- HTML ----------
bloques_html = []
# Nombre de la ciudad: tamaño de Figma en escritorio (caja de 1216 de ancho)
# y, en móvil, la misma proporción que Madrid (M06: 141,11 px para 378,22).
NOMBRE_PX = float(ap.get("nombre_px", 378.22))
k = 141.11 / 378.22
if abs(NOMBRE_PX - 378.22) < 0.01:      # Madrid: caja exacta de M06
    nm_px, nm_ancho, nm_alto = 141.11, 155, 466
else:
    nm_px, nm_ancho, nm_alto = NOMBRE_PX * k, NOMBRE_PX * k * 1.1, 1216 * k
css = [f"/* >>> {slug} (generado por .claude/herramientas/generar_ciudad.py; no editar a mano) */",
       f".{slug} .ciudad__nombre {{ font-size: {num(nm_px)}px; width: {num(nm_ancho)}px; height: {num(nm_alto)}px; }}",
       f".{slug} .v2__nombre {{ --np: {num(NOMBRE_PX)}; }}",
       "@media (min-width: 1024px) {",
       f"  .{slug} .ciudad__nombre {{ font-size: calc({num(NOMBRE_PX)} * var(--f)); width: auto; height: auto; }}"]

for bi, f in enumerate(datos, 1):
    # Fichas: solo el componente «Ficha de operación» (Formato=…); se ignoran
    # cabeceras u otras instancias sueltas dentro del bloque
    fichas = [it for it in f["items"] if it["type"] == "INSTANCE" and it.get("comp", "").startswith("Formato")]
    # Fotos: los marcos de Figma (FRAME «Foto · pXX_X»); se ignoran rectángulos sueltos
    fotos = [it for it in f["items"] if it["type"] == "FRAME"
             or (it["type"] == "RECTANGLE" and it.get("name", "").startswith("Foto"))]
    f = dict(f, items=fichas + fotos)
    sm = any(fi["comp"] == "Formato=Web S" for fi in fichas)
    tipo = "sm" if sm else "xl"
    b = f"b{bi:02d}"

    # Mismo espacio entre grupos: se recoloca el contenido del bloque
    arriba = min(it["y"] for it in f["items"])
    abajo = max(it["y"] + it["h"] for it in f["items"])
    primero, ultimo = bi == 1, bi == len(datos)
    pad_arriba = arriba if primero else ENTRE_GRUPOS / 2
    pad_abajo = (f["h"] - abajo) if ultimo else ENTRE_GRUPOS / 2
    dy = pad_arriba - arriba
    alto = (abajo - arriba) + pad_arriba + pad_abajo
    css.append(f"  .{slug} .{b} {{ height: {S(alto)}; }}")

    # Emparejar cada foto con su ficha (la más cercana)
    pares = []
    for fo in fotos:
        cx, cy = fo["x"] + fo["w"] / 2, fo["y"] + fo["h"] / 2
        fi = min(fichas, key=lambda k: (k["x"] + k["w"] / 2 - cx) ** 2 + (k["y"] + k["h"] / 2 - cy) ** 2)
        pares.append((fo, fi))
    # Orden de lectura: por número de operación
    pares.sort(key=lambda p: p[1]["t"]["Etiqueta"]["chars"])

    arts = []
    for fo, fi in pares:
        t = fi["t"]
        etiqueta = t["Etiqueta"]["chars"]
        n = etiqueta.split("·")[1].strip()
        direccion = t["Dirección"]["chars"]
        operador = t["Operador"]["chars"]
        superficie = t["Superficie"]["chars"]
        texto = t["Texto"]["chars"]
        o = f"o{n}"
        variante = "s" if fi["comp"] == "Formato=Web S" else "l"
        css.append(f"  .{slug} .{o} .op__foto {{ left: {S(fo['x'])}; top: {S(fo['y'] + dy)}; width: {S(fo['w'])}; height: {S(fo['h'])}; }}")
        css.append(f"  .{slug} .{o} .ficha {{ left: {S(fi['x'])}; top: {S(fi['y'] + dy)}; width: {S(fi['w'])}; }}")
        ancho_img, alto_img = round(fo["w"] * 2), round(fo["h"] * 2)
        alt = f"{operador}, {direccion}"
        # E18: la foto de la derecha de una fila entra 0,2 s después
        segunda = any(o2 is not fo and abs(o2["y"] - fo["y"]) < 1 and o2["x"] < fo["x"] for o2, _ in pares)
        retraso = f' data-delay="{E18_RETRASO}"' if segunda else ""
        # Primera foto de la página: sin cortina de entrada (E18), visible desde el
        # principio, porque tras la portada a pantalla completa parecía que no había
        # nada (pedido expresamente). Mantiene E17 y E16.
        entrada = ' data-reveal="clip"'
        if bi == 1 and (fo, fi) == pares[0]:
            entrada, retraso = "", ""
        if os.path.exists(os.path.join(RAIZ, "img", slug, f"{n}.jpg")):
            foto = f"""        <!-- E18 (cortina) › E17 (zoom) › E16 (desplazamiento): una capa por efecto -->
        <div class="op__foto"{entrada}{retraso}>
          <div class="op__zoom" data-media data-zoom="{E17_ZOOM}">
            <div class="op__mueve" data-media data-image-move="{E16_MOVE}">
              <picture>
                <source srcset="img/{slug}/{n}.avif?v={ver_css}" type="image/avif">
                <img src="img/{slug}/{n}.jpg?v={ver_css}" alt="{e(alt)}" width="{ancho_img}" height="{alto_img}" loading="lazy">
              </picture>
            </div>
          </div>
        </div>"""
        else:
            # Sin foto (en Figma, hueco blanco «Foto · … [PLACEHOLDER]»)
            foto = """        <!-- PENDIENTE: foto de la operación -->
        <div class="op__foto op__foto--vacia" aria-hidden="true"></div>"""
        arts.append(f"""      <article class="op {o}" id="{slug}-{n}">
{foto}
        <div class="ficha ficha--{variante}">
          <p class="ficha__etiqueta">{e(etiqueta)}</p>
          <h3 class="ficha__direccion">{e(direccion)}</h3>
          <p class="ficha__datos"><span class="ficha__operador">{e(operador)}</span> <span class="ficha__superficie">{e(superficie)}</span></p>
          <p class="ficha__texto">{e(texto)}</p>
        </div>
      </article>""")
    bloques_html.append(f"""    <!-- {e(f['name'])} (Figma {f['id'].replace(':', '-')}) -->
    <section class="bloque bloque--{tipo} {b}">
{chr(10).join(arts)}
    </section>""")

css.append("}")
css.append(f"/* <<< {slug} */")

total_ops = sum(1 for f in datos for it in f["items"] if it["type"] == "INSTANCE")

# Índice al final de la página (pedido expresamente): el mismo de index.html,
# con la ciudad de la página marcada (negrita, aria-current)
m = re.search(r"    <!-- 00 · Índice.*?</section>", index, re.S)
indice_html = m.group(0).replace("<!-- 00 · Índice", "<!-- Índice (copia del de index.html; generado)", 1)
activa = f'<a class="fila" href="{slug}.html">'
assert indice_html.count(activa) == 1, f"no está {slug} en el índice"
indice_html = indice_html.replace(activa, f'<a class="fila fila--activa" href="{slug}.html" aria-current="page">')

# Pie: el mismo de index.html (pedido expresamente; Figma 296-6061)
m = re.search(r"    <!-- Pie \(Figma.*?</footer>", index, re.S)
pie_html = m.group(0).replace("Se copia tal cual en las páginas de ciudad", "Copia del de index.html; generado", 1)

apertura_resto = f"""      <div class="ciudad__datos"{sube("0.2")}>
        <div class="ciudad__dato"><p class="ciudad__etiqueta">Operaciones</p><p class="ciudad__cifra">{e(ap['operaciones'])}</p></div>
        <div class="ciudad__dato"><p class="ciudad__etiqueta">Superficie</p><p class="ciudad__cifra">{e(ap['superficie'])}</p></div>
      </div>
      <p class="ciudad__marcas"{sube("0.3")}>{e(ap['marcas'])}</p>
    </section>"""
clase_cabecera = "cabecera cabecera--tinta"
if ap.get("hero") == "v2":
    # Portada «hero-v2» (Figma 292-5996, de prueba en Barcelona): foto arriba a
    # todo lo ancho, cifras en una caja sobre la foto, nombre y marcas debajo
    clase_cabecera += " cabecera--v2"
    hw, hh = ap.get("hero_img", [2880, 1530])
    apertura_fotos = f"""    <section class="ciudad ciudad--v2">
      <div class="v2__foto">
        {foto_hero("v2__zoom", f'''          <picture>
            <source srcset="img/{slug}/hero-1440.avif?v={ver_css} 1440w, img/{slug}/hero.avif?v={ver_css} {hw}w" sizes="100vw" type="image/avif">
            <img src="img/{slug}/hero.jpg?v={ver_css}" srcset="img/{slug}/hero-1440.jpg?v={ver_css} 1440w, img/{slug}/hero.jpg?v={ver_css} {hw}w" sizes="100vw" alt="" width="{hw}" height="{hh}" fetchpriority="high">
          </picture>''', 8)}
        <div class="v2__datos"{sube("0.2")}>
          <div class="v2__dato"><p class="v2__etiqueta">Operaciones</p><p class="v2__cifra">{e(ap['operaciones'])}</p></div>
          <span class="v2__linea" aria-hidden="true"></span>
          <div class="v2__dato"><p class="v2__etiqueta">Superficie</p><p class="v2__cifra">{e(ap['superficie'])}</p></div>
        </div>
      </div>
      <h1 class="v2__nombre"{sube("0.3")}>{e(ap['nombre'])}</h1>
      <p class="v2__marcas"{sube("0.4")}>{e(ap['marcas'])}</p>
"""
    apertura_resto = "    </section>"
elif ap.get("fondo", True):
    apertura_fotos = f"""    <section class="ciudad">
      {foto_hero("ciudad__fondo", f'''          <picture>
            <source srcset="img/{slug}/fondo.avif" type="image/avif">
            <img src="img/{slug}/fondo.jpg" alt="" width="3504" height="2476" fetchpriority="high">
          </picture>''')}
      <div class="ciudad__capa"{sube("0.4")}><h1 class="ciudad__nombre">{e(ap['nombre'])}</h1></div>
      {foto_hero("ciudad__recorte", f'''          <picture>
            <source srcset="img/{slug}/recorte.avif" type="image/avif">
            <img src="img/{slug}/recorte.png" alt="" width="1752" height="1238">
          </picture>''')}"""
else:
    # Sin foto todavía: fondo de color sólido (pedido expresamente), el gris
    # del rectángulo de Figma, hasta que llegue la foto y el recorte
    apertura_fotos = f"""    <section class="ciudad ciudad--sin-foto">
      <!-- PENDIENTE: foto de apertura y recorte del edificio (PNG con transparencia) -->
      <div class="ciudad__capa"{sube("0.4")}><h1 class="ciudad__nombre">{e(ap['nombre'])}</h1></div>"""

pagina = f"""<!doctype html>
<html lang="es" data-sk-no-smooth>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://cdn.jsdelivr.net 'sha256-CwWbBf7jQqvh/bJnN8zix/pIAcILUmqMV5j4DXi/Lmo='; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{e(ap['nombre'])} · Retail High Street · Savills</title>

  <!-- ScrollKit: siempre primero en el head -->
  <script>document.documentElement.classList.add('sk-js');try{{var s=sessionStorage,d=document.documentElement;if(s.getItem('sk-intro'))d.classList.add('sk-intro-seen');if(s.getItem('sk-transition'))d.classList.add('sk-arriving')}}catch(e){{}}</script>
  <link rel="stylesheet" href="scroll-kit/css/scroll-kit.css">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,400;1,400&display=swap">

  <!-- CSS del proyecto (diseño) -->
  <link rel="stylesheet" href="css/estilos.css?v={ver_css}">
  <link rel="icon" href="img/logo-savills.svg" type="image/svg+xml">
</head>
<body class="{slug}">

  <header class="{clase_cabecera}" data-reveal="up" data-distance="{CABECERA_BAJA}" data-start="top bottom">
    <a class="cabecera__logo" href="index.html"><img src="img/logo-savills.svg" alt="Savills · volver a la portada" width="64" height="64"></a>
    <p class="cabecera__lugar">IBERIA RETAIL HIGH STREET</p>
    <nav class="cabecera__nav" aria-label="Herramientas">
      <!-- PENDIENTE: enlaces de INGLÉS y PDF -->
      <a class="cabecera__enlace">Inglés</a>
      <a class="cabecera__enlace">PDF</a>
      <a class="cabecera__enlace" href="#indice">Índice</a>
    </nav>
  </header>

  <main id="top">

    <!-- {e(ap['nombre'])} · Apertura (Figma {ap['figma']} · móvil 282-4407) -->
{apertura_fotos}
{apertura_resto}

{chr(10).join(bloques_html)}

  </main>

  <!-- E24: el pie sube por encima del índice, que queda fijo y se oscurece -->
  <div class="pila" data-stack data-shade="0.5">

{indice_html}

{pie_html}

  </div>

  <!-- ScrollKit: librerías al final, en este orden -->
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/ScrollTrigger.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/SplitText.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.3.27/dist/lenis.min.js"></script>
  <script src="scroll-kit/js/scroll-kit.js"></script>
  <script src="js/main.js?v={ver_js}"></script>
  <script src="js/cookies.js?v={ver_js}"></script>
</body>
</html>
"""
open(os.path.join(RAIZ, f"{slug}.html"), "w", encoding="utf-8").write(pagina)

# ---------- CSS ----------
ruta_css = os.path.join(RAIZ, "css/estilos.css")
estilos = open(ruta_css, encoding="utf-8").read()
bloque = "\n".join(css) + "\n"
patron = re.compile(rf"/\* >>> {slug} .*?/\* <<< {slug} \*/\n", re.S)
if patron.search(estilos):
    estilos = patron.sub(lambda m: bloque, estilos)
else:
    estilos = estilos.rstrip("\n") + "\n\n" + bloque
open(ruta_css, "w", encoding="utf-8").write(estilos)

print(f"{slug}.html: {len(datos)} bloques, {total_ops} operaciones")
