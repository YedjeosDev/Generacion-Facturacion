from playwright.sync_api import sync_playwright
import time


def enviar_facturas_masivas(lista_envios, pausa_min=6, pausa_max=12):
    """
    lista_envios = [
        {
            "telefono": "573001112233",
            "ruta_pdf": "ruta/al/archivo.pdf",
            "cliente": "CARLOS MOLINA"
        },
        ...
    ]
    """

    mensaje_base = (
        "Hola {cliente} 👋\n"
        "Adjuntamos su factura correspondiente.\n"
        "Gracias por su pago oportuno."
    )

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False,
            args=["--start-maximized"]
        )

        context = browser.new_context(
            storage_state="whatsapp_session.json"
        )

        page = context.new_page()

        # =========================
        # ABRIR WHATSAPP WEB
        # =========================
        page.goto("https://web.whatsapp.com")

        print("\n👉 Si es la primera vez, escanea el QR.")
        print("👉 Luego presiona ENTER para continuar.")
        input()

        # Guardar sesión para no volver a escanear
        context.storage_state(path="whatsapp_session.json")

        enviados = 0

        # =========================
        # ENVÍO POR CLIENTE
        # =========================
        for envio in lista_envios:

            telefono = envio["telefono"]
            ruta_pdf = envio["ruta_pdf"]
            cliente = envio["cliente"]

            mensaje = mensaje_base.format(cliente=cliente)

            print(f"\n📤 Enviando a {cliente} — {telefono}")

            # Abrir chat directo
            url = f"https://web.whatsapp.com/send?phone={telefono}"
            page.goto(url)

            time.sleep(8)

            # =========================
            # ADJUNTAR ARCHIVO
            # =========================
            try:
                # Botón clip
                page.click("span[data-icon='clip']")

                time.sleep(2)

                # Input de archivos
                page.set_input_files(
                    "input[type='file']",
                    ruta_pdf
                )

                time.sleep(3)

                # Escribir mensaje
                page.keyboard.type(mensaje)

                time.sleep(1)

                # Enviar
                page.keyboard.press("Enter")

                enviados += 1

                print("✅ Enviado")

            except Exception as e:
                print("❌ Error enviando:", e)

            # =========================
            # PAUSA ANTI-BLOQUEO
            # =========================
            import random
            espera = random.randint(pausa_min, pausa_max)
            time.sleep(espera)

        print(f"\n🏆 Envío finalizado — {enviados} enviados")

        browser.close()