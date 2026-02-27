import os
from datetime import datetime

def crear_carpeta_facturas(ruta_base, ciclo):

    hoy = datetime.now()

    carpeta = f"{hoy.year}-{hoy.month:02d}-{ciclo}"
    ruta_final = os.path.join(ruta_base, carpeta)

    os.makedirs(ruta_final, exist_ok=True)

    return ruta_final