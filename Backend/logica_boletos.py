# Backend/logica_boletos.py
from datetime import datetime

class Asiento:
    def __init__(self, identificador):
        self.id = identificador  # Ahora será un formato mapeable. Ej: "A-1"
        self.esta_ocupado = False  # CRÍTICO: Todos los asientos inician 100% disponibles

    def ocupar(self):
        if not self.esta_ocupado:
            self.esta_ocupado = True
            return True
        return False

    def liberar(self):
        """Por si el usuario cancela la selección antes de pagar."""
        self.esta_ocupado = False


class Zona:
    def __init__(self, nombre, precio, total_asientos):
        self.nombre = nombre
        self.precio = precio
        self.total_asientos = total_asientos
        self.asientos = {}
        self._inicializar_asientos_disponibles()

    def _obtener_letras_fila(self, index):
        """Genera nombres de filas ordenados alfabéticamente (A, B... Z, AA, AB, AC...)"""
        resultado = ""
        while index >= 0:
            resultado = chr(65 + (index % 26)) + resultado
            index = (index // 26) - 1
        return resultado

    # Backend/logica_boletos.py -> Modificar solo este método en la clase Zona

    def _inicializar_asientos_disponibles(self):
        """
        CORRECCIÓN MATRICIAL: Las zonas horizontales (PREF, VID, ESCARLATA)
        se alinean estrictamente a un esquema simétrico de 13 filas (A-M) 
        para compartir la misma altura visual.
        """
        asiento_count = 0
        nombre_upper = self.nombre.upper()
        
        # Determinar geometría según el tipo de zona
        if any(k in nombre_upper for k in ["PREF", "VID", "ESCARLATA"]):
            filas_fijas = 13  # Forzamos las mismas filas (De la A a la M)
            columnas_necesarias = (self.total_asientos // filas_fijas) + (1 if self.total_asientos % filas_fijas != 0 else 0)
            
            for r in range(filas_fijas):
                fila_letra = self._obtener_letras_fila(r)
                for c in range(1, columnas_necesarias + 1):
                    if asiento_count < self.total_asientos:
                        asiento_key = f"{fila_letra}-{c}"
                        self.asientos[asiento_key] = Asiento(asiento_key)
                        asiento_count += 1
        else:
            # Comportamiento tradicional de 16 columnas para Cabeceras y Palcos
            columnas_fijas = 16
            filas_necesarias = (self.total_asientos // columnas_fijas) + (1 if self.total_asientos % columnas_fijas != 0 else 0)
            
            for r in range(filas_necesarias):
                fila_letra = self._obtener_letras_fila(r)
                for c in range(1, columnas_fijas + 1):
                    if asiento_count < self.total_asientos:
                        asiento_key = f"{fila_letra}-{c}"
                        self.asientos[asiento_key] = Asiento(asiento_key)
                        asiento_count += 1

    def obtener_disponibles(self):
        return [id_as for id_as, obj in self.asientos.items() if not obj.esta_ocupado]


class Estadio:
    def __init__(self):
        self.nombre = "Estadio Nemesio Díez"
        # Estructura con las capacidades reales exactas de las zonas del estadio
        # MODIFICACIÓN: Preferentes divididos simétricamente en IZQ y DER conforme a la interfaz
        # Backend/logica_boletos.py -> Reemplazar el diccionario zonas_config dentro de la clase Estadio

        # Backend/logica_boletos.py -> Reemplazar las líneas de GENERAL dentro de self.zonas_config

        self.zonas_config = {
            # Estructura unificada de 3 niveles para Tribuna Diablos
            "DIABLOS N3":     {"precio": 450.0,  "capacidad": 2500},
            "DIABLOS N2":     {"precio": 500.0,  "capacidad": 3000},
            "DIABLOS N1":     {"precio": 500.0,  "capacidad": 2500},
            
            # REPLICADO EXACTO: Mismo formato de tres niveles independientes para General
            "GENERAL N3":     {"precio": 600.0,  "capacidad": 2000},
            "GENERAL N2":     {"precio": 650.0,  "capacidad": 2000},
            "GENERAL N1":     {"precio": 700.0,  "capacidad": 2000},
            
            "PREF. N1 IZQ":   {"precio": 900.0,  "capacidad": 1000},
            "PREF. N1 DER":   {"precio": 900.0,  "capacidad": 1000},
            "PREF. N2 IZQ":   {"precio": 800.0,  "capacidad": 1000},
            "PREF. N2 DER":   {"precio": 800.0,  "capacidad": 1000},
            "VID EURUS":      {"precio": 3200.0, "capacidad": 500},
            "ESCARLATA":      {"precio": 900.0,  "capacidad": 500},
            "PALCOS ALTA IZQ": {"precio": 2700.0, "capacidad": 333},
            "PALCOS ALTA CEN": {"precio": 2700.0, "capacidad": 334},
            "PALCOS ALTA DER": {"precio": 2700.0, "capacidad": 333},
            "PALCOS BAJA IZQ": {"precio": 2700.0, "capacidad": 333},
            "PALCOS BAJA CEN": {"precio": 2700.0, "capacidad": 334},
            "PALCOS BAJA DER": {"precio": 2700.0, "capacidad": 333}
        }
        self.zonas = {}
        self.generar_inventario_vacio()

    def generar_inventario_vacio(self):
        """Puebla el estadio con asientos completamente limpios."""
        for nombre, conf in self.zonas_config.items():
            self.zonas[nombre] = Zona(nombre, conf["precio"], conf["capacidad"])


class Evento:
    def __init__(self, rival, fecha_hora, torneo="Liga MX"):
        """
        Cada instancia de Evento crea e independiza su PROPIO Estadio e inventario.
        Esto evita que los asientos vendidos de un juego interfieran con otro partido.
        """
        self.rival = rival
        self.fecha_hora = datetime.strptime(fecha_hora, "%Y-%m-%d %H:%M")
        self.torneo = torneo
        self.estadio = Estadio() # Instancia de inventario único para este partido concreto

    def reservar_boletos_en_zona(self, nombre_zona, lista_asientos):
        """
        MODIFICADO: Ahora recibe una lista de asientos específicos seleccionados 
        por el usuario desde la interfaz (ej: ['A-1', 'A-2']) en lugar de solo una cantidad.
        """
        nombre_zona = nombre_zona.upper().strip()
        if nombre_zona not in self.estadio.zonas:
            return False, []

        zona_obj = self.estadio.zonas[nombre_zona]
        
        # Validar que todos los asientos solicitados sigan libres en la lógica
        for id_asiento in lista_asientos:
            if id_asiento not in zona_obj.asientos or zona_obj.asientos[id_asiento].esta_ocupado:
                return False, [] # Uno o más asientos ya se ocuparon

        # Proceder a marcarlos como ocupados
        for id_asiento in lista_asientos:
            zona_obj.asientos[id_asiento].ocupar()

        return True, lista_asientos

    def __str__(self):
        return f"Toluca vs {self.rival} ({self.torneo}) - {self.fecha_hora.strftime('%d/%b/%Y')}"