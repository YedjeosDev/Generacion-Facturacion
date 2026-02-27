from datetime import datetime, timedelta

def generar_datos_factura(numero_base, prefijo, dias_vencimiento):

    fecha_emision = datetime.now().date()
    fecha_vencimiento = fecha_emision + timedelta(days=dias_vencimiento)

    numero_factura = f"{prefijo}{numero_base}"

    return {
        "numero": numero_factura,
        "fecha_emision": fecha_emision,
        "fecha_vencimiento": fecha_vencimiento
    }