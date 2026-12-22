#!/usr/bin/env python3
"""
Genera los diagramas entidad-relación del Diccionario de Datos (Anexo N°04) a partir del propio documento.

Estructura que espera en el diccionario (plantilla en references/plantillas/documentos-anexo-04.md):
- `### 2.2`: tabla de restricciones declaradas "| `tabla_hija` | `columna` | `tabla_padre.columna` | ...".
- `### 2.3`: un bloque ```mermaid erDiagram``` por módulo, con relaciones `padre ||--o{ hija : "columna"`.
- `## 3.` con `### 3.x <módulo>` y, por tabla, `#### `tabla`` seguido de "| Columna | Tipo | ... | Descripción |".
  Una sección sin encabezados `####` puede listar tablas en filas "| esquema | `tabla` | ... |" (sin columnas).

- Diagramas por módulo (sección 2.3): conserva las relaciones escritas en cada bloque ```mermaid erDiagram
  y les agrega, por cada tabla, su PK, sus FK y los primeros campos principales con su tipo, tomados de
  la sección 3 (columnas sincronizadas con la base). Cierra con "+N campos (ver 3.x)".
- Vista integral (--anexo): PDF vectorial. Página 1, en A1 horizontal: mapa con todas las tablas agrupadas por
  sección y todas las relaciones (2.2 y 2.3), con un color de línea por sección; `fdp` acomoda juntas las
  secciones relacionadas y luego se separan como bloques hasta ocupar la hoja (`_repartir`). Las secciones sin
  relaciones con otras (o solo internas) van en una columna a la derecha junto a la leyenda. Páginas siguientes, en A3 horizontal: una por sección, con la
  PK y las FK de cada tabla; las tablas de otras secciones con las que se relaciona aparecen punteadas. Se
  omiten las secciones sin columnas ni relaciones. Requiere Graphviz, poppler (pdfunite) y pypdf.

Uso (desde la raíz del repositorio del proyecto):
    python3 -I <skill>/scripts/generar_er.py docs/<sigla>/diccionario-datos.md [--anexo <salida.pdf>]
        [--version X.Y.Z] [--titulo "Diccionario de Datos del <SIGLA>"]
--version: por defecto, `version_documento` del encabezado. --titulo: por defecto, se arma desde `titulo` del
encabezado ("Diccionario de Datos del Sistema ... (SGI)" -> "Diccionario de Datos del SGI").

Es idempotente: vuelve a escribir los bloques de atributos cada vez.
"""
import os, re, subprocess, sys, tempfile

CAMPOS_PRINCIPALES = 2          # campos no clave por tabla en los diagramas por módulo
AUDITORIA = {"created_at", "updated_at", "deleted_at"}
AZUL, BORDE, GRIS = "#2E75B6", "#9DB3D1", "#595959"
# Tamaños de página (pulgadas, horizontal) para el anexo integral
LETRA_PT, LETRA_MIN = 9, 7.0


def leer_tablas(md):
    """{tabla: {"sec": "3.x", "cols": [(campo, tipo, desc)]}} de la sección 3."""
    cuerpo = md.split("\n## 3. ", 1)[1].split("\n## 4. ", 1)[0]
    tablas, sec, titulos = {}, None, {}
    actual = None
    for linea in cuerpo.splitlines():
        m = re.match(r"### (3\.\d+) (.*)", linea)
        if m:
            sec, actual = m.group(1), None
            titulos[sec] = m.group(2).strip()
            continue
        m = re.match(r"#### `([^`]+)`", linea)
        if m:
            actual = m.group(1).split(".")[-1]
            tablas[actual] = {"sec": sec, "cols": []}
            continue
        if actual and linea.startswith("|") and not linea.startswith("|-"):
            c = [x.strip() for x in linea.strip().strip("|").split("|")]
            if c[0] in ("Columna", "Campo"):
                continue
            desc = c[4] if len(c) >= 5 else ""
            tablas[actual]["cols"].append((c[0], c[1] if len(c) > 1 else "", desc))
    # secciones que solo listan tablas, sin `####` (p. ej. tablas técnicas): fila "| esquema | `tabla` | ... |"
    for m in re.finditer(r"### (3\.\d+) [^\n]*\n(.*?)(?=\n### |\Z)", cuerpo, re.S):
        if "\n#### `" in m.group(2):
            continue
        for t in re.findall(r"^\| \w+ \| `([^`]+)` \|", m.group(2), re.M):
            tablas.setdefault(t.split(".")[-1], {"sec": m.group(1), "cols": []})
    return tablas, titulos


