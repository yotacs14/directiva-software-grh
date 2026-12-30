# Catálogo de observaciones al expediente del Anexo N°04

Observaciones que recibió el expediente del SGI (`munis`) en sus dos rondas de revisión, con su causa, cómo se resolvieron y cómo prevenirlas. Sirve para:

- revisar un expediente **antes** de su primera entrega, para que no reciba las mismas observaciones;
- reconocer más rápido la causa cuando llega una observación parecida (`observaciones-sgmtd.md`, paso 1).

**Fuente:** la redacción de cada observación está resumida. El texto original lo conserva el proyecto que la recibió. En el SGI, las rondas quedaron registradas en los `*-sustento.md` (secciones "Revisión <fecha>"), en `decisiones.md` y en el `CHANGELOG.md`.

**Origen de cada observación:**
- **SGMTD:** la formuló la Sub Gerencia de Modernización.
- **Responsable:** la detectó el responsable técnico al revisar el expediente antes de reenviarlo.
- **Revisión propia:** se encontró al aplicar esta skill.

## Resumen

| Código | Observación | Origen | Ronda |
|---|---|---|---|
| OBS-01 | Diagramas ilegibles en el visor del SGD | SGMTD | 1.ª |
| OBS-02 | Imágenes poco nítidas en el PDF | Responsable | 1.ª |
| OBS-03 | Capturas que solo se leen con zoom de 200 % | Responsable | 2.ª |
| OBS-04 | Portada sin espacio para la firma digital | Responsable | 1.ª |
| OBS-05 | Secciones con "Pendiente", "Por confirmar" o "Por revisar" | SGMTD | 1.ª |
| OBS-06 | Falta el contacto de soporte | SGMTD | 1.ª |
| OBS-07 | Referencias a archivos que la SGMTD no puede revisar | SGMTD | 2.ª |
| OBS-08 | Nombre interno del repositorio y decisiones internas en el texto | Responsable | 2.ª |
| OBS-09 | Diccionario sin atributos, llaves ni vista integral | SGMTD | 1.ª |
| OBS-10 | Tabla principal ausente y relaciones mal descritas en el diccionario | Responsable | 2.ª |
| OBS-11 | Requisitos no funcionales escritos como propuesta | SGMTD | 1.ª |
| OBS-12 | Casos de uso solo a nivel general | SGMTD | 1.ª |
| OBS-13 | Actores incompletos o con acciones que no les corresponden | Responsable | 2.ª |
| OBS-14 | Casos de uso y flujos que no coinciden con el sistema | Responsable | 2.ª |
| OBS-15 | Plan de pruebas sin ejecutar | SGMTD | 1.ª |
| OBS-16 | Respaldo y restauración sin procedimiento | SGMTD | 1.ª |
| OBS-17 | Informe de licencia extenso o con compromisos ajenos | Responsable | 2.ª |
| OBS-18 | Versión del documento subida en cada ronda | Responsable | 2.ª |
| OBS-19 | Raya "—" en la redacción | Responsable | 2.ª |
| OBS-20 | Datos personales visibles en capturas | Revisión propia | 1.ª |
| OBS-21 | Repositorio compartido sin procedimiento de extracción limpia | SGMTD | 3.ª |
| OBS-22 | Anexo listado en el informe pero no adjunto; levantamiento sin elevación formal | SGMTD | 3.ª |
| OBS-23 | Contacto personal en los manuales y cita a resolución inexistente | SGMTD | 3.ª |
| OBS-24 | Titularidad sin vínculo del personal propio; cesión con errores; externos sin vínculo de época | SGMTD | 3.ª |
| OBS-25 | Anexo N°02 desactualizado y con escritura para externos sin vínculo vigente | SGMTD | 3.ª |
| OBS-26 | Seguridad: rutas sin sesión, paquetes de desarrollo, historial y datos personales | SGMTD | 3.ª |

## Forma del documento

