"""
Reglas de negocio del sistema de recomendaciones.
"""
import os
from constantes import (
    TIPO_ENERGIA, TIPO_RED, TIPO_PERIFERICOS, TIPO_TRANSACCION,
    TIPOS_INCIDENCIA, TURNOS, MEDIOS_DE_PAGO,
)
from calculos import calcular_score
import persistencia

REGLAS = {
    # ---------- Específicas por tipo ----------
    "sin_generador": {
        "tipo": TIPO_ENERGIA, "origen": "extras", "campo": "grupo_electrogeno",
        "operador": "==", "valor": "N", "puntos": 25,
        "recomendacion": "Avisar a la guardia y a la empresa eléctrica: sin generador la tienda no puede atender al público.",
    },
    "con_generador": {
        "tipo": TIPO_ENERGIA, "origen": "extras", "campo": "grupo_electrogeno",
        "operador": "==", "valor": "S", "puntos": -10,
        "recomendacion": "Pasar a operar con el generador y controlar el nivel de combustible cada hora.",
    },
    "servidor_apagado": {
        "tipo": TIPO_RED, "origen": "extras", "campo": "servidor_encendido",
        "operador": "==", "valor": "N", "puntos": 15,
        "recomendacion": "Revisar el rack/servidor y reiniciarlo junto al proveedor de redes.",
    },
    "tablero_electrico": {
        "tipo": TIPO_RED, "origen": "extras", "campo": "tablero_fallo",
        "operador": "==", "valor": "S", "puntos": 15,
        "recomendacion": "Llamar a un electricista para revisar el tablero antes de reiniciar los equipos.",
    },
    "cajas_sin_efectivo": {
        "tipo": TIPO_RED, "origen": "extras", "campo": "cajas_efectivo",
        "operador": "==", "valor": "N", "puntos": 10,
        "recomendacion": "Habilitar el modo contingencia offline para cobrar en efectivo cuanto antes.",
    },
    "cable_danado": {
        "tipo": TIPO_PERIFERICOS, "origen": "extras", "campo": "cable_danado",
        "operador": "==", "valor": "S", "puntos": 10,
        "recomendacion": "Reemplazar el cable del periférico con un repuesto de stock.",
    },
    "reinicio_fallido": {
        "tipo": TIPO_PERIFERICOS, "origen": "extras", "campo": "cable_danado",
        "operador": "==", "valor": "N", "puntos": 5,
        "recomendacion": "Escalar a soporte técnico: el reinicio no resolvió la falla del periférico.",
    },
    "pago_electronico": {
        "tipo": TIPO_TRANSACCION, "origen": "extras", "campo": "medio_de_pago",
        "operador": "==", "valor": MEDIOS_DE_PAGO[2], "puntos": 6,
        "recomendacion": "Consultar al procesador de pagos si la operación quedó autorizada para evitar un doble cobro.",
    },
    # ---------- Generales ----------
    "clientes_en_espera": {
        "tipo": None, "origen": "ticket", "campo": "clientes",
        "operador": ">=", "valor": 30, "puntos": 10,
        "recomendacion": "Abrir cajas alternativas y asignar personal a ordenar la fila de clientes.",
    },
    "reincidencia": {
        "tipo": None, "origen": "ticket", "campo": "reincidencias",
        "operador": ">=", "valor": 3, "puntos": 10,
        "recomendacion": "Derivar a mantenimiento correctivo: la falla es recurrente y no alcanza con un arreglo rápido.",
    },
    "afectacion_masiva": {
        "tipo": None, "origen": "ticket", "campo": "cajas_afectadas",
        "operador": ">=", "valor": 5, "puntos": 10,
        "recomendacion": "Informar a gerencia: hay una afectación masiva de cajas.",
    },
    "turno_noche": {
        "tipo": None, "origen": "ticket", "campo": "turno",
        "operador": "==", "valor": TURNOS[3], "puntos": 5,
        "recomendacion": "Contactar al técnico de guardia: en turno noche no hay soporte presencial.",
    },
}

def cargar_reglas_persistidas():
    return persistencia.cargar_reglas(REGLAS)

def inicializar_reglas():
    if not os.path.isfile(persistencia.ARCHIVO_REGLAS):
        persistencia.guardar_reglas(REGLAS)

def _comparar(dato, operador, valor):
    comparadores = {
        "==": lambda a, b: a == b,
        ">=": lambda a, b: a >= b,
        ">":  lambda a, b: a > b,
    }
    return comparadores[operador](dato, valor)

comparar = _comparar

def cumple_regla(regla, ticket):
    if regla["tipo"] is not None and ticket["tipo"] != regla["tipo"]:
        return False
    if regla["origen"] == "extras":
        dato = ticket["extras"][regla["campo"]]
    else:
        dato = ticket[regla["campo"]]
    return _comparar(dato, regla["operador"], regla["valor"])

def evaluar_reglas(ticket, reglas=None):
    if reglas is None:
        reglas = REGLAS
    aplicables = list(filter(lambda r: cumple_regla(r, ticket), reglas.values()))
    puntos = sum(regla["puntos"] for regla in aplicables)
    recomendaciones = [regla["recomendacion"] for regla in aplicables]
    if not recomendaciones:
        recomendaciones.append("Seguir el procedimiento estándar de atención.")
    return puntos, recomendaciones

def procesar_ticket(datos, reglas=None):
    puntos, recomendaciones = evaluar_reglas(datos, reglas)
    score = calcular_score(TIPOS_INCIDENCIA[datos["tipo"]]["score_base"], puntos)
    ticket = dict(datos)
    ticket["score"] = score
    ticket["recomendaciones"] = recomendaciones
    return ticket