def fks_declaradas(md):
    sec = md.split("### 2.2", 1)[1].split("### 2.3", 1)[0]
    return [(b.split(".")[0], a, col) for a, col, b in
            re.findall(r"^\| `(\w+)` \| `(\w+)` \| `([\w.]+)` \|", sec, re.M)]


def es_pk(campo, tipo, desc):
    return desc.startswith("PK") or tipo in ("increments", "bigIncrements", "id") or "(PK" in desc


def tipo_corto(t):
    t = t.replace("unsignedBigInteger", "bigint").replace("unsignedInteger", "integer").replace("bigIncrements", "bigserial") \
         .replace("increments", "serial").replace("smallInteger", "smallint").replace("tinyInteger", "tinyint") \
         .replace("dateTime", "timestamp").replace("longText", "text").replace(" ", "")
    return t if len(t) <= 16 else t[:15] + "…"


def atributos(nombre, info, fks_de_tabla, todos=False):
    if not info or not info["cols"]:
        return []
    cols = info["cols"]
    pk = [c for c in cols if es_pk(*c)]
    fk = [c for c in cols if c[0] in fks_de_tabla and c not in pk]
    resto = [c for c in cols if c not in pk and c not in fk and c[0] not in AUDITORIA]
    filas = [(tipo_corto(c[1]), c[0], "PK") for c in pk] + [(tipo_corto(c[1]), c[0], "FK") for c in fk]
    if not todos:
        filas += [(tipo_corto(c[1]), c[0], "") for c in resto[:CAMPOS_PRINCIPALES]]
    faltan = len(cols) - len(filas)
    if faltan > 0:
        filas.append(("mas", "campos", f'+{faltan} campos (ver {info["sec"]})'))
    return filas


def bloque_mermaid(relaciones, tablas, fks):
    """Relaciones + atributos de cada tabla del bloque."""
    nombres = []
    for a, b, lab in relaciones:
        for n in (a, b):
            if n not in nombres:
                nombres.append(n)
    hijos = {}
    for a, b, lab in relaciones:
        hijos.setdefault(b, set()).add(lab)
    for padre, hijo, col in fks:
        hijos.setdefault(hijo, set()).add(col)
    out = ["erDiagram"]
    for n in nombres:
        attrs = atributos(n, tablas.get(n), hijos.get(n, set()))
        if not attrs:
            continue
        out.append(f"    {n} {{")
        for tipo, campo, clave in attrs:
            if tipo == "mas":
                out.append(f'        mas campos "{clave}"')
            else:
                out.append(f"        {tipo} {campo}{' ' + clave if clave else ''}")
        out.append("    }")
    for a, b, lab in relaciones:
        out.append(f'    {a} ||--o{{ {b} : "{lab}"')
    return "\n".join(out) + "\n"


REL = re.compile(r'^\s*(\w+)\s+\|\|--o\{\s+(\w+)\s*:\s*"([^"]*)"', re.M)


def actualizar_23(md, tablas, fks):
    ini = md.index("### 2.3")
    fin = md.index("\n## 3. ")
    sec = md[ini:fin]

    def rehacer(m):
        if not m.group(1).lstrip().startswith("erDiagram"):
            return m.group(0)
        rel = REL.findall(m.group(1))
        return "```mermaid\n" + bloque_mermaid(rel, tablas, fks) + "```"
    sec2 = re.sub(r"```mermaid\n(.*?)```", rehacer, sec, flags=re.S)
    return md[:ini] + sec2 + md[fin:]


