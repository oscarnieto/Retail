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
- Cabecera, menú y pie se repiten en cada página HTML: al cambiarlos, actualizar todas las páginas (la cabecera y el pie se editan en `index.html` y los generadores los copian: regenerar ciudades y página legal).

## Cabecera (Figma «Cabecera web», en hero-barcelona 302-6205; pedido expresamente, 14-12-2026)

- Fija arriba (sticky) con efecto cristal en todas las páginas: barra de 64 (escritorio) con papel #efe8e3 al 45 %, desenfoque de 12 px con `saturate(1.15)` y sombra `0 4px 10px rgba(0,0,0,.08)` (en Figma, 70 %, 5 px y .15; el usuario lo pidió más sutil y menos blanco el 14-12-2026), en `.cabecera::before` (así el desplegable puede llevar su propio desenfoque).
- Izquierda (x 112, y 25): «ESPAÑA» (Montserrat 700, 12,5, 0,05em, opacidad 0,8) + ciudad (500) + flecha amarilla #ffdf07 de 4 × 2 (trazo 0,5; la de Figma, muy pequeña); 40 entre países. En las ciudades, la ciudad de la página va en su país y el otro país al 50 % (`pais--otro`, Figma #25273a80); en la home y la página legal, los dos dicen «Ciudad». Centro: logo de 64. Derecha (x 1235): «INGLÉS» y «PDF» (sin enlace aún). Ya no hay enlace «Índice» ni «Iberia Retail High Street».
- Desplegable (no hay diseño en Figma): al pulsar la ciudad o «Ciudad», lista de las ciudades del país en el orden del índice (una columna con scroll vertical que deja ver 12 ciudades, pedido expresamente), en el mismo cristal algo más opaco, ciudad actual en negrita y la marca amarilla del índice al pasar el ratón. Se cierra al pulsar otra vez, al abrir el otro país, con clic fuera, Escape (el foco vuelve al botón) o al salir con el tabulador. Código en `js/main.js`; la lista lleva `data-lenis-prevent`.
- Móvil (sin diseño en Figma; menú desplegable pedido expresamente el 15-12-2026): barra de 56 con el logo a la izquierda y el icono de menú (dos líneas que se cruzan al abrir) a la derecha, sin la palabra «Menú» (quitada a petición el 15-12-2026; queda oculta para lectores de pantalla). El menú es un panel a todo el ancho bajo la barra, en el cristal de los desplegables y con scroll propio: arriba «Descargar PDF» e «Inglés» (sin enlace aún) y debajo el selector de ciudades, cada país en una fila con su ciudad; su lista se abre dentro del panel. Se cierra al pulsar otra vez, con clic fuera, Escape, al elegir una ciudad o al pasar a escritorio. En el HTML, los países y la nav van en `<div class="cabecera__menu">`, que en escritorio es `display: contents` (sin cambios respecto a Figma); el PDF lleva `<span class="solo-movil">Descargar </span>`. CSS en «Menú de móvil» de `estilos.css` y código en `js/main.js`. No cambiar la sangría de los `.pais` en `index.html`: `generar_ciudad.py` los busca por ella.
- La cabecera maestra está en `index.html`; `generar_ciudad.py` y `generar_legal.py` la copian.

## Maquetación desde Figma

