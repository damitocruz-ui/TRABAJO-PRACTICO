"""
Estadísticas de tickets.
"""
from constantes import SEVERIDADES
from calculos import (
    calcular_promedio, calcular_porcentaje, clasificar_score,
    sumar_scores_recursivo, sumar_scores_funcional,
    buscar_posicion_mas_grave, buscar_posicion_menos_grave,
    filtrar_tickets,
)
import salidas

def calcular_estadisticas(tickets):
    if len(tickets) == 0:
        return None

    cantidad = len(tickets)
    tickets_por_categoria = {
        severidad["nombre"]: filtrar_tickets(
            tickets,
            lambda t, nombre=severidad["nombre"]: clasificar_score(t["score"]) == nombre,
        )
        for severidad in SEVERIDADES
    }

    tickets_por_tipo = {}
    for ticket in tickets:
        tickets_por_tipo.setdefault(ticket["tipo"], []).append(ticket)

    conteo_categorias = {nombre: len(lista) for nombre, lista in tickets_por_categoria.items()}
    conteo_tipos      = {tipo:   len(lista) for tipo,   lista in tickets_por_tipo.items()}

    if conteo_tipos:
        tipo_mas_frecuente = max(conteo_tipos, key=conteo_tipos.get)
        cantidad_tipo_mas_frecuente = conteo_tipos[tipo_mas_frecuente]
    else:
        tipo_mas_frecuente = None
        cantidad_tipo_mas_frecuente = 0

    pos_mas   = buscar_posicion_mas_grave(tickets, 0)
    pos_menos = buscar_posicion_menos_grave(tickets, 0)
    mas_grave   = tickets[pos_mas]
    menos_grave = tickets[pos_menos]

    total_cajas    = sum(t["cajas_afectadas"] for t in tickets)
    total_clientes = sum(t["clientes"]        for t in tickets)

    return {
        "cantidad": cantidad,
        "promedio_score":           calcular_promedio(sumar_scores_recursivo(tickets, 0), cantidad),
        "promedio_score_funcional": calcular_promedio(sumar_scores_funcional(tickets),    cantidad),
        "mas_grave":         mas_grave,
        "numero_mas_grave":  mas_grave.get("numero", pos_mas + 1),
        "menos_grave":       menos_grave,
        "numero_menos_grave": menos_grave.get("numero", pos_menos + 1),
        "tipo_mas_frecuente":          tipo_mas_frecuente,
        "cantidad_tipo_mas_frecuente": cantidad_tipo_mas_frecuente,
        "conteo_categorias": conteo_categorias,
        "conteo_tipos":      conteo_tipos,
        "promedio_cajas":   calcular_promedio(total_cajas,   cantidad),
        "total_clientes":   total_clientes,
    }

def mostrar_resumen_general(datos):
    mas_grave   = datos["mas_grave"]
    menos_grave = datos["menos_grave"]

    print(f"\nCantidad de tickets cargados: {datos['cantidad']}")
    print(f"Score promedio: {datos['promedio_score']:.1f}")
    print(f"Score máximo: {mas_grave['score']}  (ticket #{datos['numero_mas_grave']}: {mas_grave['tipo']})")
    print(f"Score mínimo: {menos_grave['score']}  (ticket #{datos['numero_menos_grave']}: {menos_grave['tipo']})")

    if datos["tipo_mas_frecuente"]:
        print(f"Incidencia más frecuente: {datos['tipo_mas_frecuente']} ({datos['cantidad_tipo_mas_frecuente']} veces)")

    print(f"Promedio de cajas afectadas: {datos['promedio_cajas']:.1f}")
    print(f"Total de clientes en espera: {datos['total_clientes']}")

def mostrar_distribucion(titulo, conteos, cantidad):
    print(f"\n{titulo}")
    for nombre, cantidad_nombre in conteos.items():
        porcentaje = calcular_porcentaje(cantidad_nombre, cantidad)
        color = salidas.COLORES_CATEGORIA.get(nombre, "")
        print(f"  {color}{nombre}{salidas.RESET}: {cantidad_nombre} ticket(s)  ({porcentaje:.1f}%)")

def mostrar_estadisticas(tickets, usuario=None):
    if len(tickets) == 0:
        salidas.mostrar_aviso("No hay tickets para mostrar estadísticas.")
        return

    datos = calcular_estadisticas(tickets)
    titulo = "ESTADÍSTICAS DE LA SESIÓN"
    if usuario:
        titulo = f"ESTADÍSTICAS DE {usuario.upper()}"
    salidas.mostrar_titulo(titulo)

    mostrar_resumen_general(datos)
    mostrar_distribucion("Distribución por severidad:", datos["conteo_categorias"], datos["cantidad"])
    print()