def todas_relaciones(md, fks):
    rel = set(REL.findall(md.split("### 2.3", 1)[1].split("\n## 3. ", 1)[0]))
    rel |= {(p, h, c) for p, h, c in fks}
    return sorted(rel)


def _medir(motor, src):
    out = subprocess.run([motor, "-Tsvg"], input=src, text=True, capture_output=True, check=True).stdout
    w, h = [float(x) / 72 for x in re.search(r'width="([\d.]+)pt" height="([\d.]+)pt"', out).groups()]
    return w, h


def _dot_pdf(src, salida, ancho, alto):
    """Dibuja `src` en PDF vectorial que quepa en ancho x alto pulgadas. Prueba Graphviz `dot` en horizontal
    y vertical, y `osage` (agrupa las secciones en cuadrícula); usa el que menos reduce. Devuelve la escala."""
    candidatos = [("dot", src), ("dot", src.replace("rankdir=LR", "rankdir=TB"))]
    for n in (3, 4, 5, 6):
        candidatos.append(("osage", src.replace("digraph G {", f'digraph G {{ pack=true; packmode="array_c{n}";', 1)))
    mejor = None
    for motor, s in candidatos:
        try:
            w, h = _medir(motor, s)
        except Exception:
            continue
        esc = min(1.0, ancho / w, alto / h)
        if mejor is None or esc > mejor[0] + 0.02:
            mejor = (esc, motor, s)
    esc, motor, s = mejor
    subprocess.run([motor, "-Tpdf", f"-Gsize={ancho:.2f},{alto:.2f}", "-o", salida], input=s, text=True, check=True)
    return esc


# Hojas del anexo (puntos PostScript, horizontal) y margen
A1 = (2383.9, 1683.8)
A3 = (1190.6, 841.9)
MARGEN = 28.35  # 1 cm
# Un color por sección para las líneas del mapa (se repiten si hay más secciones)
COLORES = ["#1F77B4", "#D62728", "#2CA02C", "#9467BD", "#FF7F0E", "#17BECF", "#8C564B", "#E377C2",
           "#7F7F7F", "#BCBD22", "#393B79", "#AD494A", "#637939", "#7B4173", "#3182BD", "#E6550D"]


def _dot_a_pdf(motor, src, salida):
    subprocess.run([motor, "-Tpdf", "-o", salida], input=src, text=True, check=True)


def _en_hoja(piezas, hoja, salida):
    """Coloca piezas PDF de Graphviz sobre una hoja vacía del tamaño `hoja`, sin perder el vector.
    `piezas`: [(ruta_pdf, caja)] con caja = (x, y, ancho, alto) en puntos desde la esquina inferior
    izquierda; cada pieza se reduce (nunca se amplía) para caber en su caja y se centra en ella.
    Devuelve la escala aplicada a cada pieza."""
    from pypdf import PdfReader, PdfWriter, PageObject, Transformation
    pagina = PageObject.create_blank_page(width=hoja[0], height=hoja[1])
    escalas = []
    for ruta, (x, y, w, h) in piezas:
        src = PdfReader(ruta).pages[0]
        pw, ph = float(src.mediabox.width), float(src.mediabox.height)
        esc = min(1.0, w / pw, h / ph)
        tx = x + (w - pw * esc) / 2
        ty = y + (h - ph * esc) / 2
        pagina.merge_transformed_page(src, Transformation().scale(esc).translate(tx, ty))
        escalas.append(esc)
    escritor = PdfWriter()
    escritor.add_page(pagina)
    with open(salida, "wb") as f:
        escritor.write(f)
    return escalas


