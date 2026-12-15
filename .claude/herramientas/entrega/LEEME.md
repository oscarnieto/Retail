# Iberia Retail High Street · Savills — web para publicar

Versión entregada: @@COMMIT@@ (@@FECHA@@). Vista previa: https://oscarnieto.github.io/Retail/

## Qué hay en esta carpeta

| Carpeta / archivo | Contenido |
|---|---|
| `web/` | La web completa (@@ARCHIVOS@@ archivos, @@TAMANO@@). Es lo que hay que subir al servidor. |
| `configuracion-servidor/` | Cabeceras de seguridad, HTTPS, tipos de archivo y caché para Apache, Nginx e IIS. |
| `LEEME.md` | Este documento. |

## Qué es

Una web estática: HTML, CSS, JavaScript e imágenes. No necesita compilación, base de datos, PHP, Node ni servidor de aplicaciones: basta con servir la carpeta `web/` tal cual. No tiene formularios ni acceso con usuario y no guarda nada en el servidor.

- Español: `index.html` (portada, carta, aperturas de país e índice), una página por ciudad (`madrid.html` … `oporto.html`, 22) y `politica-de-cookies.html`.
- Inglés: lo mismo dentro de `en/` (`en/index.html`, `en/madrid.html`… y `en/cookie-policy.html`). El enlace «Inglés» / «Spanish» de la cabecera lleva a la misma página en el otro idioma.
- Todas las rutas internas son relativas: puede ir en la raíz de un dominio o en una subcarpeta.
- Estilos en `css/estilos.css`; código en `js/` (comportamientos y aviso de cookies) y `scroll-kit/` (animaciones de scroll); fotos en `img/`, en AVIF con JPEG de respaldo.

## Pasos para publicarla

1. **Subir** el contenido de `web/` a la carpeta pública del servidor. La página de entrada es `index.html`.

2. **Poner la URL definitiva en las etiquetas de idioma.** Cada página lleva dos `<link rel="alternate" hreflang="es|en">` con la URL absoluta de la vista previa (`https://oscarnieto.github.io/Retail/`). Hay que cambiarla por la URL final de la web, terminada en `/`, en los 48 `.html`. Es lo único que apunta a la vista previa. Desde la carpeta `web/`, cambiando `https://URL-FINAL/`:
   - Linux o macOS:
     `perl -pi -e 's#https://oscarnieto\.github\.io/Retail/#https://URL-FINAL/#g' $(grep -rl 'oscarnieto.github.io' --include='*.html' .)`
   - Windows (PowerShell):
     `Get-ChildItem -Recurse -Filter *.html | ForEach-Object { $t = [IO.File]::ReadAllText($_.FullName); [IO.File]::WriteAllText($_.FullName, $t.Replace('https://oscarnieto.github.io/Retail/', 'https://URL-FINAL/')) }`

3. **Configurar el servidor** con el archivo de `configuracion-servidor/` que corresponda:

   | Archivo | Servidor | Cómo se usa |
   |---|---|---|
   | `apache.htaccess` | Apache 2.4 | Renombrar a `.htaccess` y ponerlo en la raíz de la web (necesita `AllowOverride All`), o copiar sus directivas en el `<VirtualHost>`. `ServerTokens Prod` va en la configuración general. |
   | `nginx.conf` | Nginx | Copiar las directivas dentro del bloque `server { }` HTTPS del sitio. |
   | `iis-web.config` | IIS | Renombrar a `web.config` y ponerlo en la raíz de la web. Ver dentro cómo forzar HTTPS y quitar la cabecera `Server`. |

   Con S3 + CloudFront, Azure Static Web Apps u otro servicio, configurar las mismas cabeceras en su política de respuesta.

   Qué configuran:
   - HTTPS obligatorio (redirección desde HTTP) y `Strict-Transport-Security` de un año.
   - `Content-Security-Policy`: la misma política que ya lleva cada página en una etiqueta `<meta>`, más `frame-ancestors 'none'`, que solo funciona como cabecera.
   - `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin` y `Permissions-Policy` (deniega cámara, micrófono, ubicación, pagos, etc.).
   - Sin versión del servidor en las respuestas (`Server`, `X-Powered-By`) y sin listado de carpetas.
   - Tipo `image/avif` para los `.avif` (IIS no los sirve si no se declara: da 404).
   - Caché: el HTML se revalida siempre; CSS, JS e imágenes, 7 días (sus URL llevan `?v=` y cambian cuando cambia el archivo).