- Programar el diseño de Figma tal cual: medidas, tipografías, colores, espaciados y textos exactos. No inventar ni "mejorar" el diseño.
- Imágenes: usar siempre las de Figma. Exportarlas a 2x del tamaño en que se muestran y optimizarlas en peso con buena resolución: AVIF (calidad ~60) con JPEG de respaldo (calidad ~78), o PNG si necesitan transparencia, con `<picture>`. Convertir con `sips` y **siempre con ancho y alto pares** (con medidas impares `sips` genera AVIF que se ven en blanco); si hace falta, recortar 1 px con `sips -c`. Guardarlas en `img/`, con `width`/`height` y `loading="lazy"` salvo en la primera pantalla.
- Fotos de portada (home y ciudades; optimizadas a petición, 14-12-2026): se preparan con `python3 -I .claude/herramientas/preparar_portada.py <slug|portada> [fuente]`.
  - Ciudades: 2880 (AVIF q45), 1920 y 1440 (AVIF q55), y un recorte central para móvil de 1152 × 1530 (AVIF q50), con JPEG de respaldo a q70–72.
  - Home: la foto de Figma (1456 × 816; original en `Assets/imgs/portada-original.jpg`, la primera exportación, del 7-12-2026), ampliada ×4 con superresolución a petición del usuario (14-12-2026) porque se veía pixelada: `portada.*` (2880 × 1614), `portada-1920.*`, `portada-1440.*` y `portada-movil.*` (1210 × 1614), con `srcset` y `sizes="max(100vw, 200vh)"` en `index.html` (la foto llena el alto y E16 la agranda un 12 %: en ventanas bajas se dibuja más ancha que la pantalla). `Assets/imgs/portada-fuente.png` es la versión ampliada. La de `Assets/imgs_v2/Portada/` (paso de cebra visto desde arriba) se probó el 14-12-2026 y el usuario pidió volver a la anterior: no usarla.
  - Portadas de ciudad sin foto propia en Figma (todas menos Madrid, Barcelona, Valencia y Málaga): la portadilla de cada ciudad del PowerPoint v2, recortada al centro a la proporción del marco. Alicante y Castellón comparten portadilla en el PowerPoint. `preparar_portada.py` recorta a la proporción y nunca amplía (el generador pone en el `srcset` los anchos reales).
  - Superresolución (pedido expresamente, 14-12-2026): las 12 portadillas de menos de 2880 de ancho (Oporto 1134, Alicante, Castellón y Las Palmas 1200, Palma 1576, Bilbao 1706, Lisboa 1914, Valladolid 1920, Vitoria y Huelva 2000, Murcia 2048, Pamplona 2100) se veían pixeladas y no hay originales más grandes. Se ampliaron ×4 con la superresolución de Apple (VideoToolbox, modelo ya descargado en este Mac): `swiftc -O -o <scratchpad>/superres .claude/herramientas/superresolucion.swift`, luego `<scratchpad>/superres Assets/imgs/<slug>/hero-original.png <salida.png>` y `preparar_portada.py <slug> <salida.png>`. El escalador admite como mucho 1920 de ancho: lo que mida más se reduce antes a 1920. El original se guarda en `Assets/imgs/<slug>/hero-original.png`; `hero-fuente.png` es ya la versión ampliada. Si llega otra portada pequeña, hacer lo mismo.
- Retrato de la carta: `Assets/imgs_v2/Carta director/David-Barragan-Director.jpg`, recortado al centro a 834 × 592.
  - En `<picture>`, `media="(max-width: 767px)"` sirve el recorte de móvil, porque en vertical solo se ve la franja central. En escritorio, `srcset` 1440w/1920w/2880w con `sizes="100vw"`.
  - La fuente se guarda en `Assets/imgs/` (`<slug>/hero-fuente.*`, `portada-fuente.*`) para rehacerlas sin recomprimir.
- Si falta algo (textos, imágenes, iconos, versión móvil, enlaces…), avisar en el momento y dejar un hueco visible marcado como `PENDIENTE`; nunca inventarlo.
- Diseño de Figma (archivo «Proyectos para Claude», antes «Residential New Developments», página Retail): landing en escritorio https://www.figma.com/design/jdwx4oQaPNUSJVW76JAmQG/Residential-New-Developments?node-id=282-2319 (sección «Web Completa»), móvil en la sección «Responsive» (282-4626, frames M01–M08) y sistema de diseño en https://www.figma.com/design/jdwx4oQaPNUSJVW76JAmQG/Residential-New-Developments?node-id=282-2228. Tipografías reales: Playfair Display y Montserrat (la guía del sistema dice Newsreader/Inter, pero los nodos usan Playfair/Montserrat). Colores: papel #eee8e3, tinta #25273a, tinta-2 #79828c, cifra clara #cad4de, amarillo #ffdf00.
- Leer Figma: el MCP de Figma tiene un límite de llamadas muy bajo (asiento View). Alternativa que funciona: abrir el archivo en el navegador del panel (sesión iniciada por el usuario) y usar la API de plugins con `javascript_tool` (`figma.getNodeById(...)`, `getStyledTextSegments`, `exportAsync`, `getImageByHash`). Las imágenes se pasan al disco con un receptor local (`scratchpad/receptor.py`, `fetch` POST a `http://127.0.0.1:<puerto>`).

