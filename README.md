# Análisis de Datos de Uber 2014 – Aplicación en Streamlit

Esta aplicación web permite analizar y visualizar datos de viajes de Uber del año 2014.  
El proyecto procesa archivos contenidos en un archivo ZIP, genera gráficos interactivos con Plotly y muestra mapas con Folium.

## Características principales

### 1. Carga de Datos
- Se carga un archivo `.zip` que contiene los archivos CSV/Excel originales de Uber 2014.
- Los datos se integran en un solo DataFrame.
- Conversión automática de columnas de fechas, latitud y longitud.

### 3. Visualizaciones Interactivas
Todas las gráficas están hechas con **Plotly**, con un estilo uniforme y oscuro.

Incluye:
- Distribución de latitud
- Distribución de longitud
- Conteo de viajes por hora del día
- Mapa interactivo estilo “Cluster de puntos” para ver densidad geográfica

### 4. Mapa Interactivo con Folium
El mapa muestra:
- **Puntos agrupados (clusters)** que representan ubicaciones donde se registraron viajes.
- Cada punto en el mapa es un lugar donde Uber registró una recogida.

---

## Requisitos

Este proyecto utiliza un ambiente virtual y requiere instalar las dependencias del archivo:
