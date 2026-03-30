@echo off
chcp 65001 >nul
title Guardar sesión WhatsApp — Mega Rápido

echo.
echo ╔══════════════════════════════════════════════════╗
echo ║   GUARDAR SESIÓN DE WHATSAPP                    ║
echo ║   Ejecuta esto UNA VEZ en cada PC nuevo         ║
echo ╚══════════════════════════════════════════════════╝
echo.
echo Se abrirá Chrome. Escanea el QR con tu WhatsApp.
echo Cuando cargue el chat, cierra el navegador.
echo La sesión quedará guardada en whatsapp_session.json
echo.
pause

python guardar_sesion.py
pause