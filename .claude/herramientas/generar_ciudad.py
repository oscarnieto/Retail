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
y la de la portada, cuando la haya, en img/<slug>/hero.*, hero-1920.*,
hero-1440.* y hero-movil.*, hechas con preparar_portada.py a partir del recorte
de Figma a 2x (2880 × 1530) o de la portadilla del PowerPoint. Sin ella, la
portada lleva un gris liso.

Una ficha puede llevar dos fotos (operaciones agrupadas en el PowerPoint v2,
p. ej. «Madrid · 14–15»): las fotos del bloque se emparejan con la ficha más
cercana y cada una usa como archivo su clave "n" (o el número de la ficha).

La cabecera es la de index.html, con la ciudad de la página puesta en su país
y marcada en su lista, y el otro país atenuado (pais--otro).

Versión en inglés (pedida el 15-12-2026): con --en escribe en/<slug>.html con
los textos de .claude/herramientas/datos/en/<slug>.json (PowerPoint v3 en inglés,
revisado), la cabecera, el índice y el pie de en/index.html (generar_ingles.py)
y las rutas a ../img, ../css… No toca estilos.css: usa las mismas reglas que la
página en español.
"""
import html
import json
import os
import re
import subprocess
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
HERO_MOVE = "12"
HERO_ZOOM = "1.1"
# data-start="top bottom": todo lo de la portada está a la vista al cargar, y
# lo que queda por debajo del 85 % de la pantalla no entraría hasta hacer scroll
def sube(retraso):
    return f' data-reveal="up" data-delay="{retraso}" data-start="top bottom"'
args = [a for a in sys.argv[1:] if not a.startswith("--")]
EN = "--en" in sys.argv[1:]
slug = args[0]
P = "../" if EN else ""  # prefijo de img/, css/, js/ y scroll-kit/ (las páginas en inglés están en en/)
ov = json.load(open(os.path.join(RAIZ, ".claude/herramientas/datos/en", f"{slug}.json"), encoding="utf-8")) if EN else None
TXT = ({"lang": "en", "operaciones": "Deals", "superficie": "Area", "volver": "Savills · back to home", "ciudad": "City",
        "idioma": ('href="../index.html" hreflang="es"', f'href="../{slug}.html" hreflang="es"')}
       if EN else
       {"lang": "es", "operaciones": "Operaciones", "superficie": "Superficie", "volver": "Savills · volver a la portada", "ciudad": "Ciudad",
        "idioma": ('href="en/index.html" hreflang="en"', f'href="en/{slug}.html" hreflang="en"')})
datos = json.load(open(os.path.join(RAIZ, ".claude/herramientas/datos", f"{slug}.json"), encoding="utf-8"))
ap = json.load(open(os.path.join(RAIZ, ".claude/herramientas/datos", f"{slug}-apertura.json"), encoding="utf-8"))

e = lambda s: html.escape(s, quote=True)
nombre = ov["nombre"] if EN else ap["nombre"]
superficie_total = ov["superficie"] if EN else ap["superficie"]
marcas = ov["marcas"] if EN else ap["marcas"]


def num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s


def S(v):
    return f"calc({num(v)} * var(--s))"


# Versión de caché de estilos.css (la misma que en index.html)
index = open(os.path.join(RAIZ, "en" if EN else "", "index.html"), encoding="utf-8").read()
ver_css = re.search(r"estilos\.css\?v=(\d+)", index).group(1)
ver_js = re.search(r"main\.js\?v=(\d+)", index).group(1)

# ---------- HTML ----------
bloques_html = []
# Nombre de la ciudad: tamaño de Figma en escritorio (en móvil, la misma
# proporción respecto al ancho de la pantalla)
NOMBRE_PX = float(ap.get("nombre_px", 378.22))
css = [f"/* >>> {slug} (generado por .claude/herramientas/generar_ciudad.py; no editar a mano) */",
       f".{slug} .v2__nombre {{ --np: {num(NOMBRE_PX)}; }}",
       "@media (min-width: 1024px) {"]
# Posiciones de la portada en escritorio, las de su frame en «Heros»
pt = ap.get("portada")
if pt:
    def F(v):
        return f"calc({num(v)} * var(--f))"
    css += [f"  .{slug} .v2__datos {{ left: {S(pt['caja_x'])}; top: {F(pt['caja_y'])}; width: {F(pt['caja_ancho'])}; }}",
            f"  .{slug} .v2__nombre {{ top: {F(pt['nombre_y'])}; }}",
            f"  .{slug} .v2__marcas {{ top: {F(pt['marcas_y'])}; width: {F(pt['marcas_ancho'])}; }}"]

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

    # Emparejar cada foto con su ficha (la más cercana); una ficha puede
    # llevar dos fotos (operaciones agrupadas), de izquierda a derecha
    de_ficha = {id(fi): [] for fi in fichas}
    for fo in fotos:
        cx, cy = fo["x"] + fo["w"] / 2, fo["y"] + fo["h"] / 2
        fi = min(fichas, key=lambda k: (k["x"] + k["w"] / 2 - cx) ** 2 + (k["y"] + k["h"] / 2 - cy) ** 2)
        de_ficha[id(fi)].append(fo)
    # Orden de lectura: por número de operación
    orden = sorted((fi for fi in fichas if de_ficha[id(fi)]), key=lambda fi: fi["t"]["Etiqueta"]["chars"])

    arts = []
    for fi in orden:
        t = fi["t"]
        etiqueta = t["Etiqueta"]["chars"]
        # «Madrid · 07» o, si agrupa dos operaciones, «Madrid · 14–15»: la
        # ficha toma el primer número
        n = re.findall(r"\d+", etiqueta.split("·")[1])[0]
        direccion = t["Dirección"]["chars"]
        operador = t["Operador"]["chars"]
        superficie = t["Superficie"]["chars"]
        texto = t["Texto"]["chars"]
        if EN:
            x = ov["fichas"][etiqueta.split("·")[1].strip()]
            operador, superficie, texto = x["Operador"], x["Superficie"], x["Texto"]
            etiqueta = f"{ov['nombre']} · {etiqueta.split('·', 1)[1].strip()}"
        o = f"o{n}"
        variante = "s" if fi["comp"] == "Formato=Web S" else "l"
        css.append(f"  .{slug} .{o} .ficha {{ left: {S(fi['x'])}; top: {S(fi['y'] + dy)}; width: {S(fi['w'])}; }}")
        alt = f"{operador}, {direccion}"
        fotos_html = []
        for k, fo in enumerate(sorted(de_ficha[id(fi)], key=lambda fo: fo["x"])):
            nf = fo.get("n", n)  # número del archivo de la foto
            extra = "" if k == 0 else f" f{k + 1}"
            css.append(f"  .{slug} .{o} .op__foto{extra.replace(' ', '.')} {{ left: {S(fo['x'])}; top: {S(fo['y'] + dy)}; width: {S(fo['w'])}; height: {S(fo['h'])}; }}")
            ancho_img, alto_img = round(fo["w"] * 2), round(fo["h"] * 2)
            # E18: la foto de la derecha de una fila entra 0,2 s después
            segunda = any(o2 is not fo and abs(o2["y"] - fo["y"]) < 1 and o2["x"] < fo["x"] for o2 in fotos)
            retraso = f' data-delay="{E18_RETRASO}"' if segunda else ""
            # Primera foto de la página: sin cortina de entrada (E18), visible desde el
            # principio, porque tras la portada a pantalla completa parecía que no había
            # nada (pedido expresamente). Mantiene E17 y E16.
            entrada = ' data-reveal="clip"'
            if bi == 1 and fi is orden[0] and k == 0:
                entrada, retraso = "", ""
            if os.path.exists(os.path.join(RAIZ, "img", slug, f"{nf}.jpg")):
                fotos_html.append(f"""        <!-- E18 (cortina) › E17 (zoom) › E16 (desplazamiento): una capa por efecto -->
        <div class="op__foto{extra}"{entrada}{retraso}>
          <div class="op__zoom" data-media data-zoom="{E17_ZOOM}">
            <div class="op__mueve" data-media data-image-move="{E16_MOVE}">
              <picture>
                <source srcset="{P}img/{slug}/{nf}.avif?v={ver_css}" type="image/avif">
                <img src="{P}img/{slug}/{nf}.jpg?v={ver_css}" alt="{e(alt)}" width="{ancho_img}" height="{alto_img}" loading="lazy">
              </picture>
            </div>
          </div>
        </div>""")
            else:
                # Sin foto (en Figma, hueco blanco «Foto · … [PLACEHOLDER]»)
                fotos_html.append(f"""        <!-- PENDIENTE: foto de la operación -->
        <div class="op__foto{extra} op__foto--vacia" aria-hidden="true"></div>""")
        foto = "\n".join(fotos_html)
        arts.append(f"""      <article class="op {o}" id="{slug}-{n}">
{foto}
        <div class="ficha ficha--{variante}">
          <p class="ficha__etiqueta">{e(etiqueta)}</p>
          <h3 class="ficha__direccion">{e(direccion)}</h3>
          <p class="ficha__datos"><span class="ficha__operador">{e(operador)}</span> <span class="ficha__superficie">{e(superficie)}</span></p>
          <p class="ficha__texto">{e(texto)}</p>
        </div>
      </article>""")
    origen = (f"PowerPoint {f['id'][4:6]}, diapositiva {f['id'][7:]}" if f["id"].startswith(("ppt-v2-", "ppt-v3-"))
              else f"Figma {f['id'].replace(':', '-')}")
    bloques_html.append(f"""    <!-- {e(f['name'])} ({origen}) -->
    <section class="bloque bloque--{tipo} {b}">
{chr(10).join(arts)}
    </section>""")

css.append("}")
css.append(f"/* <<< {slug} */")

total_ops = sum(len(re.findall(r"\d+", it["t"]["Etiqueta"]["chars"].split("·")[1]))
                for f in datos for it in f["items"]
                if it["type"] == "INSTANCE" and it.get("comp", "").startswith("Formato"))

# Cabecera: la de index.html (Figma «Cabecera web»), con la ciudad de la página
# en su país y marcada en la lista, y el otro país atenuado
m = re.search(r"  <header class=\"cabecera\".*?</header>", index, re.S)
cabecera_html = m.group(0)
pais_html = re.findall(r"      <div class=\"pais\" data-pais>.*?\n      </div>", cabecera_html, re.S)
assert len(pais_html) == 2, "la cabecera de index.html debe tener España y Portugal"
enlace = f'<a href="{slug}.html">'
for bloque_pais in pais_html:
    if enlace in bloque_pais:
        nuevo = bloque_pais.replace(enlace, f'<a href="{slug}.html" aria-current="page">')
        nuevo = nuevo.replace(f'<span class="pais__ciudad">{TXT["ciudad"]}</span>', f'<span class="pais__ciudad">{e(nombre)}</span>')
    else:
        nuevo = bloque_pais.replace('<div class="pais" data-pais>', '<div class="pais pais--otro" data-pais>')
    cabecera_html = cabecera_html.replace(bloque_pais, nuevo)
assert f'aria-current="page">' in cabecera_html, f"no está {slug} en la cabecera"
cabecera_html = cabecera_html.replace(
    f'<a class="cabecera__logo" href="#top"><img src="{P}img/logo-savills.svg" alt="Savills"',
    f'<a class="cabecera__logo" href="index.html"><img src="{P}img/logo-savills.svg" alt="{TXT["volver"]}"')
assert 'class="cabecera__logo" href="index.html"' in cabecera_html
# Idioma: la misma página en el otro idioma
assert TXT["idioma"][0] in cabecera_html, "falta el enlace de idioma en la cabecera"
cabecera_html = cabecera_html.replace(*TXT["idioma"])
cabecera_html = "  <!-- Cabecera: copia de la de index.html con la ciudad de la página (generado) -->\n" + cabecera_html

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

# Portada (Figma: sección «Heros» 302-6204, una por ciudad, con el diseño
# «hero-v2» 292-5996): foto arriba a todo lo ancho, cifras en una caja sobre
# la foto, nombre y marcas debajo. La foto lleva zoom (E17) › parallax (E16);
# mientras no exista img/<slug>/hero.jpg, gris liso (pedido expresamente).
def medidas(ruta):
    o = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", ruta], capture_output=True, text=True).stdout
    return int(re.search(r"pixelWidth: (\d+)", o).group(1)), int(re.search(r"pixelHeight: (\d+)", o).group(1))


def srcset(ext):
    """Versiones de escritorio con su ancho real (las portadillas del PowerPoint
    miden menos de 2880 y no se amplían: se quitan los anchos repetidos)"""
    anchos = {}
    for nombre in ("hero-1440", "hero-1920", "hero"):
        w = medidas(os.path.join(RAIZ, "img", slug, f"{nombre}.jpg"))[0]
        anchos.setdefault(w, nombre)
    return ", ".join(f"{P}img/{slug}/{nombre}.{ext}?v={ver_css} {w}w" for w, nombre in sorted(anchos.items()))


ruta_hero = os.path.join(RAIZ, "img", slug, "hero.jpg")
if os.path.exists(ruta_hero):
    hw, hh = medidas(ruta_hero)
    foto_portada = f"""      <div class="v2__foto">
        <div class="v2__zoom" data-zoom="1" data-to="{HERO_ZOOM}" data-start="top top">
          <div class="v2__mueve" data-media data-image-move="{HERO_MOVE}">
            <picture>
              <source media="(max-width: 767px)" srcset="{P}img/{slug}/hero-movil.avif?v={ver_css}" type="image/avif">
              <source media="(max-width: 767px)" srcset="{P}img/{slug}/hero-movil.jpg?v={ver_css}" type="image/jpeg">
              <source srcset="{srcset('avif')}" sizes="100vw" type="image/avif">
              <img src="{P}img/{slug}/hero.jpg?v={ver_css}" srcset="{srcset('jpg')}" sizes="100vw" alt="" width="{hw}" height="{hh}" fetchpriority="high">
            </picture>
          </div>
        </div>"""
else:
    foto_portada = """      <!-- PENDIENTE: foto de portada (prepararla con preparar_portada.py <slug> <recorte de Figma>) -->
      <div class="v2__foto v2__foto--vacia">"""
portada = f"""    <section class="ciudad">
{foto_portada}
        <div class="v2__datos"{sube("0.2")}>
          <div class="v2__dato"><p class="v2__etiqueta">{TXT["operaciones"]}</p><p class="v2__cifra">{e(ap['operaciones'])}</p></div>
          <span class="v2__linea" aria-hidden="true"></span>
          <div class="v2__dato"><p class="v2__etiqueta">{TXT["superficie"]}</p><p class="v2__cifra">{e(superficie_total)}</p></div>
        </div>
      </div>
      <h1 class="v2__nombre"{sube("0.3")}>{e(nombre)}</h1>
      <p class="v2__marcas"{sube("0.4")}>{e(marcas)}</p>
    </section>"""

pagina = f"""<!doctype html>
<html lang="{TXT['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://cdn.jsdelivr.net 'sha256-CwWbBf7jQqvh/bJnN8zix/pIAcILUmqMV5j4DXi/Lmo='; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{e(nombre)} · Retail High Street · Savills</title>
  <link rel="alternate" hreflang="es" href="https://oscarnieto.github.io/Retail/{slug}.html">
  <link rel="alternate" hreflang="en" href="https://oscarnieto.github.io/Retail/en/{slug}.html">

  <!-- ScrollKit: siempre primero en el head -->
  <script>document.documentElement.classList.add('sk-js');try{{var s=sessionStorage,d=document.documentElement;if(s.getItem('sk-intro'))d.classList.add('sk-intro-seen');if(s.getItem('sk-transition'))d.classList.add('sk-arriving')}}catch(e){{}}</script>
  <link rel="stylesheet" href="{P}scroll-kit/css/scroll-kit.css">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300..700&family=Playfair+Display:ital,wght@0,400;1,400&display=swap">

  <!-- CSS del proyecto (diseño) -->
  <link rel="stylesheet" href="{P}css/estilos.css?v={ver_css}">
  <link rel="icon" href="{P}img/logo-savills.svg" type="image/svg+xml">
</head>
<body class="{slug}">

{cabecera_html}

  <main id="top">

    <!-- {e(nombre)} · Portada (Figma, sección «Heros» 302-6204) -->
{portada}

{chr(10).join(bloques_html)}

  </main>

  <div class="pila">

{indice_html}

{pie_html}

  </div>

  <!-- ScrollKit: librerías al final, en este orden -->
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/ScrollTrigger.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/SplitText.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.3.27/dist/lenis.min.js"></script>
  <script src="{P}scroll-kit/js/scroll-kit.js"></script>
  <script src="{P}js/main.js?v={ver_js}"></script>
  <script src="{P}js/cookies.js?v={ver_js}"></script>
</body>
</html>
"""
salida = os.path.join("en", f"{slug}.html") if EN else f"{slug}.html"
open(os.path.join(RAIZ, salida), "w", encoding="utf-8").write(pagina)
if EN:  # las reglas de estilos.css son las de la página en español
    print(f"{salida}: {len(datos)} bloques, {total_ops} operaciones")
    sys.exit()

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
