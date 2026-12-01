# Título: Capa de persistencia con SQLite
# Autor: Dante Tlacaelel Mendoza Alcantar
# Fecha: 01/12/2026
# Descripción: Esquema normalizado, consultas con JOIN y lectura de tablas.
"""Todo el acceso a nodos.db vive aquí (sqlite3 y pandas)."""
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

from grafos import Grafo

# Archivo de la base de datos, junto a este módulo
RUTA_BD: Path = Path(__file__).with_name("nodos.db")

# Límites de México; sirven para rechazar coordenadas que caen fuera del mapa
LAT_MIN: float = 14.0
LAT_MAX: float = 33.0
LON_MIN: float = -119.0
LON_MAX: float = -86.0

# Tipo para guardar la ubicación (latitud, longitud) de cada nodo
Ubicaciones = Dict[str, Tuple[float, float]]

# Tablas normalizadas: cada nombre vive una sola vez en "nodos" y
# "conexiones" lo referencia con llaves foráneas
ESQUEMA: str = """
CREATE TABLE IF NOT EXISTS nodos (
    id_nodo INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE COLLATE NOCASE
        CHECK (length(trim(nombre)) > 0),
    latitud REAL NOT NULL CHECK (latitud BETWEEN 14 AND 33),
    longitud REAL NOT NULL CHECK (longitud BETWEEN -119 AND -86)
);

CREATE TABLE IF NOT EXISTS conexiones (
    id_conexion INTEGER PRIMARY KEY AUTOINCREMENT,
    id_origen INTEGER NOT NULL,
    id_destino INTEGER NOT NULL,
    peso REAL NOT NULL CHECK (peso > 0),
    FOREIGN KEY (id_origen) REFERENCES nodos (id_nodo),
    FOREIGN KEY (id_destino) REFERENCES nodos (id_nodo),
    CHECK (id_origen <> id_destino),
    UNIQUE (id_origen, id_destino)
);
"""

# Consultas; los valores siempre entran con marcadores "?"
SQL_NODOS: str = """
SELECT nombre, latitud, longitud
FROM nodos
ORDER BY id_nodo
"""

SQL_CONEXIONES: str = """
SELECT o.nombre, d.nombre, c.peso
FROM conexiones AS c
JOIN nodos AS o ON c.id_origen = o.id_nodo
JOIN nodos AS d ON c.id_destino = d.id_nodo
ORDER BY c.id_conexion
"""

SQL_TABLA: str = """
SELECT c.id_conexion AS "ID",
       o.nombre AS "Origen",
       d.nombre AS "Destino",
       c.peso AS "Distancia"
FROM conexiones AS c
JOIN nodos AS o ON c.id_origen = o.id_nodo
JOIN nodos AS d ON c.id_destino = d.id_nodo
ORDER BY c.id_conexion
"""

SQL_INSERTAR_NODO: str = """
INSERT INTO nodos (nombre, latitud, longitud)
VALUES (?, ?, ?)
"""

# Se guarda siempre el id menor como origen, así A-B y B-A son la misma
SQL_INSERTAR_CONEXION: str = """
INSERT INTO conexiones (id_origen, id_destino, peso)
SELECT MIN(o.id_nodo, d.id_nodo), MAX(o.id_nodo, d.id_nodo), ?
FROM nodos AS o
JOIN nodos AS d ON d.nombre = ?
WHERE o.nombre = ?
"""


class BaseDatosError(Exception):
    """No se pudo usar la base de datos."""


class EsquemaError(BaseDatosError):
    """Faltan tablas o no se pudieron crear."""


class RegistroDuplicadoError(BaseDatosError):
    """El registro ya existe (violación de UNIQUE)."""


def _abrir() -> sqlite3.Connection:
    """Abre la base con las llaves foráneas activadas."""
    conexion: sqlite3.Connection = sqlite3.connect(RUTA_BD)

    # Sin esta línea SQLite ignora las llaves foráneas
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def _escribir(sql: str, parametros: Tuple[object, ...]) -> int:
    """Ejecuta un INSERT y devuelve cuántas filas se guardaron."""
    try:
        with closing(_abrir()) as conexion, conexion:
            return conexion.execute(sql, parametros).rowcount
    except sqlite3.IntegrityError as error:
        if "UNIQUE" in str(error):
            raise RegistroDuplicadoError("Ese registro ya existe.") from error
        raise BaseDatosError(f"La base rechazó el dato: {error}") from error
    except sqlite3.OperationalError as error:
        raise BaseDatosError(f"No se pudo escribir: {error}") from error


