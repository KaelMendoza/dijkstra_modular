# Título: Calculadora de nodos sobre el mapa de México
# Autor: Dante Tlacaelel Mendoza Alcantar
# Fecha: 01/12/2026
# Descripción: Interfaz Streamlit con mapa, selectores y ruta más corta.
"""Vista principal: solo habla con db_handler y grafos, nunca con la BD."""
import html
from typing import Dict, List, Optional, Tuple

import plotly.graph_objects as go
import streamlit as st

import db_handler
from grafos import Grafo

# Tipo para guardar la ubicación (latitud, longitud) de cada nodo
Ubicaciones = Dict[str, Tuple[float, float]]

# Paleta: verdes, azules y blancos
VERDE: str = "#1F9D6B"
VERDE_OSCURO: str = "#0E7A4F"
VERDE_CLARO: str = "#E3F5EC"
AZUL: str = "#1F6FD1"
AZUL_OSCURO: str = "#0B3C73"
AZUL_CLARO: str = "#EAF3FB"
BLANCO: str = "#FFFFFF"
TEXTO: str = "#0B2A3C"

# Estilos CSS: fondo blanco y un mismo diseño para todos los elementos
ESTILOS: str = """
<style>
:root {
  color-scheme: light;
  --verde: #1F9D6B;
  --verde-oscuro: #0E7A4F;
  --azul: #1F6FD1;
  --azul-oscuro: #0B3C73;
  --suave: #F3F9FD;
  --borde: #CFE3F3;
  --texto: #0B2A3C;
}
html, body, .stApp, [data-testid="stAppViewContainer"],
[data-testid="stMain"], [data-testid="stHeader"] {
  background: #fff !important;
  color: var(--texto);
  font-family: "Segoe UI", system-ui, sans-serif;
}
[data-testid="stSidebar"], [data-testid="stSidebarContent"] {
  background: var(--suave) !important;
}
[data-testid="stSidebar"] { border-right: 1px solid var(--borde); }
[data-testid="stToolbar"], [data-testid="stDecoration"], footer {
  display: none !important;
}
.block-container { padding-top: 4rem; }
h1 { color: var(--azul-oscuro) !important; font-weight: 600; }
h2, h3 { color: var(--verde-oscuro) !important; font-weight: 600; }
p, label, span, li { color: var(--texto); }
[data-testid="stCaptionContainer"] p { color: #4F7391; }
[data-testid="stWidgetLabel"] p { color: var(--azul-oscuro); }
.stTextInput div[data-baseweb="input"],
.stNumberInput div[data-baseweb="input"],
.stSelectbox div[data-baseweb="select"] > div {
  background: #fff !important;
  border: 1px solid var(--borde);
  border-radius: 8px;
  transition: all .15s ease;
}
.stTextInput div[data-baseweb="input"]:focus-within,
.stNumberInput div[data-baseweb="input"]:focus-within,
.stSelectbox div[data-baseweb="select"] > div:hover {
  border-color: var(--verde);
  box-shadow: 0 0 0 2px rgba(31, 157, 107, .2);
}
.stTextInput input, .stNumberInput input { color: var(--texto); }
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {
  background: #fff !important;
  color: var(--texto) !important;
}
[data-testid="stForm"] {
  background: #fff;
  border: 1px solid var(--borde);
  border-radius: 8px;
}
.stButton button, [data-testid="stFormSubmitButton"] button {
  background: var(--verde);
  color: #fff;
  font-weight: 600;
  border: 1px solid var(--verde);
  border-radius: 8px;
  transition: all .15s ease;
}
.stButton button:hover,
[data-testid="stFormSubmitButton"] button:hover {
  background: var(--azul);
  border-color: var(--azul);
  color: #fff;
  box-shadow: 0 4px 12px rgba(31, 111, 209, .25);
}
button[data-baseweb="tab"] p { color: var(--azul-oscuro); }
[data-baseweb="tab-highlight"] { background: var(--verde) !important; }
[data-testid="stAlert"], [data-testid="stAlertContainer"] {
  background: var(--suave) !important;
  color: var(--texto);
  border: 1px solid var(--borde);
  border-left: 3px solid var(--azul);
  border-radius: 8px;
}
[data-testid="stAlert"] > div { background: transparent !important; }
[data-testid="stAlert"] p { color: var(--texto); }
[data-testid="stExpander"] {
  background: #fff;
  border: 1px solid var(--borde);
  border-radius: 8px;
}
[data-testid="stExpander"] details, [data-testid="stExpander"] summary {
  background: #fff;
  color: var(--texto);
}
[data-testid="stPlotlyChart"] {
  background: #fff;
  border: 1px solid var(--borde);
  border-radius: 8px;
}
[data-testid="stMetricLabel"] p { color: #4F7391; }
[data-testid="stMetricValue"] { color: var(--verde-oscuro); }
@keyframes aparecer {
  from { opacity: 0; transform: translateY(4px); }
  to { opacity: 1; transform: translateY(0); }
}
.nodo-ruta {
  display: inline-block;
  margin: 3px 0;
  padding: 4px 14px;
  color: var(--verde-oscuro);
  font-weight: 600;
  background: #E3F5EC;
  border: 1px solid var(--verde);
  border-radius: 8px;
  animation: aparecer .35s ease both;
}
.flecha-ruta { color: var(--azul); padding: 0 6px; }
</style>
"""


