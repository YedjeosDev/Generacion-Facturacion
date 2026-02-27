import configparser

def cargar_config(ruta="config.ini"):
    config = configparser.ConfigParser()
    config.read(ruta, encoding="utf-8")
    return config