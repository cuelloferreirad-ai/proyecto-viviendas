"""Página Streamlit para presentar el análisis de viviendas."""
import json
import os
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "viviendas_limpias.csv"
METRICS_PATH = ROOT / "models" / "metricas.json"
API_URL = os.getenv("API_BASE_URL", "http://localhost:5000").rstrip("/")

st.set_page_config(page_title="Viviendas | Ciencia de Datos", page_icon="🏠", layout="wide")


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


@st.cache_data
def load_metrics():
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


df = load_data()
metrics = load_metrics()
page = st.sidebar.radio(
    "Navegación",
    ["Resumen", "Exploración", "Modelos", "Probar predicción"],
)
st.sidebar.caption("Proyecto académico · Precios en DOP")

st.title("🏠 Análisis y predicción de precios de viviendas")
st.caption("Explora los datos, compara modelos y prueba una estimación.")

if page == "Resumen":
    st.subheader("El proyecto, de principio a fin")
    st.write(
        "Partimos del CSV de viviendas, limpiamos los datos, exploramos patrones, "
        "comparamos modelos y dejamos el proceso ejecutable con Airflow."
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Viviendas analizadas", f"{len(df):,}")
    c2.metric("Precio promedio", f"DOP {df['precio_dop'].mean():,.0f}")
    c3.metric("Área promedio", f"{df['metros_cuadrados'].mean():,.0f} m²")
    c4.metric("Modelo seleccionado", metrics["seleccionado"])

    chart = px.scatter(
        df,
        x="metros_cuadrados",
        y="precio_dop",
        color="zona",
        hover_data=["tipo_propiedad", "habitaciones", "estado_propiedad"],
        labels={"metros_cuadrados": "Área (m²)", "precio_dop": "Precio (DOP)", "zona": "Zona"},
        title="Área y precio de las viviendas",
    )
    st.plotly_chart(chart, use_container_width=True)
    st.info(
        "La base inicial tenía 281 filas. Se quitó 1 duplicado y se trataron 3 valores "
        "faltantes; el conjunto limpio quedó con 280 viviendas."
    )

elif page == "Exploración":
    st.subheader("Explora los datos")
    zonas = sorted(df["zona"].dropna().unique().tolist())
    selected_zones = st.multiselect("Filtrar por zona", zonas, default=zonas)
    filtered = df[df["zona"].isin(selected_zones)]
    chart_type = st.selectbox(
        "Visualización",
        ["Área y precio", "Distribución de precios", "Precio por zona", "Precio por habitaciones"],
    )
    if chart_type == "Área y precio":
        fig = px.scatter(
            filtered, x="metros_cuadrados", y="precio_dop", color="zona",
            hover_data=["tipo_propiedad", "habitaciones", "estado_propiedad"],
            labels={"metros_cuadrados": "Área (m²)", "precio_dop": "Precio (DOP)", "zona": "Zona"},
        )
    elif chart_type == "Distribución de precios":
        fig = px.histogram(
            filtered, x="precio_dop", color="tipo_propiedad", nbins=25,
            labels={"precio_dop": "Precio (DOP)", "tipo_propiedad": "Tipo de propiedad"},
        )
    elif chart_type == "Precio por zona":
        summary = filtered.groupby("zona", as_index=False)["precio_dop"].median().sort_values("precio_dop")
        fig = px.bar(
            summary, x="zona", y="precio_dop", color="precio_dop",
            labels={"zona": "Zona", "precio_dop": "Precio mediano (DOP)"},
        )
    else:
        summary = filtered.groupby("habitaciones", as_index=False)["precio_dop"].median()
        fig = px.bar(
            summary, x="habitaciones", y="precio_dop",
            labels={"habitaciones": "Habitaciones", "precio_dop": "Precio mediano (DOP)"},
        )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Estas relaciones describen esta muestra y no demuestran causalidad.")
    with st.expander("Ver filas del conjunto limpio"):
        st.dataframe(filtered, use_container_width=True, hide_index=True)

elif page == "Modelos":
    st.subheader("Comparación de modelos")
    model_table = pd.DataFrame(metrics["modelos"]).T.rename_axis("Modelo").reset_index()
    st.dataframe(model_table, use_container_width=True, hide_index=True)
    chosen = metrics["seleccionado"]
    st.success(f"Seleccionado por menor MAE: **{chosen}**")
    st.metric("MAE del modelo seleccionado", f"DOP {metrics['modelos'][chosen]['MAE']:,.0f}")
    st.caption(
        "La muestra es pequeña y académica. El modelo sirve como demostración y no como "
        "tasación profesional."
    )

else:
    st.subheader("Prueba una estimación")
    with st.form("prediction_form"):
        left, right = st.columns(2)
        with left:
            zone = st.selectbox("Zona", sorted(df["zona"].dropna().unique()))
            property_type = st.selectbox("Tipo de propiedad", sorted(df["tipo_propiedad"].dropna().unique()))
            rooms = st.number_input("Habitaciones", min_value=0, max_value=20, value=3)
            bathrooms = st.number_input("Baños", min_value=0, max_value=20, value=2)
        with right:
            area = st.number_input("Área (m²)", min_value=1, max_value=3000, value=120)
            age = st.number_input("Antigüedad (años)", min_value=0, max_value=150, value=10)
            parking = st.number_input("Parqueos", min_value=0, max_value=20, value=1)
            condition = st.selectbox("Estado", sorted(df["estado_propiedad"].dropna().unique()))
        submitted = st.form_submit_button("Estimar precio")

    if submitted:
        payload = {
            "zona": zone,
            "tipo_propiedad": property_type,
            "habitaciones": rooms,
            "banos": bathrooms,
            "metros_cuadrados": area,
            "antiguedad_anios": age,
            "parqueos": parking,
            "estado_propiedad": condition,
        }
        request = Request(
            f"{API_URL}/predict",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=10) as response:
                result = json.loads(response.read().decode("utf-8"))
            st.success(f"Precio estimado: **DOP {result['precio_estimado']:,.0f}**")
        except (URLError, TimeoutError, KeyError, ValueError) as exc:
            st.error(f"No se pudo consultar la API en {API_URL}. Verifica que el servicio viviendas-api esté activo. ({exc})")