4. **Comprobar**: `curl -sI https://URL-FINAL/` debe mostrar las cabeceras anteriores. En el navegador: la portada, una ciudad, la versión inglesa (`en/`), que las fotos se vean (AVIF) y que el aviso de cookies salga en la primera visita. La consola del navegador no debe mostrar errores de la política de seguridad.

## Dependencias externas

La web carga recursos de dos servicios externos, ya permitidos en su política de seguridad:

- **Google Fonts**: Playfair Display y Montserrat (`fonts.googleapis.com` y `fonts.gstatic.com`).
- **cdn.jsdelivr.net**: GSAP 3.15.0 (con ScrollTrigger y SplitText) y Lenis 1.3.27.

Si la red de destino no permite esos dominios, hay que alojar esos archivos en el propio servidor, cambiar sus URL en todas las páginas y quitarlos de la política de seguridad.

El hash `sha256-…` de la política de seguridad corresponde al pequeño script en línea del `<head>` de cada página. Si se cambia ese script, hay que recalcular el hash.

## Cookies y privacidad

- La web no instala cookies ni analítica.
- El aviso de consentimiento guarda la elección del usuario en `localStorage` (`retail-consent`, 12 meses).
- Cualquier analítica futura debe cargarse solo si `RetailConsent.get().analytics` es verdadero, y hay que actualizar la política de cookies.

## Pendiente de contenido (avisar antes de publicar)

- «PDF» de la cabecera y «Descargar PDF» del pie y del menú de móvil: todavía no llevan enlace (no hacen nada al pulsarlos).
- Vitoria: la línea de marcas de su portada dice «[PLACEHOLDER operadores]», en español y en inglés.
- La política de cookies en inglés es una traducción de la española que no ha revisado el área legal.

## Informe de cumplimiento de seguridad (Política de Seguridad de Aplicaciones v1)

Tipo de entrega: estática (sin backend).

| ID | Estado | Nota |
|---|---|---|
| INFO-01 | Activa | Depende del servidor: ocultar `Server` y `X-Powered-By`. Incluido en los archivos de configuración. |
| INFO-02 | Activa | Las URL del CDN muestran la versión de GSAP (3.15.0) y Lenis (1.3.27); sus archivos sí van minificados. Los archivos propios (`css/`, `js/`, `scroll-kit/`) no van minificados, aunque no contienen versiones. Para cerrarlo: alojar las librerías en el propio servidor sin la versión en la ruta y minificar los archivos propios. Pendiente de prueba dinámica. |
| INFO-05 | Certificado | Revisados los comentarios del HTML: solo notas de maquetación, sin datos sensibles. |
| INFO-06 | Certificado | Sin secretos, claves, tokens ni credenciales en el código. |
| HDR-01 | Activa | `frame-ancestors 'none'` y `X-Frame-Options: DENY` solo funcionan como cabecera. Incluidos en los archivos de configuración. |
| HDR-02 | Certificado | Política de seguridad restrictiva en cada página, sin `unsafe-inline` ni `unsafe-eval`; el único script en línea va autorizado por su hash. Se repite como cabecera en la configuración. |
| HDR-03 | Activa | `X-Content-Type-Options: nosniff`, en los archivos de configuración. |
| HDR-04 | Activa | `Referrer-Policy` y `Permissions-Policy`, en los archivos de configuración. |
| HDR-05 | Activa | Redirección a HTTPS y HSTS, en los archivos de configuración. La política de la página ya incluye `upgrade-insecure-requests`. |
| INFO-03, INFO-04, HDR-06, AUTH, AUTHZ, SESS, INJ | No aplica | Web estática: sin backend, acceso con usuario, sesiones, formularios ni subida de archivos. |

Controles en estado «Activa»: INFO-01, HDR-01, HDR-03, HDR-04 y HDR-05 quedan cerrados al aplicar la configuración del servidor de `configuracion-servidor/`. INFO-02 necesita alojar las librerías en el propio servidor (ver «Dependencias externas»).

Controles marcados [runtime] (INFO-02): pendientes de prueba dinámica antes de pasar a producción.

## Actualizaciones

Cada actualización se entregará con esta misma estructura: basta con sustituir el contenido de `web/` y repetir el paso 2.
