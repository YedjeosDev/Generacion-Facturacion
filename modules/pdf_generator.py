from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Spacer, Paragraph
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from datetime import timedelta


NOMBRE_EMPRESA = "NexoFactura S.A.S."
DIRECCION_EMPRESA = "Calle 00 #00-00"
CIUDAD_EMPRESA = "Ciudad Central"
TELEFONO_EMPRESA = "300 000 0000"


def generar_pdf(ruta_pdf, datos):

    doc = SimpleDocTemplate(
        ruta_pdf,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    elementos = []

    # =========================
    # ENCABEZADO CON LOGO FICTICIO
    # =========================

    logo_emblem = Paragraph(
        "<font color='white'><b>NF</b></font>",
        styles["Normal"]
    )

    empresa_texto = Paragraph(
        f"<b>{NOMBRE_EMPRESA}</b><br/>"
        f"{DIRECCION_EMPRESA}<br/>"
        f"{CIUDAD_EMPRESA}<br/>"
        f"Tel: {TELEFONO_EMPRESA}",
        styles["Normal"]
    )

    empresa_bloque = Table(
        [[logo_emblem, empresa_texto]],
        colWidths=[80, 270],
        rowHeights=[50]
    )

    empresa_bloque.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#2F5BFF")),
        ("TEXTCOLOR", (0, 0), (0, 0), colors.white),
        ("FONTNAME", (0, 0), (0, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (0, 0), 20),
        ("ALIGN", (0, 0), (0, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    titulo = Paragraph(
        "<b><font size=18>FACTURA</font></b>",
        styles["Normal"]
    )

    encabezado = Table(
        [[empresa_bloque, titulo]],
        colWidths=[350, 200]
    )

    encabezado.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
    ]))

    elementos.append(encabezado)
    elementos.append(Spacer(1, 25))

    # =========================
    # DATOS CLIENTE
    # =========================
    numero = Paragraph(
        f"<b><font size=14>{datos['numero']}</font></b>",
        styles["Normal"]
    )

    info_data = [
    ["CLIENTE", str(datos["cliente"]).upper(), "N°", numero],
    ["CEDULA", str(datos["cedula"]).upper(), "FECHA", datos["fecha_emision"]],
    ["DIRECCION", str(datos["direccion"]).upper(), "VENCIMIENTO", datos["fecha_vencimiento"]],
    ["TELEFONO", str(datos["telefono"]).upper(), "", ""],
    ]

    tabla_info = Table(info_data,
                       colWidths=[90, 230, 120, 110])

    tabla_info.setStyle(TableStyle([

    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
    ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),

    # 🔥 Compactar filas
    ("TOPPADDING", (0, 0), (-1, -1), 2),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),

    ]))

    elementos.append(tabla_info)
    elementos.append(Spacer(1, 19))

    # =========================
    # DETALLE FACTURA
    # =========================
    detalle_data = [
        ["N°", "Producto", "Cantidad", "Tarifa", "Monto"],
        [
            "1",
            datos["producto"],
            str(datos["cantidad"]),
            f"$ {datos['tarifa']:,.0f}",
            f"$ {datos['total']:,.0f}",
        ]
    ]

    tabla_detalle = Table(
        detalle_data,
        colWidths=[40, 240, 80, 90, 90]
    )

    tabla_detalle.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4F73B7")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("ALIGN", (2, 1), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ]))

    elementos.append(tabla_detalle)
    elementos.append(Spacer(1, 25))

    # =========================
    # TABLA TOTAL + SUSPENSIÓN + PAGO
    # =========================
    ancho_total = [250, 150, 140]

    fecha_suspension = datos["fecha_vencimiento"] + timedelta(days=1)

    total_data = [
        ["", "Total", f"COP {datos['total']:,.0f}"],
        ["", "", ""],  # espacio
        ["", "SUSPENSIÓN A PARTIR DE:", str(fecha_suspension)],
        ["", "TOTAL A PAGAR:", f"$ {datos['total']:,.2f}"],
    ]

    tabla_total = Table(
        total_data,
        colWidths=ancho_total
    )

    tabla_total.setStyle(TableStyle([

        # Borde del total
        ("GRID", (1, 0), (2, 0), 0.5, colors.grey),

        # Suspensión
        ("FONTNAME", (1, 2), (1, 2), "Helvetica-Bold"),
        ("ALIGN", (1, 2), (2, 2), "RIGHT"),

        # TOTAL A PAGAR
        ("BACKGROUND", (1, 3), (2, 3), colors.HexColor("#4F73B7")),
        ("TEXTCOLOR", (1, 3), (2, 3), colors.white),
        ("FONTNAME", (1, 3), (2, 3), "Helvetica-Bold"),
        ("FONTSIZE", (1, 3), (2, 3), 14),
        ("ALIGN", (2, 3), (2, 3), "RIGHT"),

        ("TOPPADDING", (1, 3), (2, 3), 10),
        ("BOTTOMPADDING", (1, 3), (2, 3), 10),
    ]))

    elementos.append(tabla_total)
    elementos.append(Spacer(1, 40))

    

    # =========================
    # FIRMA IZQUIERDA
    # =========================
    firma = Paragraph(
        f"{NOMBRE_EMPRESA}<br/><b>Firma</b>",
        styles["Normal"]
    )

    elementos.append(firma)

    # =========================
    # GENERAR PDF
    # =========================
    doc.build(elementos)