## Regla común: portadas al 100 % de alto

- **Todas las portadas** (la de la landing, las aperturas de país y las de cada ciudad, y las que vengan) miden el 100 % del alto de la pantalla (`height: 100vh; height: 100svh;`), pedido expresamente como regla general. Textos anclados arriba y cifra/foto principal anclada abajo; en escritorio, escala `--f` = mín(`--s`, 100vh / alto del frame de Figma) para que en pantallas bajas no se solapen; en móvil, los textos suben lo que falte de alto con un tope.
- Excepción (pedido expresamente con pantallazos del iPhone, 15-12-2026): en móvil (< 1024) las aperturas de país (España y Portugal) ya no miden el 100 % del alto, porque quedaban 160-290 px vacíos entre el texto y la cifra: el texto va 64 px por encima de la tinta de la cifra, que sigue anclada abajo (en `estilos.css`, bloque «Móvil: menos aire»). En escritorio siguen al 100 %.

## Responsive

- Escritorio (≥ 1024 px): la maqueta de Figma a 1440 escalada con `--s` (`calc(N * var(--s))`, 1 px de Figma = `--s`, tope a 2560 px de ancho). Las etiquetas pequeñas llevan `max(9px, …)` para no bajar de 9 px.
- Móvil (< 1024 px): diseño «Responsive» de Figma (402 px de ancho) en px. Las cifras gigantes (160, 101) son SVG exportados de Figma en móvil y texto Playfair en escritorio.
- Portada y apertura de España miden el 100 % del alto de la pantalla (pedido expresamente; en Figma, 900 en escritorio y 874 en móvil). Textos anclados arriba y cifra gigante abajo. En escritorio usan `--f` = mín(`--s`, 100vh/900): a 1440 × 900 es Figma exacto y en pantallas más bajas todo lo vertical y los tamaños se reducen en proporción para que el «160»/«101» no pisen los textos. En móvil, la portada sigue así; las aperturas de país, no (ver la excepción en «Regla común»).
- Espacio entre la carta y el índice reducido a petición (escritorio): la carta pasa de 135 a 104 de relleno inferior y sin alto mínimo; el índice, de 248 a 112 de relleno superior (también en el índice de las ciudades).
- En móvil, también reducido a petición (15-12-2026): la carta, 96 arriba (antes 168) y 64 abajo (antes 104); el índice, 80 arriba (antes 144), también en las ciudades.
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
- Página `politica-de-cookies.html` (texto de Visión adaptado a Retail), generada con `python3 -I .claude/herramientas/generar_legal.py`, que toma la cabecera y el pie de `index.html`: regenerarla si cambian. Imagen de Retail: aviso azul marino con título en Playfair cursiva y botones papel de esquinas de 4 px.

### Efectos aplicados en las páginas de ciudad

