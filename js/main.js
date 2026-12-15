// Código propio del proyecto Retail (lo que no cubre ScrollKit).

/* ---------- Pie: foco de luz que sigue al ratón sobre «IBERIA RETAIL HIGH STREET» ----------
   Mismo efecto que el lema del pie de Residential V2 (pedido expresamente): un
   degradado radial recortado al texto que sigue al ratón con suavidad y vuelve
   al centro al salir. Aquí la frase entra letra a letra (E10, ScrollKit la divide
   con SplitText), así que el degradado va en cada letra (.pie__letra) con su
   centro (--x, --y) calculado respecto a esa letra. Si la frase no está dividida
   (movimiento reducido), se aplica a la frase entera. */
(function () {
  var marca = document.querySelector('.pie__marca[data-foco]');
  if (!marca) return;
  var pie = marca.closest('footer');
  var x = null, y = null, destinoX = 0, destinoY = 0, animando = false;

  var letras = function () {
    var hojas = Array.prototype.filter.call(marca.querySelectorAll('div'), function (d) {
      return !d.querySelector('div') && d.textContent.trim() !== '';
    });
    return hojas.length ? hojas : [marca];
  };

  var pintar = function () {
    if (x === null) return;
    var r = marca.getBoundingClientRect();
    var ls = letras();
    // Si ya está dividida en letras, la frase entera no lleva degradado (se pintaría dos veces)
    if (ls[0] !== marca) marca.classList.remove('pie__letra');
    ls.forEach(function (l) {
      var lr = l.getBoundingClientRect();
      l.classList.add('pie__letra');
      l.style.setProperty('--x', (r.left + x - lr.left).toFixed(1) + 'px');
      l.style.setProperty('--y', (r.top + y - lr.top).toFixed(1) + 'px');
    });
  };

  var mover = function () {
    x += (destinoX - x) * 0.1;
    y += (destinoY - y) * 0.1;
    pintar();
    if (Math.abs(destinoX - x) > 0.5 || Math.abs(destinoY - y) > 0.5) requestAnimationFrame(mover);
    else animando = false;
  };

  var apuntar = function (px, py) {
    var r = marca.getBoundingClientRect();
    if (x === null) { x = r.width / 2; y = r.height / 2; }
    destinoX = px === null ? r.width / 2 : px - r.left;
    destinoY = py === null ? r.height / 2 : py - r.top;
    if (!animando) { animando = true; requestAnimationFrame(mover); }
  };

  // Al cargar, el foco queda en el centro de la frase (como en Residential V2)
  var centrar = function () {
    var r = marca.getBoundingClientRect();
    x = destinoX = r.width / 2;
    y = destinoY = r.height / 2;
    pintar();
  };

  if (window.matchMedia('(hover: hover)').matches) {
    pie.addEventListener('mousemove', function (e) { apuntar(e.clientX, e.clientY); });
    pie.addEventListener('mouseleave', function () { apuntar(null, null); });
  }

  // ScrollKit vuelve a dividir la frase al cargar las fuentes o cambiar el tamaño:
  // se repinta cuando cambian las letras y mientras se mueven (entrada E10, E24)
  var pendiente = false;
  var repintar = function () {
    if (pendiente) return;
    pendiente = true;
    requestAnimationFrame(function () { pendiente = false; pintar(); });
  };
  new MutationObserver(repintar).observe(marca, { childList: true, subtree: true });
  window.addEventListener('resize', function () { x = null; centrar(); });
  window.addEventListener('scroll', repintar, { passive: true });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(centrar);
  window.addEventListener('load', centrar);
  centrar();
})();

/* ---------- Fondo del rebote al final de la página ----------
   En la mitad de abajo de la página el lienzo toma el color del pie (.al-final
   en <html>, ver estilos.css): al pasarse de scroll al final (rebote de macOS
   e iOS) no asoma el papel bajo el pie. Arriba sigue siendo papel. */
(function () {
  var raiz = document.documentElement;
  var abajo = null;
  var mirar = function () {
    var ahora = window.scrollY > (raiz.scrollHeight - window.innerHeight) / 2;
    if (ahora !== abajo) { abajo = ahora; raiz.classList.toggle('al-final', ahora); }
  };
  window.addEventListener('scroll', mirar, { passive: true });
  window.addEventListener('resize', mirar);
  window.addEventListener('load', mirar);
  mirar();
})();

/* ---------- Cabecera: desplegable de ciudades de cada país ----------
   (pedido expresamente, 14-12-2026) Al pulsar «Ciudad» o la ciudad de la
   página se abre la lista de ciudades de ese país. Se cierra al pulsar otra
   vez, al abrir el otro país, al hacer clic fuera o con Escape (el foco vuelve
   al botón). */
