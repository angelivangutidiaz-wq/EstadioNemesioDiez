# front/elegir_asiento.py
import tkinter as tk
from tkinter import font
from tkinter import ttk
from tkinter import messagebox

class VistaElegirAsiento:
    def __init__(self, master_frame, zona_nombre, evento_activo=None, al_regresar_callback=None):
        self.master = master_frame
        self.zona_visual = zona_nombre.upper().strip()
        
        self.evento = evento_activo
        self.al_regresar = al_regresar_callback
        
        # --- PALETA DE COLORES "INFIERNO PREMIUM" ---
        self.ROJO_TOLUCA = "#C4161C"
        self.NEGRO_INFIERNO = "#0F0203"
        self.CARD_BG = "#190708"
        self.ORO_C_A = "#D4AF37"
        self.CYAN_ENFOQUE = "#00E5FF"
        self.TEXTO_MUTED = "#8E7273"
        self.BLANCO = "#FFFFFF"
        self.VERDE_CANCHA = "#11331E"
        
        self.COLOR_DISPONIBLE = "#520B0E"
        self.COLOR_OCUPADO = "#242424"
        self.COLOR_SELECC = "#00E5FF"
        self.COLOR_HOVER = "#E51A21"

        self.asientos_seleccionados = []  
        
        # --- PARÁMETROS DE CONTROL ZOOM Y PAN ---
        self.escala = 0.95           
        self.escala_min = 0.3       
        self.escala_max = 5.0       
        self.pan_x = 0              
        self.pan_y = 0              
        self.last_x = 0             
        self.last_y = 0
        self.asiento_bajo_mouse = None
        self.diccionario_metadatos = {} 

        # --- SISTEMA DE SUB-SECTORIZACIÓN INTELIGENTE (IHC) ---
        self.sectores_disponibles = ["Grada Completa"]
        self.sector_seleccionado = "Grada Completa"
        
        # 1. Cabeceras (Generales y Diablos) - Divididas transversalmente (Baja, Media, Alta)
        if "GENERAL" in self.zona_visual or "DIABLOS" in self.zona_visual:
            self.sectores_disponibles = ["Sector Bajo", "Sector Medio", "Sector Alto"]
            self.sector_seleccionado = "Sector Medio" # Inicia al centro por defecto
            
        # 2. Plateas Preferentes (2 bloques grandes laterales)
        elif "PREFERENTE" in self.zona_visual or "PREF" in self.zona_visual:
            self.sectores_disponibles = ["Sector Izquierdo", "Sector Derecho"]
            if "IZQ" in self.zona_visual or "IZQUIERDO" in self.zona_visual:
                self.sector_seleccionado = "Sector Izquierdo"
            elif "DER" in self.zona_visual or "DERECHO" in self.zona_visual:
                self.sector_seleccionado = "Sector Derecho"
            else:
                self.sector_seleccionado = "Sector Izquierdo"
            
        # 3. Palcos Especiales (3 bloques independientes chicos)
        elif "PALCO" in self.zona_visual:
            self.sectores_disponibles = ["Sector Izquierdo", "Sector Centro", "Sector Derecho"]
            self.sector_seleccionado = "Sector Centro"

        # Mapeo inicial de la zona hacia el identificador del Backend
        self.zona_nombre = self._mapear_nombre_zona(self.zona_visual, self.sector_seleccionado)

        if self.evento and self.zona_nombre in self.evento.estadio.zonas_config:
            self.precio_unitario = self.evento.estadio.zonas_config[self.zona_nombre]["precio"]
        else:
            self.precio_unitario = 500.0

        self.columnas_totales_backend = 16  
        self._sincronizar_con_inventario_real()

        for widget in self.master.winfo_children():
            widget.destroy()

        self._setup_ui()

    def _mapear_nombre_zona(self, nombre_visual, sector_activo):
        """Mapea el nombre visual al string indexado exactamente en el Backend."""
        nombre_upper = nombre_visual.upper()
        
        # 1. Cabeceras Diablos
        if "DIABLOS N3" in nombre_upper: return "DIABLOS N3"
        if "DIABLOS N2" in nombre_upper: return "DIABLOS N2"
        if "DIABLOS N1" in nombre_upper: return "DIABLOS N1"
        
        # 2. Cabeceras General (Estructura real de Base de Datos)
        if "GENERAL N1" in nombre_upper: return "GENERAL N1"
        if "GENERAL N2" in nombre_upper: return "GENERAL N2"
        
        # 3. Plateas Preferentes
        if "PREF. N1" in nombre_upper or "PREFERENTE N1" in nombre_upper: 
            return "PREF. N1 IZQ" if "IZQUIERDO" in sector_activo.upper() else "PREF. N1 DER"
        if "PREF. N2" in nombre_upper or "PREFERENTE N2" in nombre_upper: 
            return "PREF. N2 IZQ" if "IZQUIERDO" in sector_activo.upper() else "PREF. N2 DER"
            
        # 4. Palcos y VID
        if "EURUS" in nombre_upper: return "VID EURUS"
        if "ESCARLATA" in nombre_upper: return "ESCARLATA"
        
        sufijo_palco = "CEN"
        if "IZQUIERDO" in sector_activo.upper(): sufijo_palco = "IZQ"
        elif "DERECHO" in sector_activo.upper(): sufijo_palco = "DER"
        
        if "PALCOS ALTA" in nombre_upper: return f"PALCOS ALTA {sufijo_palco}"
        if "PALCOS BAJA" in nombre_upper: return f"PALCOS BAJA {sufijo_palco}"
        return nombre_visual

    
    def _sincronizar_con_inventario_real(self):
        self.zona_logica = None
        self.asientos_totales_lista = []
        
        if self.evento and hasattr(self.evento, "estadio"):
            if self.zona_nombre in self.evento.estadio.zonas:
                self.zona_logica = self.evento.estadio.zonas[self.zona_nombre]
                self.asientos_totales_lista = list(self.zona_logica.asientos.keys())

        self.capacidad_total = len(self.asientos_totales_lista) if self.zona_logica else 160
        self.es_horizontal = any(k in self.zona_nombre for k in ["PREF", "VID EURUS", "ESCARLATA", "PALCOS"])
        
        if self.es_horizontal:
            if any(k in self.zona_nombre for k in ["PREF", "VID", "ESCARLATA"]):
                self.filas_visuales_grada = 13 
                self.columnas_visuales_totales = 77 if "PREF" in self.zona_nombre else 39
                self.columnas_render = range(1, self.columnas_visuales_totales + 1)
            elif "PALCOS" in self.zona_nombre:
                self.columnas_visuales_totales = 30
                self.columnas_render = range(1, self.columnas_visuales_totales + 1)
                self.filas_visuales_grada = (self.capacidad_total // self.columnas_visuales_totales) + \
                                            (1 if self.capacidad_total % self.columnas_visuales_totales != 0 else 0)
        else:
            # Cabeceras verticales estándar - 16 columnas estables
            self.columnas_visuales_totales = self.columnas_totales_backend = 16
            
            filas_totales_backend = (self.capacidad_total // self.columnas_totales_backend) + \
                                    (1 if self.capacidad_total % self.columnas_totales_backend != 0 else 0)
            
            # --- COMPORTAMIENTO EXCLUSIVO PARA LAS NUEVAS ZONAS DE GENERAL ---
            # Replicamos exactamente lo que querías: renderizar la grada completa con todas sus filas consecutivas.
            if any(k in self.zona_nombre.upper() for k in ["GENERAL ALTA", "GENERAL MEDIA", "GENERAL BAJA"]):
                self.rango_filas_render = range(0, filas_totales_backend)
                self.filas_visuales_grada = filas_totales_backend
            else:
                # --- TU LÓGICA ORIGINAL PARA TRIBUNA DIABLOS Y DEMÁS CABECERAS (INTACTA) ---
                # Este bloque se mantiene al 100% fiel a tu estructura previa sin alterar una sola línea.
                self.filas_visuales_grada = filas_totales_backend // 3
                if self.filas_visuales_grada == 0: self.filas_visuales_grada = 1
                
                if self.sector_seleccionado == "Sector Bajo":
                    self.rango_filas_render = range(self.filas_visuales_grada * 2, filas_totales_backend)
                elif self.sector_seleccionado == "Sector Medio":
                    self.rango_filas_render = range(self.filas_visuales_grada, self.filas_visuales_grada * 2)
                elif self.sector_seleccionado == "Sector Alto":
                    self.rango_filas_render = range(0, self.filas_visuales_grada)
                else:
                    self.rango_filas_render = range(0, filas_totales_backend)

            self.columnas_render = range(1, 17)

        # Ajuste adaptativo del tamaño de butaca según la zona
        if any(k in self.zona_nombre for k in ["GENERAL", "DIABLOS"]):
            self.w_asiento = 28  
            self.h_asiento = 16  
            self.gap = 4
        elif "PREF" in self.zona_nombre:
            self.w_asiento = 16  
            self.h_asiento = 18
            self.gap = 3
        elif "PALCOS" in self.zona_nombre:
            self.w_asiento = 24  
            self.h_asiento = 20
            self.gap = 4
        else:
            self.w_asiento = 26
            self.h_asiento = 22
            self.gap = 4

        # Ajuste adaptativo del tamaño de butaca según la zona
        if any(k in self.zona_nombre for k in ["GENERAL", "DIABLOS"]):
            self.w_asiento = 28  
            self.h_asiento = 16  
            self.gap = 4
        elif "PREF" in self.zona_nombre:
            self.w_asiento = 16  
            self.h_asiento = 18
            self.gap = 3
        elif "PALCOS" in self.zona_nombre:
            self.w_asiento = 24  
            self.h_asiento = 20
            self.gap = 4
        else:
            self.w_asiento = 26
            self.h_asiento = 22
            self.gap = 4

    def _obtener_orientacion_cancha(self):
        nombre_upper = self.zona_nombre.upper()
        if "PALCOS" in nombre_upper: 
            return tk.BOTTOM, "⬇ TERRENO DE JUEGO (CANCHA) ⬇"
        elif any(k in nombre_upper for k in ["PREF", "VID EURUS", "ESCARLATA"]): 
            return tk.TOP, "⬆ TERRENO DE JUEGO (CANCHA) ⬆"
        elif "DIABLOS" in nombre_upper: 
            # Tribuna Diablos: La cancha se visualiza a la derecha
            return tk.RIGHT, "➡\n\nC\nA\nN\nC\nH\nA\n\n➡"
        elif "GENERAL" in nombre_upper: 
            # Zonas de General: La cancha se visualiza a la izquierda
            return tk.LEFT, "⬅\n\nC\nA\nN\nC\nH\nA\n\n⬅"
        else: 
            return tk.LEFT, "⬅\n\nC\nA\nN\nC\nH\nA\n\n⬅"

    def _setup_ui(self):
        self.master.configure(bg=self.NEGRO_INFIERNO)

        self.main_frame = tk.Frame(self.master, bg=self.NEGRO_INFIERNO)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=15)

        self.fuente_titulo = font.Font(family="Impact", size=24, weight="bold")
        self.fuente_sub = font.Font(family="Segoe UI", size=9)
        self.fuente_hud_zona = font.Font(family="Segoe UI Black", size=13, weight="bold")
        self.fuente_hud_precio = font.Font(family="Impact", size=38)

        self.col_izquierda = tk.Frame(self.main_frame, bg=self.NEGRO_INFIERNO)
        self.col_izquierda.pack(side="left", fill="both", expand=True)

        self.header = tk.Frame(self.col_izquierda, bg=self.NEGRO_INFIERNO)
        self.header.pack(fill="x", anchor="w", pady=(0, 5))
        
        if self.al_regresar:
            tk.Button(
                self.header, text="← VOLVER AL ESTADIO GENERAL", font=("Segoe UI", 9, "bold"),
                bg=self.NEGRO_INFIERNO, fg=self.ORO_C_A, bd=0, cursor="hand2",
                activebackground=self.NEGRO_INFIERNO, activeforeground=self.BLANCO,
                command=self.al_regresar
            ).pack(anchor="w", pady=(0, 4))
        
        self.lbl_titulo_zona = tk.Label(self.header, text="", font=self.fuente_titulo, bg=self.NEGRO_INFIERNO, fg=self.BLANCO)
        self.lbl_titulo_zona.pack(anchor="w")
        self._actualizar_texto_titulo()
        
        tk.Label(self.header, text="[Trackpad / Rueda] Zoom Focalizado | [Click Izquierdo + Arrastrar] Moverse por la fila", font=self.fuente_sub, bg=self.NEGRO_INFIERNO, fg=self.TEXTO_MUTED).pack(anchor="w")

        self.panel_mapa_interactivo = tk.Frame(self.col_izquierda, bg=self.NEGRO_INFIERNO)
        self.panel_mapa_interactivo.pack(fill="both", expand=True, pady=5)

        lado_cancha, texto_cancha = self._obtener_orientacion_cancha()
        self.banner_cancha = tk.Frame(self.panel_mapa_interactivo, bg=self.VERDE_CANCHA, height=32 if lado_cancha in (tk.TOP, tk.BOTTOM) else 0, width=42 if lado_cancha in (tk.LEFT, tk.RIGHT) else 0)
        self.banner_cancha.pack(side=lado_cancha, fill="x" if lado_cancha in (tk.TOP, tk.BOTTOM) else "y", pady=5 if lado_cancha in (tk.TOP, tk.BOTTOM) else 0)
        self.banner_cancha.pack_propagate(False)
        tk.Label(self.banner_cancha, text=texto_cancha, font=("Segoe UI Black", 9), bg=self.VERDE_CANCHA, fg=self.BLANCO).pack(expand=True, fill="both")

        self.canvas = tk.Canvas(self.panel_mapa_interactivo, bg=self.NEGRO_INFIERNO, highlightthickness=0, cursor="fleur")
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<ButtonPress-1>", self._iniciar_pan)
        self.canvas.bind("<B1-Motion>", self._ejecutar_pan)
        self.canvas.bind("<Motion>", self._detectar_colision_asiento)
        self.canvas.bind("<Button-1>", self._conmutar_seleccion_asiento)
        
        self.canvas.bind("<MouseWheel>", self._gestionar_zoom)      
        self.canvas.bind("<Button-4>", self._gestionar_zoom)        
        self.canvas.bind("<Button-5>", self._gestionar_zoom)        

        # --- LADO DERECHO: CONSOLA DE COMPRA (HUD) ---
        self.hud_frame = tk.Frame(self.main_frame, bg=self.CARD_BG, width=280)
        self.hud_frame.pack(side="right", fill="y", pady=(5, 5), padx=(20, 0))
        self.hud_frame.pack_propagate(False)

        tk.Frame(self.hud_frame, bg=self.ROJO_TOLUCA, height=4).pack(fill="x")

        if len(self.sectores_disponibles) > 1:
            tk.Label(self.hud_frame, text="SECTOR DE TRIBUNA", font=("Segoe UI", 9, "bold"), bg=self.CARD_BG, fg=self.ORO_C_A).pack(pady=(20, 0))
            self.combo_sectores = ttk.Combobox(self.hud_frame, state="readonly", values=self.sectores_disponibles, width=22)
            self.combo_sectores.set(self.sector_seleccionado)
            self.combo_sectores.pack(pady=5)
            self.combo_sectores.bind("<<ComboboxSelected>>", self._cambiar_sector_grada)

        tk.Label(self.hud_frame, text="LOCALIDAD ACTIVA", font=("Segoe UI", 9, "bold"), bg=self.CARD_BG, fg=self.TEXTO_MUTED).pack(pady=(25, 0))
        self.lbl_hud_zona_dinamica = tk.Label(self.hud_frame, text=self.zona_nombre, font=self.fuente_hud_zona, bg=self.CARD_BG, fg=self.BLANCO)
        self.lbl_hud_zona_dinamica.pack(pady=5)

        tk.Label(self.hud_frame, text="ASIENTOS APARTADOS", font=("Segoe UI", 9, "bold"), bg=self.CARD_BG, fg=self.TEXTO_MUTED).pack(pady=(20, 0))
        self.txt_hud_asientos = tk.Text(self.hud_frame, font=("Segoe UI Black", 11), bg=self.CARD_BG, fg=self.CYAN_ENFOQUE, bd=0, height=3, width=24, wrap="word")
        self.txt_hud_asientos.insert("1.0", "NINGUNO")
        self.txt_hud_asientos.configure(state="disabled")
        self.txt_hud_asientos.pack(pady=5, padx=10)

        tk.Label(self.hud_frame, text="MONTO TOTAL (MXN)", font=("Segoe UI", 9, "bold"), bg=self.CARD_BG, fg=self.TEXTO_MUTED).pack(pady=(20, 0))
        self.lbl_hud_precio = tk.Label(self.hud_frame, text="$0", font=self.fuente_hud_precio, bg=self.CARD_BG, fg=self.ORO_C_A)
        self.lbl_hud_precio.pack(pady=5)

        self.btn_confirmar = tk.Label(self.hud_frame, text="COMPRAR ENTRADAS", font=("Segoe UI", 10, "bold"), bg="#281112", fg=self.BLANCO, width=22, pady=12, cursor="hand2")
        self.btn_confirmar.pack(side="bottom", pady=35)
        self.btn_confirmar.bind("<Button-1>", self._solicitar_reserva_backend)

        self.master.update_idletasks()
        self._inicializar_centrado_grada()
        self._redibujar_lienzo_vectorial()

    def _actualizar_texto_titulo(self):
        subtitulo = f" — {self.sector_seleccionado.upper()}" if self.sector_seleccionado != "Grada Completa" else ""
        base_clean = self.zona_visual.replace("IZQUIERDO", "").replace("DERECHO", "").replace("CENTRO", "").replace("IZQ", "").replace("DER", "").replace("CEN", "").replace("BAJO", "").replace("MEDIO", "").replace("ALTO", "").strip()
        self.lbl_titulo_zona.config(text=f"{base_clean}{subtitulo}")

    def _cambiar_sector_grada(self, event):
        self.sector_seleccionado = self.combo_sectores.get()
        self.zona_nombre = self._mapear_nombre_zona(self.zona_visual, self.sector_seleccionado)
        
        self.asientos_seleccionados = []
        self._actualizar_hud_consola()
        
        self.lbl_hud_zona_dinamica.config(text=self.zona_nombre)
        self._actualizar_texto_titulo()
        
        self._sincronizar_con_inventario_real()
        self._inicializar_centrado_grada()
        self._redibujar_lienzo_vectorial()

    def _inicializar_centrado_grada(self):
        # Forzar a Tkinter a actualizar los widgets para obtener el ancho y alto real del Canvas en pantalla
        self.master.update_idletasks()
        
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        
        # Si la ventana aún no se renderiza bien, usamos valores por defecto sanos
        if cw <= 1: cw = 750
        if ch <= 1: ch = 450
        
        columnas_visibles_count = len(self.columnas_render)
        ancho_total_grada = columnas_visibles_count * (self.w_asiento + self.gap) * self.escala
        alto_total_grada = self.filas_visuales_grada * (self.h_asiento + self.gap) * self.escala
        
        # Centrado perfecto tanto en X como en Y basado en el tamaño real del área interactiva
        self.pan_x = (cw - ancho_total_grada) / 2
        self.pan_y = (ch - alto_total_grada) / 2
        
        # Si el cálculo da negativo por un zoom muy grande, lo dejamos con un margen limpio
        if self.pan_y < 20: self.pan_y = 30

    def _redibujar_lienzo_vectorial(self):
        # CORRECCIÓN CRÍTICA: Borramos solo lo dinámico, NUNCA el espacio total del canvas
        self.canvas.delete("dinamico")
        self.diccionario_metadatos.clear()
        
        columnas_visibles_count = len(self.columnas_render)
        
        ancho_g = columnas_visibles_count * (self.w_asiento + self.gap) * self.escala
        alto_g = self.filas_visuales_grada * (self.h_asiento + self.gap) * self.escala
        
        # Le asignamos el tag "dinamico" al fondo
        self.canvas.create_rectangle(
            self.pan_x - 20, self.pan_y - 20, 
            self.pan_x + ancho_g + 20, self.pan_y + alto_g + 20, 
            fill="#120405", outline="#2B0709", width=2,
            tags="dinamico"
        )

        filas_a_recorrer = range(self.filas_visuales_grada) if self.es_horizontal else self.rango_filas_render

        for r_idx, r_real in enumerate(filas_a_recorrer):
            if self.es_horizontal:
                base_row_idx_virtual = r_real * self.columnas_visuales_totales
            else:
                base_row_idx_virtual = r_real * self.columnas_totales_backend
            
            if self.asientos_totales_lista and base_row_idx_virtual < len(self.asientos_totales_lista):
                fila_letra = self.asientos_totales_lista[base_row_idx_virtual].split('-')[0]
            else:
                resultado = ""
                temp_r = r_real
                while temp_r >= 0:
                    resultado = chr(65 + (temp_r % 26)) + resultado
                    temp_r = (temp_r // 26) - 1
                fila_letra = resultado

            if self.escala > 0.4:  
                y_text_pos = self.pan_y + (r_idx * (self.h_asiento + self.gap) + self.h_asiento / 2) * self.escala
                self.canvas.create_text(
                    self.pan_x - 38 * self.escala, y_text_pos, 
                    text=f"FILA {fila_letra}", fill=self.TEXTO_MUTED, 
                    font=("Segoe UI", int(8 * self.escala), "bold"),
                    tags="dinamico"
                )
                self.canvas.create_text(
                    self.pan_x + ancho_g + 38 * self.escala, y_text_pos, 
                    text=f"FILA {fila_letra}", fill=self.TEXTO_MUTED, 
                    font=("Segoe UI", int(8 * self.escala), "bold"),
                    tags="dinamico"
                )

            for c_render_idx, c_real in enumerate(self.columnas_render):
                if self.es_horizontal:
                    idx_lineal = base_row_idx_virtual + c_render_idx
                else:
                    idx_lineal = base_row_idx_virtual + (c_real - 1)
                
                if self.asientos_totales_lista:
                    if idx_lineal >= len(self.asientos_totales_lista):
                        break
                    asiento_id = self.asientos_totales_lista[idx_lineal]
                    esta_ocupado = self.zona_logica.asientos[asiento_id].esta_ocupado
                else:
                    asiento_id = f"{fila_letra}-{c_real}"
                    esta_ocupado = False

                if "PREF" in self.zona_nombre:
                    num_asiento_real = c_render_idx + 1
                    asiento_id_esperado = f"{fila_letra}-{num_asiento_real}"
                    if self.zona_logica and asiento_id_esperado in self.zona_logica.asientos:
                        asiento_id = asiento_id_esperado
                        esta_ocupado = self.zona_logica.asientos[asiento_id].esta_ocupado
                    else:
                        continue

                x1 = self.pan_x + (c_render_idx * (self.w_asiento + self.gap)) * self.escala
                y1 = self.pan_y + (r_idx * (self.h_asiento + self.gap)) * self.escala
                x2 = x1 + self.w_asiento * self.escala
                y2 = y1 + self.h_asiento * self.escala

                if asiento_id in self.asientos_seleccionados:
                    color = self.COLOR_SELECC
                    borde = self.BLANCO
                elif asiento_id == self.asiento_bajo_mouse:
                    color = self.COLOR_HOVER
                    borde = self.BLANCO
                else:
                    color = self.COLOR_OCUPADO if esta_ocupado else self.COLOR_DISPONIBLE
                    borde = "#050001" if esta_ocupado else "#7C1216"

                tag_butaca = f"asiento_id_{asiento_id.replace('-', '_')}"
                
                # Agregamos los tags "dinamico" y "butaca"
                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline=borde, width=1, 
                    tags=(tag_butaca, "butaca", "dinamico")
                )
                
                self.diccionario_metadatos[tag_butaca] = (asiento_id, esta_ocupado)

                if self.escala > 1.1:
                    num_col = asiento_id.split('-')[1]
                    color_txt = self.NEGRO_INFIERNO if (asiento_id in self.asientos_seleccionados or asiento_id == self.asiento_bajo_mouse) else (self.TEXTO_MUTED if esta_ocupado else self.BLANCO)
                    self.canvas.create_text(
                        (x1 + x2)/2, (y1 + y2)/2, text=num_col, fill=color_txt, 
                        font=("Arial", int(7 * self.escala), "bold"),
                        tags="dinamico"
                    )
    
    def _gestionar_zoom(self, event):
        if event.num == 4 or event.delta > 0:
            factor = 1.20  
        else:
            factor = 0.80  

        nueva_escala = self.escala * factor
        if self.escala_min <= nueva_escala <= self.escala_max:
            mx = self.canvas.canvasx(event.x)
            my = self.canvas.canvasy(event.y)

            self.pan_x = mx - (mx - self.pan_x) * factor
            self.pan_y = my - (my - self.pan_y) * factor
            self.escala = nueva_escala
            self._redibujar_canvas_con_limites()

    def _iniciar_pan(self, event):
        self.last_x = event.x
        self.last_y = event.y

    def _ejecutar_pan(self, event):
        dx = event.x - self.last_x
        dy = event.y - self.last_y
        
        self.pan_x += dx
        self.pan_y += dy
        
        self.last_x = event.x
        self.last_y = event.y
        
        self._redibujar_canvas_con_limites()

    def _redibujar_canvas_con_limites(self):
        cw = self.canvas.winfo_width() if self.canvas.winfo_width() > 1 else 750
        ch = self.canvas.winfo_height() if self.canvas.winfo_height() > 1 else 450
        
        columnas_visibles_count = len(self.columnas_render)
        ancho_g = columnas_visibles_count * (self.w_asiento + self.gap) * self.escala
        alto_g = self.filas_visuales_grada * (self.h_asiento + self.gap) * self.escala
        
        # Límites de contención estrictos pero dinámicos para que no salte a las esquinas
        margen_x = cw - 30
        margen_y = ch - 30
        
        if self.pan_x > margen_x: self.pan_x = margen_x
        if self.pan_x < -ancho_g + 30: self.pan_x = -ancho_g + 30
        if self.pan_y > margen_y: self.pan_y = margen_y
        if self.pan_y < -alto_g + 30: self.pan_y = -alto_g + 30
        
        self._redibujar_lienzo_vectorial()

    def _detectar_colision_asiento(self, event):
        mx = self.canvas.canvasx(event.x)
        my = self.canvas.canvasy(event.y)
        
        elementos = self.canvas.find_overlapping(mx, my, mx + 1, my + 1)
        asiento_hallado = None

        for item in elementos:
            tags = self.canvas.gettags(item)
            tag_id = next((t for t in tags if t.startswith("asiento_id_")), None)
            
            if tag_id in self.diccionario_metadatos:
                asiento_id, esta_ocupado = self.diccionario_metadatos[tag_id]
                if not esta_ocupado:
                    asiento_hallado = asiento_id
                break

        if self.asiento_bajo_mouse != asiento_hallado:
            self.asiento_bajo_mouse = asiento_hallado
            self._redibujar_lienzo_vectorial()

    def _conmutar_seleccion_asiento(self, event):
        if self.asiento_bajo_mouse:
            asiento_id = self.asiento_bajo_mouse
            if asiento_id in self.asientos_seleccionados:
                self.asientos_seleccionados.remove(asiento_id)
            else:
                # --- VALIDACIÓN DE LÍMITE DE SELECCIÓN ---
                if len(self.asientos_seleccionados) >= 6:
                    messagebox.showwarning(
                        "Límite de Asientos", 
                        "No es posible seleccionar más de 6 asientos por transacción."
                    )
                    return 
                self.asientos_seleccionados.append(asiento_id)
            self._actualizar_hud_consola()
            self._redibujar_lienzo_vectorial()

    def _actualizar_hud_consola(self):
        self.txt_hud_asientos.configure(state="normal")
        self.txt_hud_asientos.delete("1.0", tk.END)

        if not self.asientos_seleccionados:
            self.txt_hud_asientos.insert("1.0", "NINGUNO")
            self.lbl_hud_precio.config(text="$0")
            self.btn_confirmar.config(bg="#281112")
        else:
            self.txt_hud_asientos.insert("1.0", ", ".join(sorted(self.asientos_seleccionados)))
            monto_total = len(self.asientos_seleccionados) * self.precio_unitario
            self.lbl_hud_precio.config(text=f"${monto_total:,.2f}")
            self.btn_confirmar.config(bg=self.ROJO_TOLUCA)
        self.txt_hud_asientos.configure(state="disabled")

    def _solicitar_reserva_backend(self, event):
        if not self.asientos_seleccionados or not self.evento:
            return
        
        # 1. VENTANA DE CONFIRMACIÓN DE COMPRA
        monto_total = len(self.asientos_seleccionados) * self.precio_unitario
        asientos_str = ", ".join(sorted(self.asientos_seleccionados))
        
        pregunta_confirmacion = messagebox.askyesno(
            "Confirmar Compra",
            f"¿Deseas proceder con la compra de los siguientes boletos?\n\n"
            f"Localidad: {self.zona_nombre}\n"
            f"Asientos: {asientos_str}\n"
            f"Total a pagar: ${monto_total:,.2f} MXN\n\n"
            f"¿Los datos son correctos?"
        )
        
        if not pregunta_confirmacion:
            return  # El usuario canceló la operación, no pasa nada
            
        # 2. PROCESAMIENTO EN BACKEND
        exito, asientos_apartados = self.evento.reservar_boletos_en_zona(
            self.zona_nombre, 
            self.asientos_seleccionados
        )
        
        if exito:
            # 3. VENTANA DE COMPRA EXITOSA
            messagebox.showinfo(
                "¡Compra Exitosa!",
                f"Tus boletos han sido reservados correctamente.\n\n"
                f"¡Nos vemos en el Infierno!"
            )
            
            print(f"✅ RESERVA EXITOSA EN BACKEND para: {asientos_apartados}")
            self.asientos_seleccionados = []
            self._sincronizar_con_inventario_real()
            self._actualizar_hud_consola()
            self._redibujar_lienzo_vectorial()
            if self.al_regresar:
                self.al_regresar()
        else:
            messagebox.showerror(
                "Error de Reserva",
                "Lamentablemente, uno o más de los asientos seleccionados "
                "fueron ocupados por otro usuario mientras realizabas la operación.\n\n"
                "Por favor, selecciona asientos disponibles e intenta de nuevo."
            )
            print("❌ ERROR: Uno o más asientos ya se encuentran ocupados en el servidor.")