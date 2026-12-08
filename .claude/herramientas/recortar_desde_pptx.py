"""Recorta los originales del PowerPoint con el encuadre que tienen en Figma
y los exporta a 2x del marco (sin ampliar) en AVIF (60) + JPEG (78).

Para ciudades cuyas fotos en Figma son miniaturas (Barcelona: ~512 px):
los originales están en Assets/imgs/<ciudad>/NN-*.{png,jpg} (extraídos del
PowerPoint) y el encuadre de cada marco de Figma en datos/<ciudad>-encuadres.json
(tamaño del marco, rectángulo de la imagen dentro y tamaño de la imagen de Figma;
"centrado": true para centrar).

uso (desde la raíz):
  python3 -I .claude/herramientas/recortar_desde_pptx.py \
    .claude/herramientas/datos/barcelona-encuadres.json \
    Assets/imgs/barcelona img/barcelona /tmp/recortes
"""
import glob
import json
import os
import re
import subprocess
import sys

enc = json.load(open(sys.argv[1]))
orig, web, tmp = sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(tmp, exist_ok=True)


def dims(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
    w = int(re.search(r"pixelWidth: (\d+)", out).group(1))
    h = int(re.search(r"pixelHeight: (\d+)", out).group(1))
    return w, h


def par(v):
    v = int(v)
    return v - (v % 2)


for n in sorted(enc):
    e = enc[n]
    src = glob.glob(os.path.join(orig, f"{n}-*"))
    src = [s for s in src if "-logo" not in s][0]
    IW, IH = dims(src)
    fw, fh = e["fw"], e["fh"]
    asp = fw / fh
    if e.get("centrado"):
        cu, cv, cw, ch = 0.5, 0.5, 1.0, 1.0
    else:
        s = max(e["w"] / e["iw"], e["h"] / e["ih"])          # FILL de Figma
        ox, oy = (e["w"] - e["iw"] * s) / 2, (e["h"] - e["ih"] * s) / 2
        cu = (-e["x"] + fw / 2 - ox) / (s * e["iw"])         # centro del marco, en fracción de la imagen
        cv = (-e["y"] + fh / 2 - oy) / (s * e["ih"])
        cw = min(1.0, fw / (s * e["iw"]))                    # parte visible en Figma
        ch = min(1.0, fh / (s * e["ih"]))
    # Recorte con la proporción del marco, lo mayor posible dentro de lo visible en Figma
    CH = ch * IH
    CW = CH * asp
    if CW > cw * IW:
        CW = cw * IW
        CH = CW / asp
    CX = min(max(cu * IW - CW / 2, 0), IW - CW)
    CY = min(max(cv * IH - CH / 2, 0), IH - CH)
    CWi, CHi = int(round(CW)), int(round(CH))
    recorte = os.path.join(tmp, f"{n}-recorte.png")
    subprocess.run(["sips", "-c", str(CHi), str(CWi), "--cropOffset", str(int(round(CY))), str(int(round(CX))),
                    src, "-s", "format", "png", "--out", recorte], capture_output=True, check=True)
    # Tamaño final: 2x del marco, sin ampliar el original; ancho y alto pares
    W = min(2 * fw, CWi)
    W = par(W)
    H = par(round(W / asp))
    final = os.path.join(tmp, f"{n}-final.png")
    subprocess.run(["sips", "-z", str(H), str(W), recorte, "--out", final], capture_output=True, check=True)
    subprocess.run(["sips", "-s", "format", "avif", "-s", "formatOptions", "60", final, "--out", os.path.join(web, f"{n}.avif")], capture_output=True, check=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "78", final, "--out", os.path.join(web, f"{n}.jpg")], capture_output=True, check=True)
    print(f"{n}: original {IW}x{IH} → recorte {CWi}x{CHi} @({int(CX)},{int(CY)}) → web {W}x{H}" + ("  (centrado)" if e.get("centrado") else ""))