(function () {
  var paises = Array.prototype.slice.call(document.querySelectorAll('[data-pais]'));
  if (!paises.length) return;

  var cerrar = function (pais, devolverFoco) {
    var boton = pais.querySelector('.pais__boton');
    var lista = pais.querySelector('.pais__lista');
    if (boton.getAttribute('aria-expanded') !== 'true') return;
    boton.setAttribute('aria-expanded', 'false');
    lista.hidden = true;
    if (devolverFoco) boton.focus();
  };

  paises.forEach(function (pais) {
    var boton = pais.querySelector('.pais__boton');
    var lista = pais.querySelector('.pais__lista');
    boton.addEventListener('click', function () {
      var abrir = boton.getAttribute('aria-expanded') !== 'true';
      paises.forEach(function (otro) { if (otro !== pais) cerrar(otro, false); });
      boton.setAttribute('aria-expanded', abrir ? 'true' : 'false');
      lista.hidden = !abrir;
    });
  });

  document.addEventListener('click', function (ev) {
    paises.forEach(function (pais) { if (!pais.contains(ev.target)) cerrar(pais, false); });
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    paises.forEach(function (pais) { cerrar(pais, pais.contains(document.activeElement)); });
  });
  // Si el foco sale del país con el tabulador, la lista se cierra
  paises.forEach(function (pais) {
    pais.addEventListener('focusout', function (ev) {
      if (ev.relatedTarget && !pais.contains(ev.relatedTarget)) cerrar(pais, false);
    });
  });
})();

/* ---------- Cabecera: menú de móvil ----------
   (pedido expresamente, 15-12-2026) «Menú» abre y cierra el panel con el PDF,
   el idioma y el selector de ciudades. Se cierra al pulsar otra vez, con clic
   fuera de la cabecera, con Escape (el foco vuelve al botón), al elegir un
   enlace o al pasar a escritorio. Al cerrarse, también se cierran las listas
   de ciudades. */
(function () {
  var cabecera = document.querySelector('.cabecera');
  var boton = cabecera && cabecera.querySelector('.cabecera__menu-boton');
  var menu = cabecera && cabecera.querySelector('.cabecera__menu');
  if (!boton || !menu) return;

  var abierto = function () { return boton.getAttribute('aria-expanded') === 'true'; };
  var poner = function (abrir, devolverFoco) {
    boton.setAttribute('aria-expanded', abrir ? 'true' : 'false');
    cabecera.classList.toggle('cabecera--menu-abierto', abrir);
    if (abrir) return;
    Array.prototype.forEach.call(menu.querySelectorAll('.pais__boton[aria-expanded="true"]'), function (b) {
      b.setAttribute('aria-expanded', 'false');
      var lista = document.getElementById(b.getAttribute('aria-controls'));
      if (lista) lista.hidden = true;
    });
    if (devolverFoco) boton.focus();
  };

  boton.addEventListener('click', function () { poner(!abierto(), false); });
  document.addEventListener('click', function (ev) {
    if (abierto() && !cabecera.contains(ev.target)) poner(false, false);
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && abierto()) poner(false, cabecera.contains(document.activeElement));
  });
  menu.addEventListener('click', function (ev) {
    if (ev.target.closest && ev.target.closest('a[href]')) poner(false, false);
  });
  var escritorio = window.matchMedia('(min-width: 1024px)');
  var alCambiar = function () { if (escritorio.matches && abierto()) poner(false, false); };
  if (escritorio.addEventListener) escritorio.addEventListener('change', alCambiar);
  else if (escritorio.addListener) escritorio.addListener(alCambiar);
})();

/* ---------- Cabecera de la home sobre la portada ----------
   (pedido expresamente, 15-12-2026; solo en index.html, la única página con
   .portada) Mientras la portada está bajo la barra, la cabecera va sin cristal
   y en blanco (.cabecera--sobre-portada); cuando el final de la portada llega
   a la barra, aparece el cristal y los textos vuelven a su color. */
(function () {
  var portada = document.querySelector('.portada');
  var cabecera = document.querySelector('.cabecera');
  if (!portada || !cabecera) return;
  var pendiente = false;
  var comprobar = function () {
    pendiente = false;
    var sobre = portada.getBoundingClientRect().bottom > cabecera.offsetHeight;
    cabecera.classList.toggle('cabecera--sobre-portada', sobre);
  };
  var pedir = function () {
    if (pendiente) return;
    pendiente = true;
    requestAnimationFrame(comprobar);
  };
  comprobar();
  window.addEventListener('scroll', pedir, { passive: true });
  window.addEventListener('resize', pedir);
})();
