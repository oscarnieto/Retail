"""Genera politica-de-cookies.html (adaptada de la web Visión, con la imagen de
Retail High Street). Toma la cabecera y el pie de index.html, así que hay que
regenerarla si cambian.

Con --en escribe la versión en inglés, en/cookie-policy.html (traducción de la
española), con la cabecera y el pie de en/index.html.

uso (desde la raíz): python3 -I .claude/herramientas/generar_legal.py [--en]
"""
import os
import re
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EN = "--en" in sys.argv[1:]
P = "../" if EN else ""
index = open(os.path.join(RAIZ, "en" if EN else "", "index.html"), encoding="utf-8").read()

ver_css = re.search(r"estilos\.css\?v=(\d+)", index).group(1)
ver_js = re.search(r"main\.js\?v=(\d+)", index).group(1)
cabecera = re.search(r'  <header class="cabecera"[^>]*>.*?</header>', index, re.S).group(0)
# Sin la entrada de la cabecera (es solo para las portadas); ninguna ciudad
# marcada y el logo lleva a la portada
cabecera = re.sub(r'<header ([^>]*?) data-reveal="up" data-distance="[^"]*" data-start="[^"]*">', r'<header \1>', cabecera)
cabecera = cabecera.replace(
    f'<a class="cabecera__logo" href="#top"><img src="{P}img/logo-savills.svg" alt="Savills"',
    f'<a class="cabecera__logo" href="index.html"><img src="{P}img/logo-savills.svg" alt="Savills · {"back to home" if EN else "volver a la portada"}"')
assert 'href="index.html"><img' in cabecera
# Idioma: la política en el otro idioma
idioma = (('href="../index.html" hreflang="es"', 'href="../politica-de-cookies.html" hreflang="es"') if EN else
          ('href="en/index.html" hreflang="en"', 'href="en/cookie-policy.html" hreflang="en"'))
assert idioma[0] in cabecera
cabecera = cabecera.replace(*idioma)
pie = re.search(r"    <!-- Pie \(Figma.*?</footer>", index, re.S).group(0)
pie = pie.replace("Se copia tal cual en las páginas de ciudad", "Copia del de index.html; generado", 1)

