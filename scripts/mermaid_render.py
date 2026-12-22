#!/usr/bin/env python3
"""
Renderizador mínimo de diagramas Mermaid sin navegador: SVG (vectorial) + PNG de respaldo.

Cubre los tipos usados en la documentación: erDiagram, flowchart/graph,
stateDiagram-v2 (vía Graphviz `dot`) y sequenceDiagram (vía matplotlib).
No pretende cubrir toda la sintaxis de Mermaid: ante una línea no reconocida
la ignora y la informa en la lista de advertencias.

Legibilidad (observación de la SGMTD: diagramas ilegibles en el visor del SGD):
- Se genera SVG para insertarlo como vector en el Word/PDF (nítido en cualquier visor)
  y un PNG a 300 ppi solo como respaldo para programas que no leen SVG.
- Los diagramas se dibujan pensando en el ancho útil de la página (ANCHO_MAX_IN). Graphviz
  prueba la orientación horizontal y la vertical y usa la que menos reduce el dibujo.
- Se calcula la letra efectiva (tamaño de letra × escala al insertarlo); si queda por debajo
  de LETRA_MIN_PT se informa como advertencia para dividir o simplificar el diagrama.

Uso como módulo:
    render(codigo, ruta_png) -> lista de advertencias            (compatibilidad)
    render_info(codigo, ruta_png) -> {"warnings", "svg", "ancho_in", "alto_in", "escala"}
"""
import re
import subprocess
import textwrap

FONT = "Arial"
ANCHO_MAX_IN = 15.5 / 2.54   # ancho útil de la página A4 vertical (márgenes GOREHCO)
ALTO_MAX_IN = 21.0 / 2.54    # alto útil aproximado (descontando encabezado y pie)
LETRA_MIN_PT = 7.0           # letra efectiva mínima aceptada
NODO_PT, ARISTA_PT = 11, 9   # letra de nodos y de etiquetas de aristas (Graphviz)
PNG_DPI = 300


def _q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def _svg_size(svg_path):
    """Tamaño natural del SVG en pulgadas (Graphviz y matplotlib escriben width/height en pt)."""
    head = open(svg_path, encoding="utf-8").read(4000)
    m = re.search(r'<svg[^>]*\bwidth="([\d.]+)(pt|px|in)?"[^>]*\bheight="([\d.]+)(pt|px|in)?"', head, re.S)
    if not m:
        return None, None
    w, uw, h, uh = m.groups()
    a_in = lambda v, u: float(v) / (1 if u == "in" else 96 if u == "px" else 72)
    return a_in(w, uw), a_in(h, uh)


def _envolver(texto, n_chars):
    """Ajuste de línea que corta en espacios y después de '/' interna (rutas de archivos);
    solo parte palabras si no queda otra opción."""
    base = re.sub(r"(?<=\S)/(?=\S)", "/\u2063 ", texto)
    limpio = lambda l: l.replace("\u2063 ", "").replace("\u2063", "")
    lineas = textwrap.wrap(base, n_chars, break_long_words=False)
    if any(len(limpio(l)) > n_chars + 2 for l in lineas):
        lineas = textwrap.wrap(base, n_chars, break_long_words=True)
    return "\n".join(limpio(l) for l in lineas)


def _escala(w, h):
    if not w or not h:
        return 1.0
    return min(1.0, ANCHO_MAX_IN / w, ALTO_MAX_IN / h)


def _graphviz(plantilla, out, preferida, min_pt=ARISTA_PT):
    """Dibuja con Graphviz probando la orientación preferida y la alternativa; usa la que menos
    reduce el diagrama. `plantilla` contiene {RANKDIR}. Devuelve (info, advertencias)."""
    svg = out[:-4] + ".svg"
    alterna = {"LR": "TB", "TB": "LR"}[preferida]
    mejor = None
    for rd in (preferida, alterna):
        src = plantilla.replace("{RANKDIR}", rd)
        cand = svg + f".{rd}.svg"
        subprocess.run(["dot", "-Tsvg", "-o", cand], input=src, text=True, check=True)
        w, h = _svg_size(cand)
        esc = _escala(w, h)
        # la alternativa gana si mejora claramente la escala (evita cambiar sin necesidad) o si
        # la preferida deja la letra bajo el mínimo y la alternativa la agranda
        if (mejor is None or esc > mejor[2] + 0.05
                or (mejor[2] * min_pt < LETRA_MIN_PT and esc > mejor[2])):
            mejor = (rd, src, esc, w, h, cand)
    rd, src, esc, w, h, cand = mejor
    subprocess.run(["mv", cand, svg], check=True)
    subprocess.run(["rm", "-f", svg + ".LR.svg", svg + ".TB.svg"], check=False)
    subprocess.run(["dot", "-Tpng", f"-Gdpi={PNG_DPI}", "-o", out], input=src, text=True, check=True)
    warn = []
    if rd != preferida:
        warn.append(f"Diagrama dibujado en orientación {rd} para que quepa en la página")
    return {"svg": svg, "ancho_in": w, "alto_in": h, "escala": esc, "letra_min_pt": min_pt}, warn


