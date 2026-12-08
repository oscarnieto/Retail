"""Prepara una ciudad a partir de su exportación de Figma (JSON con
apertura, bloques y fotos): escribe datos/<slug>.json y <slug>-apertura.json
y, si las fotos de Figma son huecos, recorta los originales del PowerPoint
(Assets/imgs/<slug>/NN-*) centrados al tamaño del marco, a 2x sin ampliar,
en img/<slug>/NN.avif (60) + .jpg (78).

uso (desde la raíz):
  python3 -I .claude/herramientas/preparar_ciudad.py export.json slug [NN=archivo ...]

Los emparejamientos operación → foto del PowerPoint se buscan por dirección,
operador y superficie (Assets/imgs/indice.csv); NN=archivo fuerza uno.
"""
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
exp = json.load(open(sys.argv[1], encoding="utf-8"))
slug = sys.argv[2]
forzar = dict(a.split("=", 1) for a in sys.argv[3:])
DATOS = os.path.join(RAIZ, ".claude/herramientas/datos")


def sl(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")


def toks(s):
    return {t for t in sl(s).split("-") if len(t) > 1 or t.isdigit()}


def dims(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
    return int(re.search(r"pixelWidth: (\d+)", out).group(1)), int(re.search(r"pixelHeight: (\d+)", out).group(1))


def par(v):
    v = int(v)
    return v - (v % 2)


# ---------- Apertura ----------
ap = exp["apertura"]
nombre = next(i for i in ap["items"] if i["type"] == "TEXT" and i["fs"].startswith("Regular") and float(i["fs"].split()[-1]) > 100)
marcas = next(i for i in ap["items"] if i["type"] == "TEXT" and i["y"] == 352)
datos_ap = next(i for i in ap["items"] if i["type"] in ("FRAME", "GROUP"))
fondo = next(i for i in ap["items"] if i["type"] == "RECTANGLE" and i["name"].startswith("Fondo"))
apertura = {
    "slug": slug,
    "nombre": nombre["chars"],
    "nombre_px": float(nombre["fs"].split()[-1]),
    "operaciones": datos_ap["textos"][0].strip(),
    "superficie": datos_ap["textos"][2].strip(),
    "marcas": marcas["chars"],
    "figma": ap["id"].replace(":", "-"),
    # En Figma el fondo es un hueco gris y el recorte está pendiente: color sólido
    "fondo": bool(fondo.get("img") and fondo["img"].get("hash")),
}
json.dump(apertura, open(os.path.join(DATOS, f"{slug}-apertura.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(exp["bloques"], open(os.path.join(DATOS, f"{slug}.json"), "w", encoding="utf-8"), ensure_ascii=False)

# ---------- Fotos ----------
idx = [r for r in csv.DictReader(open(os.path.join(RAIZ, "Assets/imgs/indice.csv"), encoding="utf-8"))
       if r["ciudad"] == slug and "portada" not in r["archivo"] and "-logo" not in r["archivo"]]
web = os.path.join(RAIZ, "img", slug)
tmp = tempfile.mkdtemp()
hechas = []
for f in exp["bloques"]:
    fichas = [i for i in f["items"] if i["type"] == "INSTANCE" and i.get("comp", "").startswith("Formato")]
    fotos = [i for i in f["items"] if i["type"] == "FRAME" or (i["type"] == "RECTANGLE" and i["name"].startswith("Foto"))]
    for fo in fotos:
        cx, cy = fo["x"] + fo["w"] / 2, fo["y"] + fo["h"] / 2
        fi = min(fichas, key=lambda k: (k["x"] + k["w"] / 2 - cx) ** 2 + (k["y"] + k["h"] / 2 - cy) ** 2)
        t = fi["t"]
        n = t["Etiqueta"]["chars"].split("·")[1].strip()
        if n in forzar:
            src = os.path.join(RAIZ, "Assets/imgs", forzar[n])
        else:
            ft = toks(t["Dirección"]["chars"]) | toks(t["Operador"]["chars"])
            sup = re.sub(r"\D", "", t["Superficie"]["chars"])
            best, bs = None, -1
            for r in idx:
                sc = len(ft & toks(os.path.basename(r["archivo"]))) * 2 + (3 if sup and sup in re.sub(r"\D", "", r["superficie"]) else 0)
                if sc > bs:
                    bs, best = sc, r
            src = os.path.join(RAIZ, "Assets/imgs", best["archivo"]) if best and bs >= 3 else None
        if not src:
            hechas.append(f"{n}: sin foto (hueco)")
            continue
        os.makedirs(web, exist_ok=True)
        IW, IH = dims(src)
        asp = fo["w"] / fo["h"]
        CW, CH = (IW, IW / asp) if IW / IH < asp else (IH * asp, IH)       # recorte centrado
        CX, CY = (IW - CW) / 2, (IH - CH) / 2
        rec = os.path.join(tmp, f"{n}-r.png")
        subprocess.run(["sips", "-c", str(int(CH)), str(int(CW)), "--cropOffset", str(int(CY)), str(int(CX)),
                        src, "-s", "format", "png", "--out", rec], capture_output=True, check=True)
        W = par(min(2 * fo["w"], int(CW)))
        H = par(round(W / asp))
        fin = os.path.join(tmp, f"{n}-f.png")
        subprocess.run(["sips", "-z", str(H), str(W), rec, "--out", fin], capture_output=True, check=True)
        subprocess.run(["sips", "-s", "format", "avif", "-s", "formatOptions", "60", fin, "--out", os.path.join(web, f"{n}.avif")], capture_output=True, check=True)
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "78", fin, "--out", os.path.join(web, f"{n}.jpg")], capture_output=True, check=True)
        hechas.append(f"{n}: {os.path.basename(src)} {IW}x{IH} → {W}x{H}")
print(slug, "·", apertura["nombre"], apertura["nombre_px"], "·", apertura["operaciones"], "ops ·", apertura["superficie"])
for h in sorted(hechas):
    print("  ", h)
