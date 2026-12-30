# Changelog

## 0.9.0 — 2026-12-29 (borrador, no publicado)

- `build_docx.py`: opción `firmas: false` (portada solo con el título o `titulo_portada`, sin logo, versión, fecha ni firmas) para documentos que no requieren aprobación.
- `build_docx.py`: modo `formato: anexo` (sin portada, índice ni saltos; A4 horizontal; título en el cuerpo) para la matriz de dependencias y otros formatos de la directiva. Plantilla de la matriz y `build-gorehco.md` actualizadas.
- Catálogo de observaciones: tercera ronda del SGI (OBS-21 a OBS-26): extracción limpia de un repositorio compartido, anexo omitido y elevación formal, contacto institucional, titularidad y cesiones, Anexo N°02 y anexo de seguridad y datos personales.

## 0.8.0 — 2026-12-22 (borrador, no publicado)

- Protocolo nuevo `observaciones-sgmtd.md`: analizar, buscar el problema en todo el expediente, lista de control (autocontenido, sin marcas, actores desde permisos, sin raya, capturas, pruebas), carpeta `…-rev-<fecha>` y verificación sobre los PDF.
- Catálogo `observaciones-catalogo.md`: 20 observaciones de las dos rondas del SGI (OBS-01 a OBS-20), con origen (SGMTD, responsable o revisión propia), causa, solución y cómo prevenirlas; sirve también para revisar un expediente antes de su primera entrega.
- `versiones-y-entregas.md` 2.1: el documento sigue en 0.1.0 hasta su aprobación; cada ronda de observaciones es una revisión con fecha.
- `scripts/capturas.py` (antes en `munis/docs/sgi/_build/`): oculta datos personales, recorta y divide capturas; los documentos se leen de la clave `documentos:` de `capturas.yaml`.
- Criterio para capturas en `build-gorehco.md`: formularios y listados cortos en una sola imagen; solo los listados extensos en dos piezas.
- `SKILL.md`: modo "levantar observaciones".
- `scripts/build_informe.py`: genera un Informe Técnico con el formato institucional (membrete de una plantilla .docx, encabezado A/DE/ASUNTO/REFERENCIA/FECHA, partes I a V, firma, c.c. y ARCHIVO, Arial 11) desde un .md. El informe de determinación de licencia (`plantillas/licenciamiento.md`, B) pasa a esa estructura; regla en `build-gorehco.md`, "Informe técnico".
- `scripts/generar_er.py` (antes en `munis/docs/sgi/_build/`): diagramas ER por módulo con PK, FK y campos, y anexo integral con el mapa en A1 (`fdp` y reparto de secciones como bloques para ocupar la hoja, color de línea por sección) y una página A3 real por sección; omite secciones sin columnas ni relaciones; título desde el encabezado o `--titulo`. Requiere `pypdf`. Estructura esperada del diccionario en `plantillas/documentos-anexo-04.md` y regla en `build-gorehco.md` (6).

## 0.7.1 — 2026-12-22 (borrador, no publicado)

- `build_docx.py`: la última imagen de una figura se mantiene en la misma página que su leyenda (`keep_with_next`); las piezas de una captura dividida pueden quedar en páginas distintas.
- Criterio para capturas (segunda observación de la SGMTD): una captura de pantalla completa impresa a 15.5 cm queda al 17-35 % y no se lee sin ampliar; se divide en piezas a ancho de página o se recorta a la zona que se explica (ejemplo en `munis/docs/sgi/_build/capturas.py`).

## 0.7.0 — 2026-12-21 (borrador, no publicado)

- Protocolo no inventar, sección 4 "Entregable sin marcas": las marcas viven solo en el sustento; lo futuro se escribe como requisito o acción con responsable.
- `build_docx.py --entrega`: no genera si hay marcas, variables sin valor, capturas faltantes o diagramas con letra < 7 pt (código de salida 2).
- `build_docx.py --vars <yaml>`: inyecta `{{clave}}` con datos que no se versionan (contacto de soporte).
- Diagramas entidad-relación con atributos: bloque `tabla { tipo campo PK|FK }` dibujado como cuadro con llaves, campos y tipos; relaciones de la PK a la FK.
- macOS: la exportación a PDF corre como macro dentro de LibreOffice con un perfil temporal (macOS bloquea su Python interno desde la terminal).

