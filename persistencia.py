""" 
Persistencia: lectura y escritura de archivos JSON, CSV y TXT.
"""
import csv
import json
import os
from datetime import datetime

CARPETA_BASE = os.path.dirname(os.path.abspath(__file__))
CARPETA_DATOS = os.path.join(CARPETA_BASE, "datos")
ARCHIVO_TICKETS   = os.path.join(CARPETA_DATOS, "tickets.json")
ARCHIVO_TICKETS_CSV = os.path.join(CARPETA_DATOS, "tickets.csv")
ARCHIVO_USUARIOS  = os.path.join(CARPETA_DATOS, "usuarios.json")
ARCHIVO_REGLAS    = os.path.join(CARPETA_DATOS, "reglas.json")
ARCHIVO_HISTORIAL = os.path.join(CARPETA_DATOS, "historial.txt")

COLUMNAS_CSV = (
    "numero", "usuario", "fecha", "tipo", "alcance",
    "reportante", "descripcion", "turno",
    "cajas_afectadas", "caja", "clientes", "reincidencias",
    "score", "severidad", "plazo",
    "extras", "recomendaciones",
)

def asegurar_carpeta():
    if not os.path.isdir(CARPETA_DATOS):
        os.makedirs(CARPETA_DATOS, exist_ok=True)

def asegurar_archivo(ruta, contenido_inicial):
    if not os.path.isfile(ruta):
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write(contenido_inicial)

def leer_json(ruta, valor_por_defecto):
    asegurar_carpeta()
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        return valor_por_defecto

def escribir_json(ruta, datos):
    asegurar_carpeta()
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)

def leer_csv(ruta):
    try:
        with open(ruta, "r", encoding="utf-8", newline="") as archivo:
            return list(csv.DictReader(archivo))
    except FileNotFoundError:
        return []

def escribir_csv(ruta, filas, columnas):
    asegurar_carpeta()
    with open(ruta, "w", encoding="utf-8", newline="") as archivo:
        writer = csv.DictWriter(archivo, fieldnames=columnas)
        writer.writeheader()
        for fila in filas:
            writer.writerow(fila)

def agregar_linea_txt(ruta, texto):
    asegurar_carpeta()
    marca = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(ruta, "a", encoding="utf-8") as archivo:
        archivo.write(f"[{marca}] {texto}\n")

def leer_lineas_txt(ruta):
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            return [linea.rstrip("\n") for linea in archivo]
    except FileNotFoundError:
        return []

def cargar_tickets():
    return leer_json(ARCHIVO_TICKETS, [])

def guardar_tickets(tickets):
    escribir_json(ARCHIVO_TICKETS, tickets)
    exportar_tickets_csv(tickets)

def _aplanar_ticket(ticket, numero):
    from calculos import clasificar_score
    from constantes import SEVERIDADES, TIPOS_INCIDENCIA

    severidad_nombre = clasificar_score(ticket.get("score", 0))
    plazo = ""
    for severidad in SEVERIDADES:
        if severidad["nombre"] == severidad_nombre:
            plazo = severidad["plazo"]
            break

    alcance = TIPOS_INCIDENCIA.get(ticket.get("tipo", ""), {}).get("alcance", "")

    return {
        "numero":          numero,
        "usuario":         ticket.get("usuario", ""),
        "fecha":           ticket.get("fecha", ""),
        "tipo":            ticket.get("tipo", ""),
        "alcance":         alcance,
        "reportante":      ticket.get("reportante", ""),
        "descripcion":     ticket.get("descripcion", ""),
        "turno":           ticket.get("turno", ""),
        "cajas_afectadas": ticket.get("cajas_afectadas", ""),
        "caja":            ticket.get("caja", ""),
        "clientes":        ticket.get("clientes", ""),
        "reincidencias":   ticket.get("reincidencias", ""),
        "score":           ticket.get("score", ""),
        "severidad":       severidad_nombre,
        "plazo":           plazo,
        "extras":          json.dumps(ticket.get("extras", {}), ensure_ascii=False),
        "recomendaciones": json.dumps(ticket.get("recomendaciones", []), ensure_ascii=False),
    }

def exportar_tickets_csv(tickets):
    filas = [_aplanar_ticket(ticket, i + 1) for i, ticket in enumerate(tickets)]
    escribir_csv(ARCHIVO_TICKETS_CSV, filas, COLUMNAS_CSV)

def cargar_usuarios():
    return leer_json(ARCHIVO_USUARIOS, [])

def guardar_usuarios(usuarios):
    escribir_json(ARCHIVO_USUARIOS, usuarios)

def cargar_reglas(valor_por_defecto):
    reglas = leer_json(ARCHIVO_REGLAS, None)
    if not reglas:
        return valor_por_defecto
    return reglas

def guardar_reglas(reglas):
    escribir_json(ARCHIVO_REGLAS, reglas)

def registrar_evento(texto):
    agregar_linea_txt(ARCHIVO_HISTORIAL, texto)

def cargar_historial():
    return leer_lineas_txt(ARCHIVO_HISTORIAL)

def inicializar():
    asegurar_carpeta()
    asegurar_archivo(ARCHIVO_TICKETS,   "[]")
    asegurar_archivo(ARCHIVO_USUARIOS,  "[]")
    asegurar_archivo(ARCHIVO_HISTORIAL, "")