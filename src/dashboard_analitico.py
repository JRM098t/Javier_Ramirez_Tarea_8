import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import warnings
import os

warnings.filterwarnings('ignore')
sns.set_theme(style="whitegrid", font_scale=1.1)

@st.cache_data
def cargar_datos(ruta_archivo):
    """Carga el dataset y calcula métricas derivadas con caché."""
    if not os.path.exists(ruta_archivo):
        st.error(f"Archivo no encontrado: {ruta_archivo}")
        st.info(f"Directorio actual: {os.getcwd()}")
        st.info(f"Contenido del directorio: {os.listdir()}")
        return None
    try:
        df = pd.read_excel(ruta_archivo)
        
        # Verificar si las columnas existen
        required_columns = ['fecha_registro', 'planta', 'DBO_entrada_mg_L', 'DBO_salida_mg_L', 
                            'caudal_entrada_m3_d', 'energia_aeracion_kWh', 'cumplimiento_norma']
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            st.error(f"Columnas faltantes en el dataset: {missing_columns}")
            return None
            
        # Convertir fecha
        df['fecha_registro'] = pd.to_datetime(df['fecha_registro'], errors='coerce')
        
        # Calcular eficiencia de remoción de DBO (%)
        df['eficiencia_dbo_pct'] = ((df['DBO_entrada_mg_L'] - df['DBO_salida_mg_L']) / 
                                     df['DBO_entrada_mg_L'] * 100)
        df['eficiencia_dbo_pct'] = df['eficiencia_dbo_pct'].clip(0, 100)
        
        # Eliminar duplicados
        df = df.drop_duplicates()
        
        # Ordenar por fecha
        df = df.sort_values('fecha_registro').reset_index(drop=True)
        
        # Mapeo de cumplimiento
        df['cumplimiento_texto'] = df['cumplimiento_norma'].map({1: 'Cumple', 0: 'No Cumple'})
        
        return df
    except Exception as e:
        st.error(f"Error al cargar datos: {e}")
        return None

def plot_linea_tendencia(df, variable='DBO_salida_mg_L'):
    fig = px.line(df, x="fecha_registro", y=variable, color="planta",
                  markers=True, title=f"Tendencia Temporal: {variable}",
                  labels={"fecha_registro": "Fecha"},
                  color_discrete_sequence=px.colors.qualitative.Set1)
    fig.update_layout(height=400, hovermode='x unified')
    return fig