CUERPO_ES = """    <section class="legal__cuerpo">
      <div class="legal__texto">
        <h2>¿Qué son las cookies?</h2>
        <p>Las cookies son pequeños archivos que un sitio web guarda en el navegador del usuario para recordar información sobre su visita. Junto a ellas existen tecnologías similares, como el almacenamiento local del navegador. La normativa europea (Directiva 2002/58/CE sobre privacidad y comunicaciones electrónicas y Reglamento (UE) 2016/679, RGPD) y, en España, el artículo 22.2 de la Ley 34/2002 (LSSI) exigen informar de su uso y pedir el consentimiento para las que no son estrictamente necesarias.</p>

        <h2>Cookies que utiliza esta web</h2>
        <p>Esta web <strong>no instala cookies propias ni de terceros</strong> con fines analíticos, publicitarios o de seguimiento.</p>
        <p>Únicamente guarda en el almacenamiento local de tu navegador tu elección sobre las cookies, para no volver a preguntarte en cada visita. Es un almacenamiento técnico, necesario para cumplir con tu decisión, y por eso no requiere consentimiento.</p>
        <div class="legal__tabla" role="region" aria-label="Almacenamiento utilizado" tabindex="0">
          <table>
            <thead>
              <tr><th scope="col">Nombre</th><th scope="col">Tipo</th><th scope="col">Titular</th><th scope="col">Finalidad</th><th scope="col">Duración</th></tr>
            </thead>
            <tbody>
              <tr><td>retail-consent</td><td>Almacenamiento local (técnico)</td><td>Propio</td><td>Recordar tu elección sobre las cookies</td><td>12 meses</td></tr>
            </tbody>
          </table>
        </div>
        <p>Si en el futuro se incorporan cookies de analítica u otras no necesarias, se actualizará esta política y solo se activarán si das tu consentimiento a través del aviso de cookies.</p>

        <h2>Servicios de terceros</h2>
        <p>Para mostrar la web, tu navegador descarga recursos de los siguientes proveedores. No instalan cookies, pero, como en cualquier conexión a internet, reciben técnicamente tu dirección IP para poder enviarte el contenido:</p>
        <ul>
          <li><strong>Google Fonts</strong> (Google Ireland Limited): tipografías de la web. <a href="https://policies.google.com/privacy?hl=es" target="_blank" rel="noopener noreferrer">Política de privacidad de Google</a>.</li>
          <li><strong>jsDelivr</strong>: red de distribución de las librerías de animación de la web. <a href="https://www.jsdelivr.com/terms/privacy-policy-jsdelivr-net" target="_blank" rel="noopener noreferrer">Política de privacidad de jsDelivr</a>.</li>
        </ul>

        <h2>Cómo gestionar tu consentimiento</h2>
        <p>Puedes aceptar, rechazar o cambiar tu elección en cualquier momento desde el botón «Configurar cookies», disponible aquí y en el pie de todas las páginas.</p>
        <p><button type="button" class="legal__boton" data-cookie-settings>Configurar cookies</button></p>
        <p>También puedes bloquear o eliminar las cookies y el almacenamiento local desde la configuración de tu navegador:</p>
        <ul>
          <li><a href="https://support.google.com/chrome/answer/95647?hl=es" target="_blank" rel="noopener noreferrer">Google Chrome</a></li>
          <li><a href="https://support.mozilla.org/es/kb/Borrar%20cookies" target="_blank" rel="noopener noreferrer">Mozilla Firefox</a></li>
          <li><a href="https://support.apple.com/es-es/guide/safari/sfri11471/mac" target="_blank" rel="noopener noreferrer">Safari</a></li>
          <li><a href="https://support.microsoft.com/es-es/microsoft-edge/eliminar-las-cookies-en-microsoft-edge-63947406-40ac-c3b8-57b9-2a946a29ae09" target="_blank" rel="noopener noreferrer">Microsoft Edge</a></li>
        </ul>

        <h2>Responsable y más información</h2>
        <p>El responsable de esta web es Savills. Para conocer quién trata tus datos, con qué finalidad y cómo ejercer tus derechos de acceso, rectificación, supresión, oposición, limitación y portabilidad, consulta la <a href="https://www.savills.es/footer/proteccion-de-datos-y-cookies.aspx" target="_blank" rel="noopener noreferrer">política de protección de datos y cookies de Savills</a>.</p>
      </div>
    </section>
"""
CUERPO_EN = """    <section class="legal__cuerpo">
      <div class="legal__texto">
        <h2>What are cookies?</h2>
        <p>Cookies are small files that a website stores in the user’s browser to remember information about their visit. There are also similar technologies, such as the browser’s local storage. European legislation (Directive 2002/58/EC on privacy and electronic communications and Regulation (EU) 2016/679, the GDPR) and, in Spain, article 22.2 of Law 34/2002 (LSSI) require websites to report their use and to ask for consent for those that are not strictly necessary.</p>

        <h2>Cookies used by this website</h2>
        <p>This website <strong>does not install its own or third-party cookies</strong> for analytics, advertising or tracking purposes.</p>
        <p>It only stores your cookie choice in your browser’s local storage, so that you are not asked again on every visit. This is technical storage, needed to respect your decision, and therefore does not require consent.</p>
        <div class="legal__tabla" role="region" aria-label="Storage used" tabindex="0">
          <table>
            <thead>
              <tr><th scope="col">Name</th><th scope="col">Type</th><th scope="col">Owner</th><th scope="col">Purpose</th><th scope="col">Duration</th></tr>
            </thead>
            <tbody>
              <tr><td>retail-consent</td><td>Local storage (technical)</td><td>First party</td><td>Remember your cookie choice</td><td>12 months</td></tr>
            </tbody>
          </table>
        </div>
        <p>If analytics or other non-essential cookies are added in the future, this policy will be updated and they will only be activated if you give your consent through the cookie notice.</p>

        <h2>Third-party services</h2>
        <p>To display the website, your browser downloads resources from the following providers. They do not install cookies but, as with any internet connection, they technically receive your IP address in order to send you the content:</p>
        <ul>
          <li><strong>Google Fonts</strong> (Google Ireland Limited): the website’s fonts. <a href="https://policies.google.com/privacy?hl=en" target="_blank" rel="noopener noreferrer">Google privacy policy</a>.</li>
          <li><strong>jsDelivr</strong>: content delivery network for the website’s animation libraries. <a href="https://www.jsdelivr.com/terms/privacy-policy-jsdelivr-net" target="_blank" rel="noopener noreferrer">jsDelivr privacy policy</a>.</li>
        </ul>

        <h2>How to manage your consent</h2>
        <p>You can accept, reject or change your choice at any time with the “Cookie settings” button, available here and in the footer of every page.</p>
        <p><button type="button" class="legal__boton" data-cookie-settings>Cookie settings</button></p>
        <p>You can also block or delete cookies and local storage in your browser settings:</p>
        <ul>
          <li><a href="https://support.google.com/chrome/answer/95647?hl=en" target="_blank" rel="noopener noreferrer">Google Chrome</a></li>
          <li><a href="https://support.mozilla.org/en-US/kb/clear-cookies-and-site-data-firefox" target="_blank" rel="noopener noreferrer">Mozilla Firefox</a></li>
          <li><a href="https://support.apple.com/en-gb/guide/safari/sfri11471/mac" target="_blank" rel="noopener noreferrer">Safari</a></li>
          <li><a href="https://support.microsoft.com/en-gb/microsoft-edge/delete-cookies-in-microsoft-edge-63947406-40ac-c3b8-57b9-2a946a29ae09" target="_blank" rel="noopener noreferrer">Microsoft Edge</a></li>
        </ul>

        <h2>Data controller and further information</h2>
        <p>This website is operated by Savills. To find out who processes your data, for what purpose and how to exercise your rights of access, rectification, erasure, objection, restriction and portability, see the <a href="https://www.savills.es/footer/proteccion-de-datos-y-cookies.aspx" target="_blank" rel="noopener noreferrer">Savills data protection and cookie policy</a> (in Spanish).</p>
      </div>
    </section>
"""
T = ({"lang": "en", "descripcion": "Cookie policy of the Savills Retail High Street website.", "titulo": "Cookie policy",
      "volver": "← Back to Retail High Street", "h1": "Cookie <em>policy</em>", "fecha": "Last updated: 15 December 2026",
      "cuerpo": CUERPO_EN, "salida": os.path.join("en", "cookie-policy.html")}
     if EN else
     {"lang": "es", "descripcion": "Política de cookies de la web Retail High Street de Savills.", "titulo": "Política de cookies",
      "volver": "← Volver a Retail High Street", "h1": "Política de <em>cookies</em>", "fecha": "Última actualización: 9 de diciembre de 2026",
      "cuerpo": CUERPO_ES, "salida": "politica-de-cookies.html"})
cuerpo = T["cuerpo"]

pagina = f"""<!doctype html>
<html lang="{T['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://cdn.jsdelivr.net 'sha256-CwWbBf7jQqvh/bJnN8zix/pIAcILUmqMV5j4DXi/Lmo='; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <meta name="description" content="{T['descripcion']}">
  <title>{T['titulo']} · Retail High Street · Savills</title>
  <link rel="alternate" hreflang="es" href="https://oscarnieto.github.io/Retail/politica-de-cookies.html">
  <link rel="alternate" hreflang="en" href="https://oscarnieto.github.io/Retail/en/cookie-policy.html">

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
<body class="legal">

{cabecera}

  <main id="top">
    <section class="legal__cabecera">
      <a class="legal__volver" href="index.html">{T['volver']}</a>
      <h1 class="legal__titulo">{T['h1']}</h1>
      <p class="legal__fecha">{T['fecha']}</p>
    </section>
  </main>

  <div class="pila">

{cuerpo}
{pie}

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
open(os.path.join(RAIZ, T["salida"]), "w", encoding="utf-8").write(pagina)
print(T["salida"])