## 0.6.0 — 2026-12-21 (borrador, no publicado)

- Diagramas vectoriales: `mermaid_render.py` genera SVG (+ PNG de respaldo a 300 ppi) y `build_docx.py` lo inserta en el Word; LibreOffice lo exporta al PDF como vector. Atiende la observación de la SGMTD (diagramas ilegibles en el visor del SGD).
- Dibujo a tamaño de página: orientación que menos reduce, nombres de tabla partidos en `_`, rutas cortadas después de `/`, secuencia dibujada a 15.5 cm; nunca se agranda un diagrama.
- Advertencia de letra efectiva menor de 7 pt (`render_info`).
- PDF sin compresión con pérdida ni reducción de resolución; logo en PNG de 1099 px (`assets/logo_gorehco.png`).
- Portada: tabla de firmas con filas de al menos 2.6 cm para la firma digital.
- `build_docx.py` encuentra el Python de LibreOffice en macOS.

## 0.5.0 — 2026-11-18 (borrador, no publicado)

- `scripts/iniciar_proyecto.py`: Fase 0 en un comando (herramientas, enlace de la skill, datos del proyecto, diagnóstico automático, estructura `docs/<sigla>/`, sección en `CLAUDE.md`). No sobrescribe ni hace commits; autores anonimizados en el archivo.
- `references/protocolos/nuevo-proyecto.md`: procedimiento completo (Fases 0 a 5) y lecciones del SGI.
- Modo "inicializar" de `SKILL.md` remite al protocolo.

## 0.4.0 — 2026-11-16 (borrador, no publicado)

- Directiva aprobada: se registran la RGG N°429-2026-GRH/GGR (21/09/2026) y el PDF firmado de la directiva en `v1.0/originales/` con su SHA-256.
- Vigencia desde el 22/09/2026 (numeral 10.1); plazo del 11.1 estimado al 17-18/12/2026, cómputo exacto POR-CONFIRMAR.
- Validador registrado: Ing. Walther Raul II Benjamin Aguirre Tello; 13 eventos `REVALIDAR` (`EVT-20261117-001` a `013`) con vigencia verificada.
- Comparación del PDF firmado con la extracción literal: misma redacción salvo el numeral 3.13 (D.S. N°098-2025-PCM). Las 13 reglas sin cambio de texto; `vigencia: VIGENTE` y página del PDF firmado (`pagina_pdf_oficial`).

## 0.3.5 — 2026-11-12 (borrador, no publicado)

- El `.docx` final se guarda desde LibreOffice tras calcular el índice de contenido: Word muestra el índice sin tener que actualizar campos (antes solo el PDF lo traía). Se retira `updateFields`.
- `uno_pdf.py`: opción `--docx-actualizado`.
- Se omiten las líneas de navegación del repositorio (`Sube a: …`) al construir.

## 0.3.4 — 2026-11-12 (borrador, no publicado)

- Justificado selectivo: no se justifican párrafos con saltos de línea manuales ni textos breves (< 160 caracteres), que se estiraban (p. ej. notas con listas cortas).

## 0.3.3 — 2026-11-12 (borrador, no publicado)

- Índice de contenido y glosa de licencia en páginas propias (salto antes del primer y del segundo encabezado de mayor nivel); el resto fluye.
- Párrafos de texto del cuerpo justificados (no títulos, imágenes ni celdas de tabla).

## 0.3.2 — 2026-11-12 (borrador, no publicado)

- Saltos de página: solo el índice de contenido ocupa página propia; el cuerpo empieza en página nueva y luego fluye sin saltos por sección (evita hojas con pocas líneas). `--sin-saltos` desactiva también ese salto.

## 0.3.1 — 2026-11-12 (borrador, no publicado)

- Cada sección general (encabezado de mayor nivel) empieza en página nueva; opción `--sin-saltos` para documentos breves.
- Tablas: anchos de columna calculados según el contenido (palabra más larga del encabezado y del cuerpo; resto proporcional al texto), diseño fijo, fila de encabezado repetida en cada página, filas que no se parten y tablas breves que no se separan de su encabezado.
- Separación entre la cabecera de página y el cuerpo.
- Listas dentro de recuadros de nota se muestran como viñetas.

