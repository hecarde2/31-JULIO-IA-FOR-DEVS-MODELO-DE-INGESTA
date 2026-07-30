import streamlit as st
import requests

# Configuración de la página
st.set_page_config(
    page_title="HU-012 | LLM Ingestion & Token Optimization",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000"

# --- ESTILOS CSS PERSONALIZADOS (Diseño Moderno & Atractivo) ---
st.markdown("""
<style>
    /* Estilo del Hero Header */
    .hero-container {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #312e81 100%);
        padding: 2.2rem 2rem;
        border-radius: 16px;
        color: #ffffff;
        box-shadow: 0 10px 25px -5px rgba(49, 46, 129, 0.4);
        margin-bottom: 2rem;
        border: 1px solid rgba(99, 102, 241, 0.2);
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0 0 0.5rem 0;
        background: linear-gradient(90deg, #ffffff, #c7d2fe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-subtitle {
        font-size: 1.05rem;
        color: #a5b4fc;
        margin: 0;
        font-weight: 400;
    }

    /* Pestañas personalizadas */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 48px;
        background-color: #1e293b;
        border-radius: 10px;
        color: #94a3b8;
        font-weight: 600;
        border: 1px solid #334155;
        padding: 0px 24px;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #4338ca, #6366f1) !important;
        color: #ffffff !important;
        border-color: #818cf8 !important;
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
    }

    /* Ajuste de métricas */
    [data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- ENCABEZADO DE LA APLICACIÓN ---
st.markdown("""
<div class="hero-container">
    <div class="hero-title">⚡ LLM Ingestion & Token Cost Optimizer</div>
    <div class="hero-subtitle">HU-012: Ingesta flexible por rutas en disco, pipeline de reducción de tokens con <code>o200k_base</code> y proyección económica.</div>
</div>
""", unsafe_allow_html=True)

# --- BARRA LATERAL DE CONFIGURACIÓN ---
st.sidebar.title("⚙️ Panel de Control")
st.sidebar.markdown("Configure los parámetros globales de procesamiento para la API:")

optent_tokens = st.sidebar.toggle(
    "🚀 Activar Optimización (Traducción)", 
    value=True,
    help="Si está activo, traduce el texto a inglés antes del envío para reducir el conteo de tokens en el tokenizer o200k_base."
)

text_column = st.sidebar.text_input(
    "📊 Columna objetivo de texto", 
    value="mensaje_texto",
    help="Nombre exacto de la columna en el archivo Excel que contiene las reseñas o mensajes."
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🌐 Estado del Backend")
st.sidebar.caption("API Server: `http://127.0.0.1:8000`")

# --- PESTAÑAS PRINCIPALES ---
tab_ingest, tab_single = st.tabs([
    "📁 Ingesta por Ruta Local", 
    "🧪 Analizador Individual de Reseña"
])

# ==========================================
# PESTAÑA 1: INGESTA POR RUTA LOCAL
# ==========================================
with tab_ingest:
    st.subheader("📁 Ingesta y Análisis Económico por Ruta")
    st.caption("Especifica la ubicación en disco de tu archivo `.xlsx` o la carpeta que contiene múltiples archivos.")

    col_mode, col_path = st.columns([1, 2])
    
    with col_mode:
        mode = st.radio(
            "Selecciona el modo de lectura:",
            ["Modo A (Archivo Único)", "Modo B (Carpeta por Lote)"],
            help="Modo A procesa un solo Excel. Modo B lee todos los Excel en una carpeta."
        )

    with col_path:
        if mode == "Modo A (Archivo Único)":
            path_input = st.text_input("Ruta local del archivo Excel (.xlsx)", value="citas_medicas_solicitudes.xlsx")
            params = {"file_path": path_input, "text_column": text_column, "optent_tokens": optent_tokens}
        else:
            path_input = st.text_input("Ruta local de la carpeta con archivos Excel", value="./mis_excels")
            params = {"folder_path": path_input, "text_column": text_column, "optent_tokens": optent_tokens}

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("🚀 Ejecutar Pipeline de Ingesta", type="primary", use_container_width=True):
        with st.spinner("Leyendo datos en disco y calculando métricas financieras..."):
            try:
                res = requests.get(f"{API_URL}/api/ingest", params=params)
                
                if res.status_code == 200:
                    data = res.json()
                    cost = data["cost_analysis"]

                    st.success(f"¡Procesamiento completado! Se analizaron exitosamente **{data['total_reviews_processed']}** reseñas.")

                    st.markdown("---")
                    st.subheader("💡 Impacto Económico Proyectado (10,000 reseñas/día)")

                    # Métrica destacada en 3 columnas
                    c1, c2, c3 = st.columns(3)

                    c1.metric(
                        label="🔴 Costo Directo (Español)",
                        value=f"${cost['original_cost_usd']} USD / día",
                        delta=f"{cost['original_total_tokens']:,} tokens",
                        delta_color="inverse"
                    )
                    c2.metric(
                        label="🟢 Costo Optimizado (Inglés)",
                        value=f"${cost['optimized_cost_usd']} USD / día",
                        delta=f"{cost['optimized_total_tokens']:,} tokens"
                    )
                    c3.metric(
                        label="💎 Ahorro Est. Diario",
                        value=f"${cost['savings_usd']} USD / día",
                        delta=f"{(cost['savings_usd'] / cost['original_cost_usd'] * 100):.1f}% de ahorro"
                    )

                    st.markdown("---")
                    st.subheader("🔍 Muestra del JSON Extraído por el LLM")
                    st.json(data["sample_results"])

                else:
                    st.error(f"⚠️ Error {res.status_code} desde la API: {res.json().get('detail')}")

            except Exception as e:
                st.error(f"❌ Error de conexión con la API en {API_URL}. ¿Uvicorn está activo? Detalle: {e}")

# ==========================================
# PESTAÑA 2: ANALIZADOR INDIVIDUAL
# ==========================================
with tab_single:
    st.subheader("🧪 Extracción & Muestreo de Texto Individual")
    st.caption("Prueba cómo el pipeline procesa una reseña específica en tiempo real.")

    user_text = st.text_area(
        "Ingresa la reseña o comentario:",
        value="Deseo solicitar la reprogramación de mi cita médica asignada con el cardiólogo por motivos personales.",
        height=100
    )

    if st.button("🔍 Analizar Reseña Individual", type="primary"):
        with st.spinner("Procesando con la API..."):
            try:
                response = requests.post(
                    f"{API_URL}/api/analyze",
                    params={"optent_tokens": optent_tokens},
                    json={"text": user_text}
                )
                if response.status_code == 200:
                    result = response.json()
                    
                    c1, c2 = st.columns(2)

                    with c1:
                        st.markdown("#### 📝 Análisis de Tokens")
                        st.info(f"**Tokens Texto Original:** {result['original_tokens']}")
                        if result.get('translated_text'):
                            st.markdown("**Traducción al Inglés:**")
                            st.success(result['translated_text'])

                    with c2:
                        st.markdown("#### ⚙️ Resultado Estructurado")
                        if result.get('optimized_tokens'):
                            st.info(f"**Tokens Optimizados:** {result['optimized_tokens']}")
                        
                        st.markdown("**JSON Extraído:**")
                        st.json(result['extracted_data'])
                else:
                    st.error("Error al procesar el texto en el servidor.")
            except Exception as e:
                st.error(f"Error de conexión: {e}")