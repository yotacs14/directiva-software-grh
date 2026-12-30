#!/usr/bin/env python3
"""
Genera un INFORME TÉCNICO (formato institucional) en Word, y opcionalmente PDF, desde un .md.

Estructura del formato: número; A, DE, ASUNTO, REFERENCIA y FECHA; texto o cuerpo del informe;
I. ANTECEDENTES, II. ANÁLISIS, III. CONCLUSIONES, IV. SUGERENCIA, V. ANEXOS; Atentamente; firma y
posfirma; c.c. (solo si hay copias) y ARCHIVO. Letra Arial 11.

Uso:
    python3 -I build_informe.py <informe.md> <carpeta_salida> --membrete <plantilla.docx> [--pdf] [--entrega]

--membrete: .docx institucional con el membrete de la unidad (cabecera, pie y márgenes). Se conserva su
            cabecera y su pie; el cuerpo se reemplaza. Vive fuera del repositorio.
--entrega:  no genera si el .md tiene marcas del protocolo (POR-CONFIRMAR, PENDIENTE…) o variables {{…}}.

Encabezado YAML del .md:
    numero: "INFORME TÉCNICO N° ___-2026-GRH/GRI-XXXX"
    a: ["NOMBRE", "Cargo"]          de: ["NOMBRE", "Cargo"]
    asunto: "…"                      referencias: ["…", "…"]
    fecha: "HUÁNUCO, ___ DE … DEL 2026."
    cc: ["…"]                        (opcional)
Cuerpo: el primer "# título" se omite; el párrafo antes del primer "## " es el texto del informe;
"## I. …" son las partes; "### 2.1 …" subtítulos; viñetas "- "; tablas "| … |"; **negrita**; `código`.
"""
import copy
import os
import re
import shutil
import subprocess
import sys
import tempfile

import yaml
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_docx import MARCAS  # noqa: E402

LETRA, LETRA_TABLA = Pt(11), Pt(9.5)
FONDO_CABECERA = "D9E2F3"


class EntregaIncompleta(Exception):
    pass


def fuente(run, size=LETRA, bold=None):
    run.font.name = "Arial"
    run.font.size = size
    rpr = run._r.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Arial")
    if bold is not None:
        run.bold = bold


def en_linea(p, texto, size=LETRA, bold=False):
    """Agrega texto con **negrita** y `código` (el código pasa a texto normal)."""
    texto = texto.replace("\\|", "|")
    for parte in re.split(r"(\*\*.+?\*\*)", texto):
        if not parte:
            continue
        negrita = parte.startswith("**") and parte.endswith("**")
        parte = parte[2:-2] if negrita else parte
        parte = re.sub(r"`([^`]+)`", r"\1", parte)
        fuente(p.add_run(parte), size, bold or negrita)


def formato(p, antes=0, despues=6, alinear=WD_ALIGN_PARAGRAPH.JUSTIFY, sangria=None, colgante=None):
    pf = p.paragraph_format
    pf.space_before, pf.space_after = Pt(antes), Pt(despues)
    pf.alignment = alinear
    if sangria is not None:
        pf.left_indent = Cm(sangria)
    if colgante is not None:
        pf.first_line_indent = Cm(-colgante)


def borde_inferior(p, color="1F3B63", grosor=12):
    ppr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", str(grosor)), ("w:space", "4"), ("w:color", color)):
        b.set(qn(k), v)
    bdr.append(b)
    ppr.append(bdr)


def sombrear(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def bordes(tabla, visibles=True):
    tblpr = tabla._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), "single" if visibles else "nil")
        if visibles:
            e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "808080")
        b.append(e)
    tblpr.append(b)


def fijar_anchos(tabla, anchos):
    """Anchos fijos: Word usa los de cada celda y LibreOffice los de la grilla; se fijan ambos."""
    tabla.autofit = False
    tblpr = tabla._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblpr.append(lay)
    grid = tabla._tbl.tblGrid
    for g, w in zip(grid.findall(qn("w:gridCol")), anchos):
        g.set(qn("w:w"), str(int(w.twips if hasattr(w, "twips") else w / 635)))
    for fila in tabla.rows:
        for c, w in zip(fila.cells, anchos):
            c.width = w


def ancho_util(doc):
    s = doc.sections[0]
    return (s.page_width - s.left_margin - s.right_margin) / 360000  # cm


