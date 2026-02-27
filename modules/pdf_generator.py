from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Spacer, Paragraph
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from datetime import timedelta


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
    # ENCABEZADO
    # =========================
    empresa = Paragraph(
        "Mega rápido<br/>"
        "Calle 11b #11-30<br/>"
        "Barrio las flores<br/>"
        "Tel: 3025142338",
        styles["Normal"]
    )

    titulo = Paragraph(
        "<b><font size=18>FACTURA</font></b>",
        styles["Normal"]
    )

    encabezado = Table([[empresa, titulo]],
                       colWidths=[350, 200])

    encabezado.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
    ]))

    elementos.append(encabezado)
    elementos.append(Spacer(1, 25))

    # =========================
    # DATOS CLIENTE
    # =========================
    numero_paragraph = Paragraph(
        f"<b><font size=14>{datos['numero']}</font></b>",
        styles["Normal"]
    )

    info_data = [
        ["CLIENTE", datos["cliente"], "N°", numero_paragraph],
        ["CEDULA", datos["cedula"], "FECHA", datos["fecha_emision"]],
        ["DIRECCION", datos["direccion"], "VENCIMIENTO", datos["fecha_vencimiento"]],
        ["TELEFONO", datos["telefono"], "", ""],
    ]

    tabla_info = Table(info_data,
                       colWidths=[90, 230, 120, 110])

    tabla_info.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
    ]))

    elementos.append(tabla_info)
    elementos.append(Spacer(1, 20))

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

    tabla_detalle = Table(detalle_data,
                          colWidths=[40, 240, 80, 90, 90])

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
    # TOTAL DERECHO (REFERENCIA)
    # =========================
    ancho_totales = [250, 150, 140]

    total_data = [
        ["", "Total", f"COP {datos['total']:,.0f}"],
    ]

    tabla_total = Table(total_data,
                        colWidths=ancho_totales)

    tabla_total.setStyle(TableStyle([
        ("GRID", (1, 0), (2, 0), 0.5, colors.grey),
    ]))

    elementos.append(tabla_total)
    elementos.append(Spacer(1, 15))

    # =========================
    # SUSPENSIÓN DERECHA
    # =========================
    fecha_suspension = datos["fecha_vencimiento"] + timedelta(days=1)

    suspension = Table(
        [["SUSPENSIÓN A PARTIR DE:", str(fecha_suspension)]],
        colWidths=[150, 140]
    )

    suspension.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
        ("FONTNAME", (0, 0), (0, 0), "Helvetica-Bold"),
    ]))

    elementos.append(suspension)
    elementos.append(Spacer(1, 15))

    # =========================
    # TOTAL A PAGAR (MISMO ANCHO)
    # =========================
    pago_data = [
        ["TOTAL A PAGAR:", f"$ {datos['total']:,.2f}"]
    ]

    tabla_pago = Table(pago_data,
                       colWidths=ancho_totales[1:])

    tabla_pago.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#4F73B7")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 14),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))

    elementos.append(tabla_pago)
    elementos.append(Spacer(1, 40))

    # =========================
    # FIRMA DERECHA (SIN HTML)
    # =========================
    firma_paragraph = Paragraph(
        "Mega rápido<br/><b>Firma</b>",
        styles["Normal"]
    )

    firma = Table([[firma_paragraph]],
                   colWidths=[540])

    firma.setStyle(TableStyle([
        ("ALIGN", (0, 0), (0, 0), "RIGHT"),
    ]))

    elementos.append(firma)

    # =========================
    # GENERAR PDF
    # =========================
    doc.build(elementos)