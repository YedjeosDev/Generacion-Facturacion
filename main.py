from modules.config_loader import cargar_config
from modules.excel_reader import leer_excel
from modules.consecutivo import obtener_consecutivo, guardar_consecutivo
from modules.factura_generator import generar_datos_factura
from modules.excel_exporter import exportar_excel
from modules.carpeta_facturas import crear_carpeta_facturas
from modules.telefono_utils import formatear_telefono
from modules.pdf_generator import generar_pdf
from modules.whatsapp_sender import enviar_facturas_masivas

import os


def main():

    print("\n🚀 INICIANDO SISTEMA DE FACTURACIÓN\n")

    # =========================
    # 1. CARGAR CONFIG
    # =========================
    config = cargar_config()

    ruta_excel       = config["RUTAS"]["excel_entrada"]
    salida_excel     = config["RUTAS"]["salida_excel"]
    salida_facturas  = config["RUTAS"]["salida_facturas"]
    ruta_consecutivo = config["RUTAS"]["archivo_consecutivo"]

    prefijo          = config["FACTURACION"]["prefijo"]
    dias_vencimiento = int(config["FACTURACION"]["dias_vencimiento"])

    # =========================
    # 2. LEER EXCEL
    # =========================
    df = leer_excel(ruta_excel)

    if df.empty:
        print("❌ El Excel está vacío")
        return

    # =========================
    # 3. CICLO
    # =========================
    ciclo = str(df["CICLO"].iloc[0]).strip()

    ruta_carpeta_facturas = crear_carpeta_facturas(salida_facturas, ciclo)

    # =========================
    # 4. CONSECUTIVO
    # =========================
    consecutivo = obtener_consecutivo(ruta_consecutivo)

    numeros       = []
    fechas_gen    = []
    fechas_ven    = []
    rutas_pdf     = []
    telefonos_wa  = []

    # =========================
    # 5. GENERAR FACTURAS
    # =========================
    for _, fila in df.iterrows():

        consecutivo += 1

        datos_factura = generar_datos_factura(consecutivo, prefijo, dias_vencimiento)

        numero_factura    = datos_factura["numero"]
        fecha_emision     = datos_factura["fecha_emision"]
        fecha_vencimiento = datos_factura["fecha_vencimiento"]

        telefono_wa    = formatear_telefono(fila["TELEFONO"])
        nombre_cliente = str(fila["CLIENTE"]).replace(" ", "_")
        nombre_pdf     = f"{numero_factura}_{nombre_cliente}.pdf"
        ruta_pdf       = os.path.join(ruta_carpeta_facturas, nombre_pdf)

        datos_pdf = {
            "numero"           : numero_factura,
            "fecha_emision"    : fecha_emision,
            "fecha_vencimiento": fecha_vencimiento,
            "cliente"          : str(fila["CLIENTE"]).upper(),
            "cedula"           : str(fila["CEDULA"]),
            "direccion"        : str(fila["DIRECCION"]).upper(),
            "telefono"         : str(fila["TELEFONO"]),
            "producto"         : str(fila["PRODUCTO"]),
            "cantidad"         : fila["CANTIDAD"],
            "tarifa"           : fila["TARIFA"],
            "total"            : fila["TOTAL"]
        }

        generar_pdf(ruta_pdf, datos_pdf)

        numeros.append(numero_factura)
        fechas_gen.append(fecha_emision)
        fechas_ven.append(fecha_vencimiento)
        rutas_pdf.append(ruta_pdf)
        telefonos_wa.append(telefono_wa)

    # =========================
    # 6. AGREGAR COLUMNAS
    # =========================
    df["NUMERO_FACTURA"]    = numeros
    df["FECHA_GENERACION"]  = fechas_gen
    df["FECHA_VENCIMIENTO"] = fechas_ven
    df["RUTA_FACTURA"]      = rutas_pdf
    df["TELEFONO_WHATSAPP"] = telefonos_wa

    # =========================
    # 7. EXPORTAR EXCEL FINAL
    # =========================
    archivo_generado = exportar_excel(df, salida_excel)

    # =========================
    # 8. GUARDAR CONSECUTIVO
    # =========================
    guardar_consecutivo(ruta_consecutivo, consecutivo)

    print("\n📄 Facturación generada correctamente")
    print(f"📁 Carpeta facturas : {ruta_carpeta_facturas}")
    print(f"📊 Excel control    : {archivo_generado}")

    # =========================
    # 9. CONFIRMAR ENVÍO WHATSAPP
    # =========================
    opcion = input("\n¿Enviar facturas por WhatsApp ahora? (S/N): ")

    if opcion.strip().upper() != "S":
        print("✔ Proceso finalizado sin envío")
        return

    # =========================
    # 10. PREPARAR LISTA ENVÍOS
    # =========================
    lista_envios = []

    for _, fila in df.iterrows():
        lista_envios.append({
            "telefono": fila["TELEFONO_WHATSAPP"].replace("+", ""),
            "ruta_pdf": fila["RUTA_FACTURA"],
            "cliente" : fila["CLIENTE"]
        })

    print(f"\n📱 Iniciando envío a {len(lista_envios)} clientes...\n")

    # =========================
    # 11. ENVIAR POR WHATSAPP
    #     Se pasa archivo_generado para guardar el estado
    #     junto al Excel de reporte (.json)
    # =========================
    enviar_facturas_masivas(
        lista_envios,
        ruta_excel_salida=archivo_generado
    )

    print("\n🏆 PROCESO COMPLETADO")


if __name__ == "__main__":
    main()