def _repartir(src, salida, ancho, alto, separacion=45, titulo=60):
    """Mapa con grupos (clusters) repartidos en la hoja. 1) `fdp` calcula una disposición que deja juntas las
    secciones relacionadas. 2) Cada sección se mueve como bloque: se separan las que quedan a menos de
    `separacion` pt y el conjunto se estira hasta ocupar `ancho` x `alto` (pt). 3) `neato -n2` dibuja con esas
    posiciones fijas, los recuadros de cada sección y líneas rectas."""
    import itertools
    import json
    js = json.loads(subprocess.run(["fdp", "-Tjson"], input=src, text=True, capture_output=True, check=True).stdout)
    pos, tam = {}, {}
    for o in js.get("objects", []):
        if "pos" in o and "width" in o:
            x, y = map(float, o["pos"].split(","))
            pos[o["name"]] = [x, y]
            tam[o["name"]] = (float(o["width"]) * 72, float(o["height"]) * 72)
    bloques = []
    for m in re.finditer(r"subgraph cluster_\d+ \{.*?\n\}", src, re.S):
        nodos = [n for n in re.findall(r'^"?([^"\n;]+)"?;$', m.group(0), re.M) if n in pos]
        if nodos:
            bloques.append({"texto": m.group(0), "nodos": nodos})

    def caja(nodos, dx=0.0, dy=0.0, pad=14.0, cab=18.0):
        xs = [pos[n][0] + dx + s * tam[n][0] / 2 for n in nodos for s in (-1, 1)]
        ys = [pos[n][1] + dy + s * tam[n][1] / 2 for n in nodos for s in (-1, 1)]
        return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad + cab

    for b in bloques:
        x1, y1, x2, y2 = caja(b["nodos"])
        b.update(c0=[(x1 + x2) / 2, (y1 + y2) / 2], w=x2 - x1, h=y2 - y1)
        b["c"] = list(b["c0"])
    ancho_d, alto_d = ancho - 40, alto - titulo - 40
    for _ in range(500):
        movio = False
        for a, b in itertools.combinations(bloques, 2):
            dx, dy = b["c"][0] - a["c"][0], b["c"][1] - a["c"][1]
            ox = (a["w"] + b["w"]) / 2 + separacion - abs(dx)
            oy = (a["h"] + b["h"]) / 2 + separacion - abs(dy)
            if ox > 0 and oy > 0:
                movio = True
                if ox / ancho_d < oy / alto_d:
                    sg = 1 if dx >= 0 else -1
                    a["c"][0] -= sg * ox / 2; b["c"][0] += sg * ox / 2
                else:
                    sg = 1 if dy >= 0 else -1
                    a["c"][1] -= sg * oy / 2; b["c"][1] += sg * oy / 2
        xs = [b["c"][0] + s * b["w"] / 2 for b in bloques for s in (-1, 1)]
        ys = [b["c"][1] + s * b["h"] / 2 for b in bloques for s in (-1, 1)]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        fx, fy = min(1.01, ancho_d / w), min(1.01, alto_d / h)
        for b in bloques:
            b["c"][0] = mx + (b["c"][0] - mx) * fx
            b["c"][1] = my + (b["c"][1] - my) * fy
        if not movio and fx < 1.005 and fy < 1.005:
            break
    for b in bloques:
        dx, dy = b["c"][0] - b["c0"][0], b["c"][1] - b["c0"][1]
        for n in b["nodos"]:
            pos[n][0] += dx; pos[n][1] += dy
    cajas = [caja(b["nodos"]) for b in bloques]
    X1 = min(c[0] for c in cajas) - 20; Y1 = min(c[1] for c in cajas) - 20
    X2 = max(c[2] for c in cajas) + 20; Y2 = max(c[3] for c in cajas) + titulo
    out = src
    for b, (x1, y1, x2, y2) in zip(bloques, cajas):
        cab = f'bb="{x1 - X1:.1f},{y1 - Y1:.1f},{x2 - X1:.1f},{y2 - Y1:.1f}"; lp="{(x1 + x2) / 2 - X1:.1f},{y2 - 9 - Y1:.1f}";'
        out = out.replace(b["texto"], b["texto"].replace("{", "{ " + cab, 1), 1)
    fijas = "\n".join(f'"{n}" [pos="{x - X1:.1f},{y - Y1:.1f}"];' for n, (x, y) in pos.items())
    out = out.replace("digraph G {", f'digraph G {{ bb="0,0,{X2 - X1:.1f},{Y2 - Y1:.1f}"; '
                                      f'lp="{(X2 - X1) / 2:.1f},{Y2 - Y1 - 25:.1f}";', 1)
    out = out.rstrip().rstrip("}") + "\n" + fijas + "\n}"
    subprocess.run(["neato", "-n2", "-Tpdf", "-o", salida], input=out, text=True, check=True)


