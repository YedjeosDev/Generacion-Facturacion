import os
import pandas as pd
from datetime import datetime

def exportar_excel(df, ruta_salida):

    carpeta = datetime.now().strftime("%Y-%m-%d")
    carpeta_final = os.path.join(ruta_salida, carpeta)

    os.makedirs(carpeta_final, exist_ok=True)

    archivo = os.path.join(carpeta_final, "facturacion_generada.xlsx")

    df.to_excel(archivo, index=False)

    return archivo