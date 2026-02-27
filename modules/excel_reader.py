import pandas as pd

def leer_excel(ruta_excel):
    df = pd.read_excel(ruta_excel)
    return df