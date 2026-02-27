from modules.config_loader import cargar_config
from modules.excel_reader import leer_excel
from modules.consecutivo import obtener_consecutivo, guardar_consecutivo
from modules.factura_generator import generar_datos_factura
from modules.excel_exporter import exportar_excel
from modules.carpeta_facturas import crear_carpeta_facturas
from modules.telefono_utils import formatear_telefono
from modules.pdf_generator import generar_pdf

import os


def main():

    # =========================
    # 1. CARGAR CONFIGURACIÓN
    # =========================
    config = cargar_config()

    ruta_excel = config["RUTAS"]["excel_entrada"]
    salida_excel = config["RUTAS"]["salida_excel"]
    salida_facturas = config["RUTAS"]["salida_facturas"]
    ruta_consecutivo = config["RUTAS"]["archivo_consecutivo"]

    prefijo = config["FACTURACION"]["prefijo"]
    dias_vencimiento = int(config["FACTURACION"]["dias_vencimiento"])

    # =========================
    # 2. LEER EXCEL
    # =========================
    df = leer_excel(ruta_excel)

    if df.empty:
        print("❌ El Excel está vacío")
        return

    # =========================
    # 3. OBTENER CICLO
    # =========================
    ciclo = str(df["CICLO"].iloc[0]).strip()

    # =========================
    # 4. CREAR CARPETA FACTURAS
    # =========================
    ruta_carpeta_facturas = crear_carpeta_facturas(
        salida_facturas,
        ciclo
    )

    # =========================
    # 5. OBTENER CONSECUTIVO
    # =========================
    consecutivo = obtener_consecutivo(ruta_consecutivo)

    numeros = []
    fechas_gen = []
    fechas_ven = []
    rutas_pdf = []
    telefonos_wa = []

    # =========================
    # 6. GENERAR FACTURAS
    # =========================
    for _, fila in df.iterrows():

        consecutivo += 1

        # Datos de factura (número + fechas)
        datos_factura = generar_datos_factura(
            consecutivo,
            prefijo,
            dias_vencimiento
        )

        numero_factura = datos_factura["numero"]
        fecha_emision = datos_factura["fecha_emision"]
        fecha_vencimiento = datos_factura["fecha_vencimiento"]

        # Formatear teléfono para WhatsApp
        telefono = formatear_telefono(fila["TELEFONO"])

        # Nombre del PDF
        nombre_cliente = str(fila["CLIENTE"]).replace(" ", "_")
        nombre_pdf = f"{numero_factura}_{nombre_cliente}.pdf"

        ruta_pdf = os.path.join(ruta_carpeta_facturas, nombre_pdf)

        # =========================
        # GENERAR PDF
        # =========================
        datos_pdf = {
        "numero": numero_factura,
        "fecha_emision": fecha_emision,
        "fecha_vencimiento": fecha_vencimiento,
        "cliente": fila["CLIENTE"],
        "cedula": fila["CEDULA"],
        "direccion": fila["DIRECCION"],
        "telefono": fila["TELEFONO"],
        "producto": fila["PRODUCTO"],
        "cantidad": fila["CANTIDAD"],
        "tarifa": fila["TARIFA"],
        "total": fila["TOTAL"]
        }

        generar_pdf(ruta_pdf, datos_pdf)

        # Guardar datos para Excel final
        numeros.append(numero_factura)
        fechas_gen.append(fecha_emision)
        fechas_ven.append(fecha_vencimiento)
        rutas_pdf.append(ruta_pdf)
        telefonos_wa.append(telefono)

    # =========================
    # 7. AGREGAR COLUMNAS
    # =========================
    df["NUMERO_FACTURA"] = numeros
    df["FECHA_GENERACION"] = fechas_gen
    df["FECHA_VENCIMIENTO"] = fechas_ven
    df["RUTA_FACTURA"] = rutas_pdf
    df["TELEFONO_WHATSAPP"] = telefonos_wa

    # =========================
    # 8. EXPORTAR EXCEL FINAL
    # =========================
    archivo_generado = exportar_excel(df, salida_excel)

    # =========================
    # 9. GUARDAR CONSECUTIVO
    # =========================
    guardar_consecutivo(ruta_consecutivo, consecutivo)

    # =========================
    # 10. RESULTADO
    # =========================
    print("\n✅ FACTURACIÓN GENERADA CORRECTAMENTE")
    print(f"📄 Excel de control: {archivo_generado}")
    print(f"📁 Carpeta de facturas: {ruta_carpeta_facturas}")
    print(f"🔢 Último consecutivo usado: {consecutivo}")


if __name__ == "__main__":
    main()