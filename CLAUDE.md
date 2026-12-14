## Publicación (obligatorio)

- La web se publica con GitHub Pages desde la rama `main`: https://oscarnieto.github.io/Retail/
- Después de cada cambio, sin esperar a que se pida: `git add -A`, commit con un mensaje breve en español y `git push origin main`. No dejar cambios sin subir al terminar un turno.
- Trabajar siempre directamente sobre `main`, sin ramas ni pull requests.
- Si `git push` o `curl` fallan con «SSL certificate … unable to get local issuer certificate», es la red corporativa (inspección HTTPS de Versa Networks): usar `/usr/bin/git` y `/usr/bin/curl` del sistema, que confían en los certificados del llavero de macOS. No desactivar la verificación SSL.
- **Cada vez que se haga un cambio**, terminar la respuesta con el enlace de GitHub Pages para verlo, con `?v=<hash corto del commit>` al final para evitar la caché (p. ej. `https://oscarnieto.github.io/Retail/?v=a1b2c3d`). Si el cambio es en otra página, enlazar esa página.
- GitHub Pages deja los CSS y JS 10 minutos en la caché del navegador y el `?v=` del enlace solo renueva la página: al cambiar `css/estilos.css` o `js/main.js`, actualizar el `?v=AAAAMMDDhhmm` de su `<link>`/`<script>` en **todas** las páginas HTML para que el cambio se vea al momento.
- Antes de dar el enlace, esperar a que el despliegue termine: consultar `https://api.github.com/repos/oscarnieto/Retail/actions/runs?per_page=1` hasta que `head_sha` coincida con el commit subido y `status` sea `completed` (si `conclusion` no es `success`, avisar).
- Esa API, sin autenticar, solo admite 60 consultas por hora: consultar como mucho cada 30 s y con una sola espera a la vez (parar la anterior al subir otro commit). Si se agota, comprobar el despliegue mirando que la página publicada ya pida el `?v=` nuevo de `css/estilos.css`.

## Estructura

- Web estática sin compilación: páginas `.html` en la raíz, estilos en `css/estilos.css`, código en `js/main.js`, imágenes en `img/`.
- Fondo del lienzo (11-12-2026): papel arriba y tinta en la mitad de abajo de la página (`html.al-final`, que pone `js/main.js` al hacer scroll), para que en el rebote del scroll de macOS e iOS no asome el papel bajo el pie. El `body` sigue en papel. (El «fondo de otro color» del que se quejaba el usuario era en realidad el oscurecido de E24, ya quitado: ver «Pie».)
- Montserrat se carga como fuente variable (`wght@300..700` en la URL de Google Fonts de todas las páginas y de los generadores). Se puso para animar el grosor en el índice; ese efecto se quitó, pero la fuente variable se mantiene.
- `.nojekyll` en la raíz para que GitHub Pages sirva los archivos tal cual. No borrarlo.
- Cabecera, menú y pie se repiten en cada página HTML: al cambiarlos, actualizar todas las páginas.

## Maquetación desde Figma

- Programar el diseño de Figma tal cual: medidas, tipografías, colores, espaciados y textos exactos. No inventar ni "mejorar" el diseño.
- Imágenes: usar siempre las de Figma. Exportarlas a 2x del tamaño en que se muestran y optimizarlas en peso con buena resolución: AVIF (calidad ~60) con JPEG de respaldo (calidad ~78), o PNG si necesitan transparencia, con `<picture>`. Convertir con `sips` y **siempre con ancho y alto pares** (con medidas impares `sips` genera AVIF que se ven en blanco); si hace falta, recortar 1 px con `sips -c`. Guardarlas en `img/`, con `width`/`height` y `loading="lazy"` salvo en la primera pantalla.
- Fotos de portada (home y ciudades; optimizadas a petición, 14-12-2026): se preparan con `python3 -I .claude/herramientas/preparar_portada.py <slug|portada> [fuente]`.
  - Ciudades: 2880 (AVIF q45), 1920 y 1440 (AVIF q55), y un recorte central para móvil de 1152 × 1530 (AVIF q50), con JPEG de respaldo a q70–72.
  - Home: `portada.*` (1456 × 816) y `portada-movil.*` (612 × 816).
  - En `<picture>`, `media="(max-width: 767px)"` sirve el recorte de móvil, porque en vertical solo se ve la franja central. En escritorio, `srcset` 1440w/1920w/2880w con `sizes="100vw"`.
  - La fuente se guarda en `Assets/imgs/` (`<slug>/hero-fuente.*`, `portada-fuente.*`) para rehacerlas sin recomprimir.
  - La foto de la home solo existe a 1456 px: si se quiere más nítida en móvil o en retina, hace falta un original más grande.
