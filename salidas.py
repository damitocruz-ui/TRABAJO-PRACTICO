"""
Presentación de información: todo lo que se imprime con formato y color.
"""
from constantes import (
    SEVERIDADES, TIPOS_INCIDENCIA, DATOS_ESPECIFICOS,
    MENU_INICIO, MENU_USUARIO, NOMBRE_PROGRAMA, VERSION,
)
from calculos import obtener_severidad

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    VERDE       = Fore.GREEN
    AMARILLO    = Fore.YELLOW
    ROJO        = Fore.RED
    ROJO_CLARO  = Fore.LIGHTRED_EX
    CIAN        = Fore.CYAN
    BRILLO      = Style.BRIGHT
    RESET       = Style.RESET_ALL
except ImportError:
    VERDE = AMARILLO = ROJO = ROJO_CLARO = CIAN = BRILLO = RESET = ""

COLORES = {
    "verde":      VERDE,
    "amarillo":   AMARILLO,
    "rojo claro": ROJO_CLARO,
    "rojo":       ROJO + BRILLO,
}

COLORES_CATEGORIA = {
    severidad["nombre"]: COLORES[severidad["color"]]
    for severidad in SEVERIDADES
}

CAMPOS_RESUMEN = (
    ("Reportante",            "reportante"),
    ("Descripción",           "descripcion"),
    ("Turno",                 "turno"),
    ("Cajas afectadas",       "cajas_afectadas"),
    ("Clientes en espera",    "clientes"),
    ("Reincidencias hoy",     "reincidencias"),
)

def mostrar_titulo(texto):
    linea = "=" * 55
    print(f"\n{CIAN}{BRILLO}{linea}")
    print(f"{CIAN}{BRILLO}{texto}")
    print(f"{CIAN}{BRILLO}{linea}")

def mostrar_separador():
    print(f"{CIAN}{'-' * 55}{RESET}")

def mostrar_error(mensaje):
    print(f"{ROJO}[ERROR] {mensaje}\n")

def mostrar_aviso(mensaje):
    print(f"{AMARILLO}[AVISO] {mensaje}")

def mostrar_exito(mensaje):
    print(f"{VERDE}[OK] {mensaje}")

def mostrar_bienvenida():
    mostrar_titulo(f"{NOMBRE_PROGRAMA}  v{VERSION}")

def mostrar_menu_inicio():
    print(f"\n{CIAN}--- INICIO ---")
    for numero, texto in MENU_INICIO.items():
        print(f"{numero}. {texto}")

def mostrar_menu_principal():
    print(f"\n{CIAN}--- MENÚ PRINCIPAL ---")
    for numero, texto in MENU_USUARIO.items():
        print(f"{numero}. {texto}")

def _mostrar_campos_comunes(ticket):
    for etiqueta, clave in CAMPOS_RESUMEN:
        print(f"{etiqueta}: {ticket[clave]}")

def _mostrar_extras(ticket):
    for clave, valor in ticket["extras"].items():
        etiqueta = DATOS_ESPECIFICOS[clave]["etiqueta"]
        print(f"{etiqueta}: {valor}")

def mostrar_resumen_datos(ticket):
    mostrar_titulo("RESUMEN DE DATOS INGRESADOS")
    alcance = TIPOS_INCIDENCIA[ticket["tipo"]]["alcance"]
    print(f"Incidencia: {ticket['tipo']} ({alcance})")

    _mostrar_campos_comunes(ticket)

    if "caja" in ticket:
        print(f"Caja afectada: {ticket['caja']}")

    _mostrar_extras(ticket)
    print()

def mostrar_ticket_generado(ticket, numero=None):
    severidad = obtener_severidad(ticket["score"])
    color = COLORES_CATEGORIA[severidad["nombre"]]

    if numero is None:
        numero = ticket.get("numero", "?")

    mostrar_titulo(f"TICKET #{numero} GENERADO CORRECTAMENTE")
    print(f"Incidencia: {ticket['tipo']}")
    print(f"Reportado por: {ticket['reportante']}  |  Turno: {ticket['turno']}")
    print(f"Score: {ticket['score']}  ->  Severidad: {color}{severidad['nombre']}{RESET}")
    print(f"Plazo de atención: {color}{severidad['plazo']}{RESET}")

    print(f"\n{CIAN}Recomendaciones:")
    for recomendacion in ticket["recomendaciones"]:
        print(f"  {VERDE}-{RESET} {recomendacion}")

def mostrar_historial_ticket(ticket):
    severidad = obtener_severidad(ticket["score"])
    color = COLORES_CATEGORIA[severidad["nombre"]]

    numero = ticket.get("numero", "?")
    fecha  = ticket.get("fecha", "(sin fecha)")

    mostrar_separador()
    print(f"{BRILLO}Ticket #{numero}{RESET}  —  {fecha}")
    print(f"  Tipo:       {ticket['tipo']}")
    print(f"  Reportante: {ticket['reportante']}   Turno: {ticket['turno']}")
    print(f"  Score:      {ticket['score']}  →  {color}{severidad['nombre']}{RESET}")
    print(f"  Plazo:      {color}{severidad['plazo']}{RESET}")
    print(f"  {CIAN}Recomendaciones:")
    for recomendacion in ticket.get("recomendaciones", []):
        print(f"    {VERDE}-{RESET} {recomendacion}")