def _cabecera(extra_nodo=""):
    return (f'digraph G {{ rankdir={{RANKDIR}}; compound=true; pad=0.1; '
            f'node [fontname="{FONT}", fontsize={NODO_PT}{extra_nodo}]; '
            f'edge [fontname="{FONT}", fontsize={ARISTA_PT}];').replace("{{RANKDIR}}", "{RANKDIR}")


def _partir(nombre, max_chars=18):
    """Nombres largos de tabla en dos o más líneas, cortando en '_' (reduce el ancho del diagrama)."""
    if len(nombre) <= max_chars or "_" not in nombre:
        return nombre
    lineas, actual = [], ""
    for trozo in nombre.split("_"):
        cand = f"{actual}_{trozo}" if actual else trozo
        if actual and len(cand) > max_chars:
            lineas.append(actual + "_")
            actual = trozo
        else:
            actual = cand
    lineas.append(actual)
    return "\n".join(lineas)


# ---------------------------------------------------------------- erDiagram
ER_PT = 9          # letra de las filas de una tabla con atributos
ER_AZUL, ER_BORDE, ER_TIPO = "#2E75B6", "#9DB3D1", "#595959"


def _h(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _tabla_html(nombre, attrs):
    """Tabla con atributos como etiqueta HTML de Graphviz: cabecera azul, filas PK/FK, campo y tipo.
    Cada fila es un puerto (nombre del campo) para que la relación una FK con PK."""
    filas = [f'<TR><TD COLSPAN="3" BGCOLOR="{ER_AZUL}" ALIGN="LEFT"><FONT COLOR="white" POINT-SIZE="{ER_PT}">'
             f'<B>{_h(nombre)}</B>{"&#160;" * max(1, len(nombre) // 8)}</FONT></TD></TR>']
    # el relleno compensa que Graphviz mide la cabecera como texto normal y se dibuja en negrita
    for tipo, campo, clave, nota in attrs:
        if tipo == "mas":   # línea "+N campos (ver 3.x)": `mas campos "texto"`
            filas.append(f'<TR><TD COLSPAN="3" ALIGN="LEFT"><FONT COLOR="{ER_TIPO}"><I>{_h(nota or campo)}</I></FONT></TD></TR>')
            continue
        k = f"<B>{_h(clave)}</B>" if clave else " "
        # puertos en las celdas de los extremos: la línea entra por el borde y no cruza el texto
        filas.append(f'<TR><TD ALIGN="LEFT" PORT="{_h(campo)}_w">{k}</TD><TD ALIGN="LEFT">{_h(campo)}</TD>'
                     f'<TD ALIGN="LEFT" PORT="{_h(campo)}_e"><FONT COLOR="{ER_TIPO}">{_h(tipo)}</FONT></TD></TR>')
    return (f'<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="2" COLOR="{ER_BORDE}" BGCOLOR="white">'
            + "".join(filas) + "</TABLE>>")


def parse_er(lines):
    """Devuelve (tablas {nombre: [(tipo, campo, clave, nota)]}, relaciones [(a, b, etiqueta)], avisos).
    Admite el bloque de atributos de Mermaid: `tabla { tipo campo PK|FK|"PK,FK" "comentario" }`."""
    warn, edges, tablas, actual = [], [], {}, None
    for l in lines:
        t = l.strip()
        if not t or t.startswith("%%"):
            continue
        if actual is not None:
            if t == "}":
                actual = None
                continue
            m = re.match(r'([\w()\[\],.-]+)\s+([\w.-]+)(?:\s+((?:PK|FK|UK)(?:\s*,\s*(?:PK|FK|UK))*))?(?:\s+"([^"]*)")?$', t)
            if m:
                tipo, campo, clave, nota = m.groups()
                tablas[actual].append((tipo, campo, (clave or "").replace(" ", ""), nota))
            else:
                warn.append(f"erDiagram: atributo ignorado: {t}")
            continue
        m = re.match(r'(\w+)\s*\{$', t)
        if m:
            actual = m.group(1)
            tablas.setdefault(actual, [])
            continue
        m = re.match(r'(\w+)\s+([|}o{]{2})--([|}o{]{2})\s+(\w+)\s*:\s*"?([^"]*)"?', t)
        if m:
            a, _, _, b, lab = m.groups()
            tablas.setdefault(a, []); tablas.setdefault(b, [])
            edges.append((a, b, lab))
        else:
            warn.append(f"erDiagram: línea ignorada: {t}")
    return tablas, edges, warn


def er_dot(tablas, edges, titulo=None):
    """Fuente Graphviz (con {RANKDIR}) de un diagrama entidad-relación."""
    con_attrs = any(tablas.values())
    if con_attrs:
        dot = [_cabecera(', shape=plain'), f'ranksep=0.45; nodesep=0.25; '
               'edge [dir=both, arrowtail=tee, arrowhead=crow, color="#5B6B80"];']
    else:
        dot = [_cabecera(', shape=box, style="rounded,filled", fillcolor="#EAF1FB", margin="0.08,0.04"'),
               'ranksep=0.35; nodesep=0.18; edge [dir=both, arrowtail=tee, arrowhead=crow];']
    if titulo:
        dot.append(f'labelloc=t; label={_q(titulo)}; fontsize=14;')
    for n in sorted(tablas):
        if con_attrs:
            dot.append(f'{_q(n)} [label={_tabla_html(n, tablas[n])}, fontsize={ER_PT}];')
        else:
            dot.append(f"{_q(n)} [label={_q(_partir(n))}];")
    for a, b, lab in edges:
        cb = {x[1] for x in tablas.get(b, [])}
        pk = next((x[1] for x in tablas.get(a, []) if "PK" in x[2]), None)
        if con_attrs and lab in cb:
            origen = f"{_q(a)}:{_q(pk + '_e')}:e" if pk else _q(a)
            dot.append(f"{origen} -> {_q(b)}:{_q(lab + '_w')}:w;")
        else:
            dot.append(f"{_q(a)} -> {_q(b)} [label={_q(lab)}];")
    dot.append("}")
    return "\n".join(dot), con_attrs


def _er(lines, out):
    tablas, edges, warn = parse_er(lines)
    src, con_attrs = er_dot(tablas, edges)
    info, w2 = _graphviz(src, out, "LR", min_pt=ER_PT if con_attrs else ARISTA_PT)
    return info, warn + w2


# ---------------------------------------------------------------- flowchart
NODE = re.compile(r'([A-Za-z0-9_]+)\s*(\(\[[^\]]*\]\)|\[\([^\)]*\)\]|\[[^\]]*\]|\(\([^\)]*\)\)|\([^\)]*\)|\{[^\}]*\})?')


def _node(tok, labels, shapes):
    m = NODE.match(tok.strip())
    if not m:
        return None
    nid, raw = m.groups()
    if raw:
        if raw.startswith("(["):
            labels[nid], shapes[nid] = raw[2:-2], "ellipse"
        elif raw.startswith("[("):
            labels[nid], shapes[nid] = raw[2:-2], "cylinder"
        elif raw.startswith("(("):
            labels[nid], shapes[nid] = raw[2:-2], "circle"
        elif raw.startswith("{"):
            labels[nid], shapes[nid] = raw[1:-1], "diamond"
        elif raw.startswith("("):
            labels[nid], shapes[nid] = raw[1:-1], "box"
        else:
            labels[nid], shapes[nid] = raw[1:-1], "box"
    labels.setdefault(nid, nid)
    shapes.setdefault(nid, "box")
    return nid


def _flow(lines, header, out):
    warn = []
    direction = "LR" if re.search(r"\bLR\b", header) else "TB"
    labels, shapes, edges, groups, stack = {}, {}, [], {}, []
    for l in lines:
        s = l.strip()
        if not s:
            continue
        if s.startswith("subgraph"):
            name = s[len("subgraph"):].strip()
            stack.append(name)
            groups.setdefault(name, [])
            continue
        if s == "end":
            if stack:
                stack.pop()
            continue
        parts = re.split(r'\s*(-\.->|-->|==>|---)\s*(?:\|([^|]*)\|\s*)?', s)
        if len(parts) >= 4:
            prev = _node(parts[0], labels, shapes)
            i = 1
            while i + 2 <= len(parts) - 1 or i + 2 == len(parts):
                arrow, lab, tok = parts[i], parts[i + 1], parts[i + 2]
                nxt = _node(tok, labels, shapes)
                if prev and nxt:
                    edges.append((prev, nxt, lab or "", "dashed" if arrow == "-.->" else "solid"))
                prev = nxt
                i += 3
                if i >= len(parts):
                    break
            continue
        nid = _node(s, labels, shapes)
        if nid:
            if stack:
                groups[stack[-1]].append(nid)
        else:
            warn.append(f"flowchart: línea ignorada: {s}")
    dot = [_cabecera(', style="filled", fillcolor="#EAF1FB"')]
    placed = set()
    for gi, (g, members) in enumerate(groups.items()):
        dot.append(f'subgraph cluster_{gi} {{ label={_q(g)}; fontname="{FONT}"; fontsize={NODO_PT}; style="rounded"; color="#9DB5D6";')
        for n in members:
            dot.append(f'{_q(n)} [label={_q(_envolver(labels[n], 24))}, shape={shapes[n]}];')
            placed.add(n)
        dot.append("}")
    for n in labels:
        if n not in placed:
            dot.append(f'{_q(n)} [label={_q(_envolver(labels[n], 24))}, shape={shapes[n]}];')
    for a, b, lab, st in edges:
        dot.append(f'{_q(a)} -> {_q(b)} [label={_q(_envolver(lab, 22))}, style={st}];')
    dot.append("}")
    info, w2 = _graphviz("\n".join(dot), out, direction)
    return info, warn + w2


# ---------------------------------------------------------------- stateDiagram
def _state(lines, out):
    warn, edges = [], []
    for l in lines:
        s = l.strip()
        if not s:
            continue
        m = re.match(r'(\[\*\]|\w+)\s*-->\s*(\[\*\]|\w+)\s*(?::\s*(.*))?$', s)
        if m:
            edges.append(m.groups())
        else:
            warn.append(f"stateDiagram: línea ignorada: {s}")
    dot = [_cabecera(', shape=box, style="rounded,filled", fillcolor="#EAF1FB"')]
    for a, b, lab in edges:
        na = "inicio" if a == "[*]" else a
        nb = "fin" if b == "[*]" else b
        for n, orig in ((na, a), (nb, b)):
            if orig == "[*]":
                dot.append(f'{_q(n)} [shape=circle, label="", width=0.2, style=filled, fillcolor=black];')
        dot.append(f'{_q(na)} -> {_q(nb)} [label={_q(_envolver(lab or "", 22))}];')
    dot.append("}")
    info, w2 = _graphviz("\n".join(dot), out, "LR")
    return info, warn + w2


# ---------------------------------------------------------------- sequenceDiagram
def _sequence(lines, out):
    """Se dibuja directamente al ancho útil de la página (escala 1): la letra impresa es la indicada."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcParams["svg.fonttype"] = "path"  # texto como trazo: idéntico en cualquier visor
    from matplotlib import font_manager
    disponibles = {f.name for f in font_manager.fontManager.ttflist}
    matplotlib.rcParams["font.family"] = next(f for f in ("Arial", "Liberation Sans", "DejaVu Sans") if f in disponibles)
    warn, parts, alias, events = [], [], {}, []
    for l in lines:
        s = l.strip()
        if not s or s == "autonumber":
            continue
        m = re.match(r'(participant|actor)\s+(\w+)(?:\s+as\s+(.*))?$', s)
        if m:
            _, pid, name = m.groups()
            parts.append(pid)
            alias[pid] = name or pid
            continue
        m = re.match(r'(\w+)\s*(-->>|->>|-->|->)\s*(\w+)\s*:\s*(.*)$', s)
        if m:
            a, arr, b, msg = m.groups()
            for p in (a, b):
                if p not in parts:
                    parts.append(p)
                    alias[p] = p
            events.append(("msg", a, b, msg, "--" in arr))
            continue
        m = re.match(r'(alt|else|opt|loop)\s*(.*)$', s)
        if m:
            events.append(("sec", m.group(1), m.group(2)))
            continue
        if s == "end":
            events.append(("end",))
            continue
        warn.append(f"sequenceDiagram: línea ignorada: {s}")

    P_PT, M_PT, S_PT = 8.0, 7.5, 7.5          # participantes, mensajes, secciones
    W = ANCHO_MAX_IN
    n = max(1, len(parts))
    col = W / n
    xs = {p: col * (i + 0.5) for i, p in enumerate(parts)}
    lin = lambda pt: pt * 1.25 / 72           # alto de una línea de texto en pulgadas
    chars = lambda ancho, pt: max(6, int(ancho * 72 / (pt * 0.53)))

    def ajustar(texto, ancho, pt):
        return _envolver(texto, chars(ancho, pt))

    def ancho_mensaje(xa, xb):
        """El texto del mensaje puede ocupar más que el tramo de la flecha (cada mensaje va en su
        propia fila), sin salirse del dibujo."""
        medio = (xa + xb) / 2
        return min(max(abs(xa - xb), 2.4 * col), 2 * min(medio, W - medio)) - 0.08

    etiquetas = {p: ajustar(alias[p], col - 0.1, P_PT) for p in parts}
    cab = max(e.count("\n") + 1 for e in etiquetas.values()) * lin(P_PT) + 0.14

    filas, k = [], 1                          # (alto, evento, texto)
    for ev in events:
        if ev[0] == "msg":
            _, a, b, msg, _d = ev
            txt = ajustar(f"{k}. {msg}", ancho_mensaje(xs[a], xs[b]), M_PT)
            filas.append((txt.count("\n") + 1) * lin(M_PT) + 0.16)
            k += 1
        elif ev[0] == "sec":
            filas.append(lin(S_PT) + 0.12)
        else:
            filas.append(0.06)
    H = cab + sum(filas) + 0.15

    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(-H, 0); ax.axis("off")
    for p, x in xs.items():
        ax.text(x, -0.06, etiquetas[p], ha="center", va="top", fontsize=P_PT, linespacing=1.1,
                bbox=dict(boxstyle="round,pad=0.25", fc="#EAF1FB", ec="#4A6FA5", lw=0.8))
        ax.plot([x, x], [-cab, -H + 0.05], color="#9DB5D6", lw=0.7, ls="--")
    y, k = -cab, 1
    for ev, alto in zip(events, filas):
        if ev[0] == "msg":
            _, a, b, msg, dashed = ev
            xa, xb = xs[a], xs[b]
            txt = ajustar(f"{k}. {msg}", ancho_mensaje(xa, xb), M_PT)
            ya = y - alto + 0.07
            ax.annotate("", xy=(xb, ya), xytext=(xa, ya),
                        arrowprops=dict(arrowstyle="->", ls="--" if dashed else "-", color="#1F3B63", lw=0.9))
            ax.text((xa + xb) / 2, ya + 0.04, txt, ha="center", va="bottom", fontsize=M_PT, linespacing=1.1)
            k += 1
        elif ev[0] == "sec":
            ax.plot([0.02, W - 0.02], [y - 0.02, y - 0.02], color="#C9A27E", lw=0.6, ls=":")
            ax.text(0.04, y - 0.04, f"[{ev[1]}] {ev[2]}", ha="left", va="top", fontsize=S_PT,
                    color="#843C0C", style="italic")
        y -= alto
    svg = out[:-4] + ".svg"
    fig.savefig(svg, format="svg")
    fig.savefig(out, dpi=PNG_DPI)
    plt.close(fig)
    return {"svg": svg, "ancho_in": W, "alto_in": H, "escala": _escala(W, H), "letra_min_pt": M_PT}, warn


def render_info(code, out):
    lines = code.strip("\n").split("\n")
    head = lines[0].strip()
    body = lines[1:]
    if head.startswith("erDiagram"):
        info, warn = _er(body, out)
    elif head.startswith("flowchart") or head.startswith("graph"):
        info, warn = _flow(body, head, out)
    elif head.startswith("stateDiagram"):
        info, warn = _state(body, out)
    elif head.startswith("sequenceDiagram"):
        info, warn = _sequence(body, out)
    else:
        raise ValueError(f"Tipo de diagrama no soportado: {head}")
    efectiva = info["letra_min_pt"] * info["escala"]
    info["letra_efectiva_pt"] = round(efectiva, 1)
    if efectiva < LETRA_MIN_PT:
        warn.append(f"Letra efectiva {efectiva:.1f} pt (< {LETRA_MIN_PT:.0f} pt): dividir o simplificar el diagrama")
    info["warnings"] = warn
    return info


def render(code, out):
    return render_info(code, out)["warnings"]