def encabezado(doc, meta):
    p = doc.add_paragraph()
    formato(p, despues=8, alinear=WD_ALIGN_PARAGRAPH.LEFT)
    r = p.add_run(meta.get("numero", "INFORME TÉCNICO N°"))
    fuente(r, bold=True)
    r.underline = True
    filas = [("A", meta.get("a") or []), ("DE", meta.get("de") or []), ("ASUNTO", [meta.get("asunto", "")]),
             ("REFERENCIA", [f"({i}) {x}" for i, x in enumerate(meta.get("referencias") or [], 1)]),
             ("FECHA", [meta.get("fecha", "")])]
    t = doc.add_table(rows=len(filas), cols=3)
    bordes(t, visibles=False)
    total = ancho_util(doc)
    anchos = (Cm(3.2), Cm(0.6), Cm(total - 3.8))
    fijar_anchos(t, anchos)
    for fila, (etiqueta, lineas) in zip(t.rows, filas):
        p0 = fila.cells[0].paragraphs[0]; formato(p0, despues=2, alinear=WD_ALIGN_PARAGRAPH.LEFT)
        fuente(p0.add_run(etiqueta), bold=True)
        p1 = fila.cells[1].paragraphs[0]; formato(p1, despues=2, alinear=WD_ALIGN_PARAGRAPH.LEFT)
        fuente(p1.add_run(":"), bold=True)
        celda = fila.cells[2]
        for i, linea in enumerate(lineas or [""]):
            pp = celda.paragraphs[0] if i == 0 else celda.add_paragraph()
            formato(pp, despues=2, alinear=WD_ALIGN_PARAGRAPH.JUSTIFY if etiqueta == "ASUNTO" else WD_ALIGN_PARAGRAPH.LEFT)
            # En A y DE, la primera línea es el nombre (negrita); el asunto va en negrita.
            negrita = (etiqueta in ("A", "DE") and i == 0) or etiqueta == "ASUNTO"
            fuente(pp.add_run(str(linea)), bold=negrita)
    linea = doc.add_paragraph()
    formato(linea, despues=10)
    borde_inferior(linea)


def tabla(doc, filas):
    n = max(len(f) for f in filas)
    t = doc.add_table(rows=len(filas), cols=n)
    bordes(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    total = ancho_util(doc) - 0.6
    # ancho por columna según el largo del texto, con un mínimo
    largo = [max(len(re.sub(r"[*`]", "", f[i])) if i < len(f) else 0 for f in filas) for i in range(n)]
    pesos = [max(6, min(l, 60)) for l in largo]
    anchos = [Cm(total * w / sum(pesos)) for w in pesos]
    fijar_anchos(t, anchos)
    for r, fila in enumerate(filas):
        for i in range(n):
            c = t.rows[r].cells[i]
            p = c.paragraphs[0]
            formato(p, despues=0, alinear=WD_ALIGN_PARAGRAPH.LEFT)
            en_linea(p, fila[i] if i < len(fila) else "", LETRA_TABLA, bold=(r == 0))
            if r == 0:
                sombrear(c, FONDO_CABECERA)
            # tabla corta: no se parte entre páginas (cada fila queda con la siguiente)
            if len(filas) <= 15 and r < len(filas) - 1:
                p.paragraph_format.keep_with_next = True
    # repetir cabecera en cada página
    trpr = t.rows[0]._tr.get_or_add_trPr()
    h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); trpr.append(h)
    espacio = doc.add_paragraph(); formato(espacio, despues=4)


def cuerpo(doc, md):
    lineas = md.splitlines()
    i = 0
    while i < len(lineas):
        ln = lineas[i].rstrip()
        if not ln.strip() or ln.startswith("# "):
            i += 1
            continue
        if ln.startswith("|"):
            bloque = []
            while i < len(lineas) and lineas[i].startswith("|"):
                if not re.match(r"^\|[\s:|-]+\|$", lineas[i].strip()):
                    bloque.append([c.strip() for c in re.split(r"(?<!\\)\|", lineas[i].strip().strip("|"))])
                i += 1
            tabla(doc, bloque)
            continue
        if ln.startswith("## "):
            p = doc.add_paragraph(); formato(p, antes=10, despues=6, alinear=WD_ALIGN_PARAGRAPH.LEFT)
            en_linea(p, ln[3:].strip().upper().replace("**", ""), bold=True)
            p.paragraph_format.keep_with_next = True
        elif ln.startswith("### "):
            p = doc.add_paragraph(); formato(p, antes=6, despues=4, alinear=WD_ALIGN_PARAGRAPH.LEFT, sangria=0.6)
            en_linea(p, ln[4:].strip(), bold=True)
            p.paragraph_format.keep_with_next = True
        elif re.match(r"^\s*- ", ln):
            nivel = (len(ln) - len(ln.lstrip())) // 2
            p = doc.add_paragraph(); formato(p, despues=4, sangria=1.2 + 0.6 * nivel, colgante=0.5)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(1.2 + 0.6 * nivel))
            fuente(p.add_run("•\t"))
            en_linea(p, ln.lstrip()[2:].strip())
            if ln.rstrip().endswith(":"):
                p.paragraph_format.keep_with_next = True
        else:
            texto = [ln.strip()]
            while i + 1 < len(lineas) and lineas[i + 1].strip() and not re.match(r"^(#|\||\s*- )", lineas[i + 1]):
                i += 1
                texto.append(lineas[i].strip())
            p = doc.add_paragraph(); formato(p, despues=6, sangria=0 if not doc_tiene_partes(doc) else 0.6)
            en_linea(p, " ".join(texto))
            if texto[-1].endswith(":"):
                p.paragraph_format.keep_with_next = True
        i += 1