### OBS-01 Diagramas ilegibles en el visor del SGD
- **Documentos:** documentación técnica y diccionario de datos.
- **Causa:** los diagramas eran imágenes más anchas que la página y se reducían al insertarlas, a una letra efectiva de 2.7 pt en el diagrama de secuencia y de 4 a 5 pt en los diagramas entidad-relación. El visor del SGD dibuja las imágenes a baja resolución. En un visor local se leían al 200 %, por eso no se notó antes.
- **Solución:** diagramas en SVG, insertados como vector y dibujados al ancho de la página. Los diagramas que no cabían se dividieron por módulo o se simplificaron.
- **Prevención:** `build_docx.py` advierte cuando la letra baja de 7 pt, y `--entrega` no genera el documento. `pdfimages -list` no debe listar diagramas.

### OBS-02 Imágenes poco nítidas en el PDF
- **Documentos:** todos los que llevan capturas.
- **Causa:** la exportación a PDF comprimía las imágenes con pérdida (95 JPEG en el manual de usuario) y el logo tenía 407 px de ancho.
- **Solución:** exportación sin compresión con pérdida ni reducción de resolución (`uno_pdf.py`) y logo de 1099 px.
- **Prevención:** `pdfimages -list <pdf> | grep -c jpeg` debe dar 0.

### OBS-03 Capturas que solo se leen con zoom de 200 %
- **Documentos:** manual de usuario y manual de instalación.
- **Causa:** capturas de pantalla completa (unos 3400 px, en pantalla retina) impresas a 15.5 cm, es decir al 17-35 % de su tamaño.
- **Solución:**
  - formularios, modales, barras y listados cortos en una sola imagen;
  - listados extensos en dos piezas, una debajo de otra;
  - capturas de terminal recortadas a la zona que se explica.
- **Lección:** dividir todas las capturas anchas tampoco sirve. Alarga el documento (el manual tenía 95 páginas con todas las capturas anchas divididas y 71 con este criterio) y parte formularios que se leen bien enteros. Se decide mirando la página a 96 ppi.
- **Prevención:** `scripts/capturas.py` con `dividir: no` por captura y revisión con `pdftoppm -r 96` (`build-gorehco.md`).

### OBS-04 Portada sin espacio para la firma digital
- **Documentos:** todos.
- **Causa:** las filas Elaborado, Revisado y Aprobado tenían la altura del texto.
- **Solución:** filas de al menos 2.6 cm y columnas de 3.6, 6.2 y 5.7 cm.
- **Prevención:** viene así en `build_docx.py`.

### OBS-18 Versión del documento subida en cada ronda
- **Documentos:** todos.
- **Causa:** cada ronda de observaciones se trató como versión nueva (0.2.0, 0.3.0).
- **Solución:** todos vuelven a 0.1.0. Cada ronda se registra como revisión con fecha.
- **Prevención:** `versiones-y-entregas.md`, sección 2.1.

### OBS-19 Raya "—" en la redacción
- **Documentos:** todos (también en celdas vacías de tabla).
- **Causa:** estilo de redacción ajeno al de la entidad.
- **Solución:** coma, dos puntos o paréntesis, y `-` en celdas vacías.
- **Prevención:** `pdftotext <pdf> - | grep -c "—"` debe dar 0.

## Contenido general

### OBS-05 Secciones con "Pendiente", "Por confirmar" o "Por revisar"
- **Documentos:** todos.
- **Causa:** las marcas del protocolo de trabajo llegaron al entregable.
- **Solución:** cada marca se resolvió con un dato verificado, se reescribió como requisito o acción, o pasó al `*-sustento.md`. Un nombre de estado del sistema que contiene esas palabras (por ejemplo, el estado "Por revisar") no es una marca.
- **Prevención:** `--entrega` bloquea las marcas (`no-inventar.md`, sección 4).

### OBS-06 Falta el contacto de soporte
- **Documentos:** manual de usuario y manual de instalación.
- **Solución:** teléfono y correo del responsable técnico. Como son datos personales, no van al repositorio: se escriben `{{contacto_telefono}}` y `{{contacto_correo}}` y se inyectan al generar con `--vars`.
- **Prevención:** `--entrega` bloquea las variables sin valor.