def plot_barras_comparacion(df, variable='eficiencia_dbo_pct'):
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=df, x="planta", y=variable, ax=ax, palette="viridis", errorbar=('ci', 95), capsize=0.1)
    ax.set_title(f"{variable} Promedio por Planta (IC 95%)", fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    return fig

def plot_histograma_distribucion(df, variable='DBO_salida_mg_L'):
    fig = px.histogram(df, x=variable, color="planta", nbins=30,
                       title=f"Distribución: {variable}", marginal="box",
                       barmode="overlay", opacity=0.7)
    fig.update_layout(height=400)
    return fig

def plot_scatter_relacion(df, x_var='caudal_entrada_m3_d', y_var='energia_aeracion_kWh'):
    fig = px.scatter(df, x=x_var, y=y_var, color="planta",
                     size="DBO_entrada_mg_L", hover_data=["fecha_registro", "eficiencia_dbo_pct"],
                     title=f"{x_var} vs {y_var}",
                     color_discrete_sequence=px.colors.qualitative.Dark2)
    fig.update_layout(height=400)
    return fig

def plot_heatmap_correlacion(df):
    cols_numericas = df.select_dtypes(include=[np.number]).columns.tolist()
    cols_numericas = [c for c in cols_numericas if c not in ['cumplimiento_norma']]
    
    fig, ax = plt.subplots(figsize=(12, 10))
    correlacion = df[cols_numericas].corr()
    sns.heatmap(correlacion, annot=True, cmap="coolwarm", fmt=".2f", linewidths=0.5, ax=ax)
    ax.set_title("Matriz de Correlación entre Variables Operativas", fontsize=14, fontweight='bold')
    plt.tight_layout()
    return fig

def plot_cumplimiento_normativo(df):
    cumplimiento_counts = df['cumplimiento_texto'].value_counts()
    colors = {'Cumple': '#2ecc71', 'No Cumple': '#e74c3c'}
    fig = px.pie(values=cumplimiento_counts.values, names=cumplimiento_counts.index,
                 title="Estado de Cumplimiento Normativo",
                 color_discrete_map=colors, hole=0.4)
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig

def main():
    st.set_page_config(page_title="Dashboard AquaLimpia", page_icon="", layout="wide")
    st.title("Dashboard Exploratorio AquaLimpia")
    st.markdown("---")

    # Corrección de ruta: Buscar en la carpeta 'data'
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ruta_dataset = os.path.join(base_dir, "data", "dataset_set_A_aguas_residuales.xlsx")
    
    # Para depuración: Mostrar la ruta que está buscando
    #st.write(f"Buscando archivo en: {ruta_dataset}")
   # st.write(f"¿Existe el archivo? {os.path.exists(ruta_dataset)}")
    
    df = cargar_datos(ruta_dataset)
    if df is None:
        st.stop()

    # Sidebar Filtros
    st.sidebar.header("Filtros de Análisis")
    plantas_disponibles = df["planta"].unique().tolist()
    plantas_seleccionadas = st.sidebar.multiselect("Seleccionar Planta(s):", 
                                                    options=plantas_disponibles, 
                                                    default=plantas_disponibles)
    
    fecha_min = df["fecha_registro"].min()
    fecha_max = df["fecha_registro"].max()
    fecha_inicio, fecha_fin = st.sidebar.date_input("Rango de Fechas:", 
                                                     value=(fecha_min, fecha_max), 
                                                     min_value=fecha_min, 
                                                     max_value=fecha_max)

    mask = (df["planta"].isin(plantas_seleccionadas)) & \
           (df["fecha_registro"] >= pd.Timestamp(fecha_inicio)) & \
           (df["fecha_registro"] <= pd.Timestamp(fecha_fin))
    df_filtrado = df.loc[mask].copy()

    if df_filtrado.empty:
        st.warning("No hay datos disponibles para los filtros seleccionados.")
        st.stop()

    # KPIs
    st.subheader("Indicadores Clave de Desempeño (KPIs)")
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.metric("Total Registros", f"{len(df_filtrado):,}")
    with kpi2:
        eff = df_filtrado['eficiencia_dbo_pct'].mean()
        st.metric("Eficiencia Promedio", f"{eff:.1f}%")
    with kpi3:
        tasa = (df_filtrado['cumplimiento_norma'] == 1).mean() * 100
        st.metric("Tasa de Cumplimiento", f"{tasa:.1f}%")
    with kpi4:
        dbo = df_filtrado['DBO_salida_mg_L'].mean()
        st.metric("DBO Salida Promedio", f"{dbo:.1f} mg/L")

    st.markdown("---")
    
    # Gráficos Fila 1
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(plot_linea_tendencia(df_filtrado, 'DBO_salida_mg_L'), use_container_width=True)
    with col2:
        fig_bar = plot_barras_comparacion(df_filtrado, 'eficiencia_dbo_pct')
        st.pyplot(fig_bar)
        plt.close(fig_bar)

    # Gráficos Fila 2
    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(plot_histograma_distribucion(df_filtrado, 'DBO_salida_mg_L'), use_container_width=True)
    with col4:
        st.plotly_chart(plot_cumplimiento_normativo(df_filtrado), use_container_width=True)

    st.markdown("---")
    st.subheader("Relaciones Operativas")
    st.plotly_chart(plot_scatter_relacion(df_filtrado, 'caudal_entrada_m3_d', 'energia_aeracion_kWh'), 
                    use_container_width=True)

    st.subheader("Análisis de Correlaciones")
    fig_heat = plot_heatmap_correlacion(df_filtrado)
    st.pyplot(fig_heat)
    plt.close(fig_heat)

if __name__ == "__main__":
    main()