- Si falta algo (textos, imágenes, iconos, versión móvil, enlaces…), avisar en el momento y dejar un hueco visible marcado como `PENDIENTE`; nunca inventarlo.
- Diseño de Figma (archivo «Proyectos para Claude», antes «Residential New Developments», página Retail): landing en escritorio https://www.figma.com/design/jdwx4oQaPNUSJVW76JAmQG/Residential-New-Developments?node-id=282-2319 (sección «Web Completa»), móvil en la sección «Responsive» (282-4626, frames M01–M08) y sistema de diseño en https://www.figma.com/design/jdwx4oQaPNUSJVW76JAmQG/Residential-New-Developments?node-id=282-2228. Tipografías reales: Playfair Display y Montserrat (la guía del sistema dice Newsreader/Inter, pero los nodos usan Playfair/Montserrat). Colores: papel #eee8e3, tinta #25273a, tinta-2 #79828c, cifra clara #cad4de, amarillo #ffdf00.
- Leer Figma: el MCP de Figma tiene un límite de llamadas muy bajo (asiento View). Alternativa que funciona: abrir el archivo en el navegador del panel (sesión iniciada por el usuario) y usar la API de plugins con `javascript_tool` (`figma.getNodeById(...)`, `getStyledTextSegments`, `exportAsync`, `getImageByHash`). Las imágenes se pasan al disco con un receptor local (`scratchpad/receptor.py`, `fetch` POST a `http://127.0.0.1:<puerto>`).

## Regla común: portadas al 100 % de alto

- **Todas las portadas** (la de la landing, las aperturas de país y las de cada ciudad, y las que vengan) miden el 100 % del alto de la pantalla (`height: 100vh; height: 100svh;`), pedido expresamente como regla general. Textos anclados arriba y cifra/foto principal anclada abajo; en escritorio, escala `--f` = mín(`--s`, 100vh / alto del frame de Figma) para que en pantallas bajas no se solapen; en móvil, los textos suben lo que falte de alto con un tope.

## Responsive

- Escritorio (≥ 1024 px): la maqueta de Figma a 1440 escalada con `--s` (`calc(N * var(--s))`, 1 px de Figma = `--s`, tope a 2560 px de ancho). Las etiquetas pequeñas llevan `max(9px, …)` para no bajar de 9 px.
- Móvil (< 1024 px): diseño «Responsive» de Figma (402 px de ancho) en px. Las cifras gigantes (160, 101) son SVG exportados de Figma en móvil y texto Playfair en escritorio.
- Portada y apertura de España miden el 100 % del alto de la pantalla (pedido expresamente; en Figma, 900 en escritorio y 874 en móvil). Textos anclados arriba y cifra gigante abajo. En escritorio usan `--f` = mín(`--s`, 100vh/900): a 1440 × 900 es Figma exacto y en pantallas más bajas todo lo vertical y los tamaños se reducen en proporción para que el «160»/«101» no pisen los textos. En móvil, el bloque de España se ancla a 640 px del fondo (como en Figma) y no sube de 72 px.
- Espacio entre la carta y el índice reducido a petición (escritorio): la carta pasa de 135 a 104 de relleno inferior y sin alto mínimo; el índice, de 248 a 112 de relleno superior (también en el índice de las ciudades).
- En móvil, Figma abrevia contenidos (la carta solo trae el primer párrafo y el índice corta la lista con «…»): se muestra el contenido completo de escritorio.

## Animaciones y efectos de scroll

