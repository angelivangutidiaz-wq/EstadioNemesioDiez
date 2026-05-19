import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

class CarteleraPro:
    def __init__(self, root):
        self.root = root
        self.root.title("SISTEMA DE BOLETAJE | ESTADIO NEMESIO DIEZ")
        
        # Ventana Completa
        self.root.state('zoomed')
        self.root.configure(bg="#ffffff")
        
        # Paleta de colores minimalista
        self.ROJO_TOLUCA = "#E30613"
        self.GRIS_FONDO = "#fcfcfc"
        self.TEXTO_PRINCIPAL = "#121212"
        self.TEXTO_SECUNDARIO = "#757575"

        self._init_ui()

    def _init_ui(self):
        self.main_container = tk.Frame(self.root, bg="#ffffff")
        self.main_container.pack(fill="both", expand=True)

        # Header Estilo App
        header = tk.Frame(self.main_container, bg="#ffffff", height=120)
        header.pack(fill="x", padx=100, pady=(40, 20))
        
        tk.Label(header, text="PRÓXIMOS ENCUENTROS", font=("Inter", 32, "bold"), 
                 bg="#ffffff", fg=self.TEXTO_PRINCIPAL).pack(side="left")
        
        tk.Label(header, text="Apertura 2026", font=("Inter", 14), 
                 bg="#ffffff", fg=self.ROJO_TOLUCA).pack(side="right", pady=(15, 0))

        # Área de Scroll
        canvas_container = tk.Frame(self.main_container, bg="#ffffff")
        canvas_container.pack(fill="both", expand=True, padx=100)

        self.canvas = tk.Canvas(canvas_container, bg="#ffffff", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(canvas_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#ffffff")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        # Ajuste de ancho del frame interno para que se centre
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=1200)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self._render_partidos()

    def _get_image(self, path, size=(90, 90)):
        try:
            img = Image.open(path).convert("RGBA")
            img = img.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except:
            # Placeholder profesional si no encuentra el archivo
            placeholder = Image.new('RGBA', size, (240, 240, 240, 255))
            return ImageTk.PhotoImage(placeholder)

    def _render_partidos(self):
        # Mapeo de equipos y sus imágenes (.png)
        datos_partidos = [
            {"rival": "Pumas UNAM", "fecha": "10 de Mayo", "hora": "12:00", "img": "pumas.png"},
            {"rival": "Club América", "fecha": "17 de Mayo", "hora": "19:00", "img": "america.png"},
            {"rival": "Chivas", "fecha": "24 de Mayo", "hora": "21:00", "img": "chivas.png"},
            {"rival": "Cruz Azul", "fecha": "31 de Mayo", "hora": "17:00", "img": "cruz_azul.png"}
        ]

        # Imagen fija del Local (Toluca)
        self.img_toluca = self._get_image("logo_toluca.png")

        for p in datos_partidos:
            # Tarjeta
            card = tk.Frame(self.scrollable_frame, bg=self.GRIS_FONDO, pady=30, padx=40)
            card.pack(fill="x", pady=15)

            # --- EQUIPOS (Local vs Visitante) ---
            teams_frame = tk.Frame(card, bg=self.GRIS_FONDO)
            teams_frame.pack(side="left")

            # Local
            lbl_toluca = tk.Label(teams_frame, image=self.img_toluca, bg=self.GRIS_FONDO)
            lbl_toluca.pack(side="left", padx=10)
            
            tk.Label(teams_frame, text="VS", font=("Arial", 18, "bold"), 
                     bg=self.GRIS_FONDO, fg="#d1d1d1").pack(side="left", padx=10)

            # Visitante (Carga dinámica)
            img_rival = self._get_image(p["img"])
            lbl_rival = tk.Label(teams_frame, image=img_rival, bg=self.GRIS_FONDO)
            lbl_rival.image = img_rival # Mantener referencia
            lbl_rival.pack(side="left", padx=10)

            # --- INFORMACIÓN ---
            info_frame = tk.Frame(card, bg=self.GRIS_FONDO)
            info_frame.pack(side="left", padx=80)

            tk.Label(info_frame, text=f"TOLUCA vs {p['rival'].upper()}", font=("Inter", 20, "bold"), 
                     bg=self.GRIS_FONDO, fg=self.TEXTO_PRINCIPAL).pack(anchor="w")
            
            tk.Label(info_frame, text=f"📅 {p['fecha']}  •  📍 Nemesio Diez", 
                     font=("Inter", 12), bg=self.GRIS_FONDO, fg=self.TEXTO_SECUNDARIO).pack(anchor="w", pady=5)
            
            tk.Label(info_frame, text=f"🕒 {p['hora']} HRS", font=("Inter", 12, "bold"), 
                     bg=self.GRIS_FONDO, fg=self.ROJO_TOLUCA).pack(anchor="w")

            # --- ACCIÓN ---
            btn_buy = tk.Button(card, text="COMPRAR ENTRADAS", bg=self.ROJO_TOLUCA, fg="white",
                               font=("Inter", 10, "bold"), relief="flat", padx=35, pady=15,
                               cursor="hand2", activebackground="#C30510", activeforeground="white",
                               command=lambda r=p['rival']: self._abrir_mapa(r))
            btn_buy.pack(side="right")

    def _abrir_mapa(self, rival):
        messagebox.showinfo("Ticket System", f"Iniciando selección de asientos para Toluca vs {rival}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CarteleraPro(root)
    root.mainloop()
    
    
    