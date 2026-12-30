# Construcción de Word/PDF con formato GOREHCO

Estado: **BORRADOR**. Implementado en `scripts/build_docx.py` (v0.3.0). Pendiente de implementar: numeración automática de figuras y tablas, índices de figuras y tablas, y hoja de control de cambios desde el `CHANGELOG.md`.

## Origen del formato

Especificación tomada de los generadores usados para los entregables del SGI en 2026 (`gen_docs_v3.py`). Ese formato se basó en una imagen de referencia de la Directiva N°03.E2.DI.SGMTD – V1.0 (documentos orientadores), según el `contexto.md` del manual del SGI. **POR-CONFIRMAR** contra el original de la Directiva N°03.E2; la Directiva N°02.S5 no define formato de impresión.

## Reglas de construcción

1. La única fuente es el `.md` del documento y este archivo. No se agrega contenido que no esté en el `.md`.
2. Se omite el bloque YAML inicial y se usan sus campos para la portada y la cabecera.
3. El `<documento>-sustento.md` no se exporta.
4. Los bloques Mermaid se convierten a diagrama **vectorial** (ver «Diagramas e imágenes legibles en cualquier visor»).
5. Los comentarios `<!-- CAPTURA: … -->` sin imagen se listan como advertencia al final del build. El documento no se marca como listo mientras existan.

## Página

| Elemento | Valor |
|---|---|
| Tamaño / orientación | A4 (21 × 29.7 cm), vertical |
| Márgenes | izq. 3 cm · der. 2.5 cm · sup. 2.3 cm · inf. 2.3 cm |
| Fuente base | Arial 10 pt |

## Cabecera (tabla 2 filas × 3 columnas, ancho 15.5 cm)

| Columna | Ancho | Fila 1 | Fila 2 |
|---|---|---|---|
| 1 | 4.15 cm | Logo `assets/logo_gorehco.png` (1099 px) a 3.86 × 1.18 cm (celda combinada verticalmente) | (combinada) |
| 2 | 8.45 cm | Título del documento, negrita 9 pt, centrado (combinada verticalmente) | (combinada) |
| 3 | 2.90 cm | `Página: {PAGE} de {NUMPAGES}` con campos de Word, 8 pt | `Versión: <version_documento>` 8 pt |

Alto de cada fila: 0.7 cm.

## Pie de página

