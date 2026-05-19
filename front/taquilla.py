# front/taquilla.py
import tkinter as tk
from tkinter import font, messagebox
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from Backend.logica_boletos import Evento 

try:
    from PIL import Image, ImageTk
    USAR_PIL = True
except ImportError:
    USAR_PIL = False

class VistaBoletos:
    def __init__(self, master_frame, al_seleccionar_partido=None):
        self.master = master_frame
        self.callback = al_seleccionar_partido if al_seleccionar_partido else lambda ev: print("Navegación no configurada")
        
        # --- PALETA "INFIERNO ESCARLATA" ---
        self.ROJO_INFIERNO = "#D3121A"      
        self.ROJO_OSCURO = "#8B0000"        
        self.ORO_PREMIUM = "#D4AF37"        
        self.BLANCO = "#FFFFFF"
        self.NEGRO_CARDINAL = "#1A0304"     
        self.TEXTO_MUTED = "#FFAAAA"        
        
        self.ROJO_HOVER_TARJETA = "#B00F14"
        self.NEGRO_HOVER_BOTON = "#250506"
        
        self.master.configure(bg=self.ROJO_INFIERNO)
        self.frame_principal = tk.Frame(self.master, bg=self.ROJO_INFIERNO)
        self.frame_principal.pack(fill=tk.BOTH, expand=True)

        # --- FUENTES ---
        self.fuente_gran_titulo = font.Font(family="Impact", size=44, weight="bold")
        self.fuente_subseccion = font.Font(family="Arial Black", size=12)
        self.fuente_texto_tarjeta = font.Font(family="Arial", size=11, weight="bold")
        self.fuente_tabla_cabecera = font.Font(family="Arial Black", size=11)
        self.fuente_tabla_datos = font.Font(family="Arial", size=11, weight="bold")
        self.fuente_btn_minimal = font.Font(family="Arial Black", size=9, weight="bold")

        self.ruta_recursos = os.path.join(os.path.dirname(os.path.dirname(__file__)), "recursos")

        # Instanciamos los eventos de la lógica
        self.partidos_disponibles = [
            {"objeto": Evento("América", "2026-06-15 19:00", "Apertura 2026"), "logo_rival": "america.png"},
            {"objeto": Evento("Chivas", "2026-06-28 12:00", "Apertura 2026"), "logo_rival": "chivas.png"},
            {"objeto": Evento("Pumas", "2026-07-05 17:00", "Apertura 2026"), "logo_rival": "pumas.png"}
        ]
        self.partido_seleccionado_idx = 0

        self.cache_imagenes = {}
        self.estados_tarjetas = {} 
        
        self._build_ui()

    def _cargar_recurso_img(self, nombre_archivo, dimensiones=None):
        ruta_completa = os.path.join(self.ruta_recursos, nombre_archivo)
        if not USAR_PIL or not os.path.exists(ruta_completa):
            return None
        try:
            img = Image.open(ruta_completa)
            if dimensiones:
                img = img.resize(dimensiones, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except:
            return None

    def _build_ui(self):
        self.panel_izquierdo = tk.Frame(self.frame_principal, bg=self.NEGRO_CARDINAL, width=360)
        self.panel_izquierdo.pack(side=tk.LEFT, fill=tk.Y)
        self.panel_izquierdo.pack_propagate(False)

        self.panel_derecho = tk.Frame(self.frame_principal, bg=self.ROJO_INFIERNO)
        self.panel_derecho.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=40)

        self.canvas_poster = tk.Canvas(self.panel_izquierdo, bg=self.NEGRO_CARDINAL, highlightthickness=0)
        self.canvas_poster.pack(fill=tk.BOTH, expand=True)
        
        self.btn_comprar = tk.Button(
            self.canvas_poster, text="SELECCIONAR LUGAR", font=self.fuente_btn_minimal,
            bg=self.NEGRO_CARDINAL, fg=self.BLANCO, activebackground=self.ORO_PREMIUM,
            activeforeground=self.NEGRO_CARDINAL, bd=1, relief=tk.SOLID, highlightthickness=1,
            highlightbackground=self.ORO_PREMIUM, highlightcolor=self.ORO_PREMIUM,
            padx=20, pady=7, cursor="hand2", command=self._confirmar_seleccion_evento
        )
        
        self.btn_comprar.bind("<Enter>", lambda e: self.btn_comprar.configure(bg=self.ORO_PREMIUM, fg=self.NEGRO_CARDINAL))
        self.btn_comprar.bind("<Leave>", lambda e: self.btn_comprar.configure(bg=self.NEGRO_CARDINAL, fg=self.BLANCO))
        
        lbl_copa = tk.Label(self.panel_derecho, text="TICKETS", font=self.fuente_gran_titulo, fg=self.ORO_PREMIUM, bg=self.ROJO_INFIERNO)
        lbl_copa.pack(pady=(20, 0), anchor="w")
        
        lbl_sub = tk.Label(self.panel_derecho, text="SELECCIÓN DE EVENTO", font=self.fuente_subseccion, fg=self.BLANCO, bg=self.ROJO_INFIERNO)
        lbl_sub.pack(pady=(0, 15), anchor="w")

        self.panel_tarjetas = tk.Frame(self.panel_derecho, bg=self.ROJO_INFIERNO)
        self.panel_tarjetas.pack(fill=tk.X, pady=10)
        self.referencias_tarjetas = []
        self._renderizar_tarjetas_partidos()

        lbl_sub_precios = tk.Label(self.panel_derecho, text="LOCALIDADES Y PRECIOS", font=self.fuente_subseccion, fg=self.BLANCO, bg=self.ROJO_INFIERNO)
        lbl_sub_precios.pack(pady=(20, 10), anchor="w")

        # Contenedor de la tabla que se redibujará dinámicamente
        self.panel_tabla = tk.Frame(self.panel_derecho, bg=self.ROJO_INFIERNO)
        self.panel_tabla.pack(fill=tk.X)
        self._renderizar_tabla_precios()

        self.panel_footer = tk.Frame(self.panel_derecho, bg=self.ROJO_INFIERNO)
        self.panel_footer.pack(fill=tk.X, side=tk.BOTTOM, pady=25)

        lbl_info = tk.Label(
            self.panel_footer, 
            text="VENTA AL PÚBLICO\n* Cargos por servicio digital incluidos.\n* Se requiere FAN ID obligatorio para el acceso al Nemesio Diez.",
            font=("Arial", 9, "bold"), fg=self.TEXTO_MUTED, bg=self.ROJO_INFIERNO, justify=tk.LEFT
        )
        lbl_info.pack(side=tk.LEFT, anchor="w")
        
        self._actualizar_poster_izquierdo()

    def _renderizar_tarjetas_partidos(self):
        for widget in self.panel_tarjetas.winfo_children():
            widget.destroy()
        self.referencias_tarjetas.clear()
        self.estados_tarjetas.clear()

        for idx, datos in enumerate(self.partidos_disponibles):
            partido = datos["objeto"]
            es_activo = (idx == self.partido_seleccionado_idx)
            
            color_fondo = self.NEGRO_CARDINAL if es_activo else "#A10E14"
            color_borde = self.ORO_PREMIUM if es_activo else "#A10E14"

            tarjeta = tk.Frame(
                self.panel_tarjetas, bg=color_fondo, 
                highlightbackground=color_borde, highlightcolor=color_borde, highlightthickness=2,
                padx=15, pady=12, cursor="hand2"
            )
            tarjeta.pack(side=tk.LEFT, padx=(0, 12))

            fecha_legible = partido.fecha_hora.strftime('%d/%b/%Y — %H:%M hrs')
            texto_resumen = f"{partido.torneo}\nEstadio Nemesio Díez\n{fecha_legible}"
            
            lbl_rival = tk.Label(tarjeta, text=f"TOLUCA vs {partido.rival.upper()}", font=self.fuente_texto_tarjeta, fg=self.BLANCO, bg=color_fondo)
            lbl_rival.pack(anchor="w")

            lbl_detalles = tk.Label(tarjeta, text=texto_resumen, font=("Arial", 8), fg=self.TEXTO_MUTED, bg=color_fondo, wraplength=180, justify=tk.LEFT)
            lbl_detalles.pack(anchor="w", pady=(2, 0))

            if es_activo:
                linea_foco = tk.Frame(tarjeta, bg=self.ORO_PREMIUM, height=3)
                linea_foco.pack(fill=tk.X, pady=(5, 0))

            t_id = str(tarjeta)
            self.estados_tarjetas[t_id] = {"fondo_base": color_fondo, "activo": es_activo}

            for w in (tarjeta, lbl_rival, lbl_detalles):
                w.bind("<Button-1>", lambda e, i=idx: self._cambiar_evento_activo(i))
                w.bind("<Enter>", lambda e, t=tarjeta: self._ejecutar_hover_tarjeta(t, entrar=True))
                w.bind("<Leave>", lambda e, t=tarjeta: self._ejecutar_hover_tarjeta(t, entrar=False))

            self.referencias_tarjetas.append(tarjeta)

    def _ejecutar_hover_tarjeta(self, tarjeta, entrar):
        t_id = str(tarjeta)
        if t_id not in self.estados_tarjetas:
            return
            
        info = self.estados_tarjetas[t_id]
        if info["activo"]:
            return
            
        color_destino = self.ROJO_HOVER_TARJETA if entrar else info["fondo_base"]
        color_borde = self.ORO_PREMIUM if entrar else info["fondo_base"]
        
        tarjeta.configure(bg=color_destino, highlightbackground=color_borde, highlightcolor=color_borde)
        for hijo in tarjeta.winfo_children():
            if hijo.winfo_class() == "Label":
                hijo.configure(bg=color_destino)

    def _renderizar_tabla_precios(self):
        # 1. Limpieza absoluta preventiva de la interfaz
        for widget in self.panel_tabla.winfo_children():
            widget.destroy()

        self.panel_tabla.columnconfigure(0, weight=4)
        self.panel_tabla.columnconfigure(1, weight=2)

        # 2. Dibujar cabeceras estables
        tk.Label(self.panel_tabla, text="LOCALIDADES", font=self.fuente_tabla_cabecera, fg=self.ORO_PREMIUM, bg=self.ROJO_INFIERNO).grid(row=0, column=0, sticky=tk.W, pady=5)
        tk.Label(self.panel_tabla, text="PRECIOS", font=self.fuente_tabla_cabecera, fg=self.ORO_PREMIUM, bg=self.ROJO_INFIERNO).grid(row=0, column=1, sticky=tk.E, pady=5)

        # 3. Obtención controlada del objeto de la lógica
        evento_actual = self.partidos_disponibles[self.partido_seleccionado_idx]["objeto"]
        
        # 4. SISTEMA DE SEGURIDAD ANTICAÍDAS: 
        # Si el backend usa 'precios', 'precios_zona', o si aún no está asignado, se auto-ajusta
        precios_dinamicos = {}
        for atributo in ('precios', 'precios_zona', 'tarifas', '_precios'):
            if hasattr(evento_actual, atributo):
                val = getattr(evento_actual, atributo)
                if isinstance(val, dict) and len(val) > 0:
                    precios_dinamicos = val
                    break
        
        # Respaldo visual si el backend está vacío o estructurado diferente temporalmente
        if not precios_dinamicos:
            precios_dinamicos = {
                "Trib. Diablos N3": 450, "Trib. Diablos N2 - N1": 500,
                "General N2": 650, "General N1": 700,
                "Preferente N2": 800, "Preferente N1": 900,
                "Escarlata Alta": 900, "Plateas": 1100, "Vid Eurus": 3200
            }

        # 5. Iteración e inserción atómica en la cuadrícula de Tkinter
        r_idx = 1
        for zona, precio in precios_dinamicos.items():
            # Si el valor dentro de tu backend es un diccionario complejo (ej: {"precio": 450, "libres": 20})
            if isinstance(precio, dict):
                precio_real = precio.get("precio", 0)
            else:
                precio_real = precio

            bg_fila = self.ROJO_INFIERNO if r_idx % 2 == 0 else "#C11017"
            f_row = tk.Frame(self.panel_tabla, bg=bg_fila, pady=3)
            f_row.grid(row=r_idx, column=0, columnspan=2, sticky="ew")
            f_row.columnconfigure(0, weight=4)
            f_row.columnconfigure(1, weight=2)

            precio_formateado = f"${precio_real:,}" if isinstance(precio_real, (int, float)) else str(precio_real)

            tk.Label(f_row, text=str(zona).upper(), font=self.fuente_tabla_datos, fg=self.BLANCO, bg=bg_fila).grid(row=0, column=0, sticky=tk.W, padx=8)
            tk.Label(f_row, text=precio_formateado, font=self.fuente_tabla_datos, fg=self.BLANCO, bg=bg_fila).grid(row=0, column=1, sticky=tk.E, padx=8)
            r_idx += 1
    
    def _actualizar_poster_izquierdo(self):
        self.canvas_poster.delete("all")
        partido_dict = self.partidos_disponibles[self.partido_seleccionado_idx]
        
        img_bg = self._cargar_recurso_img("principal.png", (360, 720))
        if img_bg:
            self.cache_imagenes["bg"] = img_bg
            self.canvas_poster.create_image(0, 0, image=img_bg, anchor="nw")

        self.canvas_poster.create_rectangle(0, 0, 360, 720, fill="#1A0304", stipple="gray50" if not USAR_PIL else "")

        img_toluca = self._cargar_recurso_img("logo_toluca.png", (90, 90))
        if img_toluca:
            self.cache_imagenes["logo_local"] = img_toluca
            self.canvas_poster.create_image(180, 110, image=img_toluca, anchor="center")

        self.canvas_poster.create_text(180, 180, text="VS", font=("Impact", 20, "italic"), fill=self.ORO_PREMIUM, anchor="center")

        img_rival = self._cargar_recurso_img(partido_dict["logo_rival"], (90, 90))
        if img_rival:
            self.cache_imagenes["logo_visita"] = img_rival
            self.canvas_poster.create_image(180, 250, image=img_rival, anchor="center")

        self.canvas_poster.create_window(180, 365, window=self.btn_comprar, anchor="center")

        img_estadio = self._cargar_recurso_img("logo_estadio.png", (130, 50))
        if img_estadio:
            self.cache_imagenes["estadio"] = img_estadio
            self.canvas_poster.create_image(180, 550, image=img_estadio, anchor="center")
            
        self.canvas_poster.create_text(180, 590, text="ESTADIO NEMESIO DIEZ", font=("Arial Black", 9), fill=self.ORO_PREMIUM, anchor="center")

    def _cambiar_evento_activo(self, index_nuevo):
        if index_nuevo == self.partido_seleccionado_idx:
            return
        self.partido_seleccionado_idx = index_nuevo
        self._renderizar_tarjetas_partidos()
        self._renderizar_tabla_precios() 
        self._actualizar_poster_izquierdo()

    def _confirmar_seleccion_evento(self):
        self.btn_comprar.configure(text="CARGANDO...", state=tk.DISABLED)
        self.master.after(200, self._ejecutar_transicion)

    def _ejecutar_transicion(self):
        self.btn_comprar.configure(text="SELECCIONAR LUGAR", state=tk.NORMAL)
        evento_activo = self.partidos_disponibles[self.partido_seleccionado_idx]["objeto"]
        self.callback(evento_activo)