- Portada de cada ciudad (pedido expresamente, 9-12-2026):
  - **Cabecera:** baja desde arriba con E13 (`data-reveal="up" data-distance="-60"`).
  - **Textos y cifras:** suben escalonados con E13 `up`: cifras 0,2 s, marcas 0,3 s y nombre 0,4 s; en la v2, cifras 0,2 s, nombre 0,3 s y marcas 0,4 s. Todos llevan `data-start="top bottom"` para que se vean al cargar aunque queden por debajo del 85 % de la pantalla.
  - **Foto:** zoom E17 (`.v2__zoom`, de 1 a 1,1 con `data-start="top top"`, para que al cargar se vea como en Figma) › parallax E16 (`.v2__mueve`, `data-image-move="12"`) › `<picture>`. Las portadas sin foto no llevan estas capas.
  - **Valores:** en las constantes `CABECERA_BAJA`, `HERO_MOVE` y `HERO_ZOOM` de `generar_ciudad.py`.
  - **Página de cookies:** `generar_legal.py` quita la entrada de la cabecera que copia de `index.html`.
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
- Todas las filas del índice enlazan a su ciudad.
- Cada página de ciudad termina con el índice (pedido expresamente): el generador copia la sección «00 · Índice» de `index.html` (con el collage) y marca la ciudad de la página con `fila--activa` (nombre en negrita, Montserrat 700) y `aria-current="page"`. Si se cambia el índice de `index.html`, regenerar todas las ciudades.
- Ciudades de Valencia a Oporto (9-12-2026): en Figma sus fotos son huecos (rectángulos blancos «Foto · pXX_X»). Se generan con `.claude/herramientas/preparar_ciudad.py <export.json> <slug> [NN=archivo]`, que escribe los datos y recorta las fotos originales del PowerPoint (`Assets/imgs/<slug>`) centradas al tamaño del marco, a 2x sin ampliar; el emparejamiento operación → foto es por dirección, operador y superficie. Para exportar de Figma, usar el mismo script de exportación de la sesión (apertura, bloques y fotos por ciudad).
- Valencia 02–03 (Colón 84 · San Vicente 34), Fermento: una sola ficha con el texto completo del PowerPoint v2 y las dos fotos (izquierda, fachada de mármol negro = Colón 84, `03.*`; derecha, «Casa de panaderos» = San Vicente, `02.*`). Confirmar con el usuario qué foto es de cada local.
- Málaga 02 «Ubicación confidencial»: sin foto a propósito (hueco blanco). La del PowerPoint es una vista de la calle Larios y delataría la ubicación; solo ponerla si el usuario lo pide. **El PowerPoint v2 trae en esa diapositiva notas internas (marca y «no podemos poner ni ubicación ni marca»): no publicarlas nunca.**
- Vitoria: marcas «[PLACEHOLDER operadores]».

### Datos del PowerPoint v2 (`Assets/operaciones-todas-v2.pptx`, 14-12-2026)

