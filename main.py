
from datetime import datetime

from inputs import (
    pedir_opcion, pedir_datos_ticket, pedir_si_no,
    pedir_usuario, pedir_clave, pedir_confirmacion,
)
from reglas import procesar_ticket, cargar_reglas_persistidas, inicializar_reglas
from estadisticas import mostrar_estadisticas
from calculos import clasificar_score, filtrar_tickets
from constantes import SEVERIDADES, FORMATO_FECHA, MENU_INICIO, MENU_USUARIO
import persistencia
import salidas

def obtener_info_severidad(score):
    nombre = clasificar_score(score)
    for severidad in SEVERIDADES:
        if severidad["nombre"] == nombre:
            return severidad
    return SEVERIDADES[0]

# =========================================================
# AUTENTICACIÓN
# =========================================================
def _buscar_usuario(usuarios, nombre):
    return next(
        (u for u in usuarios if u["nombre"].lower() == nombre.lower()),
        None,
    )

def registrar_usuario():
    usuarios = persistencia.cargar_usuarios()
    print("\n--- REGISTRO ---")
    nombre = pedir_usuario()

    if _buscar_usuario(usuarios, nombre):
        salidas.mostrar_error("Ese usuario ya existe. Probá con otro nombre.")
        return None

    clave = pedir_clave()
    usuarios.append({"nombre": nombre, "clave": clave})
    persistencia.guardar_usuarios(usuarios)
    persistencia.registrar_evento(f"REGISTRO usuario={nombre}")
    salidas.mostrar_exito(f"Usuario '{nombre}' registrado correctamente.")
    return nombre

def iniciar_sesion():
    usuarios = persistencia.cargar_usuarios()
    if not usuarios:
        salidas.mostrar_aviso("No hay usuarios registrados todavía/no se pueden iniciar sesión/No se creo ningun usuario. Por favor, registre un usuario primero.")
        return None

    print("\n--- INICIO DE SESIÓN ---")
    nombre = pedir_usuario()
    clave = pedir_clave()

    usuario = _buscar_usuario(usuarios, nombre)
    if usuario is None or usuario["clave"] != clave:
        salidas.mostrar_error("Credenciales inválidas.")
        return None

    persistencia.registrar_evento(f"LOGIN usuario={usuario['nombre']}")
    salidas.mostrar_exito(f"Bienvenido/a, {usuario['nombre']}.")
    return usuario["nombre"]

def menu_inicio():
    while True:
        salidas.mostrar_menu_inicio()
        opcion = pedir_opcion("Ingrese una opción: ", set(MENU_INICIO))

        if opcion == 1:
            usuario = iniciar_sesion()
            if usuario:
                return usuario
        elif opcion == 2:
            registrar_usuario()
        else:
            return None

# =========================================================
# CONSULTAS
# =========================================================
def obtener_datos_confirmados():
    datos = None
    confirmado = False
    cancelado = False

    while not confirmado and not cancelado:
        datos = pedir_datos_ticket()
        if datos is None:
            cancelado = True
        else:
            salidas.mostrar_resumen_datos(datos)
            confirmado = pedir_confirmacion("¿Los datos son correctos? S/N: ")
            if not confirmado:
                salidas.mostrar_aviso("Volvamos a ingresar los datos del ticket.")

    return datos

def cargar_ticket(tickets, usuario, reglas_activas):
    datos = obtener_datos_confirmados()
    if datos is None:
        salidas.mostrar_aviso("Carga de ticket cancelada.")
        return

    ticket = procesar_ticket(datos, reglas_activas)
    ticket["usuario"] = usuario
    ticket["fecha"]   = datetime.now().strftime(FORMATO_FECHA)
    ticket["numero"]  = len(tickets) + 1
    tickets.append(ticket)

    persistencia.guardar_tickets(tickets)
    persistencia.registrar_evento(
        f"TICKET #{ticket['numero']} usuario={usuario} tipo={ticket['tipo']} score={ticket['score']}"
    )

    salidas.mostrar_ticket_generado(ticket, ticket["numero"])

# =========================================================
# HISTORIAL
# =========================================================
def mostrar_historial(tickets, usuario):
    propios = filtrar_tickets(tickets, lambda t: t.get("usuario") == usuario)
    if not propios:
        salidas.mostrar_aviso("No tenés tickets en tu historial todavía.")
        return

    salidas.mostrar_titulo(f"HISTORIAL DE {usuario.upper()}")
    print(f"Total: {len(propios)} ticket(s)")

    for ticket in propios:
        salidas.mostrar_historial_ticket(ticket)

    print()
    persistencia.registrar_evento(f"HISTORIAL consultado por {usuario} ({len(propios)} tickets)")

# =========================================================
# MENÚ DEL USUARIO
# =========================================================
def menu_usuario(usuario, reglas_activas):
    tickets = persistencia.cargar_tickets()
    continuar = True

    while continuar:
        salidas.mostrar_titulo(f"USUARIO: {usuario}")
        salidas.mostrar_menu_principal()
        opcion = pedir_opcion("Ingrese una opción: ", set(MENU_USUARIO))

        if opcion == 1:
            cargar_ticket(tickets, usuario, reglas_activas)
        elif opcion == 2:
            mostrar_historial(tickets, usuario)
        elif opcion == 3:
            propios = filtrar_tickets(tickets, lambda t: t.get("usuario") == usuario)
            mostrar_estadisticas(propios, usuario=usuario)
        else:
            print("\nGenerando resumen final antes de salir...")
            propios = filtrar_tickets(tickets, lambda t: t.get("usuario") == usuario)
            mostrar_estadisticas(propios, usuario=usuario)
            persistencia.registrar_evento(f"LOGOUT usuario={usuario}")
            salidas.mostrar_exito("Saliendo del programa. ¡Hasta la próxima!")
            continuar = False

# =========================================================
# PUNTO DE ENTRADA
# =========================================================
def main():
    persistencia.inicializar()
    inicializar_reglas()
    reglas_activas = cargar_reglas_persistidas()

    salidas.mostrar_bienvenida()

    usuario = menu_inicio()
    if usuario is None:
        salidas.mostrar_exito("Hasta la próxima.")
        return

    menu_usuario(usuario, reglas_activas)

if __name__ == "__main__":
    main()