### OBS-07 Referencias a archivos que la SGMTD no puede revisar
- **Documentos:** documentación técnica, informe de licencia, matriz de dependencias y diccionario.
- **Causa:** el texto remitía a notas internas del repositorio (`00-SGI.md`, `contexto.md`, `CLAUDE.md`, `seguridad.md`, `docs/` de desarrollo) y a una fila "Fuentes técnicas detalladas". La SGMTD revisa el expediente antes de tener acceso al repositorio.
- **Solución:**
  - cada requisito y regla cita la clase, el componente o la carpeta del código que lo implementa;
  - el ámbito del sistema se describe en la documentación técnica (sección 1);
  - los demás documentos remiten a esa sección.
- **Lección:** no conviene anexar esas notas en `.md` o HTML. Son notas de desarrollo y el visor del SGD solo abre PDF. Si la SGMTD necesita el código antes de tener acceso, se entrega un ZIP del repositorio generado con `git archive`.
- **Prevención:** `pdftotext <pdf> - | grep -E "\.md|contexto|CLAUDE"` no debe encontrar nada que el destinatario no tenga.

### OBS-08 Nombre interno del repositorio y decisiones internas en el texto
- **Documentos:** todos.
- **Causa:** el texto usaba el nombre de trabajo del repositorio (`munis`) y citaba decisiones (`DEC-SGI-010`, "decisión del responsable, <fecha>").
- **Solución:** nombre definitivo del repositorio, sin más detalles. Las decisiones quedan en `decisiones.md` y en el sustento.
- **Prevención:** buscar en el PDF el nombre interno y `DEC-`.

## Diccionario de datos

### OBS-09 Diccionario sin atributos, llaves ni vista integral
- **Causa:** los diagramas por módulo eran solo cajas con flechas, faltaban tablas y había columnas que ya no existían.
- **Solución:**
  - diagramas entidad-relación por módulo con PK, FK y campos principales con su tipo;
  - vista integral en un anexo: mapa de todas las tablas en hoja A1, con las secciones relacionadas juntas y un color de línea por sección, y una página A3 por sección con PK y FK; no incluir páginas de secciones sin columnas ni relaciones (revisión 2026-12-22);
  - tablas faltantes agregadas;
  - columnas contrastadas con la base: se agregaron 77 y se retiraron 32.
- **Prevención:** contrastar el diccionario con la base real (`information_schema`) y con las migraciones antes de entregar.

### OBS-10 Tabla principal ausente y relaciones mal descritas
- **Causa:** la tabla principal de un módulo (`proy_requerimientos`) estaba al final, en otra sección, y cinco columnas `requerimiento_id` decían apuntar a otra tabla.
- **Solución:** la tabla principal abre la sección de su módulo, y las relaciones se comprobaron contra los modelos y con un cruce de datos en la base.
- **Prevención:** cada sección empieza por su tabla principal, y cada FK descrita se verifica con un `JOIN` que encuentre la fila padre.

## Documentación técnica

### OBS-11 Requisitos no funcionales escritos como propuesta
- **Solución:** cada requisito indica cómo se cumple y con qué se verificó (prueba, configuración, revisión de seguridad).
- **Prevención:** un requisito no funcional sin evidencia es una propuesta y no va al entregable.

### OBS-12 Casos de uso solo a nivel general
- **Solución:** un diagrama de casos de uso por módulo, casos especificados (actor, precondición, flujo, flujos alternos, postcondición, referencia al manual y al requisito) y diagramas de flujo de los procesos principales.
- **Prevención:** la plantilla del documento pide el nivel general y el detalle por módulo.

### OBS-13 Actores incompletos o con acciones que no les corresponden
- **Causa:** los actores se dedujeron de descripciones y no de los permisos del sistema. Faltó el administrador de la sub gerencia (`asignar.proyectos`), que asigna responsables y genera el memorando. Ese memorando se le había atribuido al Administrador GRI.
- **Solución:** la tabla de actores sale de los roles y permisos reales, y se confirma con el responsable quién hace cada acción.
- **Prevención:** listar los permisos del sistema y las pantallas que protegen antes de escribir los actores.

