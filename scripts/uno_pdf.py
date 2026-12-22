#!/usr/bin/env python3
"""Exporta un .docx a PDF con LibreOffice actualizando índices y campos (UNO).

Uso (Linux, con el Python de LibreOffice):
    python3 uno_pdf.py <entrada.docx> <salida.pdf> [--docx-actualizado <salida.docx>]
--docx-actualizado: guarda además el .docx con el índice de contenido ya calculado
(Word muestra el índice sin necesidad de actualizar campos).

macOS: el Python de LibreOffice no puede ejecutarse desde la terminal (macOS lo cierra con
"Launch Constraint Violation": solo la app puede lanzarlo). Ahí este mismo archivo se ejecuta
como macro dentro de LibreOffice (`macro_exportar`), con los parámetros en variables de entorno
SGI_SRC, SGI_DST y SGI_DOCX. Lo lanza build_docx.py (ver `exportar_pdf_macro`).
"""
import os, subprocess, sys, time
import uno
from com.sun.star.beans import PropertyValue


def prop(n, v):
    p = PropertyValue(); p.Name = n; p.Value = v; return p


def exportar(desktop, src, dst, docx_out=None):
    doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(os.path.abspath(src)), "_blank", 0,
                                       (prop("Hidden", True),))
    try:
        for _ in range(2):
            idx = doc.getDocumentIndexes()
            for i in range(idx.getCount()):
                idx.getByIndex(i).update()
            doc.getTextFields().refresh()
        # Imágenes raster (capturas, logo) sin compresión con pérdida ni reducción de resolución:
        # el visor del SGD las muestra degradadas si el PDF ya las trae en JPEG a baja resolución.
        filtro = uno.Any("[]com.sun.star.beans.PropertyValue", (
            prop("UseLosslessCompression", True),
            prop("ReduceImageResolution", False),
            prop("ExportFormFields", False),
        ))
        args = (prop("FilterName", "writer_pdf_Export"), PropertyValue("FilterData", 0, filtro, 0))
        uno.invoke(doc, "storeToURL", (uno.systemPathToFileUrl(os.path.abspath(dst)), args))
        if docx_out:
            doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(docx_out)), (prop("FilterName", "MS Word 2007 XML"),))
    finally:
        doc.close(True)


def macro_exportar(*_):
    """Punto de entrada como macro de LibreOffice (macOS)."""
    desktop = XSCRIPTCONTEXT.getDesktop()  # noqa: F821 (lo inyecta LibreOffice)
    exportar(desktop, os.environ["SGI_SRC"], os.environ["SGI_DST"], os.environ.get("SGI_DOCX") or None)


g_exportedScripts = (macro_exportar,)


def main(src, dst, docx_out=None):
    port = 2083
    proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--nologo", "--norestore",
                             f"--accept=socket,host=127.0.0.1,port={port};urp;"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        for _ in range(60):
            try:
                ctx = resolver.resolve(f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext")
                break
            except Exception:
                time.sleep(1)
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        exportar(desktop, src, dst, docx_out)
    finally:
        proc.terminate()


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[a.index("--docx-actualizado") + 1] if "--docx-actualizado" in a else None)