def doc_tiene_partes(doc):
    return any(re.match(r"^(I|II|III|IV|V|VI)\. ", p.text) for p in doc.paragraphs)


def cierre(doc, meta):
    p = doc.add_paragraph(); formato(p, antes=12, despues=6, alinear=WD_ALIGN_PARAGRAPH.LEFT)
    fuente(p.add_run("Atentamente,"), bold=True)
    for _ in range(3):  # espacio para la firma digital
        formato(doc.add_paragraph(), despues=6)
    de = meta.get("de") or []
    for k, linea in enumerate(de):
        p = doc.add_paragraph(); formato(p, despues=0, alinear=WD_ALIGN_PARAGRAPH.CENTER)
        fuente(p.add_run(str(linea)), bold=(k == 0))
    if meta.get("cc"):
        p = doc.add_paragraph(); formato(p, antes=18, despues=0, alinear=WD_ALIGN_PARAGRAPH.LEFT)
        fuente(p.add_run("c.c.:"), size=Pt(9))
        for c in meta["cc"]:
            p = doc.add_paragraph(); formato(p, despues=0, alinear=WD_ALIGN_PARAGRAPH.LEFT)
            fuente(p.add_run(str(c)), size=Pt(9))
    p = doc.add_paragraph(); formato(p, antes=6 if meta.get("cc") else 12, despues=0, alinear=WD_ALIGN_PARAGRAPH.LEFT)
    fuente(p.add_run("ARCHIVO"), size=Pt(9))


def build(md_path, salida, membrete, pdf=False, entrega=False):
    raw = open(md_path, encoding="utf-8").read()
    meta, md = {}, raw
    if raw.startswith("---"):
        _, fm, md = raw.split("---", 2)
        meta = yaml.safe_load(fm) or {}
    bloqueos = []
    for n, linea in enumerate(md.splitlines(), 1):
        for m in MARCAS.finditer(linea):
            bloqueos.append(f"Marca «{m.group(0)}» (línea {n}): {linea.strip()[:100]}")
    for k in sorted(set(re.findall(r"\{\{\s*([A-Za-z_][\w-]*)\s*\}\}", md))):
        bloqueos.append(f"Variable sin valor: {{{{{k}}}}}")
    if entrega and bloqueos:
        raise EntregaIncompleta("\n".join(bloqueos))

    doc = Document(membrete)
    body = doc.element.body
    for el in list(body):
        if el.tag != qn("w:sectPr"):
            body.remove(el)
    # El estilo Normal no se toca: lo usa también el membrete (cabecera y pie). La letra va en cada texto.
    encabezado(doc, meta)
    cuerpo(doc, md)
    cierre(doc, meta)

    os.makedirs(salida, exist_ok=True)
    base = os.path.splitext(os.path.basename(md_path))[0]
    out = os.path.join(salida, base + ".docx")
    doc.save(out)
    if pdf:
        tmp = tempfile.mkdtemp()
        soffice = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
        subprocess.run([soffice, "--headless", f"-env:UserInstallation=file://{tmp}/perfil",
                        "--convert-to", "pdf", "--outdir", tmp, out], check=True, capture_output=True)
        shutil.move(os.path.join(tmp, base + ".pdf"), os.path.join(salida, base + ".pdf"))
        shutil.rmtree(tmp, ignore_errors=True)
    return out, bloqueos


def main():
    a = sys.argv[1:]
    if len(a) < 2 or "--membrete" not in a:
        print(__doc__)
        sys.exit(1)
    try:
        out, avisos = build(a[0], a[1], a[a.index("--membrete") + 1], "--pdf" in a, "--entrega" in a)
    except EntregaIncompleta as e:
        print("NO GENERADO (--entrega):\n" + str(e))
        sys.exit(2)
    for w in avisos:
        print("Aviso:", w)
    print("Generado:", out)


if __name__ == "__main__":
    main()
