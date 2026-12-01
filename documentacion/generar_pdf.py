"""Genera el PDF del reporte a partir de su fuente Markdown."""

from __future__ import annotations

import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle

DIRECTORIO = Path(__file__).resolve().parent
FUENTE = DIRECTORIO / "Reporte_Final_Mochila01.md"
SALIDA = DIRECTORIO / "Reporte_Final_Mochila01.pdf"


def _registrar_fuentes() -> tuple[str, str, str]:
    """Registra fuentes Unicode disponibles en Windows o Linux."""
    candidatos = (
        (Path("C:/Windows/Fonts/arial.ttf"), Path("C:/Windows/Fonts/arialbd.ttf"),
         Path("C:/Windows/Fonts/consola.ttf")),
        (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
         Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
         Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")),
    )
    for normal, negrita, mono in candidatos:
        if normal.is_file() and negrita.is_file() and mono.is_file():
            pdfmetrics.registerFont(TTFont("ReporteSans", str(normal)))
            pdfmetrics.registerFont(TTFont("ReporteSansBold", str(negrita)))
            pdfmetrics.registerFont(TTFont("ReporteMono", str(mono)))
            return "ReporteSans", "ReporteSansBold", "ReporteMono"
    return "Helvetica", "Helvetica-Bold", "Courier"


def _inline(texto: str) -> str:
    """Convierte marcado Markdown en etiquetas compatibles con ReportLab."""
    texto = html.escape(texto.strip())
    texto = re.sub(r"`([^`]+)`", r'<font name="ReporteMono">\1</font>', texto)
    texto = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texto)
    texto = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", texto)
    texto = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", texto)
    return texto


def _columnas_tabla(filas: list[list[str]], ancho: float, estilos: dict) -> Table:
    celdas = [[Paragraph(_inline(celda), estilos["tabla"]) for celda in fila] for fila in filas]
    cantidad = max(len(fila) for fila in filas)
    tabla = Table(celdas, colWidths=[ancho / cantidad] * cantidad, repeatRows=1, hAlign="LEFT")
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dce8ee")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#142d3a")),
        ("FONTNAME", (0, 0), (-1, 0), estilos["negrita"]),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#9aadb6")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return tabla


def convertir(fuente: Path = FUENTE, salida: Path = SALIDA) -> Path:
    """Interpreta los elementos usados en el reporte y escribe el PDF."""
    normal, negrita, mono = _registrar_fuentes()
    base = getSampleStyleSheet()
    estilos = {
        "normal": ParagraphStyle("Reporte", parent=base["BodyText"], fontName=normal,
                                fontSize=8.5, leading=12, spaceAfter=6),
        "negrita": negrita,
        "mono": mono,
        "tabla": ParagraphStyle("Tabla", parent=base["BodyText"], fontName=normal,
                                fontSize=6.5, leading=8, spaceAfter=0),
        "codigo": ParagraphStyle("Codigo", parent=base["Code"], fontName=mono,
                                 fontSize=6.5, leading=8, leftIndent=6, rightIndent=6),
    }
    for nivel, nombre, tamano in ((1, "h1", 19), (2, "h2", 14), (3, "h3", 11)):
        base.add(ParagraphStyle(f"reporte_{nombre}", parent=base["Heading1"], fontName=negrita,
                                fontSize=tamano, leading=tamano + 3, spaceBefore=12,
                                spaceAfter=7, keepWithNext=True))
    base.add(ParagraphStyle("portada", parent=base["Title"], fontName=negrita,
                            fontSize=20, leading=25, alignment=TA_CENTER, spaceAfter=14))

    documento = SimpleDocTemplate(
        str(salida), pagesize=A4, rightMargin=1.5 * cm, leftMargin=1.5 * cm,
        topMargin=1.7 * cm, bottomMargin=1.5 * cm, title=fuente.stem.replace("_", " "),
    )
    ancho = A4[0] - 3 * cm
    lineas = fuente.read_text(encoding="utf-8").splitlines()
    contenido = []
    parrafo: list[str] = []
    en_codigo = False
    codigo: list[str] = []
    indice = 0

    def vaciar_parrafo() -> None:
        if parrafo:
            contenido.append(Paragraph(_inline(" ".join(parrafo)), estilos["normal"]))
            parrafo.clear()

    while indice < len(lineas):
        linea = lineas[indice]
        if linea.startswith("```"):
            vaciar_parrafo()
            if en_codigo:
                contenido.append(Preformatted("\n".join(codigo), estilos["codigo"], maxLineLength=100))
                contenido.append(Spacer(1, 5))
                codigo.clear()
            en_codigo = not en_codigo
            indice += 1
            continue
        if en_codigo:
            codigo.append(linea)
            indice += 1
            continue

        imagen = re.match(r"!\[([^]]*)\]\(([^)]+)\)", linea.strip())
        if imagen:
            vaciar_parrafo()
            archivo = (fuente.parent / imagen.group(2)).resolve()
            if not archivo.is_file():
                raise FileNotFoundError(f"No se encontró la imagen del reporte: {archivo}")
            figura = Image(str(archivo))
            figura._restrictSize(ancho, 10 * cm)
            contenido.extend((figura, Paragraph(_inline(imagen.group(1)), estilos["normal"])))
            indice += 1
            continue

        if linea.startswith("|"):
            vaciar_parrafo()
            filas = []
            while indice < len(lineas) and lineas[indice].startswith("|"):
                celdas = [celda.strip() for celda in lineas[indice].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", celda.replace(" ", "")) for celda in celdas):
                    filas.append(celdas)
                indice += 1
            if filas:
                contenido.append(_columnas_tabla(filas, ancho, estilos))
                contenido.append(Spacer(1, 7))
            continue

        encabezado = re.match(r"^(#{1,3})\s+(.+)$", linea)
        if encabezado:
            vaciar_parrafo()
            nivel = len(encabezado.group(1))
            estilo = "portada" if nivel == 1 and not contenido else f"reporte_h{nivel}"
            contenido.append(Paragraph(_inline(encabezado.group(2)), base[estilo]))
        elif not linea.strip() or linea.strip() == "---":
            vaciar_parrafo()
        elif linea.lstrip().startswith(("- ", "* ")):
            vaciar_parrafo()
            contenido.append(Paragraph("• " + _inline(linea.lstrip()[2:]), estilos["normal"]))
        elif re.match(r"^\d+\.\s", linea):
            vaciar_parrafo()
            contenido.append(Paragraph(_inline(linea.strip()), estilos["normal"]))
        else:
            parrafo.append(linea.strip())
        indice += 1

    vaciar_parrafo()
    salida.parent.mkdir(parents=True, exist_ok=True)
    documento.build(contenido)
    return salida


if __name__ == "__main__":
    print(convertir())
