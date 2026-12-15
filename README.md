# Iberia Retail High Street · Savills

Web estática del informe «Iberia Retail High Street» (Nº 01 · Diciembre 2026), en español y en inglés: portada con la carta del director, aperturas de España y Portugal e índice, y una página por ciudad (22).

Vista previa: https://oscarnieto.github.io/Retail/ (inglés: https://oscarnieto.github.io/Retail/en/)

## Entrega al equipo de IT

```bash
python3 -I .claude/herramientas/preparar_entrega.py
```

Crea en el escritorio la carpeta «Retail High Street - web para IT» con:

- `web/`: solo los archivos que hay que publicar (sin las herramientas, las notas ni `.nojekyll`).
- `configuracion-servidor/`: cabeceras de seguridad, HTTPS, tipo AVIF y caché para Apache, Nginx e IIS.
- `LEEME.md`: pasos para publicarla, dependencias externas, cookies, contenido pendiente e informe de cumplimiento de seguridad.

Las plantillas de la configuración y del LEEME están en `.claude/herramientas/entrega/`.

## Estructura

| Ruta | Contenido |
|---|---|
| `index.html` | Portada, carta, aperturas de país, índice y pie |
| `madrid.html` … `oporto.html` | Una página por ciudad (22) |
| `politica-de-cookies.html` | Política de cookies |
| `en/` | Versión en inglés (mismos nombres; `en/cookie-policy.html`) |
| `css/estilos.css` | Estilos |
| `js/main.js` | Comportamientos propios (cabecera, menú de móvil, fondo al final de la página, efecto de luz del pie) |
| `js/cookies.js` | Aviso de consentimiento de cookies (español e inglés) |
| `scroll-kit/` | Librería propia de animaciones de scroll (sobre GSAP y Lenis) |
| `img/` | Fotos en AVIF con JPEG de respaldo; las portadas tienen versión para móvil |

No necesita compilación: cualquier servidor web sirve la carpeta tal cual. Todas las rutas internas son relativas.

## Dependencias externas

- **Google Fonts:** Playfair Display y Montserrat (`fonts.googleapis.com` y `fonts.gstatic.com`).
- **cdn.jsdelivr.net:** GSAP 3.15.0 (con ScrollTrigger y SplitText) y Lenis 1.3.27.

## Seguridad y privacidad

- Cada página lleva una política de seguridad de contenidos en `<meta http-equiv="Content-Security-Policy">`: scripts propios, de `cdn.jsdelivr.net` y un script en línea autorizado por su hash `sha256`; estilos propios y de Google Fonts; fuentes de `fonts.gstatic.com`; imágenes propias. Si se cambia el script en línea del `<head>`, hay que recalcular su hash.
- La web no usa cookies ni analítica. El aviso de consentimiento guarda la elección en `localStorage` (`retail-consent`, 12 meses). Cualquier analítica futura debe cargarse solo si `RetailConsent.get().analytics` es verdadero.

## Edición de contenidos

- Las páginas de ciudad, la versión en inglés y la política de cookies se generan con los scripts de Python de `.claude/herramientas/` a partir de los datos exportados de Figma y de los PowerPoint de operaciones (`.claude/herramientas/datos/`). Necesitan Python 3 y `sips` de macOS.
- `CLAUDE.md` recoge las reglas de maquetación, los efectos aplicados y las decisiones tomadas en el proyecto.

## Pendiente de contenido

- Enlace del «PDF» de la cabecera y del pie (sin `href`).
- Vitoria: marcas «[PLACEHOLDER operadores]».
