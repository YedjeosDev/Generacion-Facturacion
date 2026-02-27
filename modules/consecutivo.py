def obtener_consecutivo(ruta):
    try:
        with open(ruta, "r") as f:
            return int(f.read().strip())
    except:
        return 0


def guardar_consecutivo(ruta, numero):
    with open(ruta, "w") as f:
        f.write(str(numero))