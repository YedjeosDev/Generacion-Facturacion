import customtkinter as ctk
from tkinter import filedialog, ttk
import threading
import os
import json
from datetime import datetime

# ─── Tema azul corporativo ─────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

AZUL_PRIMARIO  = "#1A6FD4"
AZUL_OSCURO    = "#0D4A9A"
AZUL_CLARO     = "#3B8FE8"
FONDO          = "#0B1426"
FONDO_PANEL    = "#112040"
FONDO_CARD     = "#162B52"
TEXTO_BLANCO   = "#E8F0FE"
TEXTO_GRIS     = "#8AA4C8"
VERDE          = "#22C55E"
ROJO           = "#EF4444"
AMARILLO       = "#F59E0B"
BORDE          = "#1E3A6E"


class SistemaFacturacion(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Sistema de Facturación — NexoFactura")
        self.geometry("1200x780")
        self.minsize(760, 500)       # mínimo más pequeño — el scroll hace el resto
        self.configure(fg_color=FONDO)

        # Estado interno
        self.df_cargado     = None
        self.ruta_excel_var = ctk.StringVar(value="")
        self.progreso_var   = ctk.DoubleVar(value=0)
        self.estado_envios  = {}
        self._hilo_envio    = None
        self._footer_actual = None  # footer visible activo

        self._construir_ui()

    # ══════════════════════════════════════════════════════════════════════
    #  CONSTRUCCIÓN UI
    # ══════════════════════════════════════════════════════════════════════

    def _construir_ui(self):

        # ── Barra lateral izquierda ────────────────────────────────────────
        self.sidebar = ctk.CTkFrame(self, width=220, fg_color=FONDO_PANEL, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo / título
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color=AZUL_OSCURO, corner_radius=0, height=80)
        logo_frame.pack(fill="x")
        logo_frame.pack_propagate(False)
        ctk.CTkLabel(
            logo_frame, text="NF\nNEXOFACTURA",
            font=ctk.CTkFont("Courier New", 18, "bold"),
            text_color=TEXTO_BLANCO
        ).pack(expand=True)

        # Menú lateral
        self.btn_facturacion = self._boton_menu("🧾  Facturación",  lambda: self._cambiar_panel("facturacion"), activo=True)
        self.btn_envio       = self._boton_menu("📱  Envío WhatsApp", lambda: self._cambiar_panel("envio"))
        self.btn_config      = self._boton_menu("⚙️  Configuración", lambda: self._cambiar_panel("config"))

        ctk.CTkLabel(
            self.sidebar,
            text=f"v2.0  •  {datetime.now().strftime('%d/%m/%Y')}",
            font=ctk.CTkFont(size=11),
            text_color=TEXTO_GRIS
        ).pack(side="bottom", pady=12)

        # ── Área principal ─────────────────────────────────────────────────
        self.area_principal = ctk.CTkFrame(self, fg_color=FONDO, corner_radius=0)
        self.area_principal.pack(side="right", fill="both", expand=True)

        # Header
        header = ctk.CTkFrame(self.area_principal, fg_color=FONDO_PANEL, height=60, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        self.lbl_titulo = ctk.CTkLabel(
            header, text="Generación de Facturas",
            font=ctk.CTkFont("Courier New", 20, "bold"),
            text_color=AZUL_CLARO
        )
        self.lbl_titulo.pack(side="left", padx=24)

        self.lbl_estado_header = ctk.CTkLabel(
            header, text="● Sin actividad",
            font=ctk.CTkFont(size=12),
            text_color=TEXTO_GRIS
        )
        self.lbl_estado_header.pack(side="right", padx=24)

        # ── Cuerpo: scroll + footer ────────────────────────────────────
        cuerpo = ctk.CTkFrame(self.area_principal, fg_color=FONDO)
        cuerpo.pack(fill="both", expand=True)

        # Área scrolleable (canvas nativo de tk para scroll vertical)
        import tkinter as tk
        self._canvas = tk.Canvas(cuerpo, bg=FONDO, highlightthickness=0, bd=0)
        self._vsb    = tk.Scrollbar(cuerpo, orient="vertical", command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=self._vsb.set)
        self._vsb.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        # Frame interior donde vivirán los paneles
        self.contenedor = ctk.CTkFrame(self._canvas, fg_color=FONDO)
        self._canvas_window = self._canvas.create_window(
            (0, 0), window=self.contenedor, anchor="nw"
        )

        # Ajustar scrollregion cuando cambie el tamaño del contenido
        self.contenedor.bind("<Configure>", self._on_contenedor_resize)
        self._canvas.bind("<Configure>",   self._on_canvas_resize)

        # Scroll con rueda del mouse
        self._canvas.bind_all("<MouseWheel>",
            lambda e: self._canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        # ── Footer fijo (siempre visible) ───────────────────────────────
        self._footer = ctk.CTkFrame(
            self.area_principal, fg_color=FONDO_PANEL,
            height=66, corner_radius=0
        )
        self._footer.pack(side="bottom", fill="x")
        self._footer.pack_propagate(False)

        # Footer panel Facturación
        self._footer_fac = ctk.CTkFrame(self._footer, fg_color="transparent")
        self.lbl_estado_gen = ctk.CTkLabel(
            self._footer_fac, text="", font=ctk.CTkFont(size=12), text_color=VERDE
        )
        self.lbl_estado_gen.pack(side="left", padx=20)
        ctk.CTkButton(
            self._footer_fac, text="🧾  Generar Facturas PDF",
            command=self._generar_facturas,
            fg_color=AZUL_PRIMARIO, hover_color=AZUL_CLARO,
            height=42, font=ctk.CTkFont(size=14, weight="bold"), width=240
        ).pack(side="right", padx=20)

        # Footer panel Envío
        self._footer_env = ctk.CTkFrame(self._footer, fg_color="transparent")
        self.lbl_estado_envio = ctk.CTkLabel(
            self._footer_env, text="", font=ctk.CTkFont(size=12), text_color=TEXTO_GRIS
        )
        self.lbl_estado_envio.pack(side="left", padx=20)
        self.btn_iniciar_envio = ctk.CTkButton(
            self._footer_env, text="📱  Iniciar Envío WhatsApp",
            command=self._iniciar_envio,
            fg_color=VERDE, hover_color="#16A34A",
            text_color="#000000",
            height=42, font=ctk.CTkFont(size=14, weight="bold"), width=240
        )
        self.btn_iniciar_envio.pack(side="right", padx=(0, 20))
        ctk.CTkButton(
            self._footer_env, text="🔄  Cargar estado",
            command=self._cargar_estado_json,
            fg_color=AZUL_OSCURO, hover_color=AZUL_PRIMARIO,
            height=42, width=150
        ).pack(side="right", padx=(0, 8))

        # Footer panel Config (vacío con guardar)
        self._footer_cfg = ctk.CTkFrame(self._footer, fg_color="transparent")
        ctk.CTkLabel(
            self._footer_cfg, text="", font=ctk.CTkFont(size=12)
        ).pack(side="left", padx=20)

        # Construir todos los paneles
        self.panel_facturacion = self._panel_facturacion()
        self.panel_envio       = self._panel_envio()
        self.panel_config      = self._panel_config()

        # Mostrar el panel inicial
        self._cambiar_panel("facturacion")

    # ── Botón menú lateral ─────────────────────────────────────────────────
    def _boton_menu(self, texto, comando, activo=False):
        color = AZUL_PRIMARIO if activo else "transparent"
        btn = ctk.CTkButton(
            self.sidebar, text=texto, command=comando,
            fg_color=color, hover_color=AZUL_OSCURO,
            text_color=TEXTO_BLANCO, anchor="w",
            font=ctk.CTkFont(size=14),
            corner_radius=6, height=44
        )
        btn.pack(fill="x", padx=10, pady=3)
        return btn

    # ── Helpers scroll ─────────────────────────────────────────────────────
    def _on_contenedor_resize(self, event):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_resize(self, event):
        # El frame interior siempre ocupa todo el ancho del canvas
        self._canvas.itemconfig(self._canvas_window, width=event.width)

    # ── Cambiar panel activo ───────────────────────────────────────────────
    def _cambiar_panel(self, nombre):
        panels = {
            "facturacion": (self.panel_facturacion, self.btn_facturacion,
                            "Generación de Facturas", self._footer_fac),
            "envio"      : (self.panel_envio,       self.btn_envio,
                            "Envío por WhatsApp",    self._footer_env),
            "config"     : (self.panel_config,      self.btn_config,
                            "Configuración",         self._footer_cfg),
        }
        for key, (panel, btn, _, footer) in panels.items():
            panel.pack_forget()
            btn.configure(fg_color="transparent")
            footer.pack_forget()

        panel, btn, titulo, footer = panels[nombre]
        panel.pack(fill="both", expand=True, padx=20, pady=20)
        btn.configure(fg_color=AZUL_PRIMARIO)
        self.lbl_titulo.configure(text=titulo)
        footer.pack(fill="both", expand=True, padx=20, pady=12)

        # Volver scroll al tope al cambiar de panel
        self._canvas.yview_moveto(0)

    # ══════════════════════════════════════════════════════════════════════
    #  PANEL 1 — FACTURACIÓN
    # ══════════════════════════════════════════════════════════════════════

    def _panel_facturacion(self):
        frame = ctk.CTkFrame(self.contenedor, fg_color="transparent")

        # ── Fila superior: cargar Excel ────────────────────────────────────
        card_carga = ctk.CTkFrame(frame, fg_color=FONDO_CARD, corner_radius=10)
        card_carga.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            card_carga, text="📂  Archivo de entrada",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=AZUL_CLARO
        ).pack(anchor="w", padx=18, pady=(14, 6))

        fila_archivo = ctk.CTkFrame(card_carga, fg_color="transparent")
        fila_archivo.pack(fill="x", padx=18, pady=(0, 14))

        ctk.CTkEntry(
            fila_archivo, textvariable=self.ruta_excel_var,
            placeholder_text="Ruta del Excel de facturación...",
            fg_color=FONDO_PANEL, border_color=BORDE,
            text_color=TEXTO_BLANCO, height=38, font=ctk.CTkFont(size=12)
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkButton(
            fila_archivo, text="Examinar", command=self._seleccionar_excel,
            fg_color=AZUL_OSCURO, hover_color=AZUL_PRIMARIO,
            width=110, height=38
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            fila_archivo, text="⬇  Cargar", command=self._cargar_excel,
            fg_color=AZUL_PRIMARIO, hover_color=AZUL_CLARO,
            width=110, height=38, font=ctk.CTkFont(weight="bold")
        ).pack(side="left")

        # ── Estadísticas rápidas ───────────────────────────────────────────
        self.frame_stats = ctk.CTkFrame(frame, fg_color="transparent")
        self.frame_stats.pack(fill="x", pady=(0, 14))

        self.stat_total    = self._stat_card(self.frame_stats, "Total clientes", "—", AZUL_CLARO)
        self.stat_ciclo    = self._stat_card(self.frame_stats, "Ciclo",          "—", AMARILLO)
        self.stat_fecha    = self._stat_card(self.frame_stats, "Fecha",          datetime.now().strftime("%d/%m/%Y"), VERDE)

        # ── Vista previa tabla clientes ────────────────────────────────────
        card_tabla = ctk.CTkFrame(frame, fg_color=FONDO_CARD, corner_radius=10)
        card_tabla.pack(fill="both", expand=True)

        ctk.CTkLabel(
            card_tabla, text="👥  Vista previa de clientes",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=AZUL_CLARO
        ).pack(anchor="w", padx=18, pady=(14, 8))

        # Tabla (ttk.Treeview con estilo oscuro)
        frame_tabla = ctk.CTkFrame(card_tabla, fg_color="transparent")
        frame_tabla.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Azul.Treeview",
            background=FONDO_PANEL,
            foreground=TEXTO_BLANCO,
            rowheight=28,
            fieldbackground=FONDO_PANEL,
            borderwidth=0,
            font=("Consolas", 11),
        )
        style.configure(
            "Azul.Treeview.Heading",
            background=AZUL_OSCURO,
            foreground=TEXTO_BLANCO,
            font=("Consolas", 11, "bold"),
            borderwidth=0,
        )
        style.map("Azul.Treeview", background=[("selected", AZUL_PRIMARIO)])

        cols = ("Cliente", "Cédula", "Teléfono", "Producto", "Total")
        self.tabla_clientes = ttk.Treeview(
            frame_tabla, columns=cols, show="headings",
            style="Azul.Treeview", height=8
        )
        for col in cols:
            self.tabla_clientes.heading(col, text=col)
            self.tabla_clientes.column(col, width=150, anchor="w")
        self.tabla_clientes.column("Total", width=100, anchor="e")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tabla_clientes.yview)
        self.tabla_clientes.configure(yscrollcommand=scroll_y.set)
        self.tabla_clientes.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        return frame

    def _stat_card(self, parent, titulo, valor, color):
        card = ctk.CTkFrame(parent, fg_color=FONDO_CARD, corner_radius=10)
        card.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkLabel(card, text=titulo, font=ctk.CTkFont(size=11), text_color=TEXTO_GRIS).pack(padx=16, pady=(10, 2))
        lbl = ctk.CTkLabel(card, text=valor, font=ctk.CTkFont("Courier New", 22, "bold"), text_color=color)
        lbl.pack(padx=16, pady=(0, 10))
        return lbl

    # ══════════════════════════════════════════════════════════════════════
    #  PANEL 2 — ENVÍO WHATSAPP
    # ══════════════════════════════════════════════════════════════════════

    def _panel_envio(self):
        frame = ctk.CTkFrame(self.contenedor, fg_color="transparent")

        # ── Barra de progreso ──────────────────────────────────────────────
        card_prog = ctk.CTkFrame(frame, fg_color=FONDO_CARD, corner_radius=10)
        card_prog.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            card_prog, text="📊  Progreso de envío",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=AZUL_CLARO
        ).pack(anchor="w", padx=18, pady=(14, 6))

        self.barra_progreso = ctk.CTkProgressBar(
            card_prog, variable=self.progreso_var,
            fg_color=FONDO_PANEL, progress_color=AZUL_PRIMARIO,
            height=18, corner_radius=6
        )
        self.barra_progreso.pack(fill="x", padx=18, pady=(0, 8))
        self.barra_progreso.set(0)

        fila_prog = ctk.CTkFrame(card_prog, fg_color="transparent")
        fila_prog.pack(fill="x", padx=18, pady=(0, 14))

        self.lbl_progreso_txt = ctk.CTkLabel(
            fila_prog, text="0 / 0 enviados",
            font=ctk.CTkFont("Courier New", 13), text_color=TEXTO_BLANCO
        )
        self.lbl_progreso_txt.pack(side="left")

        self.lbl_progreso_pct = ctk.CTkLabel(
            fila_prog, text="0%",
            font=ctk.CTkFont("Courier New", 13, "bold"), text_color=AZUL_CLARO
        )
        self.lbl_progreso_pct.pack(side="right")

        # ── Contadores estado ──────────────────────────────────────────────
        self.frame_contadores = ctk.CTkFrame(frame, fg_color="transparent")
        self.frame_contadores.pack(fill="x", pady=(0, 14))

        self.cnt_enviados  = self._stat_card(self.frame_contadores, "✅ Enviados",  "0", VERDE)
        self.cnt_pendientes= self._stat_card(self.frame_contadores, "⏳ Pendientes","0", AMARILLO)
        self.cnt_fallidos  = self._stat_card(self.frame_contadores, "❌ Fallidos",  "0", ROJO)

        # ── Tabla estado facturas ──────────────────────────────────────────
        card_tabla2 = ctk.CTkFrame(frame, fg_color=FONDO_CARD, corner_radius=10)
        card_tabla2.pack(fill="both", expand=True)

        ctk.CTkLabel(
            card_tabla2, text="📋  Estado de facturas",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=AZUL_CLARO
        ).pack(anchor="w", padx=18, pady=(14, 8))

        frame_tabla2 = ctk.CTkFrame(card_tabla2, fg_color="transparent")
        frame_tabla2.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        cols2 = ("N°", "Cliente", "Teléfono", "Factura", "Estado", "Hora")
        self.tabla_envios = ttk.Treeview(
            frame_tabla2, columns=cols2, show="headings",
            style="Azul.Treeview", height=9
        )
        anchos2 = [40, 200, 140, 120, 110, 100]
        for col, ancho in zip(cols2, anchos2):
            self.tabla_envios.heading(col, text=col)
            self.tabla_envios.column(col, width=ancho, anchor="w")

        # Tags de color por estado
        self.tabla_envios.tag_configure("ENVIADO",   foreground=VERDE)
        self.tabla_envios.tag_configure("FALLIDO",   foreground=ROJO)
        self.tabla_envios.tag_configure("PENDIENTE", foreground=AMARILLO)
        self.tabla_envios.tag_configure("EN_CURSO",  foreground=AZUL_CLARO)

        scroll_y2 = ttk.Scrollbar(frame_tabla2, orient="vertical", command=self.tabla_envios.yview)
        self.tabla_envios.configure(yscrollcommand=scroll_y2.set)
        self.tabla_envios.pack(side="left", fill="both", expand=True)
        scroll_y2.pack(side="right", fill="y")

        return frame

    # ══════════════════════════════════════════════════════════════════════
    #  PANEL 3 — CONFIGURACIÓN
    # ══════════════════════════════════════════════════════════════════════

    def _panel_config(self):
        frame = ctk.CTkFrame(self.contenedor, fg_color="transparent")

        card = ctk.CTkFrame(frame, fg_color=FONDO_CARD, corner_radius=10)
        card.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            card, text="⚙️  Parámetros de facturación",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=AZUL_CLARO
        ).pack(anchor="w", padx=18, pady=(14, 10))

        campos = [
            ("Prefijo de factura",     "INV"),
            ("Días vencimiento",       "6"),
            ("Moneda",                 "COP"),
            ("Empresa",                "NexoFactura S.A.S."),
            ("Ruta salida facturas",   "E:\\YEDJEOS\\MIRANDA\\output\\FACTURAS"),
            ("Ruta Excel salida",      "output/reportes"),
            ("Ruta consecutivo",       "E:\\YEDJEOS\\MIRANDA\\data\\consecutivo.txt"),
        ]

        self.config_vars = {}
        for label, default in campos:
            fila = ctk.CTkFrame(card, fg_color="transparent")
            fila.pack(fill="x", padx=18, pady=4)

            ctk.CTkLabel(
                fila, text=label, width=200, anchor="w",
                font=ctk.CTkFont(size=12), text_color=TEXTO_GRIS
            ).pack(side="left")

            var = ctk.StringVar(value=default)
            self.config_vars[label] = var
            ctk.CTkEntry(
                fila, textvariable=var,
                fg_color=FONDO_PANEL, border_color=BORDE,
                text_color=TEXTO_BLANCO, height=34
            ).pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            card, text="💾  Guardar config.ini",
            command=self._guardar_config,
            fg_color=AZUL_PRIMARIO, hover_color=AZUL_CLARO,
            height=38
        ).pack(padx=18, pady=(10, 18))

        # Mensaje WhatsApp
        card2 = ctk.CTkFrame(frame, fg_color=FONDO_CARD, corner_radius=10)
        card2.pack(fill="both", expand=True)

        ctk.CTkLabel(
            card2, text="💬  Plantilla del mensaje WhatsApp",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=AZUL_CLARO
        ).pack(anchor="w", padx=18, pady=(14, 6))

        ctk.CTkLabel(
            card2, text="Usa {cliente} para insertar el nombre del cliente.",
            font=ctk.CTkFont(size=11), text_color=TEXTO_GRIS
        ).pack(anchor="w", padx=18)

        self.txt_mensaje = ctk.CTkTextbox(
            card2, fg_color=FONDO_PANEL, border_color=BORDE,
            text_color=TEXTO_BLANCO, font=ctk.CTkFont("Courier New", 12),
            height=100
        )
        self.txt_mensaje.pack(fill="both", expand=True, padx=18, pady=(8, 0))
        self.txt_mensaje.insert("end", "Hola {cliente} 👋\n\nAdjuntamos su factura correspondiente, siga disfrutando.")

        ctk.CTkButton(
            card2, text="💾  Guardar mensaje_whatsapp.txt",
            command=self._guardar_mensaje,
            fg_color=AZUL_PRIMARIO, hover_color=AZUL_CLARO,
            height=38
        ).pack(padx=18, pady=(10, 18))

        return frame

    # ══════════════════════════════════════════════════════════════════════
    #  LÓGICA — FACTURACIÓN
    # ══════════════════════════════════════════════════════════════════════

    def _seleccionar_excel(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar Excel",
            filetypes=[("Excel", "*.xlsx *.xls")]
        )
        if ruta:
            self.ruta_excel_var.set(ruta)

    def _cargar_excel(self):
        ruta = self.ruta_excel_var.get().strip()
        if not ruta or not os.path.exists(ruta):
            self.lbl_estado_gen.configure(text="⚠️ Ruta inválida", text_color=AMARILLO)
            return
        try:
            import pandas as pd
            df = pd.read_excel(ruta)
            self.df_cargado = df

            # Limpiar tabla
            for row in self.tabla_clientes.get_children():
                self.tabla_clientes.delete(row)

            # Llenar tabla
            for _, fila in df.iterrows():
                self.tabla_clientes.insert("", "end", values=(
                    str(fila.get("CLIENTE", "")),
                    str(fila.get("CEDULA", "")),
                    str(fila.get("TELEFONO", "")),
                    str(fila.get("PRODUCTO", "")),
                    f"$ {fila.get('TOTAL', 0):,.0f}",
                ))

            # Stats
            self.stat_total.configure(text=str(len(df)))
            ciclo = str(df["CICLO"].iloc[0]) if "CICLO" in df.columns else "—"
            self.stat_ciclo.configure(text=ciclo)

            self.lbl_estado_gen.configure(
                text=f"✅ {len(df)} clientes cargados", text_color=VERDE
            )
            self.lbl_estado_header.configure(text="● Excel cargado", text_color=VERDE)

        except Exception as e:
            self.lbl_estado_gen.configure(text=f"❌ Error: {e}", text_color=ROJO)

    def _generar_facturas(self):
        if self.df_cargado is None:
            self.lbl_estado_gen.configure(text="⚠️ Carga primero un Excel", text_color=AMARILLO)
            return
        self.lbl_estado_gen.configure(text="⚙️ Generando facturas...", text_color=AZUL_CLARO)
        self.lbl_estado_header.configure(text="● Generando...", text_color=AZUL_CLARO)

        def _tarea():
            try:
                from modules.config_loader     import cargar_config
                from modules.consecutivo       import obtener_consecutivo, guardar_consecutivo
                from modules.factura_generator import generar_datos_factura
                from modules.excel_exporter    import exportar_excel
                from modules.carpeta_facturas  import crear_carpeta_facturas
                from modules.telefono_utils    import formatear_telefono
                from modules.pdf_generator     import generar_pdf
                import os

                config           = cargar_config()
                salida_excel     = config["RUTAS"]["salida_excel"]
                salida_facturas  = config["RUTAS"]["salida_facturas"]
                ruta_consecutivo = config["RUTAS"]["archivo_consecutivo"]
                prefijo          = config["FACTURACION"]["prefijo"]
                dias_venc        = int(config["FACTURACION"]["dias_vencimiento"])

                df = self.df_cargado
                ciclo = str(df["CICLO"].iloc[0]).strip()
                ruta_carpeta = crear_carpeta_facturas(salida_facturas, ciclo)
                consecutivo  = obtener_consecutivo(ruta_consecutivo)

                numeros = []; fechas_gen = []; fechas_ven = []
                rutas_pdf = []; telefonos_wa = []

                for _, fila in df.iterrows():
                    consecutivo += 1
                    datos_f      = generar_datos_factura(consecutivo, prefijo, dias_venc)
                    numero       = datos_f["numero"]
                    f_emision    = datos_f["fecha_emision"]
                    f_venc       = datos_f["fecha_vencimiento"]
                    tel_wa       = formatear_telefono(fila["TELEFONO"])
                    nom_pdf      = f"{numero}_{str(fila['CLIENTE']).replace(' ','_')}.pdf"
                    ruta_pdf     = os.path.join(ruta_carpeta, nom_pdf)

                    generar_pdf(ruta_pdf, {
                        "numero": numero, "fecha_emision": f_emision,
                        "fecha_vencimiento": f_venc,
                        "cliente": str(fila["CLIENTE"]).upper(),
                        "cedula": str(fila["CEDULA"]),
                        "direccion": str(fila["DIRECCION"]).upper(),
                        "telefono": str(fila["TELEFONO"]),
                        "producto": str(fila["PRODUCTO"]),
                        "cantidad": fila["CANTIDAD"],
                        "tarifa": fila["TARIFA"],
                        "total": fila["TOTAL"]
                    })
                    numeros.append(numero); fechas_gen.append(f_emision)
                    fechas_ven.append(f_venc); rutas_pdf.append(ruta_pdf)
                    telefonos_wa.append(tel_wa)

                df["NUMERO_FACTURA"]    = numeros
                df["FECHA_GENERACION"]  = fechas_gen
                df["FECHA_VENCIMIENTO"] = fechas_ven
                df["RUTA_FACTURA"]      = rutas_pdf
                df["TELEFONO_WHATSAPP"] = telefonos_wa

                self.archivo_excel_generado = exportar_excel(df, salida_excel)
                self.df_cargado = df
                guardar_consecutivo(ruta_consecutivo, consecutivo)

                n = len(df)
                self.after(0, lambda: self.lbl_estado_gen.configure(
                    text=f"✅ {n} facturas generadas", text_color=VERDE))
                self.after(0, lambda: self.lbl_estado_header.configure(
                    text="● Facturas listas", text_color=VERDE))
                self.after(0, self._poblar_tabla_envios)
                # Limpiar pantalla de facturación después de generar
                self.after(800, self._limpiar_panel_facturacion)

            except Exception as e:
                self.after(0, lambda: self.lbl_estado_gen.configure(
                    text=f"❌ {e}", text_color=ROJO))

        threading.Thread(target=_tarea, daemon=True).start()

    def _limpiar_panel_facturacion(self):
        """Limpia la UI de facturación tras generar: tabla, stats y ruta."""
        # Limpiar tabla de clientes
        for row in self.tabla_clientes.get_children():
            self.tabla_clientes.delete(row)

        # Resetear stats
        self.stat_total.configure(text="—")
        self.stat_ciclo.configure(text="—")

        # Limpiar campo de ruta
        self.ruta_excel_var.set("")

        # Ir automáticamente al panel de envío para ver el progreso
        self._cambiar_panel("envio")

    # ══════════════════════════════════════════════════════════════════════
    #  LÓGICA — ENVÍO
    # ══════════════════════════════════════════════════════════════════════

    def _poblar_tabla_envios(self):
        """Llena la tabla con TODOS los registros. Usa iid por índice para evitar duplicados."""
        if self.df_cargado is None:
            return

        for row in self.tabla_envios.get_children():
            self.tabla_envios.delete(row)

        # Mapa teléfono -> iid para actualizaciones en tiempo real
        self._iid_por_telefono = {}

        for i, (_, fila) in enumerate(self.df_cargado.iterrows(), 1):
            tel = str(fila.get("TELEFONO_WHATSAPP", "")).replace("+", "").strip()
            iid = f"row_{i}"   # iid único basado en posición, nunca choca
            self._iid_por_telefono[tel] = iid

            self.tabla_envios.insert("", "end", iid=iid, values=(
                i,
                str(fila.get("CLIENTE", "")),
                str(fila.get("TELEFONO_WHATSAPP", "")),
                str(fila.get("NUMERO_FACTURA", "")),
                "PENDIENTE",
                "—"
            ), tags=("PENDIENTE",))

        total = len(self.df_cargado)
        self.cnt_pendientes.configure(text=str(total))
        self.cnt_enviados.configure(text="0")
        self.cnt_fallidos.configure(text="0")
        self.barra_progreso.set(0)
        self.lbl_progreso_txt.configure(text=f"0 / {total} enviados")
        self.lbl_progreso_pct.configure(text="0%")

        # Iniciar auto-actualización si existe el json de estado
        self._auto_refrescar_estado()

    def _auto_refrescar_estado(self):
        """
        Refresca automáticamente la tabla leyendo el JSON de estado cada 3 segundos
        mientras el envío esté activo. No requiere presionar ningún botón.
        """
        ruta_json = getattr(self, "_ruta_estado_json", None)
        if not ruta_json:
            # Intentar deducir la ruta del excel generado
            excel = getattr(self, "archivo_excel_generado", None)
            if excel:
                base = os.path.splitext(excel)[0]
                ruta_json = base + "_estado.json"
                self._ruta_estado_json = ruta_json

        if ruta_json and os.path.exists(ruta_json):
            try:
                import json as _json
                with open(ruta_json, "r", encoding="utf-8") as f:
                    estado = _json.load(f)
                self._aplicar_estado_a_tabla(estado)
            except Exception:
                pass

        # Repetir cada 3 segundos mientras el hilo de envío esté vivo
        if self._hilo_envio and self._hilo_envio.is_alive():
            self.after(3000, self._auto_refrescar_estado)

    def _aplicar_estado_a_tabla(self, estado):
        """Aplica un dict de estado al mapa iid_por_telefono sin re-crear la tabla."""
        iid_map = getattr(self, "_iid_por_telefono", {})
        for tel, datos in estado.get("facturas", {}).items():
            iid = iid_map.get(tel)
            if not iid:
                continue
            try:
                est = datos.get("estado", "PENDIENTE")
                ts  = datos.get("timestamp") or "—"
                if ts and ts != "—":
                    ts = ts[11:19]
                item = self.tabla_envios.item(iid)
                vals = list(item["values"])
                vals[4] = est
                vals[5] = ts
                self.tabla_envios.item(iid, values=vals, tags=(est,))
            except Exception:
                pass

        env  = estado.get("enviados", 0)
        fall = estado.get("fallidos", 0)
        tot  = estado.get("total", 1)
        pend = estado.get("pendientes", 0)
        pct  = env / tot if tot else 0
        self.barra_progreso.set(pct)
        self.lbl_progreso_txt.configure(text=f"{env} / {tot} enviados")
        self.lbl_progreso_pct.configure(text=f"{int(pct*100)}%")
        self.cnt_enviados.configure(text=str(env))
        self.cnt_fallidos.configure(text=str(fall))
        self.cnt_pendientes.configure(text=str(pend))

    def _actualizar_fila_envio(self, telefono, estado, hora=""):
        """Actualiza visualmente una fila usando el mapa iid_por_telefono."""
        try:
            iid_map = getattr(self, "_iid_por_telefono", {})
            tel_limpio = str(telefono).replace("+", "").strip()
            iid = iid_map.get(tel_limpio)
            if not iid:
                return
            item = self.tabla_envios.item(iid)
            vals = list(item["values"])
            vals[4] = estado
            vals[5] = hora
            self.tabla_envios.item(iid, values=vals, tags=(estado,))
            self.tabla_envios.see(iid)
        except Exception:
            pass

    def _iniciar_envio(self):
        if self.df_cargado is None or "RUTA_FACTURA" not in self.df_cargado.columns:
            self.lbl_estado_envio.configure(text="⚠️ Genera las facturas primero", text_color=AMARILLO)
            return
        if self._hilo_envio and self._hilo_envio.is_alive():
            return

        self.btn_iniciar_envio.configure(state="disabled", text="⏳  Enviando...")
        self.lbl_estado_header.configure(text="● Enviando WhatsApp...", text_color=AZUL_CLARO)

        lista_envios = []
        for _, fila in self.df_cargado.iterrows():
            lista_envios.append({
                "telefono": str(fila["TELEFONO_WHATSAPP"]).replace("+", ""),
                "ruta_pdf": fila["RUTA_FACTURA"],
                "cliente" : fila["CLIENTE"]
            })

        total = len(lista_envios)
        enviados = [0]; fallidos = [0]

        def _tarea():
            try:
                from modules.whatsapp_sender import enviar_facturas_masivas
                # Llamamos a enviar_facturas_masivas pero necesitamos callbacks de progreso
                # Para la GUI usamos la versión con callbacks integrada abajo
                _enviar_con_progreso(lista_envios, total, enviados, fallidos)
            except Exception as e:
                self.after(0, lambda: self.lbl_estado_envio.configure(
                    text=f"❌ Error: {e}", text_color=ROJO))
            finally:
                self.after(0, lambda: self.btn_iniciar_envio.configure(
                    state="normal", text="📱  Iniciar Envío WhatsApp"))
                self.after(0, lambda: self.lbl_estado_header.configure(
                    text=f"● Envío completado: {enviados[0]} enviados", text_color=VERDE))

        def _enviar_con_progreso(lista, total, enviados, fallidos):
            import time, random, os
            from playwright.sync_api import sync_playwright
            from modules.mensaje_loader import cargar_mensaje, formatear_mensaje
            from modules.envio_estado import (
                inicializar_estado, filtrar_pendientes,
                marcar_enviado, marcar_fallido
            )

            plantilla = cargar_mensaje("mensaje_whatsapp.txt")
            archivo_excel = getattr(self, "archivo_excel_generado", "output/estado.xlsx")
            ruta_estado, estado_json = inicializar_estado(lista, archivo_excel)
            # Guardar ruta del json para auto-refresh en la GUI
            self._ruta_estado_json = ruta_estado
            pendientes = filtrar_pendientes(lista, estado_json)

            if not pendientes:
                self.after(0, lambda: self.lbl_estado_envio.configure(
                    text="✅ Ya todo fue enviado", text_color=VERDE))
                return

            # Detectar Chrome real instalado en el sistema
            rutas_chrome = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
                os.path.expandvars(r"%PROGRAMFILES%\Google\Chrome\Application\chrome.exe"),
            ]
            chrome_exe = next((r for r in rutas_chrome if os.path.exists(r)), None)

            user_agents = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36",
            ]

            args_browser = [
                "--start-maximized",
                "--disable-blink-features=AutomationControlled",
                "--no-first-run",
                "--no-default-browser-check",
            ]

            with sync_playwright() as p:
                if chrome_exe:
                    browser = p.chromium.launch(
                        executable_path=chrome_exe,
                        headless=False,
                        args=args_browser,
                    )
                else:
                    browser = p.chromium.launch(
                        headless=False,
                        args=args_browser,
                    )
                session_path = "whatsapp_session.json"
                context_kwargs = {
                    "user_agent": random.choice(user_agents),
                    "no_viewport": True,
                }
                if os.path.exists(session_path):
                    context_kwargs["storage_state"] = session_path
                else:
                    self.after(0, lambda: self.lbl_estado_envio.configure(
                        text="Sesion WhatsApp no encontrada; se abrira una nueva.",
                        text_color=AMARILLO,
                    ))

                context = browser.new_context(**context_kwargs)
                context.add_init_script(
                    "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"
                )
                page = context.new_page()
                page.goto("https://web.whatsapp.com")
                page.keyboard.press("F11")

                try:
                    page.wait_for_selector("div[role='textbox']", timeout=60000)
                except Exception:
                    page.wait_for_selector("div[role='textbox']", timeout=120000)

                # Guardar estado de sesión para reuso en futuras ejecuciones
                try:
                    context.storage_state(path=session_path)
                except Exception:
                    pass

                for idx, datos in enumerate(pendientes, 1):
                    telefono = datos["telefono"]
                    nombre   = datos["cliente"]
                    ruta_pdf = datos["ruta_pdf"]

                    # Marcar EN_CURSO en tabla
                    hora_actual = datetime.now().strftime("%H:%M:%S")
                    self.after(0, lambda t=telefono: self._actualizar_fila_envio(t, "EN_CURSO", "..."))

                    if idx > 1 and (idx - 1) % 25 == 0:
                        pausa = random.randint(120, 240)
                        self.after(0, lambda p=pausa: self.lbl_estado_envio.configure(
                            text=f"⏳ Pausa antibloqueo {p}s...", text_color=AMARILLO))
                        time.sleep(pausa)

                    try:
                        page.goto(f"https://web.whatsapp.com/send?phone={telefono}")
                        page.wait_for_selector("div[role='textbox']", timeout=60000)
                        time.sleep(random.uniform(2, 4))

                        mensaje = formatear_mensaje(plantilla, nombre)
                        caja = page.locator("div[role='textbox']").last
                        caja.click()

                        # Intentar pegar el mensaje de forma rápida usando JS
                        pasted = False
                        try:
                            caja.evaluate("(el, txt) => { el.innerText = txt; el.dispatchEvent(new InputEvent('input', {bubbles:true})); }", mensaje)
                            # Verificar
                            contenido = caja.evaluate("el => el.innerText")
                            if contenido and contenido.strip():
                                pasted = True
                        except Exception:
                            pasted = False

                        if not pasted:
                            # Fallback: tipear como humano si no quedó pegado
                            lineas  = mensaje.split("\n")
                            for i, linea in enumerate(lineas):
                                for char in linea:
                                    caja.type(char)
                                    time.sleep(random.uniform(0.04, 0.12))
                                if i < len(lineas) - 1:
                                    page.keyboard.press("Shift+Enter")

                        time.sleep(random.uniform(1, 2))
                        page.locator("span[data-icon='plus-rounded']").click()
                        time.sleep(random.uniform(1, 2))

                        with page.expect_file_chooser() as fc:
                            page.locator("text=Documento").click()
                        fc.value.set_files(ruta_pdf)
                        page.wait_for_selector("span[data-icon='wds-ic-send-filled']", timeout=60000)
                        time.sleep(random.uniform(1.5, 3))
                        page.keyboard.press("Enter")

                        marcar_enviado(ruta_estado, estado_json, telefono)
                        enviados[0] += 1
                        hora_ok = datetime.now().strftime("%H:%M:%S")

                        pct = enviados[0] / total
                        self.after(0, lambda t=telefono, h=hora_ok: self._actualizar_fila_envio(t, "ENVIADO", h))
                        self.after(0, lambda p=pct, e=enviados[0]: self._actualizar_progreso(p, e, total, fallidos[0]))

                        time.sleep(random.randint(18, 35))

                    except Exception as ex:
                        marcar_fallido(ruta_estado, estado_json, telefono, ex)
                        fallidos[0] += 1
                        hora_err = datetime.now().strftime("%H:%M:%S")
                        self.after(0, lambda t=telefono, h=hora_err: self._actualizar_fila_envio(t, "FALLIDO", h))
                        self.after(0, lambda p=(enviados[0]/total), e=enviados[0]: self._actualizar_progreso(p, e, total, fallidos[0]))
                        time.sleep(random.randint(10, 20))

                browser.close()

        self._hilo_envio = threading.Thread(target=_tarea, daemon=True)
        self._hilo_envio.start()

    def _actualizar_progreso(self, pct, enviados, total, fallidos):
        self.barra_progreso.set(pct)
        self.lbl_progreso_txt.configure(text=f"{enviados} / {total} enviados")
        self.lbl_progreso_pct.configure(text=f"{int(pct*100)}%")
        self.cnt_enviados.configure(text=str(enviados))
        self.cnt_fallidos.configure(text=str(fallidos))
        pendientes = total - enviados - fallidos
        self.cnt_pendientes.configure(text=str(max(0, pendientes)))

    def _cargar_estado_json(self):
        ruta = filedialog.askopenfilename(
            title="Cargar archivo de estado",
            filetypes=[("JSON", "*.json")]
        )
        if not ruta:
            return
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                estado = json.load(f)

            self._ruta_estado_json = ruta

            # Si la tabla ya tiene filas (iid_map existe), solo actualizar estados
            iid_map = getattr(self, "_iid_por_telefono", {})

            if iid_map:
                # Tabla ya poblada desde generación: aplicar estados encima
                self._aplicar_estado_a_tabla(estado)
            else:
                # Tabla vacía: construir desde el JSON (modo reanudación sin excel)
                for row in self.tabla_envios.get_children():
                    self.tabla_envios.delete(row)

                self._iid_por_telefono = {}
                for i, (tel, datos) in enumerate(estado.get("facturas", {}).items(), 1):
                    iid = f"row_{i}"
                    self._iid_por_telefono[tel] = iid
                    est = datos.get("estado", "PENDIENTE")
                    ts  = datos.get("timestamp") or "—"
                    if ts and ts != "—":
                        ts = ts[11:19]
                    self.tabla_envios.insert("", "end", iid=iid, values=(
                        i, datos["cliente"], tel, "—", est, ts
                    ), tags=(est,))

                self._aplicar_estado_a_tabla(estado)

            self.lbl_estado_envio.configure(text="✅ Estado cargado", text_color=VERDE)
        except Exception as e:
            self.lbl_estado_envio.configure(text=f"❌ {e}", text_color=ROJO)

    # ══════════════════════════════════════════════════════════════════════
    #  LÓGICA — CONFIG
    # ══════════════════════════════════════════════════════════════════════

    def _guardar_config(self):
        try:
            import configparser
            config = configparser.ConfigParser()
            config["RUTAS"] = {
                "excel_entrada"      : self.ruta_excel_var.get(),
                "salida_root"        : self.config_vars["Ruta salida facturas"].get(),
                "salida_facturas"    : self.config_vars["Ruta salida facturas"].get(),
                "archivo_consecutivo": self.config_vars["Ruta consecutivo"].get(),
                "salida_excel"       : self.config_vars["Ruta Excel salida"].get(),
            }
            config["FACTURACION"] = {
                "prefijo"         : self.config_vars["Prefijo de factura"].get(),
                "dias_vencimiento": self.config_vars["Días vencimiento"].get(),
                "moneda"          : self.config_vars["Moneda"].get(),
                "empresa"         : self.config_vars["Empresa"].get(),
            }
            with open("config.ini", "w", encoding="utf-8") as f:
                config.write(f)
            self.lbl_estado_header.configure(text="● config.ini guardado", text_color=VERDE)
        except Exception as e:
            self.lbl_estado_header.configure(text=f"❌ {e}", text_color=ROJO)

    def _guardar_mensaje(self):
        try:
            texto = self.txt_mensaje.get("1.0", "end").strip()
            with open("mensaje_whatsapp.txt", "w", encoding="utf-8") as f:
                f.write(texto)
            self.lbl_estado_header.configure(text="● Mensaje guardado", text_color=VERDE)
        except Exception as e:
            self.lbl_estado_header.configure(text=f"❌ {e}", text_color=ROJO)


# ══════════════════════════════════════════════════════════════════════════
#  ENTRADA
# ══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = SistemaFacturacion()
    app.mainloop()
