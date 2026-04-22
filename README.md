# NexoFactura

Sistema de facturacion de escritorio para generar PDFs, controlar consecutivos y enviar comprobantes por WhatsApp Web desde una interfaz moderna y visual.

> La marca, el nombre comercial y el logo usados en este repositorio son ficticios para proteger la privacidad del proyecto.

<p align="center">
  <img src="./assets/logo.png" alt="NexoFactura" width="140" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/GUI-CustomTkinter-1A6FD4?style=for-the-badge" alt="CustomTkinter" />
  <img src="https://img.shields.io/badge/Automation-Playwright-2EAD33?style=for-the-badge" alt="Playwright" />
  <img src="https://img.shields.io/badge/PDF-ReportLab-F24E1E?style=for-the-badge" alt="ReportLab" />
</p>

## Por Que Destaca

- Convierte un Excel de clientes en facturas PDF listas para entrega.
- Maneja consecutivos y fechas de vencimiento sin esfuerzo manual.
- Exporta un Excel de control con las rutas de cada factura generada.
- Automatiza el envio por WhatsApp Web con seguimiento de estados.
- Incluye una interfaz de escritorio pulida con tres paneles: facturacion, envio y configuracion.
- Guarda el progreso para reintentar pendientes o fallidos en otra ejecucion.

## Capturas

<p align="center">
  <img src="./Dise%C3%B1os/generacion%20de%20Facturas.png" alt="Pantalla de generacion de facturas" width="31%" />
  <img src="./Dise%C3%B1os/Envios%20Whatsapp%20Web.png" alt="Pantalla de envio por WhatsApp Web" width="31%" />
  <img src="./Dise%C3%B1os/Cofiguracion%20app.png" alt="Pantalla de configuracion" width="31%" />
</p>

<p align="center">
  <img src="./DISE%C3%91O%20FACTURA.png" alt="Plantilla de factura generada" width="78%" />
</p>

## Flujo del Proyecto

1. Cargas el Excel con la informacion de clientes.
2. Revisas la vista previa y la configuracion.
3. Generas las facturas PDF y el reporte final.
4. Abres WhatsApp Web por primera vez y guardas la sesion local.
5. Envias las facturas y monitorizas el estado de cada envio.

## Modulos Principales

- `app_gui.py`: interfaz grafica principal.
- `main.py`: flujo por consola para ejecuciones automatizadas.
- `modules/excel_reader.py`: lectura del Excel de entrada.
- `modules/factura_generator.py`: consecutivo, fecha de emision y vencimiento.
- `modules/pdf_generator.py`: armado de la factura en PDF.
- `modules/excel_exporter.py`: exportacion del reporte final.
- `modules/whatsapp_sender.py`: envio automatizado por WhatsApp Web.
- `guardar_sesion.py`: utilidad para vincular WhatsApp Web en una PC nueva.

## Columnas Requeridas

| Column | Purpose |
| --- | --- |
| `CICLO` | Ciclo o periodo para agrupar las facturas generadas. |
| `TELEFONO` | Numero base del cliente para WhatsApp. |
| `CLIENTE` | Nombre del cliente. |
| `CEDULA` | Documento de identidad. |
| `DIRECCION` | Direccion de facturacion. |
| `PRODUCTO` | Producto o servicio facturado. |
| `CANTIDAD` | Cantidad facturada. |
| `TARIFA` | Tarifa o valor unitario. |
| `TOTAL` | Total final de la factura. |

## Instalacion

```bash
git clone https://github.com/tu-usuario/mega-rapido-facturacion.git
cd mega-rapido-facturacion
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

## Ejecucion

```bash
python app_gui.py
```

Si prefieres el flujo por consola:

```bash
python main.py
```

## Primer Inicio de WhatsApp

```bash
python guardar_sesion.py
```

Tambien puedes usar `login_whatsapp.bat` en Windows.

## Compilacion

```bash
build_exe.bat
```

## Archivos Locales Fuera de Git

- `whatsapp_session.json`
- `output/`
- `Carga_Salida/`
- `data/consecutivo.txt`
- `build/`
- `dist/`
- `FACTURACION/`

## Notas

- La app usa un `config.ini` local con rutas y valores de facturacion.
- Los PDFs generados se guardan en `output/FACTURAS/`.
- Los reportes Excel generados se guardan en `output/reportes/`.
- El envio por WhatsApp depende de una sesion iniciada en WhatsApp Web.