def iniciar_estado() -> None:
    """Deja listos los valores que se recuerdan entre interacciones."""
    st.session_state.setdefault("grafo", Grafo())
    st.session_state.setdefault("ubicaciones", {})
    st.session_state.setdefault("tabla", None)
    st.session_state.setdefault("bd_cargada", False)
    st.session_state.setdefault("origen_sel", None)
    st.session_state.setdefault("destino_sel", None)
    st.session_state.setdefault("version_mapa", 0)
    st.session_state.setdefault("nueva_arista", None)


def sincronizar_desde_bd() -> bool:
    """Lee la base y deja grafo, ubicaciones y tabla en memoria (RAM)."""
    try:
        grafo, ubicaciones = db_handler.cargar_red()
        tabla = db_handler.tabla_conexiones()
    except db_handler.EsquemaError:
        st.error("A la base le faltan tablas. Revisa el archivo nodos.db.")
        return False
    except db_handler.BaseDatosError as error:
        st.error(f"No se pudo leer la base de datos: {error}")
        return False

    st.session_state["grafo"] = grafo
    st.session_state["ubicaciones"] = ubicaciones
    st.session_state["tabla"] = tabla
    return True


def cargar_una_vez() -> None:
    """Prepara la base y la lee solo la primera vez de la sesión."""
    if st.session_state["bd_cargada"]:
        return

    try:
        db_handler.inicializar_bd()
    except db_handler.EsquemaError:
        st.error("No se pudieron crear las tablas de nodos.db.")
    except db_handler.BaseDatosError as error:
        st.error(f"No se pudo abrir la base de datos: {error}")
    else:
        st.session_state["bd_cargada"] = sincronizar_desde_bd()


def elegir_nodo(nombre: str) -> None:
    """Primer toque = origen, segundo = destino, tercero = reinicia."""
    origen: Optional[str] = st.session_state["origen_sel"]
    destino: Optional[str] = st.session_state["destino_sel"]

    if origen is None:
        st.session_state["origen_sel"] = nombre
    elif destino is None and nombre != origen:
        st.session_state["destino_sel"] = nombre
    else:
        st.session_state["origen_sel"] = nombre
        st.session_state["destino_sel"] = None


def punto_medio(
    ubicaciones: Ubicaciones, a: str, b: str
) -> Tuple[float, float]:
    """Punto (latitud, longitud) justo en medio de una conexión."""
    lat_a, lon_a = ubicaciones[a]
    lat_b, lon_b = ubicaciones[b]
    return (lat_a + lat_b) / 2, (lon_a + lon_b) / 2


def lista_aristas(grafo: Grafo) -> List[Tuple[str, str, float]]:
    """Cada conexión una sola vez (A-B y no también B-A)."""
    aristas: List[Tuple[str, str, float]] = []

    for nombre, nodo in grafo.nodos.items():
        for vecino, peso in nodo.vecinos.items():
            if nombre < vecino:
                aristas.append((nombre, vecino, peso))

    return aristas


def al_tocar_mapa() -> None:
    """Se ejecuta al tocar el mapa: elige un nodo o una conexión."""
    # Cada toque cambia la llave del mapa para borrar la selección vieja
    clave: str = f"mapa_{st.session_state['version_mapa']}"
    st.session_state["version_mapa"] += 1
    st.session_state["nueva_arista"] = None

    try:
        punto = st.session_state[clave]["selection"]["points"][-1]
        longitud: Optional[float] = punto.get("lon", punto.get("x"))
        latitud: Optional[float] = punto.get("lat", punto.get("y"))
    except (KeyError, IndexError, TypeError):
        return

    if longitud is None or latitud is None:
        return

    grafo: Grafo = st.session_state["grafo"]
    ubicaciones: Ubicaciones = st.session_state["ubicaciones"]

    # Primero se busca si el toque fue sobre un nodo
    for nombre, (lat, lon) in ubicaciones.items():
        if abs(lat - latitud) < 1e-3 and abs(lon - longitud) < 1e-3:
            elegir_nodo(nombre)
            return

    # Si no, se busca si fue sobre el rombo de una conexión
    for origen, destino, _ in lista_aristas(grafo):
        lat, lon = punto_medio(ubicaciones, origen, destino)
        if abs(lat - latitud) < 1e-3 and abs(lon - longitud) < 1e-3:
            st.session_state["origen_sel"] = origen
            st.session_state["destino_sel"] = destino
            return