## 0.3.0 — 2026-11-12 (borrador, no publicado)

- `scripts/build_docx.py`: construye Word y PDF con formato GOREHCO desde un `.md` (portada con tabla de firmas, cabecera con logo y `Página X de N`, pie, índice de contenido, tablas con estilo, imágenes ajustadas, advertencias de capturas e imágenes faltantes y de marcas POR-CONFIRMAR).
- `scripts/mermaid_render.py`: diagramas Mermaid (erDiagram, flowchart/graph, stateDiagram, sequenceDiagram) a PNG con Graphviz y matplotlib, sin navegador.
- `scripts/uno_pdf.py`: exportación a PDF con LibreOffice actualizando índices y campos.
- Limitaciones conocidas: no numera figuras ni tablas automáticamente; no genera índices de figuras y tablas ni hoja de control de cambios.

## 0.2.0 — 2026-11-10 (borrador, no publicado)

- Extracción literal `directiva-literal.md` generada automáticamente del .docx (`scripts/extraer_docx.py`), con la numeración de Word reconstruida: 121/121 rótulos coinciden con el render del .docx.
- La extracción anterior se renombra `resumen-lectura.md` y se marca como resumen (no citar). Sus capítulos pasan a numeración romana (I–XII), como en el original.
- Primera sesión de validación (2026-11-09): 6.9.2, 7.3.2, 7.3.2 a) y 7.3.2 b) VALIDADO; 6.9.1 OBSERVADO (duda originada en el resumen, no en el texto citado). Revisor NO-REGISTRADO por decisión del validador.
- Protocolo de validación: admite revisor NO-REGISTRADO.
- Segunda sesión (2026-11-10/11): 6.9.1 VALIDADO tras la extracción literal; 7.3.3 a)–c) y 7.3.4 a)–c) VALIDADO tal como se presentaron. 11.1 y 11.1 a) VALIDADO el 2026-11-11: las 13 reglas piloto quedan validadas (vigencia POR-CONFIRMAR).
- Corrección en 11.1 a): la observación sobre el rótulo "a." era un error de la conversión inicial; el .docx y el PDF muestran a) y b).
- `CLAUDE.md` con reglas de mantenimiento del repositorio (estructura primero, git, no inventar, normativa, validación).
- Hallazgo sobre el original: el .docx tiene numeraciones que Word continúa entre listas distintas (6.1.9–6.1.18, 6.3.3); se reconstruyeron igual que en el render del documento.

## 0.1.0 — 2026-11-09 (borrador, no publicado)

- Originales de la Directiva N°02.S5.DI.SGMTD – V1.0 registrados con SHA-256 (.docx, PDF SGD 7501018, Anexos .docx, Anexo 05 PDF).
- Ficha de la norma (`fuente.yaml`): aprobación y vigencia POR-CONFIRMAR.
- Extracción en Markdown (documento de lectura) y guía de lectura con páginas del PDF.
- 13 reglas piloto en `BORRADOR-IA`: 6.9.1, 6.9.2, 7.3.2, 7.3.2 a), 7.3.2 b), 7.3.3 a), b), c), 7.3.4 a), b), c), 11.1, 11.1 a). Texto citado extraído del .docx y verificado como idéntico en el PDF.
- Protocolos: no inventar, validación de reglas, versiones y entregas, actualización de la norma.
- Plantillas: encabezado con glosa (Anexo 06), documentos del Anexo 04 y 04-A, sustento, índice de proyecto, cumplimiento, licenciamiento (Anexos 03 y 07), paquete de contexto.
- Especificación de construcción Word/PDF (sin script).

### Correcciones respecto de la extracción previa en `SGI/Normativas`
- El numeral de regularización se rotuló como "11.1.1 / 11.1.2"; en el original son los literales a) y b) del 11.1.
- La glosa del Anexo 06 se numeró 1–3; en el original es a)–c).
- Se retiró la afirmación de que el texto se conservaba literal en toda la extracción (parte está resumida).
