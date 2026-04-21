import os
import time
import random
from playwright.sync_api import sync_playwright
from modules.mensaje_loader import cargar_mensaje, formatear_mensaje
from modules.envio_estado import (
    inicializar_estado,
    filtrar_pendientes,
    marcar_enviado,
    marcar_fallido,
    resetear_fallidos,
    imprimir_resumen,
)


# ─────────────────────────────────────────────
#  CONFIGURACIÓN ANTIBLOQUEO
# ─────────────────────────────────────────────

PAUSA_MIN        = 12
PAUSA_MAX        = 18
PAUSA_LARGA_CADA = 20
PAUSA_LARGA_MIN  = 90
PAUSA_LARGA_MAX  = 110
RUTA_MENSAJE     = "mensaje_whatsapp.txt"

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
]

# Rutas posibles de Chrome en Windows
RUTAS_CHROME_WINDOWS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    os.path.expandvars(r"%PROGRAMFILES%\Google\Chrome\Application\chrome.exe"),
    os.path.expandvars(r"%PROGRAMFILES(X86)%\Google\Chrome\Application\chrome.exe"),
]


# ─────────────────────────────────────────────
#  DETECTAR CHROME REAL DEL SISTEMA
# ─────────────────────────────────────────────

def _detectar_chrome():
    """
    Devuelve la ruta del Chrome instalado en el sistema.
    Si no lo encuentra, retorna None (Playwright usará su Chromium).
    """
    for ruta in RUTAS_CHROME_WINDOWS:
        if os.path.exists(ruta):
            print(f"✅ Chrome encontrado: {ruta}")
            return ruta
    print("⚠️  Chrome no encontrado en rutas estándar. Usando Chromium de Playwright.")
    return None


def _lanzar_browser(p):
    """
    Lanza el navegador usando Chrome real del sistema si está disponible,
    con todos los flags necesarios para evitar detección y pantalla completa.
    """
    chrome_path = _detectar_chrome()

    args = [
        "--start-maximized",
        "--disable-blink-features=AutomationControlled",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--disable-popup-blocking",
    ]

    if chrome_path:
        # Usar el Chrome REAL instalado en el sistema
        browser = p.chromium.launch(
            executable_path=chrome_path,
            headless=False,
            args=args,
            channel=None,
        )
    else:
        # Fallback: Chromium de Playwright
        browser = p.chromium.launch(
            headless=False,
            args=args,
        )

    return browser


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────

def _pausa_humana(min_seg=0.5, max_seg=1.2):
    time.sleep(random.uniform(min_seg, max_seg))


def _escribir_como_humano(caja, texto):
    for char in texto:
        caja.type(char)
        time.sleep(random.uniform(0.01, 0.05))


def _nueva_linea_whatsapp(page):
    page.keyboard.press("Shift+Enter")
    time.sleep(random.uniform(0.1, 0.2))


def _pegar_texto_rapido(caja, texto):
    """
    Inserta el texto en el elemento contenteditable usando JS para acelerar
    el proceso (más rápido que tipear carácter a carácter).
    """
    try:
        # Usar evaluate sobre el locator para setear innerText y disparar evento input
        caja.evaluate("(el, txt) => { el.innerText = txt; el.dispatchEvent(new InputEvent('input', {bubbles:true})); }", texto)
    except Exception:
        # Fallback al tipeo humano si evaluate falla
        _escribir_como_humano(caja, texto)


# ─────────────────────────────────────────────
#  FUNCIÓN PRINCIPAL
# ─────────────────────────────────────────────