def limpiar_seleccion() -> None:
    """Borra el origen y el destino elegidos."""
    st.session_state["origen_sel"] = None
    st.session_state["destino_sel"] = None
    st.session_state["nueva_arista"] = None


def buscar_recorrido(
    grafo: Grafo, origen: Optional[str], destino: Optional[str]
) -> Tuple[float, List[str]]:
    """Ejecuta Dijkstra si hay dos nodos distintos elegidos."""
    if origen is None or destino is None or origen == destino:
        return float("inf"), []

    return grafo.dijkstra(origen, destino)


def agregar_lineas(
    figura: go.Figure,
    ubicaciones: Ubicaciones,
    pares: List[Tuple[str, str]],
    capas: Tuple[Tuple[int, float, str, str], ...],
) -> None:
    """Dibuja conexiones sobre el mapa, una línea por cada capa."""
    # Una sola línea con huecos (None) para dibujar varias conexiones
    longitudes: List[Optional[float]] = []
    latitudes: List[Optional[float]] = []

    for a, b in pares:
        longitudes += [ubicaciones[a][1], ubicaciones[b][1], None]
        latitudes += [ubicaciones[a][0], ubicaciones[b][0], None]

    # Cada capa es (grosor, opacidad, color, estilo de línea)
    for ancho, opacidad, color, estilo in capas:
        figura.add_trace(
            go.Scattergeo(
                lon=longitudes,
                lat=latitudes,
                mode="lines",
                line={"width": ancho, "color": color, "dash": estilo},
                opacity=opacidad,
                hoverinfo="skip",
            )
        )


def colores_de_nodo(
    nombre: str, origen: Optional[str], destino: Optional[str],
    ruta: List[str],
) -> Tuple[str, str, str]:
    """Devuelve (relleno, borde, color del texto) según el papel del nodo."""
    if nombre == origen:
        return VERDE, VERDE_OSCURO, BLANCO
    if nombre == destino:
        return AZUL, AZUL_OSCURO, BLANCO
    if nombre in ruta:
        return VERDE_CLARO, VERDE, VERDE_OSCURO
    return BLANCO, AZUL, AZUL_OSCURO


