import json
import os
from datetime import datetime


ESTADOS = {
    "PENDIENTE" : "PENDIENTE",
    "ENVIADO"   : "ENVIADO",
    "FALLIDO"   : "FALLIDO",
}


def _ruta_estado(ruta_excel_salida):
    """
    El archivo de estado vive junto al Excel de reporte,
    con extensión .json para no interferir con él.
    """
    base = os.path.splitext(ruta_excel_salida)[0]
    return base + "_estado.json"


# ─────────────────────────────────────────────────────────────────────────────
#  CREAR / INICIALIZAR
# ─────────────────────────────────────────────────────────────────────────────

def inicializar_estado(lista_envios, ruta_excel_salida):
    """
    Crea el archivo de estado si no existe.
    Si ya existe (reanudación), lo devuelve tal cual.
    Retorna: (ruta_estado, dict_estado)
    """
    ruta = _ruta_estado(ruta_excel_salida)

    if os.path.exists(ruta):
        print(f"♻️  Archivo de estado encontrado — reanudando desde '{ruta}'")
        with open(ruta, "r", encoding="utf-8") as f:
            return ruta, json.load(f)

    # Crear estado inicial — todos PENDIENTE
    estado = {
        "creado_en"    : datetime.now().isoformat(),
        "total"        : len(lista_envios),
        "enviados"     : 0,
        "fallidos"     : 0,
        "pendientes"   : len(lista_envios),
        "facturas"     : {}
    }

    for item in lista_envios:
        key = item["telefono"]
        estado["facturas"][key] = {
            "cliente"   : item["cliente"],
            "telefono"  : item["telefono"],
            "ruta_pdf"  : item["ruta_pdf"],
            "estado"    : ESTADOS["PENDIENTE"],
            "intento"   : 0,
            "timestamp" : None,
            "error"     : None,
        }

    _guardar(ruta, estado)
    print(f"📋 Estado inicializado — {len(lista_envios)} facturas en '{ruta}'")
    return ruta, estado


# ─────────────────────────────────────────────────────────────────────────────
#  ACTUALIZAR
# ─────────────────────────────────────────────────────────────────────────────

def marcar_enviado(ruta, estado, telefono):
    estado["facturas"][telefono]["estado"]    = ESTADOS["ENVIADO"]
    estado["facturas"][telefono]["timestamp"] = datetime.now().isoformat()
    estado["facturas"][telefono]["error"]     = None
    estado["facturas"][telefono]["intento"]  += 1
    estado["enviados"]   += 1
    estado["pendientes"] -= 1
    _guardar(ruta, estado)


def marcar_fallido(ruta, estado, telefono, error):
    estado["facturas"][telefono]["estado"]    = ESTADOS["FALLIDO"]
    estado["facturas"][telefono]["timestamp"] = datetime.now().isoformat()
    estado["facturas"][telefono]["error"]     = str(error)
    estado["facturas"][telefono]["intento"]  += 1
    estado["fallidos"]   += 1
    estado["pendientes"] -= 1
    _guardar(ruta, estado)


def resetear_fallidos(ruta, estado):
    """
    Marca todos los FALLIDOS como PENDIENTE para reintentarlos.
    Útil si el usuario quiere reintentar solo los que fallaron.
    """
    reactivados = 0
    for key, factura in estado["facturas"].items():
        if factura["estado"] == ESTADOS["FALLIDO"]:
            factura["estado"]  = ESTADOS["PENDIENTE"]
            factura["error"]   = None
            estado["pendientes"] += 1
            estado["fallidos"]   -= 1
            reactivados += 1
    if reactivados:
        _guardar(ruta, estado)
        print(f"🔄 {reactivados} facturas fallidas marcadas como PENDIENTE")
    return reactivados


# ─────────────────────────────────────────────────────────────────────────────
#  FILTRAR PENDIENTES
# ─────────────────────────────────────────────────────────────────────────────

def filtrar_pendientes(lista_envios, estado):
    """
    Devuelve solo los items de lista_envios que siguen en PENDIENTE.
    """
    pendientes = []
    for item in lista_envios:
        key = item["telefono"]
        if key in estado["facturas"]:
            if estado["facturas"][key]["estado"] == ESTADOS["PENDIENTE"]:
                pendientes.append(item)
        else:
            # Teléfono nuevo que no estaba en el estado — agregar
            pendientes.append(item)
    return pendientes


# ─────────────────────────────────────────────────────────────────────────────
#  RESUMEN
# ─────────────────────────────────────────────────────────────────────────────

def imprimir_resumen(estado):
    print("\n" + "─" * 45)
    print("📊 RESUMEN DE ENVÍOS")
    print("─" * 45)
    print(f"   Total      : {estado['total']}")
    print(f"   ✅ Enviados : {estado['enviados']}")
    print(f"   ❌ Fallidos : {estado['fallidos']}")
    print(f"   ⏳ Pendientes: {estado['pendientes']}")
    print("─" * 45)

    fallidos = [
        f for f in estado["facturas"].values()
        if f["estado"] == ESTADOS["FALLIDO"]
    ]
    if fallidos:
        print("\n📋 Facturas fallidas:")
        for f in fallidos:
            print(f"   • {f['cliente']} ({f['telefono']}): {f['error']}")


# ─────────────────────────────────────────────────────────────────────────────
#  INTERNO
# ─────────────────────────────────────────────────────────────────────────────

def _guardar(ruta, estado):
    os.makedirs(os.path.dirname(ruta) if os.path.dirname(ruta) else ".", exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)