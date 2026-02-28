import time
from playwright.sync_api import sync_playwright


def enviar_facturas_masivas(lista_envios):

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False,
            args=["--start-maximized"]
        )

        context = browser.new_context(
            storage_state="whatsapp_session.json"
        )

        page = context.new_page()

        print("🌐 Abriendo WhatsApp Web...")
        page.goto("https://web.whatsapp.com")

        # 🔥 Esperar carga real (chat o QR)
        try:
            page.wait_for_selector("div[role='textbox']", timeout=60000)
        except:
            print("⚠️ Escanea el QR si aparece...")
            page.wait_for_selector("div[role='textbox']", timeout=120000)

        print("✔ WhatsApp listo\n")

        print(f"📱 Enviando a {len(lista_envios)} clientes...\n")

        for datos in lista_envios:

            telefono = datos["telefono"]
            nombre = datos["cliente"]
            ruta_pdf = datos["ruta_pdf"]

            print(f"📤 Enviando a {nombre} — {telefono}")

            try:
                # =========================
                # ABRIR CHAT DIRECTO
                # =========================
                page.goto(f"https://web.whatsapp.com/send?phone={telefono}")

                page.wait_for_selector("div[role='textbox']", timeout=60000)

                time.sleep(2)

                # =========================
                # ESCRIBIR MENSAJE
                # =========================
                mensaje = f"Hola {nombre} 👋\nAdjuntamos su factura correspondiente."

                caja = page.locator("div[role='textbox']").last
                caja.click()
                caja.type(mensaje)

                time.sleep(1)

                # =========================
                # ADJUNTAR ARCHIVO
                # =========================
                page.locator("span[data-icon='plus-rounded']").click()

                time.sleep(1)

                with page.expect_file_chooser() as fc:
                    page.locator("text=Documento").click()

                file_chooser = fc.value
                file_chooser.set_files(ruta_pdf)

                # 🔥 Esperar vista previa del PDF
                page.wait_for_selector("span[data-icon='wds-ic-send-filled']", timeout=60000)

                time.sleep(2)

                # =========================
                # ENVIAR CON ENTER (CLAVE)
                # =========================
                page.keyboard.press("Enter")

                time.sleep(4)

            except Exception as e:
                print(f"❌ Error enviando: {e}")

        print("\n🎉 Envío finalizado")
        browser.close()