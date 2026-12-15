#!/usr/bin/env python3
"""Prepara las fotos de portada en todos sus tamaños, optimizadas para que pesen
poco y se vean nítidas (pedido expresamente, 14-12-2026).

Ciudad:  python3 -I .claude/herramientas/preparar_portada.py <slug> [fuente]
  Escribe en img/<slug>/:
    hero.avif / .jpg        2880 × 1530  pantallas retina          AVIF q45 · JPEG q70
    hero-1920.avif / .jpg   1920 × 1020  monitores de 1920 px      AVIF q55 · JPEG q72
    hero-1440.avif / .jpg   1440 × 766   pantallas de 1440 y tablets AVIF q55 · JPEG q72
    hero-movil.avif / .jpg  1152 × 1530  móvil en vertical: recorte central
                                          a toda la altura          AVIF q50 · JPEG q72
  Después, regenerar la ciudad con generar_ciudad.py.

Home:    python3 -I .claude/herramientas/preparar_portada.py portada [fuente] [fuente-movil]
  Con la proporción de la fuente (el recorte de Figma de la foto, ampliado ×4
  con superresolucion.swift) escribe en img/:
    portada.avif / .jpg        2880 de ancho                     AVIF q45 · JPEG q70
    portada-1920.avif / .jpg   1920 de ancho                     AVIF q55 · JPEG q72
    portada-1440.avif / .jpg   1440 de ancho                     AVIF q55 · JPEG q72
    portada-movil.avif / .jpg  sin fuente-movil, recorte central de 3:4 a toda
                               la altura; con ella, esa foto a 1200 de ancho
                                                                 AVIF q50 · JPEG q72
  Si la fuente es más pequeña, no se amplía. Después, ajustar width/height y el
  srcset de la portada en index.html si cambian las medidas.

La fuente es el recorte de Figma a 2x («city-img» del frame hero-<ciudad>, 2880 ×
1530) o, si no lo hay, la portadilla de la ciudad en el PowerPoint (con otra
proporción se recorta al centro; si mide menos de 2880, no se amplía). Se guarda en Assets/imgs/ (hero-fuente.* de la ciudad o portada-fuente.*)
para poder rehacer las versiones sin volver a comprimir lo ya comprimido. Sin
fuente, se usa la guardada; si no la hay, la versión grande actual, que se guarda
como fuente.

En móvil la foto llena una caja vertical (object-fit: cover) y solo se ve su
franja central: por eso lleva un recorte propio, que pesa menos que la foto
entera y tiene el doble de resolución donde se ve.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def sips(*args):
    subprocess.run(["sips", *args], check=True, capture_output=True)


def medidas(ruta):
    salida = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", ruta],
                            capture_output=True, text=True, check=True).stdout
    return (int(re.search(r"pixelWidth: (\d+)", salida).group(1)),
            int(re.search(r"pixelHeight: (\d+)", salida).group(1)))


def codifica(png, destino, q_avif, q_jpg):
    """Escribe destino.avif y destino.jpg desde un PNG (medidas pares: con
    medidas impares sips genera AVIF que se ven en blanco)."""
    ancho, alto = medidas(png)
    assert ancho % 2 == 0 and alto % 2 == 0, f"medidas impares en {destino}: {ancho} × {alto}"
    sips("-s", "format", "avif", "-s", "formatOptions", str(q_avif), png, "--out", destino + ".avif")
    sips("-s", "format", "jpeg", "-s", "formatOptions", str(q_jpg), png, "--out", destino + ".jpg")
    for ext in (".avif", ".jpg"):
        print(f"  {os.path.relpath(destino + ext, RAIZ):34} {ancho} × {alto}  {os.path.getsize(destino + ext) // 1024} KB")


def fuente_de(guardada_sin_ext, actual, dada):
    """Devuelve la ruta de la fuente y, si hace falta, la guarda en Assets."""
    os.makedirs(os.path.dirname(guardada_sin_ext), exist_ok=True)
    if dada and os.path.splitext(dada)[0] == guardada_sin_ext:
        return dada  # ya es la fuente guardada
    if dada:
        ext = os.path.splitext(dada)[1].lower()
        for viejo in (".jpg", ".jpeg", ".png"):
            if os.path.exists(guardada_sin_ext + viejo):
                os.remove(guardada_sin_ext + viejo)
        shutil.copy2(dada, guardada_sin_ext + ext)
        return guardada_sin_ext + ext
    for ext in (".png", ".jpg", ".jpeg"):
        if os.path.exists(guardada_sin_ext + ext):
            return guardada_sin_ext + ext
    if not os.path.exists(actual):
        sys.exit(f"No hay fuente: pasa la foto como segundo argumento ({actual} no existe).")
    shutil.copy2(actual, guardada_sin_ext + ".jpg")
    return guardada_sin_ext + ".jpg"


def main():
    if len(sys.argv) not in (2, 3, 4) or (len(sys.argv) == 4 and sys.argv[1] != "portada"):
        sys.exit(__doc__)
    slug = sys.argv[1]
    dada = os.path.abspath(sys.argv[2]) if len(sys.argv) >= 3 else None
    dada_movil = os.path.abspath(sys.argv[3]) if len(sys.argv) == 4 else None
    tmp = tempfile.mkdtemp()
    try:
        if slug == "portada":
            fuente = fuente_de(os.path.join(RAIZ, "Assets", "imgs", "portada-fuente"),
                               os.path.join(RAIZ, "img", "portada.jpg"), dada)
            print(f"Fuente: {os.path.relpath(fuente, RAIZ)}")
            png = os.path.join(tmp, "fuente.png")
            sips("-s", "format", "png", fuente, "--out", png)
            ancho, alto = medidas(png)
            par = lambda v: int(v) - int(v) % 2
            prop = ancho / alto
            tw = par(min(2880, ancho))
            th = par(round(tw / prop))
            base = os.path.join(tmp, "base.png")
            sips("-z", str(th), str(tw), png, "--out", base)
            codifica(base, os.path.join(RAIZ, "img", "portada"), 45, 70)
            for objetivo in (1920, 1440):
                w = par(min(objetivo, tw))
                h = par(round(w / prop))
                version = os.path.join(tmp, f"{objetivo}.png")
                sips("-z", str(h), str(w), base, "--out", version)
                codifica(version, os.path.join(RAIZ, "img", f"portada-{objetivo}"), 55, 72)
            movil = os.path.join(tmp, "movil.png")
            fuente_movil = os.path.join(RAIZ, "Assets", "imgs", "portada-movil-fuente.png")
            if dada_movil:
                shutil.copy2(dada_movil, fuente_movil) if dada_movil.endswith(".png") else sips("-s", "format", "png", dada_movil, "--out", fuente_movil)
            if os.path.exists(fuente_movil):
                print(f"Fuente de móvil: {os.path.relpath(fuente_movil, RAIZ)}")
                mw, mh = medidas(fuente_movil)
                w = par(min(1200, mw))
                sips("-z", str(par(round(w * mh / mw))), str(w), fuente_movil, "--out", movil)
            else:
                recorte = par(th * 0.75)
                sips("-c", str(th), str(recorte), "--cropOffset", "0", str((tw - recorte) // 2), base, "--out", movil)
            codifica(movil, os.path.join(RAIZ, "img", "portada-movil"), 50, 72)
            return

        carpeta = os.path.join(RAIZ, "img", slug)
        os.makedirs(carpeta, exist_ok=True)
        fuente = fuente_de(os.path.join(RAIZ, "Assets", "imgs", slug, "hero-fuente"),
                           os.path.join(carpeta, "hero.jpg"), dada)
        print(f"Fuente: {os.path.relpath(fuente, RAIZ)}")
        # Recorte central a la proporción del marco de Figma (2880 × 1530) si la
        # fuente tiene otra (p. ej. las portadillas del PowerPoint, en 16:9) y,
        # si es más pequeña que 2880, sin ampliar: cada versión mide como mucho
        # lo que la fuente (generar_ciudad.py lee las medidas reales).
        prop = 2880 / 1530
        png = os.path.join(tmp, "fuente.png")
        sips("-s", "format", "png", fuente, "--out", png)
        ancho, alto = medidas(png)
        if abs(ancho / alto - prop) > 0.003:
            cw, ch = (round(alto * prop), alto) if ancho / alto > prop else (ancho, round(ancho / prop))
            sips("-c", str(ch), str(cw), "--cropOffset", str((alto - ch) // 2), str((ancho - cw) // 2), png, "--out", png)
            ancho, alto = cw, ch
        par = lambda v: int(v) - int(v) % 2
        tw = par(min(2880, ancho))
        th = par(round(tw / prop))
        base = os.path.join(tmp, "base.png")
        sips("-z", str(th), str(tw), png, "--out", base)
        codifica(base, os.path.join(carpeta, "hero"), 45, 70)
        for objetivo in (1920, 1440):
            w = par(min(objetivo, tw))
            h = par(round(w / prop))
            version = os.path.join(tmp, f"{objetivo}.png")
            sips("-z", str(h), str(w), base, "--out", version)
            codifica(version, os.path.join(carpeta, f"hero-{objetivo}"), 55, 72)
        movil = os.path.join(tmp, "movil.png")
        mw = par(round(th * 1152 / 1530))
        sips("-c", str(th), str(mw), "--cropOffset", "0", str((tw - mw) // 2), base, "--out", movil)
        codifica(movil, os.path.join(carpeta, "hero-movil"), 50, 72)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
