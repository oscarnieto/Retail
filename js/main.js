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

/* ---------- Índice: negrita letra a letra al pasar el ratón ----------
   Divide el nombre de cada ciudad enlazada en letras con su orden (--i) para
   que estilos.css las pase a negrita de izquierda a derecha (pedido
   expresamente). Los lectores de pantalla leen el nombre entero (.oculto). */
(function () {
  Array.prototype.forEach.call(document.querySelectorAll('a.fila .fila__ciudad'), function (ciudad) {
    var texto = ciudad.textContent;
    var lector = document.createElement('span');
    lector.className = 'oculto';
    lector.textContent = texto;
    var letras = document.createElement('span');
    letras.className = 'fila__letras';
    letras.setAttribute('aria-hidden', 'true');
    Array.prototype.forEach.call(Array.from(texto), function (letra, i) {
      var s = document.createElement('span');
      s.textContent = letra;
      s.style.setProperty('--i', i);
      letras.appendChild(s);
    });
    ciudad.textContent = '';
    ciudad.appendChild(lector);
    ciudad.appendChild(letras);
  });
})();
