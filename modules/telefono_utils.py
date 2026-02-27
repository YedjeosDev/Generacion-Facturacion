def formatear_telefono(numero):

    numero = str(numero).strip()

    # Quitar espacios y caracteres
    numero = numero.replace(" ", "").replace("-", "")

    # Si no tiene prefijo internacional
    if not numero.startswith("+57"):
        numero = "+57" + numero

    return numero