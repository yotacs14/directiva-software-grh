#!/usr/bin/env python3
"""Aplica a las capturas de los documentos los ajustes de <docs>/_build/capturas.yaml
y las deja legibles en la página.

Criterio (observaciones de la SGMTD, 2026-12; ver references/build-gorehco.md):
- Formularios, modales, barras y listados cortos: una sola imagen ("dividir: no").
- Listados extensos (muchas filas o columnas) o tablas con letra pequeña de
  origen: dos piezas, una debajo de otra.
- Se decide mirando la página a 96 ppi (zoom 100 %), no solo por el ancho.

- ocultar: pixela zonas con datos personales (numeral 6.6). El pixelado se
  hace sobre bloques grandes, así que no se puede revertir.
- recortar: conserva solo una zona de la captura.
- piezas: una captura ancha impresa a 15.5 cm queda con el texto ilegible.
  Si mide más de UMBRAL px de ancho, se corta en piezas verticales de hasta
  ANCHO_PIEZA px (mínimo 2) y cada pieza se guarda como imagen aparte
  (<nombre>_p1.png, <nombre>_p2.png...), que el documento muestra una debajo de
  otra. El corte se hace en la columna más uniforme cerca del punto ideal, para
  no partir texto. "dividir: [x, ...]" fija los cortes a mano (% del ancho);
  "dividir: no" deja la captura entera.

Si la captura tiene original en --originales (carpeta fuera del repositorio),
se procesa siempre desde ese original. Las que llevan "ocultar" o "recortar"
copian ahí su original la primera vez; las demás usan la imagen del
repositorio, que no se modifica. Volver a ejecutar el script da el mismo
resultado.

Al final actualiza en cada documento las referencias a las piezas.

El YAML indica qué documento usa cada carpeta de img/:
  documentos:
    manual-usuario: manual-usuario.md
    pruebas: pruebas/registro-pruebas-1.0.0.md

Uso:
  python3 -I capturas.py docs/<sigla> --originales /ruta/privada/capturas-originales
"""
import argparse
import math
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

BLOQUE = 18          # px del pixelado
UMBRAL = 1500        # px: desde este ancho la captura se divide
ANCHO_PIEZA = 1750   # px: ancho máximo de cada pieza
BUSQUEDA = 0.12      # fracción del ancho en que se busca la columna de corte


def pixelar(im, caja):
    x0, y0, x1, y1 = caja
    zona = im.crop(caja)
    w, h = zona.size
    chica = zona.resize((max(1, w // BLOQUE), max(1, h // BLOQUE)), Image.BILINEAR)
    im.paste(chica.resize((w, h), Image.NEAREST), (x0, y0))


def a_px(im, pct):
    x0, y0, x1, y1 = pct
    W, H = im.size
    return (round(W * x0 / 100), round(H * y0 / 100), round(W * x1 / 100), round(H * y1 / 100))


def cortes_auto(im):
    """Posiciones x de corte en las columnas más uniformes cerca de W*i/k."""
    W = im.width
    k = max(2, math.ceil(W / ANCHO_PIEZA))
    gris = np.asarray(im.convert("L"), dtype=np.float32)
    # cuánto se aparta cada columna de su color más común: 0 = columna lisa
    ruido = np.abs(gris - np.median(gris, axis=0)).mean(axis=0)
    ruido = ruido / (ruido.max() or 1)
    xs = []
    for i in range(1, k):
        ideal = W * i / k
        a = max(int(ideal - W * BUSQUEDA), 1)
        b = min(int(ideal + W * BUSQUEDA), W - 1)
        dist = np.abs(np.arange(a, b) - ideal) / W
        xs.append(int(a + np.argmin(ruido[a:b] + dist)))
    return xs


def procesar(fuente, ajuste):
    im = Image.open(fuente).convert("RGB")
    for zona in ajuste.get("ocultar", []):
        pixelar(im, a_px(im, zona))
    if ajuste.get("recortar"):
        im = im.crop(a_px(im, ajuste["recortar"]))
    return im


def piezas(im, ajuste):
    regla = ajuste.get("dividir")
    if regla is False or regla == "no" or (regla is None and im.width <= UMBRAL):  # YAML lee "no" como False
        return [im]
    xs = [round(im.width * c / 100) for c in regla] if regla else cortes_auto(im)
    xs = [0] + xs + [im.width]
    return [im.crop((xs[i], 0, xs[i + 1], im.height)) for i in range(len(xs) - 1)]


def referencias(md, carpeta):
    """Nombres (sin el sufijo _pN de pieza) de las imágenes de la carpeta usadas en el documento."""
    nombres = []
    for m in re.finditer(rf"\]\((?:\.\./)?img/{carpeta}/([^)/]+)\.png\)", md):
        n = re.sub(r"_p\d+$", "", m.group(1))
        if n not in nombres:
            nombres.append(n)
    return nombres


def reescribir(md, carpeta, nombre, total):
    """Cambia el grupo de referencias a <nombre> por sus piezas (o por la imagen entera)."""
    ref = rf"!\[[^\]]*\]\(((?:\.\./)?img/{carpeta}/){re.escape(nombre)}(?:_p\d+)?\.png\)(?:\{{[^}}]*\}})?"
    patron = re.compile(rf"{ref}(?:\n\n?{ref})*\n")

    def nuevo(m):
        base = m.group(1)
        if total == 1:
            return f"![]({base}{nombre}.png)\n"
        return "\n".join(f"![]({base}{nombre}_p{i}.png)\n" for i in range(1, total + 1))
    return patron.sub(nuevo, md)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sgi", type=Path, help="carpeta docs/<sigla>")
    ap.add_argument("--originales", type=Path, required=True)
    a = ap.parse_args()
    cfg = yaml.safe_load((a.sgi / "_build" / "capturas.yaml").read_text()) or {}
    documentos = cfg.get("documentos") or {}
    if not documentos:
        sys.exit("capturas.yaml no tiene la clave 'documentos' (carpeta de img/ -> documento)")
    for carpeta, doc in documentos.items():
        ruta_md = a.sgi / doc
        md = ruta_md.read_text(encoding="utf-8")
        ajustes = cfg.get(carpeta) or {}
        dir_img = a.sgi / "img" / carpeta
        for nombre in referencias(md, carpeta):
            ajuste = ajustes.get(f"{nombre}.png") or {}
            actual = dir_img / f"{nombre}.png"
            original = a.originales / carpeta / f"{nombre}.png"
            if not original.exists() and (ajuste.get("ocultar") or ajuste.get("recortar")):
                if not actual.exists():
                    sys.exit(f"No existe {actual}")
                original.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(actual, original)
            if original.exists():
                im = procesar(original, ajuste)
                im.save(actual, optimize=True)
            elif actual.exists():
                im = procesar(actual, ajuste)
            else:
                sys.exit(f"No existe {actual}")
            trozos = piezas(im, ajuste)
            for viejo in dir_img.glob(f"{nombre}_p*.png"):
                if re.fullmatch(rf"{re.escape(nombre)}_p\d+", viejo.stem):
                    viejo.unlink()
            if len(trozos) > 1:
                for i, t in enumerate(trozos, 1):
                    t.save(dir_img / f"{nombre}_p{i}.png", optimize=True)
            md = reescribir(md, carpeta, nombre, len(trozos))
            anchos = " + ".join(str(t.width) for t in trozos)
            print(f"{carpeta}/{nombre}.png: {im.width}x{im.height} -> {len(trozos)} pieza(s) ({anchos} px)")
        ruta_md.write_text(md, encoding="utf-8")


if __name__ == "__main__":
    main()
