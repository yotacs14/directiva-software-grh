---
name: directiva-software-grh
description: >-
  Documenta, audita y mantiene software institucional del Gobierno Regional Huánuco conforme a la
  Directiva N°02.S5.DI.SGMTD (desarrollo, documentación, versionamiento, licenciamiento y
  repositorios). Úsala cuando se pida documentar un sistema "según la directiva", preparar o
  actualizar los documentos del Anexo N°04 (manual de usuario, manual de instalación, diccionario
  de datos, documentación técnica) en Markdown dentro del repositorio, sincronizar la documentación
  tras cambios en el código ("actualiza documentación"), revisar o validar reglas de la directiva,
  evaluar la licencia de un software contra el Anexo N°05, generar Word/PDF con formato GOREHCO
  desde los .md, levantar las observaciones de la SGMTD sobre el expediente, auditar el cumplimiento
  o incorporar una nueva versión de la directiva.
---

# Directiva de software institucional — GRH

Versión de la skill: ver `CHANGELOG.md`. Norma cargada: `references/normativa/directiva-02S5/fuente.yaml`.

## Antes de cualquier modo

1. Leer `references/protocolos/no-inventar.md` y aplicarlo a toda salida.
2. Leer `references/normativa/directiva-02S5/fuente.yaml`: la directiva fue aprobada con RGG N°429-2026-GRH/GGR (21/09/2026) y está vigente desde el 22/09/2026 (numeral 10.1). El plazo de 60 días hábiles del 11.1 vence alrededor del 17-18/12/2026; el cómputo exacto está POR-CONFIRMAR.
3. Para ubicar un tema usar `v1.0/guia-lectura.md`; para leer el texto completo, `v1.0/extraccion/directiva-literal.md`; para citar, el original (texto del .docx; página del PDF firmado, `pagina_pdf_oficial`). `resumen-lectura.md` es un resumen y no se usa para citar.
4. Respetar las reglas del repositorio del proyecto (p. ej. "ESTRUCTURA PRIMERO" y reglas de git de su `CLAUDE.md`). Esta skill no ejecuta commits ni crea tags salvo pedido expreso.
5. Armar un paquete de contexto (`references/plantillas/paquete-contexto.yaml`) y cargar solo lo necesario.

## Modos

### inicializar — "documenta según la directiva"
Seguir `references/protocolos/nuevo-proyecto.md` (Fases 0 a 5). Si no existe `docs/<sigla>/`, indicar primero el comando de la Fase 0: `python3 <skill>/scripts/iniciar_proyecto.py <repo>`. Luego:
1. Diagnóstico del repositorio: naturaleza (independiente / utilitario), modalidad, ámbito, si está en producción (si no consta: POR-CONFIRMAR), dependencias externas, documentación existente.
2. Vía de cumplimiento: hitos (7.3.1) o regularización (11.1).
3. Contrastar los insumos existentes contra el código y listar errores.
4. Proponer la estructura `docs/<proyecto>/` (plantillas en `references/plantillas/`) y **esperar aprobación** antes de crear archivos.

### actualizar documentos — "actualiza documentación"
`git diff --name-only` → documentos cuyo `cubre:` coincide → actualizar solo esas secciones y su sustento → registrar en `CHANGELOG.md` del proyecto. Si el documento está `APROBADO`, escribir en `<documento>-propuesta.md` (`references/protocolos/versiones-y-entregas.md`).

### auditar — "¿cumple la directiva?"
Recorrer las reglas aplicables (`reglas/`, según `aplica_a` y `momento`), ejecutar su `verificacion` sobre el repositorio y actualizar `cumplimiento.md`. Reportar bloqueantes y no verificables. Las reglas en `BORRADOR-IA` se usan como lista de control, sin presentarlas como validadas.

### revisar reglas — "revisemos reglas"
Seguir `references/protocolos/validacion-reglas.md`. Solo se registra `VALIDADO` con respuesta expresa del validador en la conversación.

### levantar observaciones — "observaciones de la SGMTD"
Seguir `references/protocolos/observaciones-sgmtd.md`: analizar cada observación y buscar el mismo problema en todo el expediente, proponer en texto y esperar aprobación, corregir con la lista de control, generar con `--entrega` en una carpeta `…-rev-<fecha>/` y verificar. La versión del documento no sube mientras no esté aprobado (0.1.0).

### licenciar — "evalúa la licencia"
Matriz de dependencias desde archivos de bloqueo (`references/dependencias.md`) e informe de determinación contra el Anexo N°05 (`references/plantillas/licenciamiento.md`). Cada celda del Anexo N°05 citada se contrasta con el PDF original (la extracción está SIN-REVISAR).

### construir — "genera Word/PDF de …"
Seguir `references/build-gorehco.md`. Fuente única: el `.md` del documento. Comando: `python3 -I scripts/build_docx.py <doc.md> <carpeta_salida> --pie "<texto con <version>>" --pdf`. Revisar las advertencias que imprime.

### actualizar norma — "salió una nueva versión de la directiva"
Seguir `references/protocolos/actualizacion-norma.md`. La extracción literal se genera con `python3 -I scripts/extraer_docx.py <docx> <salida.md> --pdf-texto <pdftotext.txt>`.

## Estado del contenido de la skill

- Reglas: 13 piloto (6.9, 7.3.2, 7.3.3, 7.3.4, 11.1). Al 2026-11-16: las 13 en `VALIDADO` y `VIGENTE`. El resto de la directiva aún no está descompuesto en reglas.
- Script de construcción: disponible (v0.3.0); sin numeración automática de figuras/tablas ni índices de figuras y tablas.