def anexo(md, tablas, titulos, fks, salida, version, nombre_doc):
    """Anexo: página 1 = mapa integral en A1 (todas las tablas y relaciones); páginas siguientes = una
    por sección en A3, con PK y FK de cada tabla. Se omiten las secciones sin columnas ni relaciones."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from mermaid_render import _tabla_html, _q
    rel = todas_relaciones(md, fks)
    hijos = {}
    for a, b, lab in rel:
        hijos.setdefault(b, set()).add(lab)
    secs = {}
    for t, info in tablas.items():
        secs.setdefault(info["sec"], []).append(t)
    orden = sorted(secs, key=lambda x: [int(p) for p in x.split(".")])
    titulo = lambda sub: f"{nombre_doc} v{version} · Anexo: modelo entidad-relación integral · {sub}"
    tmp = tempfile.mkdtemp()
    paginas, informe = [], []

    # 1) Mapa integral en A1. Van al mapa las secciones que se relacionan con otras; `fdp` las acomoda en dos
    #    dimensiones dejando juntas las relacionadas y `_repartir` las separa para aprovechar toda la hoja.
    #    Las secciones sin relaciones con otras (o solo internas) y la leyenda van en una columna a la derecha.
    sec_de = {t: tablas[t]["sec"] for t in tablas}
    con_rel = {n for a, b, _ in rel for n in (a, b)}
    cruzadas = {x for a, b, _ in rel if sec_de.get(a) != sec_de.get(b) for x in (sec_de.get(a), sec_de.get(b))}
    conectadas = [s for s in orden if s in cruzadas]
    laterales = [s for s in orden if s not in cruzadas]
    con_lineas = [s for s in orden if any(t in con_rel for t in secs[s])]
    color = {s: COLORES[i % len(COLORES)] for i, s in enumerate(con_lineas)}
    en_mapa = {t for s in conectadas for t in secs[s]}
    nodo = (f'node [shape=box, style="rounded,filled", fillcolor="#EAF1FB", fontname="Arial", fontsize={LETRA_PT}, '
            f'margin="0.06,0.03", height=0.22];')
    arista = 'edge [dir=both, arrowtail=tee, arrowhead=crow, penwidth=0.6, arrowsize=0.5];'

    # Columna derecha: leyenda de colores y secciones laterales, una debajo de otra. Cada bloque se dibuja por
    # separado (`fdp` dibuja también las relaciones internas) y luego se apilan en la columna.
    filas_ley = "".join(
        f'<TR><TD BGCOLOR="{color[s]}" WIDTH="28"> </TD><TD ALIGN="LEFT">{s} {titulos.get(s, "")}</TD></TR>'
        for s in con_lineas)
    ley = (f'<<TABLE BORDER="1" COLOR="{BORDE}" STYLE="rounded" CELLBORDER="0" CELLSPACING="3" CELLPADDING="2">'
           f'<TR><TD COLSPAN="2" ALIGN="LEFT"><B>Color de las líneas: sección de la tabla padre</B></TD></TR>{filas_ley}</TABLE>>')
    bloques_col = []
    p_ley = os.path.join(tmp, "leyenda.pdf")
    _dot_a_pdf("dot", f'digraph G {{ pad=0.1; fontname="Arial"; node [fontname="Arial", fontsize={LETRA_PT}]; '
                      f'leyenda [shape=plain, label={ley}]; }}', p_ley)
    bloques_col.append(p_ley)
    for k, sname in enumerate(laterales):
        internas = [r for r in rel if sec_de.get(r[0]) == sname and sec_de.get(r[1]) == sname]
        nota = "relaciones solo dentro de la sección" if internas else "sin relaciones"
        trazo = "rounded" if internas else "rounded,dashed"
        col = color.get(sname, GRIS)
        g = ['digraph G { pad=0.1; fontname="Arial"; start=1; splines=line;', nodo, arista,
             f'subgraph cluster_0 {{ label={_q(sname + " " + titulos.get(sname, ""))}; fontsize=12; style="{trazo}"; '
             f'color="{col}"; fontcolor="{col}";']
        g += [f"{_q(t)};" for t in sorted(secs[sname])]
        g.append("}")
        g += [f'{_q(a)} -> {_q(b)} [color="{col}"];' for a, b, _ in internas]
        g.append(f'labelloc=b; fontsize=10; fontcolor="{GRIS}"; label={_q("(" + nota + ")")};')
        g.append("}")
        p_lat = os.path.join(tmp, f"lateral{k}.pdf")
        _dot_a_pdf("fdp", "\n".join(g), p_lat)
        bloques_col.append(p_lat)

    from pypdf import PdfReader
    alto_util = A1[1] - 2 * MARGEN
    medidas = [(float(PdfReader(b).pages[0].mediabox.width), float(PdfReader(b).pages[0].mediabox.height)) for b in bloques_col]
    ancho_franja = min(max(w for w, _ in medidas), (A1[0] - 2 * MARGEN) * 0.25)
    hueco = 14
    total = sum(h * min(1.0, ancho_franja / w) for w, h in medidas) + hueco * (len(medidas) - 1)
    reduc = min(1.0, alto_util / total)
    caja_mapa = (MARGEN, MARGEN, A1[0] - 2 * MARGEN - ancho_franja - 14, alto_util)
    cajas_col, y = [], A1[1] - MARGEN
    for b, (w, h) in zip(bloques_col, medidas):
        hh = h * min(1.0, ancho_franja / w) * reduc
        y -= hh
        cajas_col.append((b, (A1[0] - MARGEN - ancho_franja, y, ancho_franja, hh)))
        y -= hueco

    dot = ['digraph G { pad=0.3; fontname="Arial"; start=1; splines=line;', nodo, arista,
           f'labelloc=t; fontsize=20; label={_q(titulo("mapa de todas las tablas"))};']
    for k, sname in enumerate(conectadas):
        dot.append(f'subgraph cluster_{k} {{ label={_q(sname + " " + titulos.get(sname, ""))}; fontsize=12; '
                   f'style="rounded"; color="{color[sname]}"; penwidth=1.4; fontcolor="{color[sname]}";')
        for t in sorted(secs[sname]):
            dot.append(f"{_q(t)};")
        dot.append("}")
    for a, b, lab in rel:
        if a in en_mapa and b in en_mapa:
            dot.append(f'{_q(a)} -> {_q(b)} [color="{color.get(sec_de.get(a), GRIS)}"];')
    dot.append("}")
    p_mapa = os.path.join(tmp, "mapa.pdf")
    _repartir("\n".join(dot), p_mapa, caja_mapa[2], caja_mapa[3])

    p = os.path.join(tmp, "p00.pdf")
    escalas = _en_hoja([(p_mapa, caja_mapa)] + cajas_col, A1, p)
    paginas.append(p); informe.append(("mapa (A1)", LETRA_PT * min(escalas)))

    # 2) Una página A3 por sección con PK y FK
    ancho, alto = (A3[0] - 2 * MARGEN) / 72, (A3[1] - 2 * MARGEN) / 72
    omitidas = []
    for k, sname in enumerate(orden):
        ts = sorted(secs[sname])
        dentro = [r for r in rel if r[0] in ts or r[1] in ts]
        if not dentro and not any((tablas.get(t) or {}).get("cols") for t in ts):
            omitidas.append(sname)
            continue
        externas = sorted({n for r in dentro for n in r[:2] if n not in ts})
        dot = ['digraph G { rankdir=LR; pad=0.2; fontname="Arial"; ranksep=0.5; nodesep=0.2;',
               f'node [shape=plain, fontname="Arial", fontsize={LETRA_PT}];',
               'edge [dir=both, arrowtail=tee, arrowhead=crow, color="#5B6B80"];',
               f'labelloc=t; fontsize=16; label={_q(titulo(sname + " " + titulos.get(sname, "")))};']
        for t in ts:
            attrs = atributos(t, tablas.get(t), hijos.get(t, set()), todos=True)
            attrs = [(a, b, c, None) if a != "mas" else ("mas", "campos", "", c.split(" (ver")[0] + " (ver " + sname + ")") for a, b, c in attrs]
            dot.append(f"{_q(t)} [label={_tabla_html(t, attrs)}];" if attrs else
                       f'{_q(t)} [shape=box, style="rounded,filled", fillcolor="#EAF1FB", label={_q(t)}];')
        for t in externas:
            dot.append(f'{_q(t)} [shape=box, style="rounded,dashed", color="{GRIS}", fontcolor="{GRIS}", label={_q(t + " (" + tablas.get(t, {}).get("sec", "") + ")")}];')
        for a, b, lab in dentro:
            pk = next((c[0] for c in (tablas.get(a) or {"cols": []})["cols"] if es_pk(*c)), None)
            tiene = any(c[0] == lab for c in (tablas.get(b) or {"cols": []})["cols"])
            o = f"{_q(a)}:{_q(pk + '_e')}:e" if (pk and a in ts) else _q(a)
            d = f"{_q(b)}:{_q(lab + '_w')}:w" if (tiene and b in ts) else _q(b)
            dot.append(f"{o} -> {d};")
        dot.append("}")
        crudo = os.path.join(tmp, f"c{k + 1:02d}.pdf")
        esc = _dot_pdf("\n".join(dot), crudo, ancho, alto)
        p = os.path.join(tmp, f"p{k + 1:02d}.pdf")
        _en_hoja([(crudo, (MARGEN, MARGEN, A3[0] - 2 * MARGEN, A3[1] - 2 * MARGEN))], A3, p)
        paginas.append(p); informe.append((sname, LETRA_PT * esc))
    subprocess.run(["pdfunite", *paginas, salida], check=True)
    bajas = [f"{n}: {e:.1f} pt" for n, e in informe if e < LETRA_MIN]
    print(f"Anexo ER integral: {salida} (mapa A1 + {len(paginas) - 1} páginas A3, {len(tablas)} tablas, {len(rel)} relaciones). "
          f"Letra efectiva del mapa {informe[0][1]:.1f} pt; mínima {min(e for _, e in informe):.1f} pt"
          + (f"; bajo {LETRA_MIN} pt: {', '.join(bajas)}" if bajas else "")
          + (f". Secciones omitidas (sin columnas ni relaciones): {', '.join(omitidas)}" if omitidas else ""))


def encabezado(md):
    """Campos simples del encabezado YAML (clave: valor)."""
    m = re.match(r"---\n(.*?)\n---", md, re.S)
    return dict(re.findall(r"^(\w+):\s*(.+?)\s*$", m.group(1), re.M)) if m else {}


def titulo_corto(titulo):
    """'Diccionario de Datos del Sistema de Gestión de Inversiones (SGI)' -> 'Diccionario de Datos del SGI'."""
    m = re.match(r"(.*?\bdel)\s+.*\((\w+)\)\s*$", titulo)
    return f"{m.group(1)} {m.group(2)}" if m else titulo


def main():
    a = sys.argv[1:]
    ruta = a[0]
    md = open(ruta, encoding="utf-8").read()
    enc = encabezado(md)
    tablas, titulos = leer_tablas(md)
    fks = fks_declaradas(md)
    md2 = actualizar_23(md, tablas, fks)
    if md2 != md:
        open(ruta, "w", encoding="utf-8").write(md2)
        print("Diagramas por módulo actualizados en", ruta)
    if "--anexo" in a:
        version = a[a.index("--version") + 1] if "--version" in a else enc.get("version_documento", "")
        nombre = a[a.index("--titulo") + 1] if "--titulo" in a else titulo_corto(enc.get("titulo", "Diccionario de Datos"))
        anexo(md2, tablas, titulos, fks, a[a.index("--anexo") + 1], version, nombre)


if __name__ == "__main__":
    main()
