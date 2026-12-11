"""
Ingreso de datos por teclado con validación y reingreso.
"""
try:
    from getpass import getpass
except ImportError:
    getpass = input

from constantes import (
    TIPO_PERIFERICOS, ALCANCE_LINEA, ALCANCES,
    TIPOS_INCIDENCIA, DATOS_ESPECIFICOS, TURNOS, LIMITES,
)
from validaciones import (
    es_entero, es_numero_decimal, esta_en_rango, longitud_valida,
    es_texto_alfabetico, es_texto_no_vacio, es_respuesta_si_no,
    es_usuario_valido, es_clave_valida,
)
import salidas

# =========================================================
# PEDIDOS GENÉRICOS
# =========================================================
def pedir_opcion(mensaje, opciones_validas):
    valor = 0
    entrada_valida = False
    while not entrada_valida:
        entrada = input(mensaje).strip()
        if not es_entero(entrada):
            salidas.mostrar_error("Debe ingresar un número. Intente nuevamente.")
        else:
            valor = int(entrada)
            if valor in opciones_validas:
                entrada_valida = True
            else:
                salidas.mostrar_error("Opción inválida. Intente nuevamente.")
    return valor

def pedir_entero_rango(texto, limites):
    minimo, maximo = limites
    valor = 0
    entrada_valida = False
    while not entrada_valida:
        entrada = input(f"{texto} ({minimo}-{maximo}): ").strip()
        if not es_entero(entrada):
            salidas.mostrar_error("Debe ingresar un número entero (sin signos ni letras).")
        else:
            valor = int(entrada)
            if esta_en_rango(valor, minimo, maximo):
                entrada_valida = True
            else:
                salidas.mostrar_error(f"El valor debe estar entre {minimo} y {maximo}.")
    return valor

def pedir_si_no(mensaje):
    respuesta = ""
    entrada_valida = False
    while not entrada_valida:
        respuesta = input(mensaje).strip().upper()
        if es_respuesta_si_no(respuesta):
            entrada_valida = True
        else:
            salidas.mostrar_error("Ingreso inválido. Debe responder S o N.")
    return respuesta

def pedir_confirmacion(mensaje="¿Confirma? S/N: "):
    return pedir_si_no(mensaje) == "S"

def pedir_texto(mensaje, limites, solo_letras):
    minimo, maximo = limites
    texto = ""
    entrada_valida = False
    while not entrada_valida:
        texto = input(mensaje).strip()
        if not es_texto_no_vacio(texto):
            salidas.mostrar_error("El dato no puede estar vacío.")
        elif solo_letras and not es_texto_alfabetico(texto):
            salidas.mostrar_error("Solo puede tener letras y espacios.")
        elif not longitud_valida(texto, minimo, maximo):
            salidas.mostrar_error(f"Debe tener entre {minimo} y {maximo} caracteres.")
        else:
            entrada_valida = True
    return texto

def pedir_categoria(titulo, opciones):
    print(titulo)
    for numero, texto in opciones.items():
        print(f"{numero}. {texto}")
    eleccion = pedir_opcion("Ingrese una opción: ", set(opciones))
    return opciones[eleccion]

def pedir_menu_con_volver(titulo, opciones):
    if 8 in opciones:
        salidas.mostrar_error("Error de configuración: el número 8 está reservado para 'Volver'.")
        return None
    print(titulo)
    validas = []
    for numero, texto in opciones.items():
        print(f"{numero}. {texto}")
        validas.append(numero)
    print("8. Volver al menú principal")
    validas.append(8)
    eleccion = pedir_opcion("Ingrese una opción: ", validas)
    if eleccion == 8:
        return None
    return eleccion

# =========================================================
# AUTENTICACIÓN
# =========================================================
def pedir_usuario():
    usuario = ""
    valido = False
    while not valido:
        usuario = input("Usuario: ").strip()
        if es_usuario_valido(usuario):
            valido = True
        else:
            salidas.mostrar_error("Usuario inválido: sin espacios, 3-20 caracteres, solo letras/dígitos/._-")
    return usuario

def pedir_clave():
    clave = ""
    valido = False
    while not valido:
        try:
            clave = getpass("Contraseña: ")
        except Exception:
            clave = input("Contraseña: ")
        if es_clave_valida(clave):
            valido = True
        else:
            salidas.mostrar_error("Contraseña inválida: 4-40 caracteres.")
    return clave

# =========================================================
# MENÚS DE INCIDENCIA
# =========================================================
def pedir_tipo_incidencia():
    numero_alcance = pedir_menu_con_volver("\nNUEVO TICKET\n¿Qué cajas están afectadas?\n", ALCANCES)
    if numero_alcance is None:
        return None
    alcance = ALCANCES[numero_alcance]

    tipos_del_alcance = []
    opciones = {}
    for tipo, datos in TIPOS_INCIDENCIA.items():
        if datos["alcance"] == alcance:
            tipos_del_alcance.append(tipo)
            opciones[len(tipos_del_alcance)] = datos["menu"]

    numero_tipo = pedir_menu_con_volver("\nIndique el problema actual:\n", opciones)
    if numero_tipo is None:
        return None
    return tipos_del_alcance[numero_tipo - 1]

def pedir_datos_especificos(tipo):
    extras = {}
    for clave, dato in DATOS_ESPECIFICOS.items():
        if dato["tipo"] == tipo:
            if "opciones" in dato:
                extras[clave] = pedir_categoria(dato["pregunta"], dato["opciones"])
            else:
                extras[clave] = pedir_si_no(dato["pregunta"])

    if tipo == TIPO_PERIFERICOS and extras["cable_danado"] == "N":
        reiniciado = pedir_si_no("¿Reiniciaron el periférico? S/N: ")
        if reiniciado == "N":
            salidas.mostrar_aviso("Favor de reiniciar el periférico y volver a generar el ticket de ser necesario.")
            return None
    return extras

# =========================================================
# ARMADO COMPLETO DE LOS DATOS DE UN TICKET
# =========================================================
def pedir_datos_ticket():
    tipo = pedir_tipo_incidencia()
    if tipo is None:
        return None

    ticket = {"tipo": tipo}

    print("\n--- Datos del reporte ---")
    ticket["reportante"]  = pedir_texto("Nombre de quien reporta: ", LIMITES["nombre"], True)
    ticket["descripcion"] = pedir_texto("Descripción breve del problema: ", LIMITES["descripcion"], False)
    ticket["turno"] = pedir_categoria("\nTurno en que ocurre la incidencia:", TURNOS)

    print("\n--- Datos de impacto ---")
    if TIPOS_INCIDENCIA[tipo]["alcance"] == ALCANCE_LINEA:
        ticket["cajas_afectadas"] = pedir_entero_rango("Cantidad de cajas afectadas", LIMITES["cajas_linea"])
    else:
        ticket["caja"] = pedir_entero_rango("Número de caja afectada", LIMITES["numero_caja"])
        ticket["cajas_afectadas"] = 1

    ticket["clientes"]      = pedir_entero_rango("Clientes en espera", LIMITES["clientes"])
    ticket["reincidencias"] = pedir_entero_rango("Veces que ocurrió hoy esta falla antes de ahora", LIMITES["reincidencias"])

    print("\n--- Datos técnicos ---")
    extras = pedir_datos_especificos(tipo)
    if extras is None:
        return None
    ticket["extras"] = extras

    return ticket