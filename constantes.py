
# =========================================================
# VERSIÓN / METADATOS
# =========================================================
VERSION = "5.0"
NOMBRE_PROGRAMA = "Gestor de Tickets UTN Retail"
FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"

# =========================================================
# ALCANCE DE LA INCIDENCIA
# =========================================================
ALCANCE_LINEA = "Toda la línea de cajas"
ALCANCE_POS   = "POS individual"

ALCANCES = {1: ALCANCE_LINEA, 2: ALCANCE_POS}

# =========================================================
# TIPOS DE INCIDENCIA
# =========================================================
TIPO_ENERGIA     = "Corte de energía / Fallo en tablero eléctrico"
TIPO_RED         = "Falla en servidor / red"
TIPO_PERIFERICOS = "Falla en periféricos"
TIPO_TRANSACCION = "Transacción trabada"

TIPOS_INCIDENCIA = {
    TIPO_ENERGIA: {
        "alcance": ALCANCE_LINEA, "score_base": 45,
        "menu": "Corte de energía externo / Fallo en tablero eléctrico",
    },
    TIPO_RED: {
        "alcance": ALCANCE_LINEA, "score_base": 35,
        "menu": "Falla en el servidor / rack de comunicaciones (redes)",
    },
    TIPO_PERIFERICOS: {
        "alcance": ALCANCE_POS, "score_base": 10,
        "menu": "Fallo en periféricos (scanner de mesa, scanner de mano, pinpad)",
    },
    TIPO_TRANSACCION: {
        "alcance": ALCANCE_POS, "score_base": 20,
        "menu": "Transacción trabada",
    },
}

# =========================================================
# DATOS CATEGÓRICOS
# =========================================================
TURNOS         = {1: "Mañana", 2: "Tarde", 3: "Noche"}
MEDIOS_DE_PAGO = {1: "EFECTIVO", 2: "PAGO ELECTRONICO"}

# =========================================================
# DATOS ESPECÍFICOS POR TIPO DE INCIDENCIA
# =========================================================
DATOS_ESPECIFICOS = {
    "grupo_electrogeno": {
        "tipo": TIPO_ENERGIA, "etiqueta": "Grupo electrógeno operativo",
        "pregunta": "¿La tienda posee Grupo Electrógeno operativo? S/N: ",
    },
    "cajas_efectivo": {
        "tipo": TIPO_RED, "etiqueta": "Cajas operando en efectivo",
        "pregunta": "¿Las cajas siguen operando en efectivo? S/N: ",
    },
    "servidor_encendido": {
        "tipo": TIPO_RED, "etiqueta": "Servidor encendido",
        "pregunta": "¿El servidor se encuentra encendido? S/N: ",
    },
    "tablero_fallo": {
        "tipo": TIPO_RED, "etiqueta": "Falla en el tablero eléctrico",
        "pregunta": "¿Hubo falla en el tablero eléctrico? S/N: ",
    },
    "cable_danado": {
        "tipo": TIPO_PERIFERICOS, "etiqueta": "Cable del periférico dañado",
        "pregunta": "¿El cable del periférico se encuentra dañado? S/N: ",
    },
    "medio_de_pago": {
        "tipo": TIPO_TRANSACCION, "etiqueta": "Medio de pago",
        "pregunta": "\nMedio de pago de la transacción:",
        "opciones": MEDIOS_DE_PAGO,
    },
}

# =========================================================
# SEVERIDADES
# =========================================================
SEVERIDADES = (
    {"nombre": "BAJO",    "limite": 40,  "color": "verde",
     "plazo": "Resolver dentro de las próximas 24hs."},
    {"nombre": "MEDIO",   "limite": 60,  "color": "amarillo",
     "plazo": "Asignar técnico dentro de las próximas 4hs."},
    {"nombre": "ALTO",    "limite": 80,  "color": "rojo claro",
     "plazo": "Atender dentro de la próxima hora."},
    {"nombre": "CRITICO", "limite": 101, "color": "rojo",
     "plazo": "Atención inmediata - notificar a guardia."},
)

# =========================================================
# MENÚS
# =========================================================
MENU_INICIO = {
    1: "Iniciar sesión",
    2: "Registrarse",
    8: "Salir",
}

MENU_USUARIO = {
    1: "Consultas (cargar nuevo ticket)",
    2: "Historial",
    3: "Estadísticas",
    8: "Salir",
}

MENU_PRINCIPAL = MENU_USUARIO  # Alias por compatibilidad

# =========================================================
# LÍMITES DE VALIDACIÓN
# =========================================================
TOTAL_CAJAS = 30

LIMITES = {
    "cajas_linea": (2, TOTAL_CAJAS),
    "numero_caja": (1, TOTAL_CAJAS),
    "clientes":    (0, 500),
    "reincidencias": (0, 20),
    "nombre":       (2, 30),
    "descripcion":  (5, 80),
    "usuario": (3, 20),
    "clave":   (4, 40),
}