- Añadir animaciones solo cuando se pidan, con el efecto de ScrollKit indicado.
- Usar exclusivamente ScrollKit (skill `scrollkit`). Archivos del kit: `scroll-kit/css/scroll-kit.css` y `scroll-kit/js/scroll-kit.js`.
- Catálogo de efectos con códigos E01–E31, snippets y recetas: `.claude/skills/scrollkit/EFECTOS.md`. Leerlo antes de añadir cualquier animación.
- Cuando se pida un efecto por código (p. ej. "E16 en la galería"), aplicar el snippet exacto de su ficha.
- No modificar los archivos del kit salvo petición expresa. El diseño va en el CSS del proyecto.
- Toda página HTML nueva parte de `.claude/skills/scrollkit/plantilla.html`.
- Efectos que no estén en el kit solo si se piden expresamente; anotarlos aquí.
- La landing solo lleva los efectos pedidos expresamente (portada, índice y pie; ver abajo). El smooth scroll (E01) está activo en toda la web (pedido expresamente, 11-12-2026), con la inercia por defecto del kit (sin `data-sk-lerp`); no volver a poner `data-sk-no-smooth` en `<html>`. Si se añade un bloque con scroll propio (p. ej. un aviso o una lista desplegable), ponerle `data-lenis-prevent`.

### Índice: marca amarilla al pasar el ratón (pedido expresamente con un pantallazo, 11-12-2026; no es de ScrollKit)

- Sustituye a la negrita letra a letra, que se quitó a petición del usuario.
- Al pasar el ratón (o con el foco del teclado) por una ciudad, un bloque amarillo #ffde00 cubre el nombre avanzando de izquierda a derecha. Al salir se recoge también hacia la derecha.
- Cada nombre va en `<span class="fila__marca">` dentro de `.fila__ciudad`, en `index.html`; el generador lo copia a las ciudades.
- En `estilos.css` es un `linear-gradient` cuyo `background-size` pasa de 0 % a 100 % en 0,45 s.
- Medidas del pantallazo: sobresale 0,24em a la izquierda y 0,17em a la derecha (compensado con márgenes negativos) y ocupa el 83 % del alto de la letra.
- El texto se queda en 300. Sin animación con movimiento reducido.

### Pie (Figma 296-6061)