def construir_figura(
    grafo: Grafo,
    ubicaciones: Ubicaciones,
    origen: Optional[str],
    destino: Optional[str],
    ruta: List[str],
) -> go.Figure:
    """Arma el mapa de México con las conexiones y los nodos encima."""
    figura: go.Figure = go.Figure()
    aristas: List[Tuple[str, str, float]] = lista_aristas(grafo)
    nombres: List[str] = list(grafo.nodos)

    # Conexiones normales, finas y tenues
    pares: List[Tuple[str, str]] = [(a, b) for a, b, _ in aristas]
    agregar_lineas(figura, ubicaciones, pares, ((2, 0.55, AZUL, "solid"),))

    # Última conexión agregada, resaltada hasta el siguiente toque
    nueva = st.session_state["nueva_arista"]
    if nueva is not None and nueva[0] in ubicaciones:
        agregar_lineas(
            figura, ubicaciones, [nueva],
            ((3, 1.0, AZUL_OSCURO, "dot"),),
        )

    # Recorrido encontrado: línea verde con un halo suave
    if len(ruta) > 1:
        agregar_lineas(
            figura, ubicaciones, list(zip(ruta, ruta[1:])),
            ((14, 0.2, VERDE, "solid"), (5, 1.0, VERDE, "solid")),
        )

    # Rombos con el peso en medio de cada conexión (se pueden tocar)
    medios = [punto_medio(ubicaciones, a, b) for a, b, _ in aristas]
    figura.add_trace(
        go.Scattergeo(
            lon=[m[1] for m in medios],
            lat=[m[0] for m in medios],
            mode="markers+text",
            text=[f"{peso:g}" for _, _, peso in aristas],
            textposition="top center",
            textfont={"color": AZUL_OSCURO, "size": 12},
            marker={
                "size": 9,
                "symbol": "diamond",
                "color": BLANCO,
                "line": {"color": AZUL, "width": 1.5},
            },
            hovertext=[f"{a} - {b}: clic para elegir" for a, b, _ in aristas],
            hoverinfo="text",
            unselected={"marker": {"opacity": 1}},
        )
    )

    # Colores de cada nodo según su papel en el recorrido
    estilos = [colores_de_nodo(n, origen, destino, ruta) for n in nombres]

    # Nodos (se pueden tocar)
    figura.add_trace(
        go.Scattergeo(
            lon=[ubicaciones[n][1] for n in nombres],
            lat=[ubicaciones[n][0] for n in nombres],
            mode="markers+text",
            text=nombres,
            textposition="middle center",
            textfont={
                "size": 14,
                "family": "Segoe UI, sans-serif",
                "color": [e[2] for e in estilos],
            },
            marker={
                "size": 30,
                "color": [e[0] for e in estilos],
                "line": {"color": [e[1] for e in estilos], "width": 2},
            },
            hovertext=[f"Nodo {n}: clic para elegirlo" for n in nombres],
            hoverinfo="text",
            unselected={"marker": {"opacity": 1}},
        )
    )

    # Mapa base: México con tierra verde clara y mares azul claro
    figura.update_layout(
        showlegend=False,
        height=560,
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        paper_bgcolor=BLANCO,
        geo={
            "scope": "north america",
            "resolution": 50,
            "projection": {"type": "mercator"},
            "lonaxis": {"range": [-119, -86]},
            "lataxis": {"range": [14, 33.5]},
            "bgcolor": BLANCO,
            "showframe": False,
            "showland": True,
            "landcolor": VERDE_CLARO,
            "showocean": True,
            "oceancolor": AZUL_CLARO,
            "showcountries": True,
            "countrycolor": "#7FB4DC",
            "showcoastlines": True,
            "coastlinecolor": "#7FB4DC",
            "showsubunits": True,
            "subunitcolor": "#B5DCC8",
        },
        hoverlabel={
            "bgcolor": BLANCO,
            "bordercolor": AZUL,
            "font": {"color": TEXTO},
        },
    )
    return figura


def armar_chips(ruta: List[str]) -> str:
    """Convierte la ruta en cajitas HTML separadas por flechas."""
    # Una caja por nodo; el retraso las muestra una tras otra
    piezas: List[str] = []

    for posicion, nombre in enumerate(ruta):
        retraso: float = posicion * 0.1
        piezas.append(
            f'<span class="nodo-ruta" style="animation-delay: {retraso:.1f}s">'
            f"{html.escape(nombre)}</span>"
        )

    return '<span class="flecha-ruta">→</span>'.join(piezas)


def mostrar_formulario_conexion(grafo: Grafo) -> None:
    """Formulario para registrar una conexión entre nodos existentes."""
    # Nombres de los nodos activos; alimentan los selectores
    nombres: List[str] = list(grafo.nodos)

    if len(nombres) < 2:
        st.info("Agrega al menos dos nodos para crear una conexión.")
        return

    with st.form("form_conexion", clear_on_submit=True):
        origen: str = st.selectbox("Origen", nombres, key="form_origen")
        destino: str = st.selectbox(
            "Destino", nombres, index=1, key="form_destino"
        )
        peso: float = st.number_input(
            "Distancia o costo", min_value=0.1, value=1.0, step=0.5
        )
        enviado: bool = st.form_submit_button("Guardar conexión")

    if not enviado:
        return

    try:
        db_handler.agregar_conexion(origen, destino, peso)
    except ValueError as error:
        st.error(str(error))
    except db_handler.RegistroDuplicadoError:
        st.warning(f"La conexión {origen} - {destino} ya existe.")
    except db_handler.BaseDatosError as error:
        st.error(f"No se pudo guardar la conexión: {error}")
    else:
        # La base ya cambió, así que se actualiza también la memoria
        if sincronizar_desde_bd():
            st.session_state["nueva_arista"] = (origen, destino)
            st.success(f"Conexión {origen} - {destino} guardada.")
            st.toast("Conexión agregada al mapa")


