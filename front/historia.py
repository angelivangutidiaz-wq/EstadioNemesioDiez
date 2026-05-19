import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

class vista_historia:
    def __init__(self, root):
        self.root = root
        self.root.title("HISTORIA ESCARLATA | DEPORTIVO TOLUCA")
        self.root.state('zoomed')
        
        # Paleta de Colores de Alto Contraste (Toluca Premium)
        self.NEGRO_INFINITO = "#0A0A0A"
        self.GRIS_CARBON = "#161616"
        self.ROJO_TOLUCA = "#E30613"
        self.BLANCO_PURA = "#FFFFFF"
        self.GRIS_DETALLE = "#888888"

        self._setup_ui()

    def _setup_ui(self):
        # Canvas principal con fondo ultra oscuro
        self.canvas = tk.Canvas(self.root, bg=self.NEGRO_INFINITO, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.NEGRO_INFINITO)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((self.root.winfo_screenwidth() // 2, 0), 
                                  window=self.scrollable_frame, anchor="n")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # --- SECCIÓN DE TÍTULO (HERO) ---
        hero = tk.Frame(self.scrollable_frame, bg=self.NEGRO_INFINITO, pady=80)
        hero.pack(fill="x")

# Eliminamos 'letterspacing=5' para evitar el error
        tk.Label(hero, text="NUESTRA", font=("Helvetica", 18, "bold"), 
         bg=self.NEGRO_INFINITO, fg=self.ROJO_TOLUCA).pack()

        tk.Label(hero, text="HISTORIA", font=("Impact", 80), 
         bg=self.NEGRO_INFINITO, fg=self.BLANCO_PURA).pack()

# Línea decorativa central
        tk.Frame(hero, bg=self.ROJO_TOLUCA, height=4, width=60).pack(pady=20)

        # --- HITOS HISTÓRICOS ---
        self.hitos = [
            {
                "año": "1917", "titulo": "EL NACIMIENTO", 
                "desc": "Fundado por los hermanos Henkel, nace el club que daría identidad a toda una ciudad bajo los colores rojo y blanco.",
                "img": "h1.png"
            },
            {
                "año": "1953", "titulo": "EL ASCENSO", 
                "desc": "Bajo la dirección de Tomas Fábregas, el equipo logra la hazaña y asciende a la Primera División para no volver a irse jamás.",
                "img": "h2.png"
            },
            {
                "año": "1966", "titulo": "LA PRIMERA GLORIA", 
                "desc": "Se inicia la época dorada con el primer título de liga, marcando el comienzo de un equipo ganador y respetado.",
                "img": "h3.png"
            },
            {
                "año": "1998", "titulo": "LA ERA CARDOSO", 
                "desc": "Una década de dominio absoluto donde el 'Príncipe Guaraní' y una generación brillante redefinieron el fútbol mexicano.",
                "img": "h4.png"
            }
        ]

        for i, hito in enumerate(self.hitos):
            self._crear_entrada_historia(hito, i)

    def _get_image(self, path, size=(500, 320)):
        try:
            img = Image.open(path).convert("RGBA")
            # Redimensionado con alta calidad
            img = img.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except:
            # Placeholder con estilo: gris oscuro con borde rojo
            placeholder = Image.new('RGBA', size, (22, 22, 22, 255))
            return ImageTk.PhotoImage(placeholder)

    def _crear_entrada_historia(self, data, index):
        # Contenedor de la fila
        fila = tk.Frame(self.scrollable_frame, bg=self.NEGRO_INFINITO, pady=60)
        fila.pack(fill="x", padx=100)

        # Determinar posición (Alternada)
        es_par = index % 2 == 0
        
        # Frame de Información
        info_frame = tk.Frame(fila, bg=self.NEGRO_INFINITO)
        
        # Año resaltado en Rojo
        tk.Label(info_frame, text=data["año"], font=("Impact", 45), 
                 bg=self.NEGRO_INFINITO, fg=self.ROJO_TOLUCA).pack(anchor="w" if es_par else "e")
        
        # Título en Blanco
        tk.Label(info_frame, text=data["titulo"].upper(), font=("Helvetica", 22, "bold"), 
                 bg=self.NEGRO_INFINITO, fg=self.BLANCO_PURA).pack(anchor="w" if es_par else "e", pady=5)
        
        # Descripción
        tk.Label(info_frame, text=data["desc"], font=("Helvetica", 11), 
                 bg=self.NEGRO_INFINITO, fg=self.GRIS_DETALLE, wraplength=400, 
                 justify="left" if es_par else "right").pack(anchor="w" if es_par else "e", pady=15)

        # Imagen con marco sutil
        img_tk = self._get_image(data["img"])
        img_label = tk.Label(fila, image=img_tk, bg=self.GRIS_CARBON, bd=0)
        img_label.image = img_tk

        # Layout Final
        if es_par:
            info_frame.pack(side="left", padx=(50, 0), expand=True)
            img_label.pack(side="right", padx=(0, 50))
        else:
            img_label.pack(side="left", padx=(50, 0))
            info_frame.pack(side="right", padx=(0, 50), expand=True)

if __name__ == "__main__":
    root = tk.Tk()
    app = vista_historia(root)
    root.mainloop()
    
    