def _leer(sql: str) -> List[Tuple]:
    """Ejecuta un SELECT y devuelve todas las filas."""
    try:
        with closing(_abrir()) as conexion:
            return conexion.execute(sql).fetchall()
    except sqlite3.OperationalError as error:
        if "no such table" in str(error):
            raise EsquemaError("Faltan las tablas de la base.") from error
        raise BaseDatosError(f"No se pudo leer: {error}") from error
    except sqlite3.DatabaseError as error:
        raise BaseDatosError("nodos.db no es una base válida.") from error


def inicializar_bd() -> None:
    """Crea las tablas si todavía no existen."""
    try:
        with closing(_abrir()) as conexion:
            conexion.executescript(ESQUEMA)
    except sqlite3.OperationalError as error:
        mensaje: str = f"No se pudieron crear las tablas: {error}"
        raise EsquemaError(mensaje) from error
    except sqlite3.DatabaseError as error:
        raise BaseDatosError("nodos.db no es una base válida.") from error


def limpiar_nombre(nombre: str) -> str:
    """Quita espacios sobrantes; lanza ValueError si queda vacío."""
    # Nombre sin espacios al inicio ni al final
    limpio: str = nombre.strip()

    if limpio == "":
        raise ValueError("El nombre no puede estar vacío.")
    return limpio


def agregar_nodo(nombre: str, latitud: float, longitud: float) -> None:
    """Registra un nodo nuevo con su ubicación en el mapa."""
    nombre = limpiar_nombre(nombre)

    if not LAT_MIN <= latitud <= LAT_MAX:
        raise ValueError("La latitud debe estar entre 14 y 33.")
    if not LON_MIN <= longitud <= LON_MAX:
        raise ValueError("La longitud debe estar entre -119 y -86.")

    _escribir(SQL_INSERTAR_NODO, (nombre, latitud, longitud))


def agregar_conexion(origen: str, destino: str, peso: float) -> None:
    """Registra una conexión entre dos nodos que ya existen."""
    origen = limpiar_nombre(origen)
    destino = limpiar_nombre(destino)

    if origen.lower() == destino.lower():
        raise ValueError("El origen y el destino deben ser distintos.")
    if not peso > 0:
        raise ValueError("La distancia debe ser mayor que 0.")

    # Filas guardadas; es 0 si alguno de los dos nodos no existe
    guardadas: int = _escribir(SQL_INSERTAR_CONEXION, (peso, destino, origen))

    if guardadas == 0:
        raise ValueError("Alguno de los nodos no existe en la base.")


def cargar_red() -> Tuple[Grafo, Ubicaciones]:
    """Lee nodos y conexiones (con JOIN) y arma el grafo en memoria."""
    grafo: Grafo = Grafo()

    # Ubicación (latitud, longitud) de cada nodo, para dibujar el mapa
    ubicaciones: Ubicaciones = {}

    for nombre, latitud, longitud in _leer(SQL_NODOS):
        grafo.agregar_nodo(nombre)
        ubicaciones[nombre] = (latitud, longitud)

    for origen, destino, peso in _leer(SQL_CONEXIONES):
        grafo.agregar_conexion(origen, destino, peso)

    return grafo, ubicaciones


def tabla_conexiones() -> pd.DataFrame:
    """Devuelve las conexiones como tabla (consulta con JOIN)."""
    try:
        with closing(_abrir()) as conexion:
            return pd.read_sql_query(SQL_TABLA, conexion)
    except pd.errors.DatabaseError as error:
        if "no such table" in str(error):
            raise EsquemaError("Faltan las tablas de la base.") from error
        raise BaseDatosError("No se pudo leer la tabla.") from error
    except sqlite3.DatabaseError as error:
        raise BaseDatosError("nodos.db no es una base válida.") from error