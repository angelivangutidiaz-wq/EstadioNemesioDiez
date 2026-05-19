# front/elegir_zona.py
import tkinter as tk
from tkinter import font
import os
from PIL import Image, ImageTk

class ElegirZonaVentana:
    def __init__(self, master_frame, al_seleccionar_zona_callback):
        """
        master_frame: Contenedor dinámico de la vista.
        al_seleccionar_zona_callback: Transición hacia Elegir Asiento.
        """
        self.master = master_frame
        self.on_select_zona = al_seleccionar_zona_callback
        
        # --- PALETA DE COLORES OFICIAL "INFIERNO PREMIUM" ---
        self.ROJO_TOLUCA = "#C4161C"        # Rojo Escarlata Institucional
        self.ROJO_HOVER = "#FF2229"         # Rojo Neón Táctico
        self.ROJO_REPOSO = "#260405"        # Fondo de tribuna apagada
        self.NEGRO_INFIERNO = "#0F0203"     # Fondo general profundo de la App
        self.CARD_BG = "#190708"            # Fondo de paneles HUD de información
        self.ORO_C_A = "#D4AF37"            # Acento premium para VIP/Palcos
        self.CYAN_ENFOQUE = "#00E5FF"       # Cursor táctico tecnológico
        self.TEXTO_MUTED = "#8E7273"        # Gris rojizo elegante para subtítulos
        self.BLANCO = "#FFFFFF"

        # Ruta de recursos basada en tu estructura de carpetas
        self.ruta_recursos = os.path.join(os.path.dirname(__file__), "..", "recursos")
        self.imagenes_cache = {}

        self._setup_ui()

    def _setup_ui(self):
        self.master.configure(bg=self.NEGRO_INFIERNO)

        self.main_frame = tk.Frame(self.master, bg=self.NEGRO_INFIERNO)
        self.main_frame.pack(fill="both", expand=True, padx=25, pady=20)

        # --- SISTEMA TIPOGRÁFICO ---
        self.fuente_titulo = font.Font(family="Impact", size=26, weight="bold")
        self.fuente_sub = font.Font(family="Segoe UI", size=10)
        self.fuente_hud_zona = font.Font(family="Segoe UI Black", size=18, weight="bold")
        self.fuente_hud_precio = font.Font(family="Impact", size=44)

        # --- COLUMNA IZQUIERDA (MAPA Y ENCABEZADO) ---
        self.col_izquierda = tk.Frame(self.main_frame, bg=self.NEGRO_INFIERNO)
        self.col_izquierda.pack(side="left", fill="both", expand=True)

        # Encabezado
        header = tk.Frame(self.col_izquierda, bg=self.NEGRO_INFIERNO)
        header.pack(fill="x", anchor="w", pady=(0, 10))
        
        tk.Label(
            header, text="SELECCIÓN DE LOCALIDAD", 
            font=self.fuente_titulo, bg=self.NEGRO_INFIERNO, fg=self.BLANCO
        ).pack(anchor="w")
        
        tk.Label(
            header, text="Haz clic sobre el sector del mapa interactivo para desplegar los asientos en preventa.",
            font=self.fuente_sub, bg=self.NEGRO_INFIERNO, fg=self.TEXTO_MUTED
        ).pack(anchor="w", pady=(2, 0))

        # SOLUCIÓN CRÍTICA: Se amplió el ancho del Canvas de 820 a 860 para evitar cortes en GENERAL N2
        self.canvas = tk.Canvas(self.col_izquierda, width=860, height=500, bg=self.NEGRO_INFIERNO, highlightthickness=0)
        self.canvas.pack(anchor="nw")

        # --- COLUMNA DERECHA (HUD DE TAQUILLA EXPANDIDO) ---
        self.hud_frame = tk.Frame(self.main_frame, bg=self.CARD_BG, width=280)
        self.hud_frame.pack(side="right", fill="y", pady=(10, 10), padx=(20, 0))
        self.hud_frame.pack_propagate(False)

        # Línea estética superior del HUD
        tk.Frame(self.hud_frame, bg=self.ROJO_TOLUCA, height=4).pack(fill="x")

        # Intentar renderizar el logotipo oficial de Toluca en el HUD
        self._cargar_e_inyectar_logo()

        # Labels del HUD de Precios con más separación y fuentes escaladas
        self.lbl_hud_zona = tk.Label(self.hud_frame, text="SELECCIONA\nTRIBUNA", font=self.fuente_hud_zona, bg=self.CARD_BG, fg=self.TEXTO_MUTED, justify="center")
        self.lbl_hud_zona.pack(pady=(40, 5))

        self.lbl_hud_precio = tk.Label(self.hud_frame, text="--", font=self.fuente_hud_precio, bg=self.CARD_BG, fg=self.ORO_C_A)
        self.lbl_hud_precio.pack(pady=10)

        tk.Label(self.hud_frame, text="MXN * ABONADOS", font=("Segoe UI", 10, "bold"), bg=self.CARD_BG, fg=self.TEXTO_MUTED).pack()

        # Botón dinámico tipo taquilla electrónica más ancho
        self.btn_accion_hud = tk.Label(self.hud_frame, text="RESERVAR SECTOR", font=("Segoe UI", 10, "bold"), bg="#2A1113", fg=self.BLANCO, width=22, pady=10)
        self.btn_accion_hud.pack(side="bottom", pady=40)

        # --- RENDERIZADO DEL ESTADIO (MAPA RECORRIDO CON OFFSET SEGURO) ---
        self.offset_x = 35 
        
        self._dibujar_cancha_real()
        self._dibujar_macroapoyos_esquinas()
        self._mapear_y_dibujar_tribunas()

    def _cargar_e_inyectar_logo(self):
        try:
            ruta_img = os.path.join(self.ruta_recursos, "logo_toluca.png")
            if os.path.exists(ruta_img):
                img = Image.open(ruta_img).convert("RGBA")
                img = img.resize((90, 90), Image.Resampling.LANCZOS)
                self.imagenes_cache["logo"] = ImageTk.PhotoImage(img)
                lbl_logo = tk.Label(self.hud_frame, image=self.imagenes_cache["logo"], bg=self.CARD_BG)
                lbl_logo.pack(pady=(30, 0))
        except Exception:
            pass

    def _dibujar_cancha_real(self):
        """Dibuja el terreno de juego con el característico rayado bitono oficial."""
        x_start, y_start, x_end, y_end = 210 + self.offset_x, 165, 590 + self.offset_x, 335
        ancho_franja = (x_end - x_start) / 10
        
        for i in range(10):
            color_franja = "#154218" if i % 2 == 0 else "#194D1D"
            self.canvas.create_rectangle(
                x_start + (i * ancho_franja), y_start, 
                x_start + ((i + 1) * ancho_franja), y_end, 
                fill=color_franja, outline=""
            )
        self.canvas.create_rectangle(x_start, y_start, x_end, y_end, outline=self.BLANCO, width=2)
        mid_x = (x_start + x_end) / 2
        self.canvas.create_line(mid_x, y_start, mid_x, y_end, fill=self.BLANCO, width=2)
        self.canvas.create_oval(mid_x-45, ((y_start+y_end)/2)-45, mid_x+45, ((y_start+y_end)/2)+45, outline=self.BLANCO, width=2)

    def _dibujar_macroapoyos_esquinas(self):
        """Renderiza los 4 pilares estructurales externos."""
        ox = self.offset_x
        self.canvas.create_polygon(30+ox, 30, 160+ox, 30, 205+ox, 115, 30+ox, 115, fill="#1B1C21", outline="#2F323B")
        self.canvas.create_polygon(640+ox, 30, 770+ox, 30, 770+ox, 115, 595+ox, 115, fill="#1B1C21", outline="#2F323B")
        self.canvas.create_polygon(30+ox, 385, 205+ox, 385, 160+ox, 470, 30+ox, 470, fill="#1B1C21", outline="#2F323B")
        self.canvas.create_polygon(595+ox, 385, 770+ox, 385, 770+ox, 470, 640+ox, 470, fill="#1B1C21", outline="#2F323B")

    def _mapear_y_dibujar_tribunas(self):
        """Mapeo poligonal real basado exactamente en el mapa oficial de tribunas."""
        ox = self.offset_x
        
        # Coordenadas calculadas al píxel en columnas verticales reales
        self.datos_zonas = {
            # --- TRIBUNA NORTE (PARTE SUPERIOR DEL CANVAS) ---
            "Palcos Alta": {"coords": [165+ox, 30, 635+ox, 30, 635+ox, 72, 165+ox, 72], "precio": 2700, "borde": self.ORO_C_A},
            "Palcos Baja": {"coords": [165+ox, 76, 635+ox, 76, 595+ox, 115, 205+ox, 115], "precio": 2700, "borde": self.ORO_C_A},
            
            # --- TRIBUNA DIABLOS (IZQUIERDA) - Columnas Verticales de afuera hacia adentro ---
            "DIABLOS N3": {"coords": [10+ox, 120, 56+ox, 120, 56+ox, 380, 10+ox, 380], "precio": 450, "borde": self.ROJO_TOLUCA},
            "DIABLOS N2": {"coords": [62+ox, 120, 108+ox, 120, 108+ox, 380, 62+ox, 380], "precio": 500, "borde": self.ROJO_TOLUCA},
            "DIABLOS N1": {"coords": [114+ox, 120, 160+ox, 120, 160+ox, 380, 114+ox, 380], "precio": 500, "borde": self.ROJO_TOLUCA},
            
            # --- TRIBUNA GENERAL (DERECHA) - Columnas Verticales de adentro hacia afuera ---
            "GENERAL N1": {"coords": [640+ox, 120, 711+ox, 120, 711+ox, 380, 640+ox, 380], "precio": 700, "borde": "#7A7A7A"},
            "GENERAL N2": {"coords": [717+ox, 120, 788+ox, 120, 788+ox, 380, 717+ox, 380], "precio": 650, "borde": "#7A7A7A"},
            
            # --- TRIBUNA SUR - PRIMER NIVEL (PEGADO A LA CANCHA) ---
            "Preferente N1 (Izq)": {"coords": [160+ox, 385, 340+ox, 385, 340+ox, 425, 160+ox, 425], "precio": 900, "borde": "#1C73B4"},
            "VID Eurus": {"coords": [344+ox, 385, 456+ox, 385, 456+ox, 425, 344+ox, 425], "precio": 3200, "borde": self.ORO_C_A},
            "Preferente N1 (Der)": {"coords": [460+ox, 385, 640+ox, 385, 640+ox, 425, 460+ox, 425], "precio": 900, "borde": "#1C73B4"},
            
            # --- TRIBUNA SUR - SEGUNDO NIVEL (PARTE INFERIOR EXTERNA) ---
            "Preferente N2 (Izq)": {"coords": [160+ox, 430, 340+ox, 430, 340+ox, 470, 160+ox, 470], "precio": 800, "borde": "#1C73B4"},
            "Escarlata Alta": {"coords": [344+ox, 430, 456+ox, 430, 456+ox, 470, 344+ox, 470], "precio": 900, "borde": self.ROJO_TOLUCA},
            "Preferente N2 (Der)": {"coords": [460+ox, 430, 640+ox, 430, 640+ox, 470, 460+ox, 470], "precio": 800, "borde": "#1C73B4"}
        }

        self.mapa_relaciones = {}

        for nombre_zona, info in self.datos_zonas.items():
            color_fondo = "#3A3010" if nombre_zona == "VID Eurus" else self.ROJO_REPOSO
            
            tag_id = self.canvas.create_polygon(
                info["coords"], 
                fill=color_fondo, 
                outline=info["borde"], 
                width=1.5
            )

            pts = info["coords"]
            centro_x = sum(pts[0::2]) / len(pts[0::2])
            centro_y = sum(pts[1::2]) / len(pts[1::2])

            siglas = nombre_zona
            if "Preferente N1" in nombre_zona:
                siglas = "PREF. N1"
            elif "Preferente N2" in nombre_zona:
                siglas = "PREF. N2"
            elif "Escarlata" in nombre_zona:
                siglas = "ESCARLATA"
                
            es_lateral = "DIABLOS" in siglas or "GENERAL" in siglas

            # SOLUCIÓN CRÍTICA: Tamaño de fuente en 7 para asegurar empaquetado perfecto en el renderizado
            texto_id = self.canvas.create_text(
                centro_x, centro_y, 
                text=siglas, 
                fill=self.TEXTO_MUTED, 
                font=("Arial Black" if es_lateral else "Segoe UI Semibold", 11 if es_lateral else 8),
                angle=90 if es_lateral else 0,
                state="disabled"
            )

            self.mapa_relaciones[tag_id] = {
                "texto_id": texto_id,
                "nombre": nombre_zona,
                "precio": info["precio"],
                "borde_original": info["borde"]
            }

            self.canvas.tag_bind(tag_id, "<Enter>", lambda e, t=tag_id: self._on_hover_enter(t))
            self.canvas.tag_bind(tag_id, "<Leave>", lambda e, t=tag_id: self._on_hover_leave(t))
            self.canvas.tag_bind(tag_id, "<Button-1>", lambda e, t=tag_id: self._zona_hizo_clic(t))
    
    def _on_hover_enter(self, tag_id):
        relacion = self.mapa_relaciones[tag_id]
        
        self.canvas.itemconfig(tag_id, fill=self.ROJO_TOLUCA, outline=self.CYAN_ENFOQUE, width=2.5)
        self.canvas.itemconfig(relacion["texto_id"], fill=self.BLANCO)
        self.canvas.tag_raise(tag_id)        
        self.canvas.tag_raise(relacion["texto_id"])
        self.canvas.config(cursor="hand2")

        self.lbl_hud_zona.config(text=relacion["nombre"].upper(), fg=self.BLANCO)
        self.lbl_hud_precio.config(text=f"${relacion['precio']:,}")
        self.btn_accion_hud.config(bg=self.ROJO_TOLUCA)

    def _on_hover_leave(self, tag_id):
        relacion = self.mapa_relaciones[tag_id]
        
        color_fondo = "#3A3010" if relacion["nombre"] == "VID Eurus" else self.ROJO_REPOSO
        self.canvas.itemconfig(tag_id, fill=color_fondo, outline=relacion["borde_original"], width=1.5)
        self.canvas.itemconfig(relacion["texto_id"], fill=self.TEXTO_MUTED)
        self.canvas.config(cursor="")

        self.lbl_hud_zona.config(text="SELECCIONA\nTRIBUNA", fg=self.TEXTO_MUTED)
        self.lbl_hud_precio.config(text="--")
        self.btn_accion_hud.config(bg="#2A1113")

    def _zona_hizo_clic(self, tag_id):
        """Ejecuta el callback de redirección hacia elegir_asiento pasando la zona."""
        nombre_zona = self.mapa_relaciones[tag_id]["nombre"]
        self.on_select_zona(nombre_zona)

def abrir_ventana_estadio(master_frame, callback):
    return ElegirZonaVentana(master_frame, callback)