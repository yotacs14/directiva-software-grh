# Plantillas de licenciamiento

## A. Matriz de dependencias y licencias (formato del Anexo N°03) — `licenciamiento/matriz-dependencias.md`

**1. Datos generales**
- Nombre del software / componente:
- Licencia elegida para el software: (POR-CONFIRMAR hasta el informe de determinación)

**2. Matriz de dependencias**

| Capa / Componente (librería, framework, paquete, etc.) | Versión | Licencia de origen | ¿Compatible con la licencia elegida? (Sí/No) |
|---|---|---|---|
| **BACKEND** | | | |
| **FRONTEND** | | | |
| **BASE DE DATOS Y OTROS** | | | |

Columnas adicionales permitidas (no exigidas por el Anexo N°03): `¿Se usa en el código?` (con la ruta que lo importa), `Observación`.

Reglas:
- Versiones y licencias se toman del archivo de bloqueo (`composer.lock`, `package-lock.json`, etc.) o del paquete instalado, nunca de memoria. Ver `../dependencias.md`.
- Licencias comerciales o no estándar (`SEE LICENSE IN …`, URL de tienda) se registran tal cual y se revisa el texto de la licencia.
- Una dependencia declarada pero no importada en el código se registra como "instalada, sin uso".
- **Formato de entrega:** la matriz es un anexo, no un manual: lleva `formato: anexo` en el encabezado YAML y se genera con `build_docx.py` sin portada, índice ni glosa, en hoja horizontal. El cuerpo es solo el título `# ANEXO N°03 - MATRIZ DE DEPENDENCIAS Y LICENCIAS DEL <SIGLA>`, las líneas de nombre del software y licencia elegida, y las tablas BACKEND, FRONTEND y BASE DE DATOS Y OTROS. El método y el resumen van al `*-sustento.md`; las dependencias que no pasan al repositorio, a la Documentación técnica (observación de la SGMTD, 2026-12).

## B. Informe técnico de determinación de licencia — `licenciamiento/informe-determinacion.md`

Base normativa: numerales 6.7.1, 7.3.3 y Anexo N°05. Se redacta con el **formato de Informe Técnico** de la entidad y se genera con `scripts/build_informe.py` (ver `build-gorehco.md`, "Informe técnico"). Encabezado YAML: `numero`, `a`, `de`, `asunto`, `referencias`, `fecha`, `cc`.

- **Texto o cuerpo del informe:** un párrafo que presenta la determinación conforme al numeral 7.3.3.
- **I. ANTECEDENTES:** la directiva (6.7.1 y 7.3.3); naturaleza, ámbito y modo de uso del software (web, escritorio, librería), modalidad de desarrollo y titularidad; informes anteriores que se reemplazan; base documental (Anexo N°05 con su SHA-256 y matriz de dependencias).
- **II. ANÁLISIS:**
  - 2.1 Objetivo.
  - 2.2 Requisitos de selección: obligatorios y deseables, cada uno con su fuente.
  - 2.3 Evaluación de candidatas contra los criterios del Anexo N°05: tabla con los criterios que apliquen (copyleft, uso en red/SaaS, uso propietario sin liberar todo, patentes, traducción oficial). Cada celda debe coincidir con el Anexo N°05 original.
  - 2.4 Compatibilidad con dependencias: compatibles, condicionantes, incompatibles y retiradas.
  - 2.5 Consideraciones técnicas, funcionales y legales.
  - 2.6 Condiciones de implementación (7.3.4): glosas (Anexo N°06), archivo de licencia (Anexo N°07), referencias en el código, dependencias retiradas o por reemplazar.
- **III. CONCLUSIONES:** régimen y licencia (identificador SPDX) y su sustento; alternativa si la hay; compatibilidad de las dependencias; estado de las condiciones. Si ninguna libre es compatible: esquema privativo institucional sustentado (7.3.3 b).
- **IV. SUGERENCIA:** adoptar la licencia y remitir el informe con el expediente a la SGMTD. Sin compromisos de otras unidades.
- **V. ANEXOS:** Anexo N°05 y matriz de dependencias.

## C. LICENCIA.txt (modelo literal del Anexo N°07)

```text
Nombre del software: [Nombre del software]

Entidad titular: [Nombre de la entidad]

Versión del software: [Versión]

Licencia aplicable: [Nombre completo de la licencia libre o abierta]

Archivo de licencia: LICENCIA.txt

El presente software es de titularidad del [Nombre de la entidad] y se libera bajo los términos de la licencia [Nombre completo de la licencia], permitiendo su uso, revisión, modificación, redistribución y reutilización conforme a las condiciones establecidas en dicha licencia.

Las redistribuciones del código fuente deberán conservar la información sobre titularidad, derechos de autor, licencia aplicable y referencia al presente archivo LICENCIA.txt.

Cualquier modificación, derivación o bifurcación del software deberá respetar los términos de la licencia libre o abierta bajo la cual se libera el código fuente.

El presente software se entrega sin garantía de ningún tipo. En ningún caso el [Nombre de la entidad] será responsable por daños, riesgos, perjuicios, pérdida de información, afectación de datos, aplicaciones, infraestructura tecnológica o cualquier consecuencia directa o indirecta derivada del uso, modificación, implementación o redistribución del software.

Se entienden incorporados al presente archivo los términos completos de la licencia [Nombre completo de la licencia], cuyo texto deberá ser incluido a continuación o adjuntado en el mismo repositorio.

[Insertar aquí el texto completo de la licencia libre o abierta aplicable, o incorporar la referencia oficial correspondiente, según corresponda.]
```

Si el software es un módulo dentro de un repositorio mayor, agregar después del modelo una sección **"Ámbito"** con las rutas cubiertas. Esto es una decisión del proyecto (la directiva no regula este caso) y debe constar en `decisiones.md`.

## D. Referencia en archivos fuente (Tabla 2 de la directiva, numeral 7.3.4 c)

```text
/* (…)
@licencia [nombre de la licencia libre o abierta] ver LICENCIA.txt
(…) */
```
```text
''' (…)
@licencia ver LICENCIA.txt
(…) '''
```