### OBS-14 Casos de uso y flujos que no coinciden con el sistema
- **Causa:**
  - un caso de uso describía el registro en el SGD desde un módulo que ya solo proyecta el documento (el botón estaba desactivado en el código);
  - los flujos alternos de otro caso no correspondían a las validaciones del formulario;
  - faltaba el flujo de un proceso (modificatorias entre proyectos).
- **Solución:** el caso de uso se movió al módulo que hace la acción, los flujos alternos se escribieron desde las validaciones del formulario y del controlador, y se agregó el flujo que faltaba.
- **Prevención:** cada paso de un caso de uso se comprueba en el componente y el controlador (botón visible, condición, validación). El código comentado no cuenta.

## Pruebas y operación

### OBS-15 Plan de pruebas sin ejecutar
- **Solución:** 11 casos ejecutados con fecha, ejecutor, resultado y evidencia; reporte de pruebas como anexo.
  - Los casos de servidor (HTTPS, página de error, copia y restauración) se ejecutaron por comandos, guardando la salida.
  - Los casos de pantalla los ejecutó el responsable con fichas guiadas, que indican qué captura tomar en cada caso.
- **Lección:** las diferencias con la ficha (datos reales en vez de ficticios, un primer intento rechazado) se anotan tal cual. Si un caso no cumple, se registra y la corrección va como cambio aparte.
- **Prevención:** `no-inventar.md`, regla 3. Sin evidencia el caso queda `PENDIENTE-DE-EJECUCION` y `--entrega` no genera el documento.

### OBS-16 Respaldo y restauración sin procedimiento
- **Solución:** procedimiento paso a paso de copia y restauración, probado copiando y restaurando un esquema y comparando las filas.
- **Prevención:** el manual de instalación incluye el procedimiento y su prueba.

## Licenciamiento

### OBS-17 Informe de licencia extenso o con compromisos ajenos
- **Causa:** el informe explicaba de más, recomendaba la revisión de otra área (Asesoría Jurídica) y fijaba un plazo y un responsable para reemplazar una dependencia.
- **Solución:** consideraciones breves, sin recomendar a otras áreas lo que les toca decidir, y condiciones sin plazos ni responsables que no consten en un documento.
- **Prevención:** `observaciones-sgmtd.md`, lista de control, apartado "Sin compromisos ajenos".

## Datos personales

### OBS-20 Datos personales visibles en capturas
- **Causa:** seis capturas mostraban nombres reales: una columna de responsables, un asiento del cuaderno de obra, descripciones de resoluciones, la firma digital de un PDF y apellidos sueltos. Después aparecieron siglas de una persona y el nombre de un contratista en una captura nueva.
- **Solución:** zonas pixeladas con `scripts/capturas.py`. Los originales quedan fuera del repositorio.
- **Lección:** las capturas que se versionaron antes de ocultar los datos siguen en el historial de git. Conviene revisarlas **antes** del primer commit.
- **Prevención:** revisar cada captura nueva antes de incorporarla (directiva, numeral 6.6).

## Tercera ronda: expediente y repositorio

### OBS-21 Repositorio compartido sin procedimiento de extracción limpia
- **Causa:** el software convive en un repositorio con otros módulos. La matriz declaraba un único juego de dependencias compartido y el manual mostraba variables de otros aplicativos en el `.env`.
- **Solución:** sección "Extracción al repositorio `<sigla>-<nombre>`" en la Documentación técnica: qué se incorpora (código propio, base del framework, componentes compartidos que se usan, dependencias, configuración), qué se excluye y un procedimiento paso a paso con historial nuevo y cambio de credenciales. El alcance del frontend se obtiene con un trazado de importaciones desde el punto de entrada del software, no por carpeta. La matriz separa las dependencias que pasan de las que no se incorporan.
- **Sistemas externos:** un servicio que el software consume por HTTP/JSON (otro software institucional, 6.1.14) no se prohíbe; se nombra igual en todos los documentos, con una sección de interfaz, y queda fuera del repositorio.
- **Prevención:** si el repositorio es compartido, documentar la extracción desde la primera entrega. No mostrar capturas del `.env` de producción.

