"""
guardar_sesion.py
─────────────────
Abre Chrome, espera que escanees el QR de WhatsApp Web
y guarda la sesión en whatsapp_session.json.

Ejecuta este script UNA VEZ en cada PC nuevo antes de usar el sistema.
"""

import os
import time
from playwright.sync_api import sync_playwright

# Rutas posibles de Chrome en Windows
RUTAS_CHROME = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    os.path.expandvars(r"%PROGRAMFILES%\Google\Chrome\Application\chrome.exe"),
]


def main():
    chrome_exe = next((r for r in RUTAS_CHROME if os.path.exists(r)), None)

    print("🌐 Abriendo Chrome...")

    with sync_playwright() as p:

        args = [
            "--start-maximized",
            "--disable-blink-features=AutomationControlled",
            "--no-first-run",
        ]

        if chrome_exe:
            print(f"✅ Usando Chrome: {chrome_exe}")
            browser = p.chromium.launch(
                executable_path=chrome_exe,
                headless=False,
                args=args,
            )
        else:
            print("⚠️  Chrome no encontrado, usando Chromium interno")
            browser = p.chromium.launch(headless=False, args=args)

        context = browser.new_context(no_viewport=True)

        context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )

        page = context.new_page()
        page.goto("https://web.whatsapp.com")
        page.keyboard.press("F11")

        print("\n📱 Escanea el código QR con tu WhatsApp...")
        print("   Menú WhatsApp → Dispositivos vinculados → Vincular dispositivo\n")

        # Esperar hasta que cargue el chat (textbox = listo)
        try:
            page.wait_for_selector("div[role='textbox']", timeout=120000)
            print("✅ Login exitoso. Guardando sesión...")
        except Exception:
            print("⏱️  Tiempo agotado. Intenta de nuevo.")
            browser.close()
            return

        # Guardar sesión
        context.storage_state(path="whatsapp_session.json")
        print("💾 Sesión guardada en: whatsapp_session.json")
        print("\nPuedes cerrar el navegador. La sesión está lista.")

        time.sleep(3)
        browser.close()

    print("\n🏆 Listo. Ahora puedes usar el sistema normalmente.")


if __name__ == "__main__":
    main()