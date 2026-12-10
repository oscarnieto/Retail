"""Genera politica-de-cookies.html (adaptada de la web Visión, con la imagen de
Retail High Street). Toma el pie de index.html y la cabecera de madrid.html,
así que hay que regenerarla si cambian.

uso (desde la raíz): python3 -I .claude/herramientas/generar_legal.py
"""
import os
import re

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
index = open(os.path.join(RAIZ, "index.html"), encoding="utf-8").read()
madrid = open(os.path.join(RAIZ, "madrid.html"), encoding="utf-8").read()

ver_css = re.search(r"estilos\.css\?v=(\d+)", index).group(1)
ver_js = re.search(r"main\.js\?v=(\d+)", index).group(1)
cabecera = re.search(r'  <header class="cabecera cabecera--tinta[^"]*"[^>]*>.*?</header>', madrid, re.S).group(0)
# Sin la entrada de la cabecera de las ciudades (es solo para sus portadas)
cabecera = re.sub(r'<header ([^>]*?) data-reveal="up" data-distance="[^"]*" data-start="[^"]*">', r'<header \1>', cabecera)
cabecera = cabecera.replace('href="#indice"', 'href="index.html#indice"')
pie = re.search(r"    <!-- Pie \(Figma.*?</footer>", index, re.S).group(0)
pie = pie.replace("Se copia tal cual en las páginas de ciudad", "Copia del de index.html; generado", 1)

pagina = f"""<!doctype html>
<html lang="es" data-sk-no-smooth>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://cdn.jsdelivr.net 'sha256-CwWbBf7jQqvh/bJnN8zix/pIAcILUmqMV5j4DXi/Lmo='; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <meta name="description" content="Política de cookies de la web Retail High Street de Savills.">
  <title>Política de cookies · Retail High Street · Savills</title>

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
<body class="legal">

{cabecera}

  <main id="top">
    <section class="legal__cabecera">
      <a class="legal__volver" href="index.html">← Volver a Retail High Street</a>
      <h1 class="legal__titulo">Política de <em>cookies</em></h1>
      <p class="legal__fecha">Última actualización: 9 de diciembre de 2026</p>
    </section>
  </main>

  <!-- E24: el pie sube por encima del texto de la política, como en el resto de páginas -->
  <div class="pila" data-stack data-shade="0.5">

    <section class="legal__cuerpo">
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

{pie}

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
open(os.path.join(RAIZ, "politica-de-cookies.html"), "w", encoding="utf-8").write(pagina)
print("politica-de-cookies.html")