- Pasados a la web: cambios de Madrid (superficies, textos, operador de Sol 5 «Confidencial», «United Souvenirs», DIA en San Blas, TKO 353 m²; 16.779 m² en total), Palma («Paseo del Borne»), España 52.458 m², y Lisboa y Oporto completas (12 + 12 operaciones, 4.725 + 6.383 m²; Portugal: 24 operaciones y 11.108 m², con el «24» en la apertura como el «101» de España y el texto vertical a su derecha).
- Fichas agrupadas como en el PowerPoint: «Madrid · 14–15» (Laagam), «Madrid · 16–17» (Joe & The Juice) y «Valencia · 02–03» (Fermento). Una ficha con dos fotos: en los datos, la foto lleva su número de archivo en `"n"`; la segunda foto lleva la clase `f2`. Madrid sigue sumando 29 operaciones.
- Lisboa y Oporto no tienen bloques en Figma: se maquetaron con los bloques de Madrid y Barcelona como plantilla (XL A/B/C alternos; en Lisboa, MD para Kiwoko/Normal y SM para las cuatro últimas). En XL A la ficha acaba a ras del pie de la foto y en XL B va centrada en ella, como en Figma. Las fotos son las del PowerPoint, recortadas con su recorte de la diapositiva y al marco, a 2x sin ampliar.
- Fotos sustituidas por las nuevas del PowerPoint: Madrid 03, 06, 08, 10, 11, 12, 14 y 27; San Sebastián 01 y 02; A Coruña, Oviedo y Salamanca 01.
- Los altos de las fichas (`h`) de Madrid, Valencia, Palma, Lisboa y Oporto se midieron en el navegador a 1440 para que los textos nuevos no se salgan del bloque.
- En el PowerPoint v2 quedan sin resolver (no se tocaron en la web): Valencia 05 y 06 repiten el texto de Antony Morato (se mantienen los de Figma); Huelva habla de Córdoba; la carta lleva la nota «Misma que el año pasado?»; Lisboa 04 trae el crédito «Image source: www.nit.pt»; la home dice 160 operaciones y 101 + 24 = 125.
- Aperturas de país, diseño nuevo (9-12-2026): España en Figma 296-6091 (1440 × 781: el mismo diseño más compacto, texto a 33,9 del borde superior) y Portugal en 296-6099 (1440 × 785, fondo #cad4de, título y cifra en #2d2e45, textos en negro, texto vertical en tinta). Siguen al 100 % del alto (regla de portadas), con `--f` sobre 781 / 785. En Figma los textos de Portugal son una copia de los de España (20 ciudades, 101, lista de ciudades españolas): se mantienen los de Portugal («2 ciudades · 24 operaciones · 11.108 m²», «Lisboa, Oporto.») y la cifra «24» (`cifra--portugal`, texto Playfair también en móvil). Apertura de Portugal en `index.html`, tras la de España. Sin móvil en Figma: como España M05 con los colores de Portugal.
- **Portadas de ciudad** (pedido expresamente, 10-12-2026: «cambia todas las cabeceras a las nuevas y borra todo lo relacionado con las antiguas»): todas usan el diseño de la sección «Heros» de Figma (302-6204, un frame `hero-<ciudad>` por ciudad, basado en «hero-v2» 292-5996). Foto a todo lo ancho arriba (765 de 1126), cifras sobre la foto en papel #efe8e3 con la línea vertical en amarillo #ffdf07 (en el diseño del 14-12-2026 la caja queda oculta: se mantiene su hueco), un degradado de tinta en la parte de abajo de la foto (`.v2__foto::after`: 355 de Figma en escritorio, 220 px en móvil, de #25273a a transparente), nombre en azul marino debajo y marcas en negro. Cabecera: la fija de cristal (ver «Cabecera»); el velo papel de arriba de la foto y la `cabecera--v2` se quitaron. Al 100 % del alto, con `--f` sobre 1126. Sin móvil en Figma: foto que llena lo que queda de pantalla, caja de cifras sobre ella y nombre al ancho de la pantalla. Medidas por ciudad en `portada` de `<slug>-apertura.json` (el nombre es más pequeño en Las Palmas, San Sebastián, Salamanca y Pamplona, y la caja de Barcelona está 8,5 px más a la izquierda). Foto: `img/<slug>/hero.*`, `hero-1920.*`, `hero-1440.*` y `hero-movil.*`, hechas con `preparar_portada.py` desde el recorte de Figma de `city-img` a 2x (2880 × 1530; ver «Fotos de portada»). El generador la usa si existe `hero.jpg`; si no, gris liso #79828c sin aviso (`v2__foto--vacia`). Con foto propia en Figma (10-12-2026): Madrid, Barcelona, Valencia y Málaga; las demás llevan en Figma la de Madrid como relleno y NO se usa: llevan la portadilla del PowerPoint v2 (ver «Fotos de portada»). Si el usuario pasa otra foto: `preparar_portada.py <slug> <archivo>` y regenerar. La portada antigua (foto de fondo, recorte del edificio y nombre vertical en móvil) se borró: no recuperarla.
- Barcelona 22 (Ferran 38, Tapa Tapa): el texto es «[PLACEHOLDER: el texto original habla de Castañer en Málaga]», tal cual en Figma (el PowerPoint de origen también trae el texto equivocado).
- Madrid 10 y 22: resueltos con el PowerPoint v2 (operador «Confidencial», 790 m²; TKO, 353 m²).

### Lecciones aprendidas en otros proyectos

- En `data-expand` (E19) escribir los porcentajes sin ceros finales (`16.9%`, no `16.90%`): GSAP los interpola mal.
- Las máscaras de E09/E10 cortan g, p, y: ampliarlas por abajo en `estilos.css` (`[data-reveal="lines"] > div`).
- Con E16, el marco necesita alto explícito (no `aspect-ratio`): Safari no resuelve la altura en % de la imagen y aparece una franja del fondo.
- Elementos al final de la página (p. ej. la marca del pie) necesitan `data-start="top bottom"`: nunca llegan al 85 % de la pantalla y no se animarían.
- Un vídeo dentro de una sección fijada con E19 no debe usar E29 (calcula mal la entrada y salida): controlarlo con IntersectionObserver en `js/main.js`.
- Carruseles: no usar `data-lenis-prevent` (Lenis les pone `overscroll-behavior: contain` y la página deja de bajar con la rueda). El gesto horizontal se queda en el carrusel con `stopPropagation` en `js/main.js`.
