# main.py
import tkinter as tk
from tkinter import font
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Importaciones ordenadas desde 'front'
from front.Entradas import VistaEntradas          
from front.taquilla import VistaBoletos           
from front.elegir_zona import abrir_ventana_estadio 
from front.historia import vista_historia 

try:
    from PIL import Image, ImageTk
    USAR_PIL = True
except ImportError:
    USAR_PIL = False

class AplicacionPrincipal:
    def __init__(self, root):
        self.root = root
        self.root.title("HISTORIA ESCARLATA | GRAN FINAL")
        self.root.state('zoomed')
        
        # --- PALETA DE COLORES ---
        self.ROJO_SISTEMA = "#E11B22"       
        self.BLANCO = "#FFFFFF"
        self.NEGRO_BARRA = "#0F0F11"
        self.TEXTO_OSCURO = "#222222"
        self.NEGRO_FADE = "#111111"         
        
        self.root.configure(bg=self.ROJO_SISTEMA)

        # --- FUENTES ---
        self.fuente_menu = font.Font(family="Arial", size=11, weight="bold")
        self.fuente_categoria = font.Font(family="Arial", size=13, weight="bold")
        self.fuente_gran_titulo = font.Font(family="Arial Black", size=48, weight="bold")
        self.fuente_desc = font.Font(family="Arial", size=14)

        # --- CONTROL DEL CARRUSEL Y ANIMACIÓN ---
        self.indice_carrusel = 0
        self.progreso_actual = 0.0          
        self.tiempo_slide = 5000            
        self.intervalo_actualizacion = 30   
        self.loop_id = None                 
        self.animando_carrusel = False      
        
        self.datos_carrusel = [
            ("principal.png", "VARONIL", "TOLUCA vs TIGRES", "Gran Final Liga MX — El infierno decidirá al campeón.", "ADQUIRIR BOLETOS", self.ir_a_boletos),
            ("noticias.png", "CLUB", "NOTICIAS ESCARLATAS", "Entérate de las últimas novedades y el día a día del cuadro rojo.", "VER NOTICIAS", self.ir_a_calendario),
            ("historia.png", "INSTITUCIONAL", "NUESTRA HISTORIA", "Repasa las más de diez décadas de gloria, orgullo y tradición del Toluca F.C.", "CONOCER MÁS", self.ir_a_historia)
        ]

        self.evento_seleccionado = None
        self._setup_menu()
        
        self.zona_dinamica = tk.Frame(self.root, bg=self.ROJO_SISTEMA)
        self.zona_dinamica.pack(fill="both", expand=True)

        # Cortina de transición para ventanas
        self.cortina_transicion = tk.Frame(self.root, bg=self.NEGRO_FADE)

        self.cargar_inicio()

    def _setup_menu(self):
        panel_menu = tk.Frame(self.root, bg=self.BLANCO, height=60)
        panel_menu.pack(fill=tk.X, side=tk.TOP)

        contenedor = tk.Frame(panel_menu, bg=self.BLANCO)
        contenedor.pack(expand=True)

        menu_opciones = {
            "INICIO": self.cargar_inicio,
            "BOLETOS": self.ir_a_boletos,  
            "CALENDARIO": self.ir_a_calendario,
            "HISTORIA": self.ir_a_historia
        }

        for texto, comando in menu_opciones.items():
            lbl = tk.Label(contenedor, text=texto, font=self.fuente_menu, 
                           bg=self.BLANCO, fg=self.ROJO_SISTEMA, padx=25, pady=20, cursor="hand2")
            lbl.pack(side=tk.LEFT)
            lbl.bind("<Button-1>", lambda e, cmd=comando: self.transicion_ventana_pro(cmd))
            lbl.bind("<Enter>", lambda e, l=lbl: l.configure(fg=self.TEXTO_OSCURO))
            lbl.bind("<Leave>", lambda e, l=lbl: l.configure(fg=self.ROJO_SISTEMA))

    def limpiar_pantalla(self):
        if self.loop_id:
            self.root.after_cancel(self.loop_id)
            self.loop_id = None
        for widget in self.zona_dinamica.winfo_children():
            if widget != self.cortina_transicion:
                widget.destroy()

    def transicion_ventana_pro(self, funcion_destino):
        """Muestra una cortina negra, renderiza la vista y fuerza el pintado antes de mostrarla"""
        if self.loop_id:
            self.root.after_cancel(self.loop_id)
            self.loop_id = None

        # Desplegar cortina sobre la zona dinámica
        self.cortina_transicion.place(in_=self.zona_dinamica, x=0, y=0, relwidth=1, relheight=1)
        self.cortina_transicion.lift()
        self.root.update_idletasks()

        def procesar_cambio():
            self.limpiar_pantalla()
            
            # Ejecutamos la función que construye la nueva ventana (ej. ir_a_taquilla)
            funcion_destino() 
            
            # CRUCIAL: Forzamos a Tkinter a renderizar los nuevos botones/labels 
            # para que dejen de estar "invisibles" detrás del fondo rojo
            self.root.update() 
            
            # Quitamos la cortina una vez que el contenido real ya está dibujado
            self.cortina_transicion.place_forget()

        # Un micro-delay para asegurar que el hilo de Tkinter procese el cambio limpiamente
        self.root.after(50, procesar_cambio)

    def cargar_inicio(self):
        self.limpiar_pantalla()
        self.zona_dinamica.configure(bg=self.ROJO_SISTEMA)

        self.contenedor_carrusel = tk.Frame(self.zona_dinamica, bg=self.ROJO_SISTEMA)
        self.contenedor_carrusel.pack(fill="both", expand=True)

        self.canvas_inicio = tk.Canvas(self.contenedor_carrusel, bg=self.ROJO_SISTEMA, highlightthickness=0)
        self.canvas_inicio.pack(fill="both", expand=True)

        self.barra_inferior = tk.Frame(self.zona_dinamica, bg=self.BLANCO, pady=30, padx=120)
        self.barra_inferior.pack(fill=tk.X, side=tk.BOTTOM)

        self.panel_izq = tk.Frame(self.barra_inferior, bg=self.BLANCO)
        self.panel_izq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.desc_linea1 = tk.Label(self.panel_izq, text="", font=("Arial", 15, "bold"), bg=self.BLANCO, fg=self.TEXTO_OSCURO, anchor="w")
        self.desc_linea1.pack(fill=tk.X)

        self.desc_linea2 = tk.Label(self.panel_izq, text="Acompaña al equipo en esta sección oficial.", font=self.fuente_desc, bg=self.BLANCO, fg="#555555", anchor="w", pady=5)
        self.desc_linea2.pack(fill=tk.X)

        self.btn_accion = tk.Button(
            self.barra_inferior, text="", font=("Helvetica", 11, "bold"),
            bg=self.ROJO_SISTEMA, fg=self.BLANCO, padx=40, pady=14, bd=0, cursor="hand2",
            activebackground="#B81218", activeforeground=self.BLANCO
        )
        self.btn_accion.pack(side=tk.RIGHT, anchor="center")

        self.btn_izq = tk.Button(self.contenedor_carrusel, text="‹", font=("Arial", 28), bg="#1A1A1A", fg="white",
                                 bd=0, width=2, height=1, cursor="hand2", activebackground=self.ROJO_SISTEMA, activeforeground="white",
                                 command=self.retroceder_carrusel)

        self.btn_der = tk.Button(self.contenedor_carrusel, text="›", font=("Arial", 28), bg="#1A1A1A", fg="white",
                                 bd=0, width=2, height=1, cursor="hand2", activebackground=self.ROJO_SISTEMA, activeforeground="white",
                                 command=self.avanzar_carrusel)

        self.cargar_slide_estatico()
        self.animar_linea_carga()

    def cargar_slide_estatico(self):
        self.canvas_inicio.delete("all")
        nombre_img, categoria, titulo, subtitulo, texto_btn, funcion_destino = self.datos_carrusel[self.indice_carrusel]
        
        if USAR_PIL:
            try:
                img = Image.open(nombre_img)
                ancho = self.root.winfo_screenwidth()
                alto = int(self.root.winfo_screenheight() * 0.78)
                self.img_actual_tk = ImageTk.PhotoImage(img.resize((ancho, alto), Image.Resampling.LANCZOS))
                self.canvas_inicio.create_image(0, 0, image=self.img_actual_tk, anchor="nw", tags="bg_actual")
            except:
                pass

        self._dibujar_textos_y_botones(categoria, titulo, subtitulo, texto_btn, funcion_destino)

    def _dibujar_textos_y_botones(self, cat, tit, sub, txt_btn, func):
        self.canvas_inicio.create_text(120, 210, text=cat, font=self.fuente_categoria, fill=self.BLANCO, anchor="w", tags="texto_flotante")
        self.canvas_inicio.create_text(120, 270, text=tit, font=self.fuente_gran_titulo, fill=self.BLANCO, anchor="w", tags="texto_flotante")
        self.canvas_inicio.create_rectangle(122, 330, 272, 333, fill="#555555", outline="", tags="texto_flotante")
        
        self.canvas_inicio.tag_bind("texto_flotante", "<Button-1>", lambda e: self.transicion_ventana_pro(func))
        self.desc_linea1.configure(text=sub)
        self.btn_accion.configure(text=txt_btn, command=lambda: self.transicion_ventana_pro(func))
        
        self.canvas_inicio.create_window(50, 250, window=self.btn_izq, anchor="w")
        self.canvas_inicio.create_window(self.root.winfo_screenwidth() - 50, 250, window=self.btn_der, anchor="e")

    # =========================================================================
    # NUEVA ANIMACIÓN: DESPLAZAMIENTO ULTRA SUAVE (REFS AJUSTADAS A 5MS)
    # =========================================================================
    def ejecutar_animacion_desplazamiento(self, direccion="derecha"):
        """Física de arrastre de alta fidelidad con micro-pasos calibrados"""
        if self.animando_carrusel or not USAR_PIL:
            return
        self.animando_carrusel = True

        ancho = self.root.winfo_screenwidth()
        alto = int(self.root.winfo_screenheight() * 0.78)
        idx_viejo = (self.indice_carrusel - 1 if direccion == "derecha" else self.indice_carrusel + 1) % len(self.datos_carrusel)
        
        try:
            img_vieja = Image.open(self.datos_carrusel[idx_viejo][0]).resize((ancho, alto), Image.Resampling.LANCZOS)
            img_nueva = Image.open(self.datos_carrusel[self.indice_carrusel][0]).resize((ancho, alto), Image.Resampling.LANCZOS)
            
            self.img_saliente_ref = ImageTk.PhotoImage(img_vieja)
            self.img_entrante_ref = ImageTk.PhotoImage(img_nueva)
        except:
            self.animando_carrusel = False
            self.cargar_slide_estatico()
            return

        self.canvas_inicio.delete("texto_flotante")
        self.canvas_inicio.delete("barra_progreso_mini")
        self.canvas_inicio.delete("bg_actual")

        x_nueva_inicial = ancho if direccion == "derecha" else -ancho
        
        id_vieja = self.canvas_inicio.create_image(0, 0, image=self.img_saliente_ref, anchor="nw", tags="slide_anim")
        id_nueva = self.canvas_inicio.create_image(x_nueva_inicial, 0, image=self.img_entrante_ref, anchor="nw", tags="slide_anim")

        x_actual_nueva = x_nueva_inicial

        def desplazar_frame_pro():
            nonlocal x_actual_nueva
            distancia_faltante = abs(x_actual_nueva)
            
            # --- CURVA DE REFRESCO DE ALTA VELOCIDAD ---
            # Bajamos el multiplicador a 0.16 para que la transición calcule más pasos intermedios,
            # pero bajamos el delay de ejecución a solo 5ms. El movimiento se ve sedoso.
            paso = max(int(distancia_faltante * 0.16), 3) 

            if distancia_faltante > paso:
                if direccion == "derecha":
                    self.canvas_inicio.move(id_vieja, -paso, 0)
                    self.canvas_inicio.move(id_nueva, -paso, 0)
                    x_actual_nueva -= paso
                else:
                    self.canvas_inicio.move(id_vieja, paso, 0)
                    self.canvas_inicio.move(id_nueva, paso, 0)
                    x_actual_nueva += paso
                
                # Sincronización a 5ms en lugar de 10ms/12ms (Duplica los cuadros por segundo del render)
                self.root.after(5, desplazar_frame_pro)
            else:
                self.canvas_inicio.delete("slide_anim")
                self.canvas_inicio.create_image(0, 0, image=self.img_entrante_ref, anchor="nw", tags="bg_actual")
                
                _, cat, tit, sub, txt_btn, func = self.datos_carrusel[self.indice_carrusel]
                self._dibujar_textos_y_botones(cat, tit, sub, txt_btn, func)
                self.animando_carrusel = False

        desplazar_frame_pro()

    # =========================================================================
    # LÍNEA DE CARGA MINIMALISTA FLOTANTE
    # =========================================================================
    def animar_linea_carga(self):
        if self.animando_carrusel:
            self.loop_id = self.root.after(self.intervalo_actualizacion, self.animar_linea_carga)
            return

        incremento = (self.intervalo_actualizacion / self.tiempo_slide) * 100
        self.progreso_actual += incremento

        if self.progreso_actual >= 100:
            self.progreso_actual = 0
            self.indice_carrusel = (self.indice_carrusel + 1) % len(self.datos_carrusel)
            self.ejecutar_animacion_desplazamiento("derecha")

        self.canvas_inicio.delete("barra_progreso_mini")
        ancho_maximo_barra = 150 
        ancho_actual = (self.progreso_actual / 100) * ancho_maximo_barra

        self.canvas_inicio.create_rectangle(
            122, 330, 122 + ancho_actual, 333, 
            fill=self.BLANCO, outline="", tags="barra_progreso_mini"
        )

        self.loop_id = self.root.after(self.intervalo_actualizacion, self.animar_linea_carga)

    def avanzar_carrusel(self):
        if self.animando_carrusel: return
        self.progreso_actual = 0
        self.indice_carrusel = (self.indice_carrusel + 1) % len(self.datos_carrusel)
        self.ejecutar_animacion_desplazamiento("derecha")

    def retroceder_carrusel(self):
        if self.animando_carrusel: return
        self.progreso_actual = 0
        self.indice_carrusel = (self.indice_carrusel - 1) % len(self.datos_carrusel)
        self.ejecutar_animacion_desplazamiento("izquierda")

    # =========================================================================
    # CAPA DE ENLACES EXTERNOS A MÓDULOS FRONT
    # =========================================================================
    def ir_a_boletos(self):
        self.limpiar_pantalla()
        VistaEntradas(self.zona_dinamica, al_hacer_clic_enlace=self.ir_a_taquilla)

    def ir_a_taquilla(self):
        for widget in self.zona_dinamica.winfo_children():
            widget.destroy()
            
        # Modificamos el callback para capturar el evento seleccionado antes de ir al mapa del estadio
        def capturar_y_avanzar(evento):
            self.evento_seleccionado = evento
            self.ir_a_elegir_zona()
            
        VistaBoletos(self.zona_dinamica, al_seleccionar_partido=capturar_y_avanzar)
    
    def ir_a_elegir_zona(self):
        self.limpiar_pantalla()
        self.zona_dinamica.configure(bg=self.BLANCO)
        abrir_ventana_estadio(self.zona_dinamica, self.al_seleccionar_zona)

    def al_seleccionar_zona(self, zona):
        self.limpiar_pantalla()
        self.zona_dinamica.configure(bg=self.ROJO_SISTEMA)
        try:
            from front.elegir_asiento import VistaElegirAsiento
            # SOLUCIÓN: Pasamos el evento guardado y la función para regresar al mapa del estadio
            VistaElegirAsiento(
                self.zona_dinamica, 
                zona, 
                self.evento_seleccionado, 
                al_regresar_callback=self.ir_a_elegir_zona
            )
        except ImportError:
            tk.Label(self.zona_dinamica, text=f"Zona: {zona}\nCargando matriz de asientos...", 
                     font=("Impact", 30), bg=self.ROJO_SISTEMA, fg=self.BLANCO).pack(expand=True)

    def ir_a_calendario(self):
        self.limpiar_pantalla()
        self.zona_dinamica.configure(bg=self.ROJO_SISTEMA)
        tk.Label(self.zona_dinamica, text="CALENDARIO DE PARTIDOS Y NOTICIAS\nPróximamente", 
                 font=("Impact", 40), bg=self.ROJO_SISTEMA, fg=self.BLANCO).pack(expand=True)

    def ir_a_historia(self):
        self.limpiar_pantalla()
        self.zona_dinamica.configure(bg=self.ROJO_SISTEMA)
        vista_historia(self.zona_dinamica)

if __name__ == "__main__":
    root = tk.Tk()
    app = AplicacionPrincipal(root)
    root.mainloop()