### OBS-22 Anexo listado en el informe pero no adjunto; levantamiento sin elevación formal
- **Causa:** el informe inicial listaba el Anexo 9 (acta del equipo técnico) y no se cargó al SGD. El levantamiento siguiente fue un informe interno dirigido al gerente, sin documento de elevación por la GRPPAT.
- **Solución:** adjuntar el anexo omitido con la misma numeración; preparar el memorándum del gerente a la GRPPAT para su derivación a la SGMTD (11.1), que además valida los actuados del levantamiento anterior.
- **Prevención:** antes de enviar, comparar la lista de anexos del informe con los archivos cargados en el SGD. Todo levantamiento va con su memorándum de elevación.

### OBS-23 Contacto personal en los manuales y cita a resolución inexistente
- **Causa:** el contacto era un correo y un teléfono personales; la base legal del manual de usuario citaba la resolución que lo aprobaría.
- **Solución:** contacto con unidad, cargo de soporte, correo institucional y atención presencial, inyectado con `--vars`. Sin teléfono si la unidad no tiene uno institucional. Se retira toda cita a actos que aún no existen (6.9.2).
- **Prevención:** el contacto siempre institucional, ligado al cargo y no a la persona.

### OBS-24 Titularidad sin vínculo del personal propio; cesión con errores; externos sin vínculo de época
- **Causa:** se declaró modalidad mixta sin acreditar el vínculo del personal propio; una cesión del Anexo N°01 tenía otro cedente, tres nombres del software y un periodo errado; no se indicó el vínculo de época de los externos.
- **Solución:** citar el contrato (CAS, nombramiento) del personal propio; tabla consolidada de desarrolladores y commits desde el inicio (repositorio y ámbito, agrupando todas las cuentas de cada persona, con periodo); corregir la cesión y volver a firmarla; declarar que los externos no tuvieron vínculo y sustentar la cesión gratuita posterior con el D.L. N°822 (transferencia por escrito, gratuita, sobre obra ya creada; derechos morales del autor).
- **Prevención:** generar cada Anexo N°01 desde una plantilla con los datos verificados en git (fechas y commits), un solo nombre del software, y revisar el cedente antes de la firma.

### OBS-25 Anexo N°02 desactualizado y con escritura para externos sin vínculo vigente
- **Causa:** el formato pedía Escritura para colaboradores sin contrato vigente, tenía nombres incompletos, versiones y tecnologías desactualizadas, menciones a archivos internos y un nombre de repositorio fuera del estándar.
- **Solución:** Escritura o Mantenimiento solo para personal con vínculo vigente (6.1.12, 6.5.1, 7.2.1), con nombre completo, cuenta y correo institucional; tecnologías iguales a las del manual de instalación; nombre `<sigla-entidad>-<nombre-corto>` (en el GRH, Memorándum Múltiple N°887-2026-GRH-GGR).
- **Prevención:** actualizar el Anexo N°02 en cada ronda junto con los demás documentos.

### OBS-26 Seguridad: rutas sin sesión, paquetes de desarrollo, historial y datos personales
- **Causa:** la documentación admitía rutas sin sesión y un encabezado Bearer sin validar; paquetes de desarrollo figuraban "en ejecución"; no se acreditó la limpieza del historial ni la rotación de credenciales; faltaba el inventario de datos personales; una librería de hash no tenía propósito declarado.
- **Solución:** anexo propio "Seguridad de la Información y Protección de Datos Personales": controles, cada ruta sin sesión con qué devuelve y su control previsto, estado de los mecanismos de autenticación sin uso, paquetes de desarrollo en `require-dev`, historial nuevo y cambio de credenciales con acta, inventario de tablas con datos personales (campo, finalidad, medidas y trazabilidad real), correspondencia con la NTP ISO/IEC 27001 y propósito de cada librería de hash.
- **Prevención:** incluir este anexo desde la primera entrega; no declarar controles que no existen (la trazabilidad se describe tal como está).

