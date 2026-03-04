import time
import random
from playwright.sync_api import sync_playwright
from modules.mensaje_loader import cargar_mensaje, formatear_mensaje


# ─────────────────────────────────────────────
#  CONFIGURACIÓN ANTIBLOQUEO
# ─────────────────────────────────────────────

# Pausa aleatoria entre cada envío (segundos)
PAUSA_MIN = 5
PAUSA_MAX = 10

# Cada cuántos envíos hacer una pausa larga
PAUSA_LARGA_CADA = 15

# Duración de la pausa larga (segundos)
PAUSA_LARGA_MIN = 16
PAUSA_LARGA_MAX = 20

# Ruta del archivo de mensaje
RUTA_MENSAJE = "mensaje_whatsapp.txt"

# User-Agents reales para rotar
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
]


def _pausa_humana(min_seg=0.8, max_seg=2.2):
    """Pausa corta que simula comportamiento humano entre acciones."""
    time.sleep(random.uniform(min_seg, max_seg))


def _escribir_como_humano(caja, texto):
    """
    Escribe el texto caracter a caracter con delays variables
    para simular escritura humana real.
    """
    for char in texto:
        caja.type(char)
        time.sleep(random.uniform(0.04, 0.13))


def _nueva_linea_whatsapp(page):
    """Inserta un salto de línea en WhatsApp (Shift+Enter)."""
    page.keyboard.press("Shift+Enter")
    time.sleep(random.uniform(0.1, 0.3))


def enviar_facturas_masivas(lista_envios, ruta_mensaje=RUTA_MENSAJE):

    # ── Cargar plantilla de mensaje ──────────────────────────────────────
    plantilla_mensaje = cargar_mensaje(ruta_mensaje)
    print(f"📝 Mensaje cargado desde '{ruta_mensaje}'")

    # ── Seleccionar user-agent aleatorio para esta sesión ─────────────────
    user_agent = random.choice(USER_AGENTS)

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False,
            args=[
                "--start-maximized",
                "--disable-blink-features=AutomationControlled",  # oculta webdriver
            ]
        )

        context = browser.new_context(
            storage_state="whatsapp_session.json",
            user_agent=user_agent,
            viewport={"width": 1280, "height": 800},
        )

        # Ocultar navigator.webdriver
        context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )

        page = context.new_page()

        print("🌐 Abriendo WhatsApp Web...")
        page.goto("https://web.whatsapp.com")

        # Esperar carga real (chat o QR)
        try:
            page.wait_for_selector("div[role='textbox']", timeout=60000)
        except Exception:
            print("⚠️  Escanea el QR si aparece...")
            page.wait_for_selector("div[role='textbox']", timeout=120000)

        print("✔ WhatsApp listo\n")
        print(f"📱 Enviando a {len(lista_envios)} clientes...\n")

        enviados = 0
        fallidos = []

        for idx, datos in enumerate(lista_envios, start=1):

            telefono = datos["telefono"]
            nombre   = datos["cliente"]
            ruta_pdf = datos["ruta_pdf"]

            print(f"[{idx}/{len(lista_envios)}] 📤 Enviando a {nombre} — {telefono}")

            # ── Pausa larga periódica (antibloqueo) ──────────────────────
            if idx > 1 and (idx - 1) % PAUSA_LARGA_CADA == 0:
                pausa_larga = random.randint(PAUSA_LARGA_MIN, PAUSA_LARGA_MAX)
                print(f"\n⏳ Pausa antibloqueo: {pausa_larga}s (~{pausa_larga//60} min)...\n")
                time.sleep(pausa_larga)

            try:
                # ── Abrir chat directo ────────────────────────────────────
                page.goto(f"https://web.whatsapp.com/send?phone={telefono}")
                page.wait_for_selector("div[role='textbox']", timeout=60000)
                _pausa_humana(2, 4)

                # ── Construir mensaje con nombre real ─────────────────────
                mensaje = formatear_mensaje(plantilla_mensaje, nombre)
                lineas  = mensaje.split("\n")

                caja = page.locator("div[role='textbox']").last
                caja.click()
                _pausa_humana(0.5, 1.2)

                # Escribir línea a línea simulando tecleo humano
                for i, linea in enumerate(lineas):
                    _escribir_como_humano(caja, linea)
                    if i < len(lineas) - 1:
                        _nueva_linea_whatsapp(page)

                _pausa_humana(1, 2)

                # ── Adjuntar PDF ──────────────────────────────────────────
                page.locator("span[data-icon='plus-rounded']").click()
                _pausa_humana(1, 2)

                with page.expect_file_chooser() as fc:
                    page.locator("text=Documento").click()

                file_chooser = fc.value
                file_chooser.set_files(ruta_pdf)

                # Esperar vista previa del PDF
                page.wait_for_selector(
                    "span[data-icon='wds-ic-send-filled']",
                    timeout=60000
                )
                _pausa_humana(1.5, 3)

                # ── Enviar ────────────────────────────────────────────────
                page.keyboard.press("Enter")
                enviados += 1
                print(f"   ✅ Enviado correctamente")

                # ── Pausa entre envíos (antibloqueo) ──────────────────────
                pausa = random.randint(PAUSA_MIN, PAUSA_MAX)
                print(f"   ⏱ Esperando {pausa}s antes del siguiente...")
                time.sleep(pausa)

            except Exception as e:
                print(f"   ❌ Error: {e}")
                fallidos.append({"telefono": telefono, "cliente": nombre, "error": str(e)})
                # Pausa extra tras un error antes de continuar
                time.sleep(random.randint(10, 20))

        # ── Resumen final ─────────────────────────────────────────────────
        print(f"\n🎉 Envío finalizado")
        print(f"   ✅ Enviados : {enviados}")
        print(f"   ❌ Fallidos : {len(fallidos)}")

        if fallidos:
            print("\n📋 Detalle de fallidos:")
            for f in fallidos:
                print(f"   • {f['cliente']} ({f['telefono']}): {f['error']}")

        browser.close()