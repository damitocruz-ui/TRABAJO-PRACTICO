"""
Cálculos numéricos del Gestor de Tickets UTN.
"""
from functools import reduce
from constantes import SEVERIDADES

def calcular_score(base, puntos_reglas):
    score = base + puntos_reglas
    # max y min ya son una sola expresión
    return max(0, min(100, score))

def obtener_severidad(score):
    resultado = SEVERIDADES[-1]  # Valor por defecto (CRITICO)
    for severidad in SEVERIDADES:
        if score < severidad["limite"]:
            resultado = severidad
            break 
    return resultado

def clasificar_score(score):
    return obtener_severidad(score)["nombre"]

def calcular_promedio(suma, cantidad):
    # Operador ternario: si cantidad es 0 devuelve 0, sino hace la división
    return 0 if cantidad == 0 else suma / cantidad

def calcular_porcentaje(parte, total):
    return 0 if total == 0 else (parte / total) * 100

# =========================================================
# RECURSIVAS
# =========================================================
def sumar_scores_recursivo(tickets, indice):
    if indice >= len(tickets):
        resultado = 0
    else:
        resultado = tickets[indice]["score"] + sumar_scores_recursivo(tickets, indice + 1)
    return resultado

def buscar_posicion_mas_grave(tickets, indice):
    if len(tickets) == 0:
        resultado = -1
    elif indice == len(tickets) - 1:
        resultado = indice
    else:
        pos_resto = buscar_posicion_mas_grave(tickets, indice + 1)
        if tickets[indice]["score"] >= tickets[pos_resto]["score"]:
            resultado = indice
        else:
            resultado = pos_resto
    return resultado

def buscar_posicion_menos_grave(tickets, indice):
    if len(tickets) == 0:
        resultado = -1
    elif indice == len(tickets) - 1:
        resultado = indice
    else:
        pos_resto = buscar_posicion_menos_grave(tickets, indice + 1)
        if tickets[indice]["score"] <= tickets[pos_resto]["score"]:
            resultado = indice
        else:
            resultado = pos_resto
    return resultado

def buscar_ticket_mas_grave(tickets, indice):
    posicion = buscar_posicion_mas_grave(tickets, indice)
    return None if posicion == -1 else tickets[posicion]

def buscar_ticket_menos_grave(tickets, indice):
    posicion = buscar_posicion_menos_grave(tickets, indice)
    return None if posicion == -1 else tickets[posicion]

# =========================================================
# UTILIDADES FUNCIONALES
# =========================================================
def sumar_scores_funcional(tickets):
    return reduce(
        lambda acumulado, ticket: acumulado + ticket["score"],
        tickets,
        0,
    )

def filtrar_tickets(tickets, condicion):
    return list(filter(condicion, tickets))

def promedio_scores(tickets):
    return calcular_promedio(sumar_scores_recursivo(tickets, 0), len(tickets))