`Versión <version_documento>  |  <año>  |  <unidad_responsable>  |  Gobierno Regional Huánuco`, 8 pt, gris (#595959), centrado.

## Correspondencia Markdown → Word

| Markdown | Word |
|---|---|
| `#` / `##` / `###` | Título 1 / 2 / 3 (azul #2E75B6 para nivel 1) |
| Tabla | Tabla con cabecera azul #2E75B6 y texto blanco; filas alternas gris #F2F2F2 |
| Bloque de código | Tabla de una celda, fondo gris claro, Courier New |
| `> [!nota]`, `> [!advertencia]`, `> [!critico]` | Recuadro azul / amarillo / rojo |
| `![Figura: …](img/…)` | Imagen con pie "Figura N.M", numerada por capítulo |
| Tabla precedida de `Tabla: …` | Pie "Tabla N.M", numerada por capítulo |

## Partes que agrega el build

1. Portada: logo, entidad, título, versión, fecha y tabla de firmas (Elaborado / Revisado / Aprobado) con nombres **solo** si constan en el manifiesto de la entrega; si no, en blanco. Columnas de 3.6 / 6.2 / 5.7 cm y filas de al menos 2.6 cm, para insertar la firma digital (observación de la SGMTD, 2026-12).
   Con `firmas: false` en el encabezado YAML la portada queda solo con el título (`titulo_portada` si se indica, p. ej. "Anexo Diccionario de Datos del …"), sin logo, versión, fecha, estado ni tabla de firmas: para documentos que no pasan por aprobación (diccionario de datos, reporte de pruebas, anexo de seguridad).
2. Hoja de control de cambios a partir del `CHANGELOG.md` del proyecto.
3. Índice de contenido, índice de figuras e índice de tablas (estos dos últimos solo listan figuras y tablas).

## Formato anexo (matrices y formatos de la directiva)

Con `formato: anexo` en el encabezado YAML, `build_docx.py` no agrega portada, índice ni saltos de página; la hoja es A4 horizontal (márgenes de 2 cm, 25.7 cm útiles) y el primer título `#` queda en el cuerpo, centrado. Se mantienen la cabecera GOREHCO (título, versión y página) y el pie. Se usa para documentos que son solo una tabla o un formato de la directiva, como la matriz de dependencias (Anexo N°03).

## Diagramas e imágenes legibles en cualquier visor

Origen: observación de la Sub Gerencia de Modernización (2026-12). Los diagramas del expediente se veían ilegibles en el visor de PDF del SGD, aunque se leían en un visor local al 200 %. Causa verificada en los PDF del expediente 1.0.0: los diagramas eran imágenes (PNG/JPEG) dibujadas más anchas que la página y reducidas al insertarlas (letra efectiva de 2.7 pt en el diagrama de secuencia y de 4–5 pt en los diagramas entidad-relación más anchos). El visor del SGD dibuja las imágenes a baja resolución; el texto vectorial no se afecta. El funcionamiento interno de ese visor no está documentado; las reglas siguientes funcionan con cualquier visor.

1. **Vector, no imagen.** `mermaid_render.py` genera SVG y un PNG a 300 ppi solo de respaldo. `build_docx.py` inserta el SVG en el Word (extensión `svgBlip` de Office 2016+) y LibreOffice lo exporta al PDF como vector. Comprobación: `pdfimages -list` no debe listar los diagramas (solo el logo y las capturas).
2. **Dibujo a tamaño final.** Ancho útil 15.5 cm. Graphviz prueba la orientación horizontal y la vertical y usa la que menos reduce el dibujo; los nombres largos de tabla se parten en `_` y las rutas después de `/`. El diagrama de secuencia se dibuja directamente a 15.5 cm. Un diagrama nunca se agranda por encima de su tamaño natural.
3. **Letra efectiva mínima de 7 pt** (letra × escala de inserción). Si un diagrama queda por debajo, el build lo advierte: se divide o se simplifica en el `.md`.
4. **Imágenes raster (capturas, logo).** El PDF se exporta sin compresión con pérdida ni reducción de resolución (`UseLosslessCompression`, `ReduceImageResolution=false` en `uno_pdf.py`).
   **Criterio para capturas** (segunda observación de la SGMTD, 2026-12-22):
   - Formularios, modales, barras y listados cortos: **una sola imagen**, recortada a la zona que se explica cuando la pantalla tiene paneles ajenos.
   - Listados extensos (muchas filas o columnas) y tablas capturadas con letra pequeña de origen: **dos piezas** verticales, una debajo de otra (mitad izquierda y luego la derecha), cortadas por la columna más lisa.
   - Se decide mirando la página a 96 ppi, no solo por el ancho en píxeles. Dividir todas las capturas anchas alarga el documento y separa formularios que se leen bien enteros.
   - `scripts/capturas.py <docs/sigla> --originales <carpeta privada>` aplica `docs/<sigla>/_build/capturas.yaml`: `ocultar` (pixela datos personales), `recortar`, `dividir: no` o cortes en %, y la clave `documentos:` (carpeta de `img/` → documento). Reescribe las referencias del `.md` y trabaja siempre desde el original, que queda fuera del repositorio.
5. **Revisión antes de entregar:** generar las páginas a 96 ppi (`pdftoppm -r 96 -png …`), que equivale a verlas en pantalla sin zoom, y comprobar que se leen.
6. **Diagramas entidad-relación del diccionario.** `scripts/generar_er.py docs/<sigla>/diccionario-datos.md [--anexo <salida.pdf>]` completa los diagramas por módulo (2.3) con PK, FK y campos principales, y arma el anexo de la vista integral (requiere Graphviz, poppler y `pypdf`):
   - página 1, **mapa de todas las tablas en hoja A1 horizontal**: `fdp` deja juntas las secciones relacionadas y luego cada sección se separa como bloque hasta ocupar la hoja, para que no queden amontonadas ni con espacios vacíos; un color de línea por sección de la tabla padre, con leyenda; las secciones sin relaciones con otras (o con relaciones solo internas) van en una columna a la derecha;
   - páginas siguientes, **una por sección en A3 horizontal real**, con PK y FK de cada tabla; las tablas de otras secciones aparecen punteadas;
   - se omiten las secciones sin columnas ni relaciones, que solo mostrarían cajas sueltas;
   - el script informa la letra efectiva del mapa; debe quedar en 7 pt o más.
   El título sale del `titulo` del encabezado ("Diccionario de Datos del … (SIGLA)" → "Diccionario de Datos del SIGLA") o de `--titulo`.

## Variables y modo entrega

- `--vars <archivo.yaml>`: reemplaza `{{clave}}` en el `.md` con los valores del YAML. Se usa para datos que no deben versionarse (teléfono y correo de soporte). El YAML se guarda fuera del repositorio, en la carpeta de documentación institucional.
- `--entrega`: genera solo si el documento está completo. Bloquea con marcas del protocolo, variables `{{…}}` sin valor, comentarios `CAPTURA` sin imagen, imágenes que no existen o diagramas con letra efectiva menor de 7 pt. Si bloquea, imprime `NO GENERADO`, la lista de motivos y sale con código 2.
- Sin `--entrega` el build genera igual y solo advierte (borradores de trabajo).

## Tablas y saltos de página

- Anchos de columna calculados según el contenido; columnas de números o códigos cortos angostas, columnas descriptivas anchas.
- Encabezado de tabla repetido en cada página; filas que no se parten; tablas breves (≤ 20 filas y ≤ 1200 caracteres) no se separan.
- El índice de contenido y la glosa de licencia ocupan páginas propias; el resto del cuerpo fluye sin saltos forzados (`--sin-saltos` desactiva estos saltos).
- Párrafos del cuerpo de varias líneas justificados; no se justifican textos breves (< 160 caracteres), párrafos con saltos de línea manuales, títulos, imágenes ni celdas de tabla.

## Informe técnico (formato institucional)

Los informes del expediente que se tramitan como documento (por ejemplo, el de determinación de licencia) siguen el formato de Informe Técnico de la entidad, no el de documento con portada. `scripts/build_informe.py <informe.md> <salida> --membrete <plantilla.docx> [--pdf] [--entrega]`:

- **Membrete:** se toma de un .docx institucional de la unidad (cabecera, pie y márgenes), que queda fuera del repositorio. El cuerpo se reemplaza y el estilo Normal no se toca, porque lo usa el membrete.
- **Encabezado** desde el YAML: `numero` (con el número en blanco, que asigna el SGD), `a` y `de` (nombre y cargo), `asunto`, `referencias` (numeradas (1), (2)…), `fecha` y `cc` (opcional).
- **Estructura:** texto o cuerpo del informe; `## I. ANTECEDENTES`, `## II. ANÁLISIS` (con `### 2.1 …`), `## III. CONCLUSIONES`, `## IV. SUGERENCIA`, `## V. ANEXOS`; luego Atentamente, espacio para la firma digital, nombre y cargo, c.c. (solo si hay copias) y ARCHIVO.
- **Letra:** Arial 11 en todo el texto; tablas en 9.5 pt con cabecera sombreada `D9E2F3`, anchos fijos y cabecera repetida en cada página. Los títulos no quedan solos al final de una página.
- **`--entrega`:** no genera si quedan marcas del protocolo o variables sin valor.

## Salida

Fuera del repositorio del proyecto (p. ej. la carpeta de documentación institucional). Los derivados no se versionan en el repositorio del código.
