# front/Entradas.py
import tkinter as tk
from tkinter import font

try:
    from PIL import Image, ImageTk
    USAR_PIL = True
except ImportError:
    USAR_PIL = False

class VistaEntradas:
    def __init__(self, master_frame, al_hacer_clic_enlace=None):
        self.master = master_frame
        self.callback = al_hacer_clic_enlace
        
        self.master.configure(bg="white")
        self.frame_principal = tk.Frame(self.master, bg="white")
        self.frame_principal.pack(fill=tk.BOTH, expand=True)

        # --- FUENTES ---
        self.fuente_titulo_grande = font.Font(family="Arial", size=55, weight="bold")
        self.fuente_titulo_infierno = font.Font(family="Arial", size=38, weight="bold")
        self.fuente_cuerpo = font.Font(family="Arial", size=14)
        self.fuente_enlace = font.Font(family="Arial", size=16, weight="bold")

        self._build_ui()

    def _build_ui(self):
        # --- TÍTULO ---
        titulo_entradas = tk.Label(
            self.frame_principal, 
            text="Entradas", 
            font=self.fuente_titulo_grande, 
            fg="black", 
            bg="white", 
            anchor="w", 
            padx=100, 
            pady=40
        )
        titulo_entradas.pack(fill=tk.X)

        # --- CONTENEDOR DISTRIBUCIÓN ---
        panel_contenido = tk.Frame(self.frame_principal, bg="white")
        panel_contenido.pack(fill=tk.BOTH, expand=True, padx=100)

        # Imagen Izquierda
        panel_imagen = tk.Frame(panel_contenido, bg="white")
        panel_imagen.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        if USAR_PIL:
            try:
                img_original = Image.open("imagen123.png")
                img_redim = img_original.resize((480, 320), Image.Resampling.LANCZOS)
                imagen_tk = ImageTk.PhotoImage(img_redim)
                label_foto = tk.Label(panel_imagen, image=imagen_tk, bg="white")
                label_foto.image = imagen_tk
                label_foto.pack(anchor="nw")
            except Exception as e:
                print("Error al cargar la imagen:", e)
        else:
            tk.Frame(panel_imagen, width=480, height=320, bg="#F0F0F0").pack(anchor="nw")

        # Texto Derecha
        panel_texto = tk.Frame(panel_contenido, bg="white")
        panel_texto.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(40, 0))

        label_infierno = tk.Label(
            panel_texto, 
            text="¡Nos vemos en el\nInfierno!", 
            font=self.fuente_titulo_infierno, 
            fg="#1A1A1A", 
            bg="white", 
            justify=tk.LEFT, 
            anchor="w"
        )
        label_infierno.pack(fill=tk.X, pady=(0, 20))

        label_descripcion = tk.Label(
            panel_texto, 
            text="Nos vemos en el Nemesio Diez. Apoya al equipo en el estadio con el mejor ambiente de México y donde mejor se ve el futbol.\n\nCada jugada y cada gol lo viviremos juntos.", 
            font=self.fuente_cuerpo, 
            fg="#444444", 
            bg="white", 
            justify=tk.LEFT, 
            anchor="w", 
            wraplength=450
        )
        label_descripcion.pack(fill=tk.X)

        # Enlace con estilo Toluca F.C.
        label_enlace = tk.Label(
            panel_texto, 
            text="Adquiere tus entradas aquí.", 
            font=self.fuente_enlace, 
            fg="#C4161C", 
            bg="white", 
            cursor="hand2", 
            anchor="w", 
            pady=40
        )
        label_enlace.pack(fill=tk.X)

        # --- INTERACCIÓN Y ENLACE A TAQUILLA ---
        if self.callback:
            # Al hacer clic, se invoca de forma segura a ir_a_taquilla() a través de main.py
            label_enlace.bind("<Button-1>", lambda e: self.callback())
            
            # Hover sofisticado: cambia a color oscuro y aplica un sutil subrayado simulado
            label_enlace.bind("<Enter>", lambda e: label_enlace.configure(fg="#1A1A1A", font=(font.Font(family="Arial", size=16, weight="bold", underline=True))))
            label_enlace.bind("<Leave>", lambda e: label_enlace.configure(fg="#C4161C", font=self.fuente_enlace))