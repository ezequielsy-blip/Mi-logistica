import streamlit as st
import sqlite3
import pandas as pd

# Configuración de la página (Modo Oscuro por defecto)
st.set_page_config(page_title="WMS Móvil", layout="centered")

st.markdown("""
    <style>
    .stButton>button { width: 100%; height: 60px; font-size: 20px; font-weight: bold; }
    .stMetric { background-color: #262730; padding: 15px; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

st.title("📦 Picking Móvil")

# Conexión a la base (Aquí usaríamos la ruta de tu Drive)
# Para probar ahora, creamos una conexión local
conn = sqlite3.connect('inventario_wms.db', check_same_thread=False)

# 1. Buscador de Producto
busqueda = st.text_input("🔍 Buscar Producto por Nombre o Código")

if busqueda:
    query = f"SELECT cod_int, nombre FROM maestra WHERE nombre LIKE '%{busqueda}%' OR cod_int LIKE '%{busqueda}%' LIMIT 5"
    df_res = pd.read_sql(query, conn)
    
    if not df_res.empty:
        seleccion = st.selectbox("Seleccione el producto:", df_res['nombre'].tolist())
        cod_seleccionado = df_res[df_res['nombre'] == seleccion]['cod_int'].values[0]
        
        # 2. Ver Stock Disponible
        st.subheader("Lotes Disponibles")
        query_stock = f"SELECT rowid, cantidad, ubicacion, fecha FROM inventario WHERE cod_int = '{cod_seleccionado}' AND cantidad > 0 ORDER BY fecha ASC"
        df_stock = pd.read_sql(query_stock, conn)
        
        if not df_stock.empty:
            for index, row in df_stock.iterrows():
                with st.container():
                    col1, col2 = st.columns([2, 1])
                    col1.metric("Ubicación", row['ubicacion'], f"Vence: {row['fecha']}")
                    col1.write(f"Stock: {row['cantidad']} unidades")
                    
                    if col2.button(f"DESCONTAR", key=row['rowid']):
                        # Aquí pedimos la cantidad a descontar
                        cant = st.number_input(f"¿Cuántos sacaste de {row['ubicacion']}?", min_value=1.0, max_value=float(row['cantidad']), step=1.0)
                        if st.button("CONFIRMAR SALIDA"):
                            cursor = conn.cursor()
                            cursor.execute("UPDATE inventario SET cantidad = cantidad - ? WHERE rowid = ?", (cant, row['rowid']))
                            conn.commit()
                            st.success("¡Stock actualizado!")
                            st.rerun()
        else:
            st.warning("Sin stock disponible.")