- El pie está en `index.html` y el generador lo copia en todas las ciudades (regenerar si cambia). Sin móvil en Figma: logo, menú y enlaces en filas que se reparten y la frase al ancho de la pantalla (6,42vw, misma proporción que a 1440).
- Sin E24 (quitado a petición del usuario el 11-12-2026): el pie va a continuación de la última sección, con scroll normal. Queda el envoltorio `<div class="pila">` fuera de `<main>`, sin atributos ni estilos, con la última sección y el pie. No volver a poner `data-stack` salvo que se pida.
- «IBERIA RETAIL HIGH STREET» (#cad4de al 6 %): entra letra a letra con E10 (`data-reveal="chars"`, `data-start="top bottom"` por estar al final de la página, `data-stagger="0.03"`) y lleva el foco de luz del lema del pie de Residential V2 (pedidos expresamente): degradado radial recortado al texto que sigue al ratón (suavizado 0,1) y vuelve al centro al salir; en táctil, quieto en el centro. Como SplitText divide la frase en letras, el degradado va en cada letra (`.pie__letra`, `--x`/`--y` por letra, en `js/main.js`); radios menores que en Residential (0,9em / 2,6em) porque aquí las letras son mucho más grandes.
- Enlaces: «Ir a Savills.es» → savills.es; «Volver arriba» → `#top`; «Política de cookies» → `politica-de-cookies.html` (en pestaña nueva, pedido expresamente, como «Protección de datos»); «Configurar cookies» → botón `data-cookie-settings` (abre el aviso); «Protección de datos» → savills.es/footer/proteccion-de-datos-y-cookies.aspx. PENDIENTE: «Descargar PDF» (sin `href`).

### Cookies (adaptado de la web Visión, pedido expresamente)

- La web no instala cookies. Aviso de consentimiento en `js/cookies.js` (cargado en todas las páginas tras `main.js`, misma versión `?v=`): guarda `retail-consent` en localStorage 12 meses; «Rechazar» y «Aceptar» con el mismo peso (AEPD) y segunda capa «Configurar». API `window.RetailConsent` (`get`, `onChange`, `open`): cualquier analítica futura debe cargarse solo con `RetailConsent.get().analytics` y actualizar la política.
- Página `politica-de-cookies.html` (texto de Visión adaptado a Retail), generada con `python3 -I .claude/herramientas/generar_legal.py`, que toma la cabecera de `madrid.html` y el pie de `index.html`: regenerarla si cambian. Imagen de Retail: aviso azul marino con título en Playfair cursiva y botones papel de esquinas de 4 px.

### Efectos aplicados en las páginas de ciudad

- Portada de cada ciudad (pedido expresamente, 9-12-2026):
  - **Cabecera:** baja desde arriba con E13 (`data-reveal="up" data-distance="-60"`).
  - **Textos y cifras:** suben escalonados con E13 `up`: cifras 0,2 s, marcas 0,3 s y nombre 0,4 s; en la v2, cifras 0,2 s, nombre 0,3 s y marcas 0,4 s. Todos llevan `data-start="top bottom"` para que se vean al cargar aunque queden por debajo del 85 % de la pantalla.
  - **Foto:** zoom E17 (`.v2__zoom`, de 1 a 1,1 con `data-start="top top"`, para que al cargar se vea como en Figma) › parallax E16 (`.v2__mueve`, `data-image-move="12"`) › `<picture>`. Las portadas sin foto no llevan estas capas.
  - **Valores:** en las constantes `CABECERA_BAJA`, `HERO_MOVE` y `HERO_ZOOM` de `generar_ciudad.py`.
  - **Página de cookies:** `generar_legal.py` quita la entrada de la cabecera que copia de Madrid.
  - **Portada de la landing** (pedido expresamente, 11-12-2026), con los mismos valores que las de ciudad:
    - cabecera con E13 desde arriba (`data-distance="-60"`);
    - el título y la línea «Nº 01 · …» (`.portada__cabecera`) suben con E13 `up` a 0,2 s;
    - la cifra «160 operaciones firmadas» sube igual, 0,5 s después (0,7 s);
    - todos llevan `data-start="top bottom"`;
    - la foto lleva zoom E17 (`.portada__zoom`, de 1 a 1,1 con `data-start="top top"`) › parallax E16 (`.portada__mueve`, `data-image-move="12"`) › `<picture>`; el velo de tinta (`.portada__foto::after`) queda por encima.

- Fotos de las operaciones: E16 + E17 + E18 con los valores de la demo del kit (pedido expresamente: `data-image-move="25"`, `data-zoom="1.35"`, `data-reveal="clip"`; la foto de la derecha de cada fila con `data-delay="0.2"`, como en la demo). Una capa por efecto para que no se pisen: `.op__foto` (E18, recorta y escala su primer `[data-media]`) › `.op__zoom` (`data-media` + E17, escala su hijo) › `.op__mueve` (`data-media` + E16, mueve el `<picture>`). Valores en las constantes de `generar_ciudad.py`. La primera foto de cada ciudad NO lleva cortina de entrada (E18), solo E17 y E16: visible desde el principio, porque tras la portada a pantalla completa parecía que no había nada al bajar (pedido expresamente).

## Páginas de ciudad

- Cada ciudad es una página propia (`madrid.html`, …): en Figma, cada portada de ciudad lleva su cabecera, como la portada. La fila del índice de la portada enlaza a su página (`<a class="fila">`).
- Se generan con `python3 -I .claude/herramientas/generar_ciudad.py <slug>` (hechas las 22: madrid, barcelona, valencia, malaga, las-palmas, san-sebastian, sevilla, a-coruna, murcia, salamanca, alicante, castellon, valladolid, oviedo, pamplona, cordoba, huelva, palma, bilbao, vitoria, lisboa, oporto) a partir de `.claude/herramientas/datos/<slug>.json` (posiciones y textos de los bloques, exportados de Figma con la API de plugins; solo cuentan como fotos los FRAME «Foto · …») y `<slug>-apertura.json` (textos de la portada; `nombre_px` = tamaño del nombre y `portada` = posiciones de la caja de cifras, el nombre y las marcas en su frame de «Heros», exportados de Figma). El script escribe `<slug>.html` y el bloque de CSS de esa ciudad al final de `css/estilos.css` (entre `/* >>> slug */` y `/* <<< slug */`; no editarlo a mano, regenerar). Toma la versión `?v=` de `index.html`: subirla allí antes de regenerar.
- Escritorio: cada bloque de Figma (XL A, XL B, XL C, MD, SM) se maqueta con las posiciones exactas de Figma (absolutas, en `--s`), salvo el espacio entre grupos de operaciones, que es el mismo para todos (pedido expresamente): 104 px a 1440 (`ENTRE_GRUPOS` en el generador). El usuario lo redujo en Figma el 8-12-2026 (quedó entre 52 y 216, mediana 107) y pidió igualarlo. Antes del primer grupo y tras el último se mantiene Figma. Al reexportar de Figma, el generador recoloca el contenido de cada bloque con ese espacio. Móvil: fotos y fichas apiladas según M07 (XL/MD: foto 338 × 423, margen 32) y M08 (SM: margen 22, foto con la proporción de escritorio); 100 px entre todas las operaciones, también entre grupos (pedido expresamente), y 144 / 104 antes de la primera y tras la última.
- Fotos: el recorte de Figma a 2x (frame «Foto · pXX_X» exportado) en `img/<slug>/NN.avif` + `.jpg`. Las URLs llevan `?v=` (la versión de `estilos.css`) para que, al sustituir una foto con el mismo nombre, no se vea la antigua en caché: subir la versión y regenerar.
- Barcelona: en Figma las fotos son miniaturas de ~512 px y se veían en baja calidad. Se sustituyeron (pedido expresamente) por los originales del PowerPoint (`Assets/imgs/barcelona`), recortados con el mismo encuadre que en Figma con `.claude/herramientas/recortar_desde_pptx.py` y `datos/barcelona-encuadres.json` (la 16, Pasture, centrada). No volver a exportarlas de Figma. Si otra ciudad tiene miniaturas en Figma, hacer lo mismo.
- En móvil Figma resume los textos de las fichas: se usan los textos completos de escritorio.

### Pendientes de contenido

- Enlaces de «Inglés» y «PDF» de la cabecera (sin `href`).
- Operaciones de Portugal, Lisboa y Oporto: en Figma figuran como `[PLACEHOLDER]` / `[PH]` y se mantienen así.
- Todas las filas del índice enlazan a su ciudad.
- Cada página de ciudad termina con el índice (pedido expresamente): el generador copia la sección «00 · Índice» de `index.html` (con el collage) y marca la ciudad de la página con `fila--activa` (nombre en negrita, Montserrat 700) y `aria-current="page"`. El enlace «Índice» de la cabecera de las ciudades va a `#indice`. Si se cambia el índice de `index.html`, regenerar todas las ciudades.
- Ciudades de Valencia a Oporto (9-12-2026): en Figma sus fotos son huecos (rectángulos blancos «Foto · pXX_X»). Se generan con `.claude/herramientas/preparar_ciudad.py <export.json> <slug> [NN=archivo]`, que escribe los datos y recorta las fotos originales del PowerPoint (`Assets/imgs/<slug>`) centradas al tamaño del marco, a 2x sin ampliar; el emparejamiento operación → foto es por dirección, operador y superficie. Para exportar de Figma, usar el mismo script de exportación de la sesión (apertura, bloques y fotos por ciudad).
- Valencia 02 (San Vicente Mártir 34) y 03 (Colón 84), Fermento: el PowerPoint trae las dos fotos en una diapositiva «Colón 84 y San Vicente 34»; se asignó la izquierda (fachada de mármol negro) a Colón 84 y la derecha («Casa de panaderos») a San Vicente. Confirmar con el usuario.
- Málaga 02 «Ubicación confidencial»: sin foto a propósito (hueco blanco). La del PowerPoint es una vista de la calle Larios y delataría la ubicación; solo ponerla si el usuario lo pide.
- Lisboa y Oporto: todo `[PLACEHOLDER]` en Figma (datos y fotos, huecos blancos); Vitoria: marcas «[PLACEHOLDER operadores]».
- Aperturas de país, diseño nuevo (9-12-2026): España en Figma 296-6091 (1440 × 781: el mismo diseño más compacto, texto a 33,9 del borde superior) y Portugal en 296-6099 (1440 × 785, fondo #cad4de, título y cifra en #2d2e45, textos en negro, texto vertical en tinta). Siguen al 100 % del alto (regla de portadas), con `--f` sobre 781 / 785. En Figma los textos de Portugal son una copia de los de España (20 ciudades, 101, lista de ciudades españolas): se mantienen los de Portugal («2 ciudades · [PLACEHOLDER] operaciones · [PLACEHOLDER] m²», «Lisboa, Oporto.») y la cifra pendiente como texto «[PLACEHOLDER nº operaciones Portugal]» en #2d2e45, alineado con la columna de texto. Apertura de Portugal en `index.html`, tras la de España. Sin móvil en Figma: como España M05 con los colores de Portugal.
- **Portadas de ciudad** (pedido expresamente, 10-12-2026: «cambia todas las cabeceras a las nuevas y borra todo lo relacionado con las antiguas»): todas usan el diseño de la sección «Heros» de Figma (302-6204, un frame `hero-<ciudad>` por ciudad, basado en «hero-v2» 292-5996). Foto a todo lo ancho arriba (765 de 1126), cifras en una caja color papel con línea vertical sobre el borde inferior de la foto, nombre en azul marino debajo y marcas en negro; cabecera con logo de 72 × 73 y «Iberia Retail High Street» en SemiBold a la derecha, junto a los enlaces (`cabecera--v2`; en Figma, en tinta también sobre la foto). Como el menú no se leía sobre algunas fotos, la foto lleva arriba un velo color papel que se desvanece (`.v2__foto::after`: 210 px de Figma en escritorio y 150 px en móvil, de 0,85 a 0; pedido expresamente, 11-12-2026); las portadas sin foto no lo llevan. Al 100 % del alto, con `--f` sobre 1126. Sin móvil en Figma: foto que llena lo que queda de pantalla, caja de cifras sobre ella y nombre al ancho de la pantalla. Medidas por ciudad en `portada` de `<slug>-apertura.json` (el nombre es más pequeño en Las Palmas, San Sebastián, Salamanca y Pamplona, y la caja de Barcelona está 8,5 px más a la izquierda). Foto: `img/<slug>/hero.*`, `hero-1920.*`, `hero-1440.*` y `hero-movil.*`, hechas con `preparar_portada.py` desde el recorte de Figma de `city-img` a 2x (2880 × 1530; ver «Fotos de portada»). El generador la usa si existe `hero.jpg`; si no, gris liso #79828c sin aviso (`v2__foto--vacia`). Con foto propia en Figma (10-12-2026): Madrid, Barcelona, Valencia y Málaga; las demás llevan en Figma la de Madrid como relleno y NO se usa. El usuario irá pasando las fotos: exportar `city-img` de su frame, pasarlo por `preparar_portada.py <slug> <archivo>` y regenerar. La portada antigua (foto de fondo, recorte del edificio y nombre vertical en móvil) se borró: no recuperarla.
- Barcelona 22 (Ferran 38, Tapa Tapa): el texto es «[PLACEHOLDER: el texto original habla de Castañer en Málaga]», tal cual en Figma (el PowerPoint de origen también trae el texto equivocado).
- Madrid: operador de la 10 («[PLACEHOLDER: ¿Legends o Real Madrid?]») y superficie de la 22 («[PLACEHOLDER m²]»), tal cual en Figma.

### Lecciones aprendidas en otros proyectos

- En `data-expand` (E19) escribir los porcentajes sin ceros finales (`16.9%`, no `16.90%`): GSAP los interpola mal.
- Las máscaras de E09/E10 cortan g, p, y: ampliarlas por abajo en `estilos.css` (`[data-reveal="lines"] > div`).
- Con E16, el marco necesita alto explícito (no `aspect-ratio`): Safari no resuelve la altura en % de la imagen y aparece una franja del fondo.
- Elementos al final de la página (p. ej. la marca del pie) necesitan `data-start="top bottom"`: nunca llegan al 85 % de la pantalla y no se animarían.
- Un vídeo dentro de una sección fijada con E19 no debe usar E29 (calcula mal la entrada y salida): controlarlo con IntersectionObserver en `js/main.js`.
- Carruseles: no usar `data-lenis-prevent` (Lenis les pone `overscroll-behavior: contain` y la página deja de bajar con la rueda). El gesto horizontal se queda en el carrusel con `stopPropagation` en `js/main.js`.
