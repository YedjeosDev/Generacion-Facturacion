@echo off
chcp 65001 >nul
title Compilando Sistema de Facturación — NexoFactura

echo.
echo ╔══════════════════════════════════════════════════╗
echo ║   BUILD — Sistema de Facturación NexoFactura    ║
echo ╚══════════════════════════════════════════════════╝
echo.

:: ─── 1. Verificar Python ────────────────────────────────────────────────────
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no encontrado. Instala Python 3.10+ desde python.org
    pause
    exit /b 1
)

:: ─── 2. Instalar dependencias ────────────────────────────────────────────────
echo [1/4] Instalando dependencias...
pip install pyinstaller customtkinter playwright pandas openpyxl reportlab --quiet
if errorlevel 1 (
    echo [ERROR] Fallo al instalar dependencias
    pause
    exit /b 1
)
echo       OK

:: ─── 3. Instalar navegador Playwright (Chromium como respaldo) ───────────────
echo [2/4] Instalando Playwright Chromium...
playwright install chromium
echo       OK

:: ─── 4. Detectar ruta de customtkinter para incluirla ────────────────────────
echo [3/4] Detectando ruta de customtkinter...
for /f "delims=" %%i in ('python -c "import customtkinter; import os; print(os.path.dirname(customtkinter.__file__))"') do set CTK_PATH=%%i
echo       Encontrado en: %CTK_PATH%

:: ─── 5. Compilar con PyInstaller ─────────────────────────────────────────────
echo [4/4] Compilando .exe con PyInstaller...
echo.

pyinstaller ^
    --noconfirm ^
    --onedir ^
    --windowed ^
    --name "NexoFactura" ^
    --icon "assets\logo.ico" ^
    --add-data "assets;assets" ^
    --add-data "modules;modules" ^
    --add-data "mensaje_whatsapp.txt;." ^
    --add-data "config.ini;." ^
    --add-data "%CTK_PATH%;customtkinter" ^
    --hidden-import customtkinter ^
    --hidden-import PIL ^
    --hidden-import PIL._imagingtk ^
    --hidden-import PIL.Image ^
    --hidden-import tkinter ^
    --hidden-import tkinter.ttk ^
    --hidden-import pandas ^
    --hidden-import openpyxl ^
    --hidden-import reportlab ^
    --hidden-import playwright ^
    --hidden-import playwright.sync_api ^
    --hidden-import configparser ^
    --collect-all customtkinter ^
    --collect-all playwright ^
    app_gui.py

if errorlevel 1 (
    echo.
    echo [ERROR] Fallo la compilacion. Revisa los mensajes anteriores.
    pause
    exit /b 1
)

:: ─── 6. Copiar archivos necesarios al dist ───────────────────────────────────
echo.
echo Copiando archivos al directorio dist...

if not exist "dist\NexoFactura\assets" mkdir "dist\NexoFactura\assets"
if exist "assets" xcopy /E /I /Y "assets" "dist\NexoFactura\assets" >nul

if exist "mensaje_whatsapp.txt" copy /Y "mensaje_whatsapp.txt" "dist\NexoFactura\" >nul
if exist "config.ini"           copy /Y "config.ini"           "dist\NexoFactura\" >nul
:: La sesion de WhatsApp se mantiene local para no publicar datos sensibles.

:: Crear carpetas necesarias en el dist
if not exist "dist\NexoFactura\output\reportes"  mkdir "dist\NexoFactura\output\reportes"
if not exist "dist\NexoFactura\data"             mkdir "dist\NexoFactura\data"

:: ─── 7. Crear data\consecutivo.txt si no existe ──────────────────────────────
if not exist "dist\NexoFactura\data\consecutivo.txt" (
    echo 0 > "dist\NexoFactura\data\consecutivo.txt"
)

echo.
echo ╔══════════════════════════════════════════════════╗
echo ║   COMPILACION EXITOSA                           ║
echo ║                                                  ║
echo ║   Ejecutable en:                                 ║
echo ║   dist\NexoFactura\                   ║
echo ║   NexoFactura.exe                     ║
echo ╚══════════════════════════════════════════════════╝
echo.
echo Puedes comprimir la carpeta dist\NexoFactura\
echo y entregarla a otro PC. No requiere instalar Python.
echo.
pause
