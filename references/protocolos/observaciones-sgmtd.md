# Protocolo: levantar observaciones de la SGMTD

Se aplica cuando la Sub Gerencia de Modernización y Transformación Digital (SGMTD) devuelve el expediente del Anexo N°04 con observaciones. Recoge lo aprendido en las dos rondas de observaciones del SGI (2026-12-21 y 2026-12-22). Cada observación recibida, con su causa, solución y prevención, está en `observaciones-catalogo.md`. Ese catálogo también sirve para revisar un expediente antes de su primera entrega.

## 1. Analizar antes de corregir

1. Copiar cada observación tal como llegó (texto o captura) y ubicar el documento y la sección.
2. Buscarla en `observaciones-catalogo.md`: si ya ocurrió, aplicar su solución y su prevención. Revisar también si ya se atendió en una ronda anterior. Si se repite, buscar la causa real: por ejemplo, capturas que siguen ilegibles o una referencia interna que reapareció en otro documento.
3. Buscar el mismo problema en **todos** los documentos del expediente, no solo donde se señaló.
4. Entregar el análisis y la propuesta en texto y esperar la aprobación (regla "estructura primero" del proyecto). Lo que dependa de una persona (quién hace una acción en el sistema, datos de contacto, nombre definitivo del repositorio) se pregunta; no se supone.

## 2. Versión del documento

Mientras el expediente no esté aprobado, cada documento sigue en `version_documento: 0.1.0`. Una ronda de observaciones **no sube la versión**: se registra como revisión con fecha (ver `versiones-y-entregas.md`, sección 2.1).

## 3. Lista de control

**Contenido**
- **Autocontenido.** El entregable no remite a archivos que la SGMTD no tiene: notas internas (`contexto.md`, `CLAUDE.md`, `docs/` de desarrollo), archivos `.md` del repositorio o decisiones internas (`DEC-*`). Se cita el código (clase, componente o carpeta) o el propio expediente (documento y sección). El repositorio se nombra con su nombre definitivo, sin más detalles.
- **Sin marcas** (`PENDIENTE`, `POR-CONFIRMAR`, `Por revisar`). Se resuelven, se reescriben como requisito o se pasan al sustento (`no-inventar.md`, sección 4). `--entrega` lo comprueba.
- **Actores y casos de uso desde el sistema.** Los actores salen de los roles y permisos reales. Cada caso de uso describe una acción que existe en el código, y sus flujos alternos salen de las validaciones del formulario y del controlador. Si una pantalla ya no hace algo (por ejemplo, registrar en el SGD), el caso de uso se mueve al módulo que sí lo hace.
- **Sin compromisos ajenos.** No se recomienda a otras áreas lo que les toca decidir (por ejemplo, "corresponde revisión de Asesoría Jurídica"). Tampoco se fijan plazos ni responsables que no consten en un documento.
- **Pruebas ejecutadas.** Cada caso tiene resultado, evidencia y ejecutor (`no-inventar.md`, regla 3). El reporte de pruebas va como anexo.
- **Datos de contacto** con `{{variable}}` y `--vars`, nunca en el repositorio.

**Redacción**
- Sin raya (`—`): se usan coma, dos puntos o paréntesis. Frases cortas.
- Celdas vacías de tabla con `-`.
- Las precisiones internas (por qué se decidió algo, quién y cuándo) van en el `*-sustento.md`, no en el entregable.

**Forma** (`build-gorehco.md`)
- Diagramas vectoriales con letra efectiva de al menos 7 pt; si no cabe, se divide por módulo o se simplifica.
- Capturas según el criterio de la sección "Diagramas e imágenes legibles en cualquier visor": formularios y listados cortos en una sola imagen, y solo los listados extensos en dos piezas. Los datos personales se ocultan con `scripts/capturas.py` y los originales quedan fuera del repositorio.
- Portada con espacio para la firma digital.

## 4. Generar y comparar

1. Generar con `--entrega` en una carpeta **nueva**: `expediente-<sigla>-<versión del software>-rev-<AAAA-MM-DD>/`. La carpeta anterior no se toca, para poder comparar.
2. Comprobar sobre los PDF:
   - `pdfimages -list <pdf> | grep -c jpeg` da 0;
   - `pdftotext <pdf> - | grep -c "—"` da 0, y tampoco aparecen el nombre interno del repositorio, rutas a `.md` ni marcas;
   - `pdftoppm -r 96 -f <p> -l <p> -png <pdf> <salida>` en las páginas observadas: se leen sin zoom.
3. Informar al usuario el estado de cada observación (resuelta, o qué falta y de quién depende).

## 5. Registrar

- En cada `*-sustento.md`, agregar la sección `## Revisión <AAAA-MM-DD> (<n>.ª ronda de observaciones de la SGMTD)` con lo cambiado y su fuente.
- En el `CHANGELOG.md` del proyecto, una línea por ronda: tipo Z (documentación) y versión del documento sin cambio.
- Si la observación es nueva, agregarla a `observaciones-catalogo.md` (código `OBS-NN`, origen, ronda, causa, solución, prevención).
- Lo que el usuario confirma o decide (quién hace una acción, qué se mantiene) se escribe en el documento y, si cambia alcance o licencia, en `decisiones.md`.