def enviar_facturas_masivas(
    lista_envios,
    ruta_excel_salida,
    ruta_mensaje=RUTA_MENSAJE
):
    # ── Cargar plantilla ──────────────────────────────────────────────────
    plantilla_mensaje = cargar_mensaje(ruta_mensaje)
    print(f"📝 Mensaje cargado desde '{ruta_mensaje}'")

    # ── Estado persistente ────────────────────────────────────────────────
    ruta_estado, estado = inicializar_estado(lista_envios, ruta_excel_salida)
    pendientes = filtrar_pendientes(lista_envios, estado)

    if not pendientes:
        print("✅ Todas las facturas ya fueron enviadas.")
        imprimir_resumen(estado)
        return

    fallidos_prev = estado.get("fallidos", 0)
    if fallidos_prev > 0:
        opcion_retry = input(
            f"\n⚠️  Hay {fallidos_prev} facturas fallidas de sesión anterior. "
            "¿Reintentar también estas? (S/N): "
        )
        if opcion_retry.strip().upper() == "S":
            resetear_fallidos(ruta_estado, estado)
            pendientes = filtrar_pendientes(lista_envios, estado)

    print(f"\n📱 Facturas pendientes: {len(pendientes)}\n")

    user_agent = random.choice(USER_AGENTS)

    with sync_playwright() as p:

        browser = _lanzar_browser(p)

        session_path = "whatsapp_session.json"
        context_kwargs = {
            "user_agent": user_agent,
            "no_viewport": True,
        }
        if os.path.exists(session_path):
            context_kwargs["storage_state"] = session_path
        else:
            print("WARNING: no se encontro whatsapp_session.json. Se abrira una sesion nueva.")

        context = browser.new_context(**context_kwargs)

        context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )

        page = context.new_page()

        print("🌐 Abriendo WhatsApp Web...")
        page.goto("https://web.whatsapp.com")
        page.keyboard.press("F11")
        time.sleep(0.5)

        try:
            page.wait_for_selector("div[role='textbox']", timeout=60000)
        except Exception:
            print("⚠️  Escanea el QR si aparece...")
            page.wait_for_selector("div[role='textbox']", timeout=120000)

        # Guardar el estado de la sesión tras el inicio exitoso
        try:
            context.storage_state(path=session_path)
            print(f"🔒 Estado de sesión guardado en '{session_path}'")
        except Exception:
            pass

        print("✔ WhatsApp listo\n")

        total_sesion = len(pendientes)

        for idx, datos in enumerate(pendientes, start=1):

            telefono = datos["telefono"]
            nombre   = datos["cliente"]
            ruta_pdf = datos["ruta_pdf"]

            print(f"[{idx}/{total_sesion}] 📤 {nombre} — {telefono}")

            if idx > 1 and (idx - 1) % PAUSA_LARGA_CADA == 0:
                pausa_larga = random.randint(PAUSA_LARGA_MIN, PAUSA_LARGA_MAX)
                print(f"\n⏳ Pausa antibloqueo: {pausa_larga}s (~{pausa_larga // 60} min)...\n")
                time.sleep(pausa_larga)

            try:
                page.goto(f"https://web.whatsapp.com/send?phone={telefono}")
                page.wait_for_selector("div[role='textbox']", timeout=60000)
                _pausa_humana(2, 4)

                mensaje = formatear_mensaje(plantilla_mensaje, nombre)
                caja = page.locator("div[role='textbox']").last
                caja.click()
                _pausa_humana(0.2, 0.6)

                # Insertar todo el mensaje de forma rápida (evitar tipear carácter a carácter)
                _pegar_texto_rapido(caja, mensaje)

                # Verificar que el texto quedó en la caja; si no, fallback a tipeo
                try:
                    contenido = caja.evaluate("el => el.innerText")
                except Exception:
                    contenido = ""

                if not contenido or contenido.strip() == "":
                    # Fallback: tipear como humano (más fiable)
                    lineas = mensaje.split("\n")
                    for i, linea in enumerate(lineas):
                        _escribir_como_humano(caja, linea)
                        if i < len(lineas) - 1:
                            _nueva_linea_whatsapp(page)

                _pausa_humana(1, 2)

                page.locator("span[data-icon='plus-rounded']").click()
                _pausa_humana(1, 2)

                with page.expect_file_chooser() as fc:
                    page.locator("text=Documento").click()

                file_chooser = fc.value
                file_chooser.set_files(ruta_pdf)

                page.wait_for_selector(
                    "span[data-icon='wds-ic-send-filled']",
                    timeout=60000
                )
                _pausa_humana(1.5, 3)

                page.keyboard.press("Enter")

                marcar_enviado(ruta_estado, estado, telefono)
                print(f"   ✅ Enviado ({estado['enviados']}/{estado['total']})")

                pausa = random.randint(PAUSA_MIN, PAUSA_MAX)
                print(f"   ⏱  Esperando {pausa}s...")
                time.sleep(pausa)

            except Exception as e:
                marcar_fallido(ruta_estado, estado, telefono, e)
                print(f"   ❌ Error: {e}")
                time.sleep(random.randint(10, 20))

        browser.close()

    imprimir_resumen(estado)

    if estado["pendientes"] == 0 and estado["fallidos"] == 0:
        print("\n🏆 Todos los envíos completados exitosamente.")
    elif estado["fallidos"] > 0:
        print(f"\n⚠️  {estado['fallidos']} facturas fallidas. "
              "Vuelve a ejecutar el programa para reintentarlas.")
