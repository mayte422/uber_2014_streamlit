import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import zipfile
import io
import folium
from streamlit_folium import st_folium
from geopy.distance import geodesic
import plotly.express as px
from folium.plugins import HeatMap, MarkerCluster
import numpy as np

# ============================================================
# Configuración de página
# ============================================================
st.set_page_config(page_title="Análisis Uber 2014", layout="wide")
st.title("Análisis del Dataset Uber 2014")
st.markdown("---")

# ============================================================
# Carga del archivo ZIP
# ============================================================
st.sidebar.header("Cargar dataset")
uploaded_file = st.sidebar.file_uploader("Archivo ZIP con los CSV", type="zip")

if uploaded_file:

    with zipfile.ZipFile(uploaded_file, 'r') as z:
        archivos = z.namelist()
        st.sidebar.write("Archivos encontrados:")
        st.sidebar.write(archivos)

        dfs = []
        for file in archivos:
            if file.endswith(".csv") and not file.startswith("__MACOSX"):
                raw = z.read(file)
                buffer = io.BytesIO(raw)

                try:
                    df = pd.read_csv(buffer, encoding="utf-8")
                except:
                    df = pd.read_csv(buffer, encoding="latin-1")

                dfs.append(df)

        data = pd.concat(dfs, ignore_index=True)

    # ============================================================
    # Limpieza y transformación
    # ============================================================
    data.columns = [c.strip().lower() for c in data.columns]
    data["date/time"] = pd.to_datetime(data["date/time"])
    data["month"] = data["date/time"].dt.month_name()
    data["day"] = data["date/time"].dt.day
    data["hour"] = data["date/time"].dt.hour
    data["weekday"] = data["date/time"].dt.day_name()

    # ============================================================
    # Vista general del dataset
    # ============================================================
    st.subheader("Vista general del dataset")
    st.write("Dimensiones:", data.shape)
    st.write("Columnas:", data.columns.tolist())
    st.dataframe(data.head())

    with st.expander("Resumen estadístico"):
        st.write(data.describe(include="all"))

    # ============================================================
    # Viajes por mes
    # ============================================================
    st.subheader("Viajes por mes")
    viajes_mes = data["month"].value_counts()

    fig, ax = plt.subplots(figsize=(8,4))
    sns.barplot(x=viajes_mes.index, y=viajes_mes.values, palette="crest")
    ax.set_title("Viajes por mes")
    st.pyplot(fig)

    # ============================================================
    # Actividad por base
    # ============================================================
    st.subheader("Actividad por base")
    base_stats = (
        data.groupby(["base", "month"]).size()
        .groupby("base").mean()
        .reset_index(name="promedio_mensual")
    )
    st.dataframe(base_stats)

    fig, ax = plt.subplots(figsize=(7,4))
    sns.barplot(x="base", y="promedio_mensual", data=base_stats, palette="viridis")
    ax.set_title("Promedio mensual por base")
    st.pyplot(fig)

    # ============================================================
    # Distribución por hora
    # ============================================================
    st.subheader("Distribución por hora")
    viajes_hora = data.groupby("hour").size()

    fig, ax = plt.subplots(figsize=(8,4))
    sns.lineplot(x=viajes_hora.index, y=viajes_hora.values, marker="o", color="royalblue")
    ax.set_title("Viajes por hora del día")
    st.pyplot(fig)

    # ============================================================
    # Viajes por día de la semana
    # ============================================================
    st.subheader("Viajes por día de la semana")

    fig, ax = plt.subplots(figsize=(8,4))
    sns.countplot(
        x="weekday",
        data=data,
        order=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
        palette="mako"
    )
    plt.xticks(rotation=45)
    ax.set_title("Viajes por día")
    st.pyplot(fig)

    # ============================================================
    # Heatmap día vs hora
    # ============================================================
    st.subheader("Día vs hora")
    pivot = data.pivot_table(index="weekday", columns="hour", values="base", aggfunc="count")
    pivot = pivot.loc[["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]]

    fig, ax = plt.subplots(figsize=(12,5))
    sns.heatmap(pivot, cmap="YlGnBu")
    ax.set_title("Mapa de calor día/hora")
    st.pyplot(fig)

    # ============================================================
    # Comparación base/mes
    # ============================================================
    st.subheader("Comparación base/mes")
    fig, ax = plt.subplots(figsize=(10,5))
    sns.countplot(x="month", hue="base", data=data, palette="Set2")
    plt.xticks(rotation=45)
    ax.set_title("Viajes por mes y base")
    st.pyplot(fig)

    # ============================================================
    # Análisis geográfico
    # ============================================================
    st.subheader("Análisis geográfico")

    if "lat" in data.columns and "lon" in data.columns:

        meses_unicos = sorted(
            data["month"].unique(),
            key=lambda x: pd.to_datetime(x, format="%B").month
        )
        mes_geo = st.selectbox("Mes", meses_unicos)
        df_mes_geo = data[data["month"] == mes_geo]

        # ------- Histograma Latitud -------
        sample_lat = df_mes_geo["lat"].sample(min(15000, len(df_mes_geo)), random_state=42)
        fig_lat = px.histogram(sample_lat, nbins=60, title="Distribución de latitud", template="plotly_dark")
        st.plotly_chart(fig_lat, use_container_width=True)

        # ------- Histograma Longitud -------
        sample_lon = df_mes_geo["lon"].sample(min(15000, len(df_mes_geo)), random_state=42)
        fig_lon = px.histogram(sample_lon, nbins=60, title="Distribución de longitud", template="plotly_dark")
        st.plotly_chart(fig_lon, use_container_width=True)

        # ------- Mapa Cluster de Puntos -------
        st.subheader("Mapa interactivo - Clúster de puntos")

        mapa_center = [df_mes_geo["lat"].mean(), df_mes_geo["lon"].mean()]
        mapa = folium.Map(location=mapa_center, zoom_start=11, tiles="CartoDB dark_matter")

        df_sample_map = df_mes_geo.sample(min(8000, len(df_mes_geo)), random_state=42)

        cluster = MarkerCluster()

        for _, r in df_sample_map.iterrows():
            cluster.add_child(
                folium.CircleMarker(
                    location=[r["lat"], r["lon"]],
                    radius=2,
                    color="#00aaff",
                    fill=True,
                    fill_opacity=0.6,
                    popup=f"Lat: {r['lat']}, Lon: {r['lon']}"
                )
            )

        mapa.add_child(cluster)
        st_folium(mapa, width=900, height=600)

    # ============================================================
    # Conclusiones
    # ============================================================
    st.subheader("Conclusiones")
    st.write("""
    • Mayor actividad en horas pico.  
    • Los meses de verano presentan más viajes.  
    • Las bases mantienen patrones consistentes.  
    • La distribución geográfica revela concentración en zonas específicas.
    """)

else:
    st.info("Sube un archivo ZIP para comenzar.")