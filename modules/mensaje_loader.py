def cargar_mensaje(ruta="mensaje_whatsapp.txt"):
    """
    Carga el mensaje desde un archivo .txt.
    Soporta el placeholder {cliente} que se reemplaza por el nombre real.
    """
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"⚠️  No se encontró '{ruta}'. Usando mensaje por defecto.")
        return "Hola {cliente} 👋\nAdjuntamos su factura correspondiente."


def formatear_mensaje(plantilla, cliente):
    """
    Reemplaza {cliente} en la plantilla por el nombre real del cliente.
    """
    return plantilla.replace("{cliente}", str(cliente))