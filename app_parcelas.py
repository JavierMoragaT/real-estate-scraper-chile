import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Configuración de la página
st.set_page_config(page_title="Monitor Eden Zero", layout="wide")

st.title("🌲 Monitor de Precios: Proyecto Eden Zero")
st.markdown("### Inteligencia de Mercado para Parcelas en Los Ríos")

# 2. Cargar los datos (Usamos el archivo limpio que generaste)
@st.cache_data # Esto hace que no recargue el archivo a cada rato
def cargar_datos():
    try:
        # Asegúrate de que el nombre del archivo sea el mismo que generó tu limpiador
        return pd.read_csv("parcelas_limpias_final.csv")
    except:
        return pd.DataFrame()

df = cargar_datos()

if not df.empty:
    # 3. Sidebar (Barra lateral) con Filtros
    st.sidebar.header("🔍 Filtros")
    
    # Filtro de Precio
    max_price = int(df['Precio_Millones'].max())
    min_price = int(df['Precio_Millones'].min())
    
    precio_limite = st.sidebar.slider(
        "Precio Máximo (Millones)", 
        min_value=min_price, 
        max_value=max_price, 
        value=40 # Valor por defecto
    )
    
    # Aplicar filtro
    df_filtrado = df[df['Precio_Millones'] <= precio_limite]
    
    # 4. Métricas Clave (KPIs)
    col1, col2, col3 = st.columns(3)
    col1.metric("Parcelas Encontradas", len(df_filtrado))
    col2.metric("Precio Más Bajo", f"${df_filtrado['Precio_Millones'].min()} M")
    col3.metric("Promedio en Selección", f"${round(df_filtrado['Precio_Millones'].mean(), 1)} M")
    
    # 5. Gráfico Interactivo
    fig = px.scatter(
        df_filtrado, 
        x="Precio_Millones", 
        y="Titulo", 
        size="Precio_Millones",
        color="Precio_Millones",
        hover_data=["Ubicacion"],
        title="Distribución de Precios (Más barato a la izquierda)",
        color_continuous_scale="RdYlGn_r" # Rojo (caro) a Verde (barato)
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # 6. Tabla de Datos
    st.subheader("📋 Listado Detallado")
    # Mostramos la tabla pero hacemos los links clicables
    st.dataframe(
        df_filtrado[['Titulo', 'Precio_Millones', 'Ubicacion', 'Link']],
        column_config={
            "Link": st.column_config.LinkColumn("Ver en Portal")
        },
        hide_index=True
    )

else:
    st.error("⚠️ No se encontró el archivo 'parcelas_limpias_final.csv'. Ejecuta primero el limpiador.")