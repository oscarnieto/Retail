"""Genera la home en inglés (en/index.html) a partir de index.html.

La traducción sale del PowerPoint v3 en inglés (Assets/operaciones-todas-v3-eng.pptx),
revisada; lo que no está en el PowerPoint (menú, índice, pie…) se traduce aquí.
Cada sustitución tiene que encontrarse en index.html: si se cambia un texto de la
home, el script falla y hay que poner aquí su traducción.

Después hay que regenerar las ciudades en inglés (generar_ciudad.py <slug> --en)
y la política de cookies (generar_legal.py --en), que copian de en/index.html la
cabecera, el índice y el pie.

uso (desde la raíz): python3 -I .claude/herramientas/generar_ingles.py
"""
import os
import re

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
h = open(os.path.join(RAIZ, "index.html"), encoding="utf-8").read()

# Rutas: la página está en en/, los archivos comunes en la raíz
h = re.sub(r'(?<=["\s,])(img|css|js|scroll-kit)/', r"../\1/", h)

# Nombres de ciudad que cambian en inglés (las demás se quedan igual)
CIUDADES_EN = {"sevilla": ("Sevilla", "Seville"), "lisboa": ("Lisboa", "Lisbon"), "oporto": ("Oporto", "Porto")}

B = '<span class="solo-escritorio"><br></span>'
VERTICAL_ES = 'Operaciones<span class="solo-escritorio">&nbsp;&nbsp;</span> firmadas'
VERTICAL_EN = 'Signed<span class="solo-escritorio">&nbsp;&nbsp;</span> deals'

CARTA_EN = [
    "Sometimes I get the feeling that everything is changing too quickly. Our shopping habits, technology, generations and the way we discover and engage with brands are all evolving.",
    "We live in a world of constant change, where trends are increasingly short-lived and new retailers burst onto the scene with enormous momentum, only to disappear just as quickly. The online world and artificial intelligence are accelerating this transformation even further.",
    "And yet, one thing remains constant: physical retail spaces.",
    "Retail has always known how to reinvent itself, but I believe we are living through a particularly interesting period. Today, brands have more opportunities than ever to reach millions of consumers, but they also face an enormous challenge: giving those consumers a reason to stay with them over time.",
    "This is where physical retail spaces offer something truly distinctive.",
    "Simply selling products is no longer enough. For years, retailers have needed to create experiences, evoke emotions and transform their spaces into places where customers can meet, find inspiration and connect with brands. But what began as a market trend has now become a necessity. Every brand needs to connect with people in the real world if it wants to stand the test of time.",
    "I am convinced that retail will continue to evolve. New retailers will emerge and others will disappear, but physical retail spaces will remain part of our cities and our lives.",
    "The past 18 months have been intense, filled with hard work, significant challenges and, above all, many rewarding achievements.",
    "At Savills, we have advised on more than 125 retail leasing transactions across Iberia, a figure we are particularly proud of and one that reflects the continued dynamism of the retail sector.",
    "Behind every transaction lies much more than a retail unit. There are projects, new retailers, property owners who place their trust in us, negotiations, ambition and many people working together to make things happen.",
    "In this newsletter, we want to share some of those moments with you, along with the transactions that have shaped our journey.",
    "I would like to take this opportunity to express my heartfelt thanks to the Savills Retail High Street team for their hard work, dedication and determination to keep moving forward.",
    "And, of course, to all our clients, property owners and retailers, thank you for continuing to place your trust in us and allowing us to be part of your projects.",
    "Because, ultimately, beyond the transactions and the numbers, what truly matters is the people and the relationships we build along the way.",
    "Thank you for being part of our journey!",
]

