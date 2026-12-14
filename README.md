# Iberia Retail High Street · Savills

Web estática del informe «Iberia Retail High Street» (Nº 01 · Diciembre 2026): portada con la carta del director, aperturas de España y Portugal e índice, y una página por ciudad (22).

Versión publicada: https://oscarnieto.github.io/Retail/

## Cómo se publica

- No necesita compilación ni servidor de aplicaciones: basta con servir la carpeta tal cual desde cualquier servidor web (Apache, Nginx, IIS, S3, etc.). La entrada es `index.html`.
- Todas las rutas son relativas, así que puede ir en la raíz de un dominio o en una subcarpeta.
- `.nojekyll` solo se usa en GitHub Pages; en otro servidor sobra.
- Los CSS, los JS y las fotos llevan `?v=` en la URL para renovar la caché cuando cambian.

## Estructura

| Ruta | Contenido |
|---|---|
| `index.html` | Portada, carta, aperturas de país, índice y pie |
| `madrid.html` … `oporto.html` | Una página por ciudad (22) |
| `politica-de-cookies.html` | Política de cookies |
| `css/estilos.css` | Estilos |
| `js/main.js` | Comportamientos propios (fondo al final de la página, efecto de luz del pie) |
| `js/cookies.js` | Aviso de consentimiento de cookies |
| `scroll-kit/` | Librería propia de animaciones de scroll (sobre GSAP y Lenis) |
| `img/` | Fotos en AVIF con JPEG de respaldo; las portadas tienen versión para móvil |

## Dependencias externas

La web carga estos recursos de terceros:

- **Google Fonts:** Playfair Display y Montserrat (`fonts.googleapis.com` y `fonts.gstatic.com`).
- **cdn.jsdelivr.net:** GSAP 3.15.0 (con ScrollTrigger y SplitText) y Lenis 1.3.27.

Si la red de destino no permite esos dominios, hay que descargar esos archivos, servirlos desde el propio servidor y cambiar sus URLs en todas las páginas y en la política de seguridad.

## Seguridad y privacidad

- Cada página lleva una política de seguridad de contenidos (CSP) en una etiqueta `<meta http-equiv="Content-Security-Policy">`. Solo admite:
  - scripts propios, de `cdn.jsdelivr.net` y un script en línea identificado por su hash `sha256`;
  - estilos propios y de Google Fonts;
  - fuentes de `fonts.gstatic.com`;
  - imágenes propias.
- Si el servidor envía su propia cabecera CSP, debe permitir lo mismo. Si se cambia el script en línea del `<head>`, hay que recalcular su hash.
- La web no usa cookies ni analítica. El aviso de consentimiento guarda la elección del usuario en `localStorage` (`retail-consent`, 12 meses). Cualquier analítica futura debe cargarse solo si `RetailConsent.get().analytics` es verdadero.

## Edición de contenidos

- Las páginas de ciudad y la de cookies se generan con los scripts de Python de `.claude/herramientas/` a partir de los datos exportados de Figma (`.claude/herramientas/datos/`). Necesitan Python 3 y `sips` de macOS.
- `CLAUDE.md` recoge las reglas de maquetación, los efectos aplicados y las decisiones tomadas en el proyecto.

## Pendiente de contenido

- Enlaces «Inglés» y «PDF» de la cabecera, y «Descargar PDF» del pie.
- Datos y fotos de Portugal (Lisboa y Oporto), que figuran como `[PLACEHOLDER]`.
- Fotos de portada de las ciudades que aún no la tienen (salen en gris).
