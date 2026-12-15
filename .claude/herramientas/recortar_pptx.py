"""Recorta una foto de una diapositiva del PowerPoint al marco de la web.

Toma la imagen original del .pptx (la que tiene ese md5 en esa diapositiva),
le aplica el recorte que tiene en la diapositiva (srcRect), la recorta al
centro con la proporción del marco y la exporta a 2x del marco, sin ampliar,
en AVIF (60) + JPEG (78), con ancho y alto pares.

uso (desde la raíz):
  python3 -I .claude/herramientas/recortar_pptx.py <pptx> <diapositiva> <md5> \
      <ancho_marco> <alto_marco> <salida sin extensión> [foco_x foco_y]

  md5: los 10 primeros caracteres del md5 del archivo de imagen del pptx.
  foco_x, foco_y (0-1, opcionales): centro del recorte dentro de la parte
  visible en la diapositiva (por defecto 0.5 0.5).

Ejemplo:
  python3 -I .claude/herramientas/recortar_pptx.py Assets/operaciones-todas-v3.pptx \
      11 3ee53bd5e4 592 680 img/madrid/10
"""
import hashlib
import os
import posixpath
import re
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
REMB = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"


def dims(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
    return int(re.search(r"pixelWidth: (\d+)", out).group(1)), int(re.search(r"pixelHeight: (\d+)", out).group(1))


def par(v):
    v = int(v)
    return v - (v % 2)


pptx, diapo, md5, fw, fh, salida = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
fx, fy = (float(sys.argv[7]), float(sys.argv[8])) if len(sys.argv) > 8 else (0.5, 0.5)

z = zipfile.ZipFile(pptx)
pres = ET.fromstring(z.read("ppt/presentation.xml"))
prels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))}
ruta = "ppt/" + prels[pres.find("p:sldIdLst", NS)[diapo - 1].get(RID)]
rels = {r.get("Id"): posixpath.normpath(posixpath.join(posixpath.dirname(ruta), r.get("Target")))
        for r in ET.fromstring(z.read(posixpath.join(posixpath.dirname(ruta), "_rels", posixpath.basename(ruta) + ".rels")))}
x = ET.fromstring(z.read(ruta))
for pic in x.iter("{%s}pic" % NS["p"]):
    bl = pic.find(".//a:blip", NS)
    if bl is None or bl.get(REMB) not in rels:
        continue
    medio = rels[bl.get(REMB)]
    datos = z.read(medio)
    if hashlib.md5(datos).hexdigest().startswith(md5):
        src = pic.find(".//a:srcRect", NS)
        src = {k: int(v) / 100000 for k, v in (src.attrib.items() if src is not None else [])}
        break
else:
    sys.exit(f"no hay imagen {md5} en la diapositiva {diapo}")

tmp = tempfile.mkdtemp()
orig = os.path.join(tmp, "original" + os.path.splitext(medio)[1])
open(orig, "wb").write(datos)
IW, IH = dims(orig)
# Parte visible en la diapositiva (srcRect; los valores negativos son relleno)
x0 = max(0.0, src.get("l", 0)) * IW
x1 = IW - max(0.0, src.get("r", 0)) * IW
y0 = max(0.0, src.get("t", 0)) * IH
y1 = IH - max(0.0, src.get("b", 0)) * IH
VW, VH = x1 - x0, y1 - y0
asp = fw / fh
CW, CH = (VW, VW / asp) if VW / VH < asp else (VH * asp, VH)
CX = min(max(x0 + fx * VW - CW / 2, x0), x1 - CW)
CY = min(max(y0 + fy * VH - CH / 2, y0), y1 - CH)
rec = os.path.join(tmp, "recorte.png")
subprocess.run(["sips", "-c", str(int(CH)), str(int(CW)), "--cropOffset", str(int(CY)), str(int(CX)),
                orig, "-s", "format", "png", "--out", rec], capture_output=True, check=True)
W = par(min(2 * fw, int(CW)))
H = par(round(W / asp))
fin = os.path.join(tmp, "final.png")
subprocess.run(["sips", "-z", str(H), str(W), rec, "--out", fin], capture_output=True, check=True)
os.makedirs(os.path.dirname(salida) or ".", exist_ok=True)
subprocess.run(["sips", "-s", "format", "avif", "-s", "formatOptions", "60", fin, "--out", salida + ".avif"], capture_output=True, check=True)
subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "78", fin, "--out", salida + ".jpg"], capture_output=True, check=True)
print(f"{salida}: {os.path.basename(medio)} {IW}x{IH}, visible {int(VW)}x{int(VH)} → recorte {int(CW)}x{int(CH)} → {W}x{H}")