SUSTITUCIONES = [
    ('<html lang="es">', '<html lang="en">'),
    # Cabecera
    ('<span class="cabecera__menu-texto">Menú</span>', '<span class="cabecera__menu-texto">Menu</span>'),
    ('aria-label="Ciudades"', 'aria-label="Cities"'),
    ('<span class="pais__nombre">España</span>', '<span class="pais__nombre">Spain</span>'),
    ('<span class="pais__ciudad">Ciudad</span>', '<span class="pais__ciudad">City</span>'),
    ('aria-label="Herramientas"', 'aria-label="Tools"'),
    ('<a class="cabecera__enlace" href="en/index.html" hreflang="en">Inglés</a>',
     '<a class="cabecera__enlace" href="../index.html" hreflang="es">Spanish</a>'),
    ('<span class="solo-movil">Descargar </span>PDF', '<span class="solo-movil">Download </span>PDF'),
    # Portada
    ('<p class="portada__meta portada__antetitulo">Un nuevo horizonte para el Retail</p>',
     '<p class="portada__meta portada__antetitulo">A new horizon for Retail</p>'),
    (f'<h1 class="portada__titulo">Innovación, experiencia{B} y estrategia en un{B} mercado en <em>constante</em>{B} <em>evolución</em>.</h1>',
     f'<h1 class="portada__titulo">Innovation, experience{B} and strategy in a{B} constantly <em>evolving</em>{B} <em>market</em>.</h1>'),
    ('Nº 01 · Diciembre 2026 · IBERIA Retail High Street', 'Nº 01 · December 2026 · IBERIA Retail High Street'),
    ('aria-label="165 operaciones firmadas"', 'aria-label="165 signed deals"'),
    (VERTICAL_ES, VERTICAL_EN),
    # Índice
    ('<h2 class="indice__titulo">Ín<em>dice</em></h2>', '<h2 class="indice__titulo">In<em>dex</em></h2>'),
    ('>22 ciudades<span', '>22 cities<span'),
    ('España y Portugal</p>', 'Spain and Portugal</p>'),
    ('<span>I. España</span>', '<span>I. Spain</span>'),
    ('<span class="solo-escritorio">operaciones</span><span class="solo-movil">op.</span>',
     '<span class="solo-escritorio">deals</span><span class="solo-movil">deals</span>'),
    ('alt="Collage de monumentos de las ciudades"', 'alt="Collage of landmarks from the cities"'),
    # Aperturas
    ('20 ciudades · 101 operaciones · 52.458 m²', '20 cities · 101 deals · 52,458 sq m'),
    ('<h2 class="apertura__titulo">Espa<em>ñ</em>a</h2>', '<h2 class="apertura__titulo">Sp<em>a</em>in</h2>'),
    ('aria-label="101 operaciones firmadas"', 'aria-label="101 signed deals"'),
    ('2 ciudades · 24 operaciones · 11.108 m²', '2 cities · 24 deals · 11,108 sq m'),
    ('<p class="apertura__texto">Lisboa, Oporto.</p>', '<p class="apertura__texto">Lisbon, Porto.</p>'),
    ('aria-label="24 operaciones firmadas"', 'aria-label="24 signed deals"'),
    # Pie
    ('aria-label="Pie"', 'aria-label="Footer"'),
    ('>Ir a Savills.es</a>', '>Go to Savills.es</a>'),
    ('<a>Descargar PDF</a>', '<a>Download PDF</a>'),
    ('<a href="#top">Volver arriba</a>', '<a href="#top">Back to top</a>'),
    ('<p>Desde hace 170 años, Savills ayuda a las personas a prosperar a través de lugares y espacios, bien sea a través de una empresa internacional en expansión, un inversor que desea optimizar su cartera de forma sostenible o una familia que busca un nuevo hogar. Cotizada en la Bolsa de Londres, contamos con más de 42.000 profesionales en más de 70 paises que colaboran ofreciendo una cobertura y experiencia única en<br class="solo-escritorio"> el mundo inmobiliario, en el sector terciario y en residencial prime.</p>',
     '<p>For 170 years, Savills has helped people thrive through places and spaces, whether it is an expanding international business, an investor looking to optimise its portfolio sustainably or a family looking for a new home. Listed on the London Stock Exchange, we have more than 42,000 professionals in over 70 countries working together to offer unique coverage and expertise in real estate, commercial property and prime residential.</p>'),
    ('<p>Este documento tiene un fin meramente informativo. Savills no se hace responsable de cualquier pérdida o perjuicio, directo o indirecto, derivado de su uso. Quedan reservados todos los derechos: se prohibe su<br class="solo-escritorio"> reproducción total o parcial sin previa autorización escrita de Savills Research. © Savills Commercial Ltd.</p>',
     '<p>This document is for information purposes only. Savills accepts no liability for any loss or damage, direct or indirect, arising from its use. All rights reserved: no part of it may be reproduced, in whole or in part, without the prior written permission of Savills Research. © Savills Commercial Ltd.</p>'),
    ('<a href="politica-de-cookies.html" target="_blank" rel="noopener noreferrer">Política de cookies</a>',
     '<a href="cookie-policy.html" target="_blank" rel="noopener noreferrer">Cookie policy</a>'),
    ('<button type="button" data-cookie-settings>Configurar cookies</button>', '<button type="button" data-cookie-settings>Cookie settings</button>'),
    ('rel="noopener noreferrer">Protección de datos</a>', 'rel="noopener noreferrer">Data protection</a>'),
]
for es, en in SUSTITUCIONES:
    assert es in h, f"no está en index.html: {es[:80]}"
    h = h.replace(es, en)

for slug, (es, en) in CIUDADES_EN.items():
    for patron in (f'<a href="{slug}.html">{es}</a>', f'<span class="fila__marca">{es}</span>'):
        assert patron in h, patron
        h = h.replace(patron, patron.replace(f">{es}<", f">{en}<"))
# Texto de la apertura de España (lista de ciudades)
m = re.search(r'<p class="apertura__texto">(Madrid, [^<]+)</p>', h)
h = h.replace(m.group(1), m.group(1).replace("Sevilla", "Seville"))

# Carta
m = re.search(r'(      <div class="carta__texto">\n)(.*?)(        <p class="carta__despedida">)', h, re.S)
h = h[:m.start(2)] + "".join(f"        <p>{t}</p>\n" for t in CARTA_EN) + h[m.end(2):]

# Que no quede texto en español a la vista (comprobación rápida)
visibles = re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->|<script.*?</script>", "", h, flags=re.S))
for resto in ("operaciones", "Operaciones", "ciudades", "Descargar", "Configurar", "Volver", "España", "Inglés"):
    assert resto not in visibles, f"queda «{resto}» sin traducir"

os.makedirs(os.path.join(RAIZ, "en"), exist_ok=True)
open(os.path.join(RAIZ, "en", "index.html"), "w", encoding="utf-8").write(h)
print("en/index.html")