def mostrar_formulario_nodo() -> None:
    """Formulario para registrar un nodo nuevo con su ubicación."""
    with st.form("form_nodo", clear_on_submit=True):
        nombre: str = st.text_input("Nombre del nodo")
        latitud: float = st.number_input(
            "Latitud",
            min_value=db_handler.LAT_MIN,
            max_value=db_handler.LAT_MAX,
            value=23.6,
            format="%.4f",
        )
        longitud: float = st.number_input(
            "Longitud",
            min_value=db_handler.LON_MIN,
            max_value=db_handler.LON_MAX,
            value=-102.5,
            format="%.4f",
        )
        enviado: bool = st.form_submit_button("Guardar nodo")

    if not enviado:
        return

    try:
        db_handler.agregar_nodo(nombre, latitud, longitud)
    except ValueError as error:
        st.error(str(error))
    except db_handler.RegistroDuplicadoError:
        st.warning("Ya existe un nodo con ese nombre.")
    except db_handler.BaseDatosError as error:
        st.error(f"No se pudo guardar el nodo: {error}")
    else:
        if sincronizar_desde_bd():
            st.success(f"Nodo {nombre.strip()} guardado.")
            st.toast("Nodo agregado al mapa")


def mostrar_barra_lateral(grafo: Grafo) -> None:
    """Barra lateral con los formularios para ampliar la red."""
    with st.sidebar:
        st.header("Agregar a la red")
        tab_conexion, tab_nodo = st.tabs(["Conexión", "Nodo"])

        with tab_conexion:
            mostrar_formulario_conexion(grafo)
        with tab_nodo:
            mostrar_formulario_nodo()


def mostrar_panel(
    grafo: Grafo,
    origen: Optional[str],
    destino: Optional[str],
    costo: float,
    ruta: List[str],
) -> None:
    """Selectores de origen y destino, y el resultado de Dijkstra."""
    # Nodos activos en memoria; los selectores salen de aquí
    opciones: List[str] = list(grafo.nodos)

    st.subheader("Tu ruta")
    st.selectbox(
        "Origen", opciones, index=None, key="origen_sel",
        placeholder="Elige un nodo",
    )
    st.selectbox(
        "Destino", opciones, index=None, key="destino_sel",
        placeholder="Elige un nodo",
    )
    st.button("Limpiar selección", on_click=limpiar_seleccion)

    if origen is None and destino is None:
        st.info("Elige un origen y un destino, o toca dos nodos del mapa.")
    elif origen is None or destino is None:
        st.info("Falta elegir el otro nodo.")
    elif origen == destino:
        st.info("El origen y el destino son el mismo nodo.")
    elif len(ruta) == 0:
        st.warning(f"No hay un camino entre {origen} y {destino}.")
    else:
        st.metric("Costo total", f"{costo:g}")
        st.markdown(armar_chips(ruta), unsafe_allow_html=True)


def mostrar_tabla() -> None:
    """Muestra las conexiones guardadas en la base de datos."""
    tabla = st.session_state["tabla"]

    if tabla is None or len(tabla) == 0:
        st.info("Todavía no hay conexiones.")
    else:
        st.dataframe(tabla, hide_index=True)


def main() -> None:
    """Arma la página completa."""
    st.set_page_config(page_title="Calculadora de nodos", layout="wide")
    st.markdown(ESTILOS, unsafe_allow_html=True)
    st.title("Calculadora de nodos")
    st.caption(
        "Elige un origen y un destino para ver la ruta más corta sobre el "
        "mapa de México. También puedes tocar los nodos del mapa."
    )

    iniciar_estado()
    cargar_una_vez()

    # El formulario va antes del mapa para que un cambio se dibuje ya
    mostrar_barra_lateral(st.session_state["grafo"])

    # Datos en memoria, ya sincronizados con la base de datos
    grafo: Grafo = st.session_state["grafo"]
    ubicaciones: Ubicaciones = st.session_state["ubicaciones"]

    # Nodos elegidos (en los selectores o tocando el mapa) y su ruta
    origen: Optional[str] = st.session_state["origen_sel"]
    destino: Optional[str] = st.session_state["destino_sel"]
    costo, ruta = buscar_recorrido(grafo, origen, destino)

    col_mapa, col_panel = st.columns([3, 2])

    with col_mapa:
        if len(grafo.nodos) == 0:
            st.info("Todavía no hay nodos. Agrega el primero en la barra.")
        else:
            st.plotly_chart(
                construir_figura(grafo, ubicaciones, origen, destino, ruta),
                key=f"mapa_{st.session_state['version_mapa']}",
                on_select=al_tocar_mapa,
                selection_mode="points",
                config={"displayModeBar": False},
            )

    with col_panel:
        mostrar_panel(grafo, origen, destino, costo, ruta)

    with st.expander("Ver todas las conexiones"):
        mostrar_tabla()


main()
