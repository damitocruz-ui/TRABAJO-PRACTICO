"""
Funciones de validación PURAS: reciben un valor, devuelven True/False.
No usan input() ni print(); eso es responsabilidad de inputs.py.
(Separar "validar" de "pedir" permite reutilizar cada cosa por separado.)

Se usan herramientas del paradigma funcional (all(), any(), generadores,
comprensiones) para expresar las validaciones de forma declarativa.
"""

from constantes import LIMITES


# =========================================================
# LISTAS DE CARACTERES PERMITIDOS
# Se arman con append (como pide el TP) y se comparan con "in".
# =========================================================

DIGITOS = []
for numero in range(10):
    DIGITOS.append(str(numero))          # "0", "1", ..., "9"

LETRAS = []
for letra in "abcdefghijklmnñopqrstuvwxyzáéíóúü":
    LETRAS.append(letra)

# Símbolos extra para nombres de usuario (Sprint 5)
SIMBOLOS_USUARIO = [".", "_", "-"]

# Set completo de caracteres válidos para un usuario: letras + dígitos + símbolos.
CARACTERES_USUARIO = []
for caracter in LETRAS + DIGITOS + SIMBOLOS_USUARIO:
    CARACTERES_USUARIO.append(caracter)


# =========================================================
# VALIDACIONES BÁSICAS
# =========================================================

def es_entero(cadena):
    """Descripción: Revisa si la cadena es un entero no negativo
        (todos sus caracteres son dígitos).
    Parámetros:
        cadena (str): texto ingresado por el usuario.
    Retorna:
        bool: True si todos los caracteres son dígitos y no está vacía.
    """
    if cadena == "":                        # all() de un vacío devuelve True → se filtra
        return False
    return all(caracter in DIGITOS for caracter in cadena)


def es_numero_decimal(cadena):
    """Descripción: Revisa si la cadena representa un número entero o
        decimal (solo dígitos y, como máximo, un punto).
    Parámetros:
        cadena (str): texto ingresado por el usuario.
    Retorna:
        bool: True si es un número válido (ej: "1500", "1500.50", ".5").
    """
    if cadena == "":
        return False

    tiene_otros = any(c != "." and c not in DIGITOS for c in cadena)
    cantidad_puntos = sum(1 for c in cadena if c == ".")
    cantidad_digitos = sum(1 for c in cadena if c in DIGITOS)

    return (not tiene_otros) and cantidad_puntos <= 1 and cantidad_digitos >= 1


def esta_en_rango(valor, minimo, maximo):
    """Descripción: Verifica que un número esté dentro de un rango (inclusive).
    Parámetros:
        valor (int | float): número a evaluar.
        minimo (int | float): límite inferior permitido.
        maximo (int | float): límite superior permitido.
    Retorna:
        bool: True si minimo <= valor <= maximo.
    """
    return minimo <= valor <= maximo


def longitud_valida(cadena, minimo, maximo):
    """Descripción: Verifica que la longitud de un texto esté dentro de un rango.
    Parámetros:
        cadena (str): texto a evaluar.
        minimo (int): cantidad mínima de caracteres.
        maximo (int): cantidad máxima de caracteres.
    Retorna:
        bool: True si la longitud está entre minimo y maximo (inclusive).
    """
    return esta_en_rango(len(cadena), minimo, maximo)


def es_texto_no_vacio(cadena):
    """Descripción: Verifica que el texto tenga al menos un carácter
        que no sea espacio.
    Parámetros:
        cadena (str): texto a evaluar.
    Retorna:
        bool: True si no está vacío ni formado solo por espacios.
    """
    return cadena.strip() != ""


def es_respuesta_si_no(cadena):
    """Descripción: Verifica que la respuesta sea "S" o "N" (en mayúscula).
    Parámetros:
        cadena (str): respuesta del usuario, ya pasada a mayúsculas.
    Retorna:
        bool
    """
    return cadena in ("S", "N")


# =========================================================
# VALIDACIONES DE TEXTO
# =========================================================

def es_texto_alfabetico(cadena):
    """Descripción: Verifica que el texto tenga solo letras (con tildes/ñ)
        y espacios, y al menos una letra.
    Parámetros:
        cadena (str): texto a evaluar (ej: un nombre).
    Retorna:
        bool
    """
    if not es_texto_no_vacio(cadena):
        return False
    # Todos los caracteres deben ser letras o espacios
    return all(c.lower() in LETRAS or c == " " for c in cadena)


# =========================================================
# VALIDACIONES DE AUTENTICACIÓN (Sprint 5)
# =========================================================

def es_usuario_valido(cadena):
    """Descripción: Valida un nombre de usuario:
        no vacío, sin espacios, longitud dentro de LIMITES["usuario"]
        y solo caracteres de CARACTERES_USUARIO (letras/dígitos/._-).
    Parámetros:
        cadena (str): nombre de usuario a validar.
    Retorna:
        bool
    """
    if not es_texto_no_vacio(cadena):
        return False
    if " " in cadena:
        return False
    if not longitud_valida(cadena, *LIMITES["usuario"]):
        return False
    return all(c.lower() in CARACTERES_USUARIO for c in cadena)


def es_clave_valida(cadena):
    """Descripción: Valida una contraseña: no vacía y longitud dentro de
        LIMITES["clave"]. No se restringe el tipo de caracteres
        (recomendación habitual de seguridad).
    Parámetros:
        cadena (str): contraseña a validar.
    Retorna:
        bool
    """
    if not es_texto_no_vacio(cadena):
        return False
    return longitud_valida(cadena, *LIMITES["clave"])