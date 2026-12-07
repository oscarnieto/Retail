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
css = [f"/* >>> {slug} (generado por .claude/herramientas/generar_ciudad.py; no editar a mano) */",
       "@media (min-width: 1024px) {"]

for bi, f in enumerate(datos, 1):
    fichas = [it for it in f["items"] if it["type"] == "INSTANCE"]
    fotos = [it for it in f["items"] if it["type"] != "INSTANCE"]
    sm = any(fi["comp"] == "Formato=Web S" for fi in fichas)
    tipo = "sm" if sm else "xl"
    b = f"b{bi:02d}"
    css.append(f"  .{slug} .{b} {{ height: {S(f['h'])}; }}")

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
        css.append(f"  .{slug} .{o} .op__foto {{ left: {S(fo['x'])}; top: {S(fo['y'])}; width: {S(fo['w'])}; height: {S(fo['h'])}; }}")
        css.append(f"  .{slug} .{o} .ficha {{ left: {S(fi['x'])}; top: {S(fi['y'])}; width: {S(fi['w'])}; }}")
        ancho, alto = round(fo["w"] * 2), round(fo["h"] * 2)
        alt = f"{operador}, {direccion}"
        arts.append(f"""      <article class="op {o}" id="{slug}-{n}">
        <picture class="op__foto">
          <source srcset="img/{slug}/{n}.avif" type="image/avif">
          <img src="img/{slug}/{n}.jpg" alt="{e(alt)}" width="{ancho}" height="{alto}" loading="lazy">
        </picture>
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
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500&family=Playfair+Display:ital,wght@0,400;1,400&display=swap">

  <!-- CSS del proyecto (diseño) -->
  <link rel="stylesheet" href="css/estilos.css?v={ver_css}">
  <link rel="icon" href="img/logo-savills.svg" type="image/svg+xml">
</head>
<body class="{slug}">

  <header class="cabecera cabecera--tinta">
    <a class="cabecera__logo" href="index.html"><img src="img/logo-savills.svg" alt="Savills · volver a la portada" width="64" height="64"></a>
    <p class="cabecera__lugar">IBERIA RETAIL HIGH STREET</p>
    <nav class="cabecera__nav" aria-label="Herramientas">
      <!-- PENDIENTE: enlaces de INGLÉS y PDF -->
      <a class="cabecera__enlace">Inglés</a>
      <a class="cabecera__enlace">PDF</a>
      <a class="cabecera__enlace" href="index.html#indice">Índice</a>
    </nav>
  </header>

  <main id="top">

    <!-- {e(ap['nombre'])} · Apertura (Figma {ap['figma']} · móvil 282-4407) -->
    <section class="ciudad">
      <picture class="ciudad__fondo">
        <source srcset="img/{slug}/fondo.avif" type="image/avif">
        <img src="img/{slug}/fondo.jpg" alt="" width="3504" height="2476" fetchpriority="high">
      </picture>
      <h1 class="ciudad__nombre">{e(ap['nombre'])}</h1>
      <picture class="ciudad__recorte">
        <source srcset="img/{slug}/recorte.avif" type="image/avif">
        <img src="img/{slug}/recorte.png" alt="" width="1752" height="1238">
      </picture>
      <div class="ciudad__datos">
        <div class="ciudad__dato"><p class="ciudad__etiqueta">Operaciones</p><p class="ciudad__cifra">{e(ap['operaciones'])}</p></div>
        <div class="ciudad__dato"><p class="ciudad__etiqueta">Superficie</p><p class="ciudad__cifra">{e(ap['superficie'])}</p></div>
      </div>
      <p class="ciudad__marcas">{e(ap['marcas'])}</p>
    </section>

{chr(10).join(bloques_html)}

  </main>

  <!-- ScrollKit: librerías al final, en este orden -->
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/ScrollTrigger.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/SplitText.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.3.27/dist/lenis.min.js"></script>
  <script src="scroll-kit/js/scroll-kit.js"></script>
  <script src="js/main.js?v={ver_js}"></script>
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
