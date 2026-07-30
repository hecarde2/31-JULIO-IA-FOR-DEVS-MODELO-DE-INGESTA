import io
import pandas as pd
import requests
import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="HU-012 | Dashboard de Ingesta & LLM",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = "http://127.0.0.1:8000"

# --- CSS PERSONALIZADO (Tipografía Grande & UI Premium) ---
st.markdown(
    """
<style>
    /* Estilo Global y Fuentes Grandes */
    html, body, [class*="css"] {
        font-size: 18px !important;
    }

    /* Fondo principal con gradiente elegante */
    .stApp {
        background: radial-gradient(circle at top left, #1e1b4b, #0f172a 60%);
        color: #f8fafc;
    }

    /* Header Principal */
    .hero-card {
        background: linear-gradient(135deg, rgba(67, 56, 202, 0.4) 0%, rgba(30, 27, 75, 0.6) 100%);
        backdrop-filter: blur(10px);
        border: 2px solid #6366f1;
        border-radius: 20px;
        padding: 2.5rem 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.4);
    }
    .hero-title {
        font-size: 2.8rem !important;
        font-weight: 900;
        margin-bottom: 0.8rem;
        background: linear-gradient(90deg, #ffffff, #a5b4fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-subtitle {
        font-size: 1.25rem !important;
        color: #c7d2fe;
        line-height: 1.5;
    }

    /* Pestañas Gigantes y Estilizadas */
    .stTabs [data-baseweb="tab-list"] {
        gap: 16px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 60px;
        background-color: rgba(30, 41, 59, 0.8);
        border-radius: 12px;
        color: #94a3b8;
        font-size: 1.2rem !important;
        font-weight: 700;
        border: 1px solid #334155;
        padding: 0px 32px;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #4338ca, #6366f1) !important;
        color: #ffffff !important;
        border-color: #818cf8 !important;
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
    }

    /* Tarjetas de Contenido / Glassmorphism */
    .content-box {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.8rem;
        margin-bottom: 1.5rem;
    }

    /* Aumentar tamaño de Labels y Entradas de texto */
    .stTextInput > label, .stTextArea > label, .stSelectbox > label {
        font-size: 1.2rem !important;
        font-weight: 700 !important;
        color: #e2e8f0 !important;
    }

    /* Títulos de Métricas en grande */
    [data-testid="stMetricValue"] {
        font-size: 2.3rem !important;
        font-weight: 800 !important;
    }
    [data-testid="stMetricLabel"] {
        font-size: 1.15rem !important;
        font-weight: 600 !important;
    }

    /* Botón Principal */
    div.stButton > button:first-child {
        font-size: 1.25rem !important;
        font-weight: 800 !important;
        padding: 0.8rem 2rem !important;
        border-radius: 12px !important;
        background: linear-gradient(90deg, #4f46e5, #7c3aed) !important;
        border: none !important;
        box-shadow: 0 8px 20px rgba(124, 58, 237, 0.3) !important;
        color: white !important;
    }
    div.stButton > button:first-child:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 25px rgba(124, 58, 237, 0.5) !important;
    }
</style>
""",
    unsafe_allow_html=True,
)


# --- FUNCIÓN AUXILIAR PARA GENERAR EXCEL EN MEMORIA ---
def convert_df_to_excel(df: pd.DataFrame) -> bytes:
  output = io.BytesIO()
  with pd.ExcelWriter(output, engine="openpyxl") as writer:
    df.to_excel(writer, index=False, sheet_name="Resultados_LLM")
  return output.getvalue()


# --- HERO BANNER ---
st.markdown(
    """
<div class="hero-card">
    <div class="hero-title">⚡ Ingesta & Optimización Económica de LLM</div>
    <div class="hero-subtitle">
        Pipeline de la <b>HU-012</b>: Procesa tu archivo Excel de solicitudes, optimiza los tokens enviando en inglés a <code>o200k_base</code> y visualiza el ahorro proyectado en dólares.
    </div>
</div>
""",
    unsafe_allow_html=True,
)

# --- PANEL DE CONTROL SIDEBAR ---
st.sidebar.markdown("## ⚙️ Configuración Global")
st.sidebar.markdown("Ajusta los parámetros para la API:")

optent_tokens = st.sidebar.toggle(
    "🚀 Optimizar Tokens (Traducción previa)",
    value=True,
    help=(
        "Al estar activo, traduce las reseñas a inglés antes de tokenizar para"
        " reducir costos en modelos de lenguaje."
    ),
)

text_column = st.sidebar.text_input(
    "📊 Nombre de la Columna objetivo",
    value="mensaje_texto",
    help=(
        "Nombre exacto de la columna en el archivo Excel que contiene el texto"
        " de la solicitud."
    ),
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🌐 Servidor Backend")
st.sidebar.info("🔗 **FastAPI URL:** `http://127.0.0.1:8000`")

# --- PESTAÑAS PRINCIPALES ---
tab_ingest, tab_single = st.tabs(
    ["📂 Ingesta de Archivo Excel", "🧪 Probar Texto Individual"]
)

# ==========================================
# PESTAÑA 1: INGESTA POR RUTA DE ARCHIVO EXCEL
# ==========================================
with tab_ingest:
  st.markdown(
      """
    <div class="content-box">
        <h3 style="margin-top:0; font-size:1.6rem; color:#a5b4fc;">📄 Procesar Archivo Excel Local</h3>
        <p style="color:#cbd5e1; font-size:1.1rem;">
            Ingresa la ruta local donde se encuentra guardado tu archivo <code>.xlsx</code> para analizar todas las filas y calcular el impacto financiero.
        </p>
    </div>
    """,
      unsafe_allow_html=True,
  )

  file_path = st.text_input(
      "Ruta del archivo Excel (.xlsx):", value="citas_medicas_solicitudes.xlsx"
  )

  st.markdown("<br>", unsafe_allow_html=True)

  if st.button(
      "🚀 Ejecutar Análisis Económico", type="primary", use_container_width=True
  ):
    with st.spinner(
        "Leyendo archivo Excel y procesando métricas con FastAPI..."
    ):
      try:
        params = {
            "file_path": file_path,
            "text_column": text_column,
            "optent_tokens": optent_tokens,
        }

        res = requests.get(f"{API_URL}/api/ingest", params=params)

        if res.status_code == 200:
          data = res.json()
          cost = data["cost_analysis"]

          st.success(
              "¡Análisis Exitoso! Se procesaron correctamente"
              f" **{data['total_reviews_processed']}** filas del archivo."
          )

          st.markdown("---")
          st.markdown(
              "### 💡 Impacto Financiero Proyectado (a 10,000 reseñas/día)"
          )

          # Métricas en tarjetas
          c1, c2, c3 = st.columns(3)

          c1.metric(
              label="🔴 Costo Directo (Español)",
              value=f"${cost['original_cost_usd']} USD/día",
              delta=f"{cost['original_total_tokens']:,} tokens",
              delta_color="inverse",
          )
          c2.metric(
              label="🟢 Costo Optimizado (Inglés)",
              value=f"${cost['optimized_cost_usd']} USD/día",
              delta=f"{cost['optimized_total_tokens']:,} tokens",
          )
          c3.metric(
              label="💎 Ahorro Diario Estimado",
              value=f"${cost['savings_usd']} USD/día",
              delta=(
                  f"{(cost['savings_usd'] / cost['original_cost_usd'] * 100):.1f}%"
                  " de reducción"
              ),
          )

          st.markdown("---")
          st.markdown("### 📊 Extracción Estructurada de Datos (Tabla)")

          # CONVERSIÓN DE RESULTADOS A DATAFRAME DE PANDAS
          sample_results = data.get("sample_results", [])
          if sample_results:
            # Normalizar diccionarios (desanida objetos JSON si están anidados)
            df_results = pd.json_normalize(sample_results)

            # 1. MOSTRAR TABLA INTERACTIVA
            st.dataframe(
                df_results,
                use_container_width=True,
                hide_index=True,
                height=350,
            )

            # 2. BOTÓN DE DESCARGA EN FORMATO EXCEL
            excel_bytes = convert_df_to_excel(df_results)
            st.download_button(
                label="📥 Descargar Resultados en Excel (.xlsx)",
                data=excel_bytes,
                file_name="resultados_procesados_llm.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
          else:
            st.warning(
                "No se obtuvieron registros procesados en la muestra de"
                " resultados."
            )

        else:
          st.error(
              f"⚠️ Error {res.status_code} desde la API:"
              f" {res.json().get('detail')}"
          )

      except Exception as e:
        st.error(
            f"❌ No se pudo conectar con la API en {API_URL}. Revisa que uvicorn"
            f" esté corriendo. Detalle: {e}"
        )

# ==========================================
# PESTAÑA 2: ANALIZADOR INDIVIDUAL
# ==========================================
with tab_single:
  st.markdown(
      """
    <div class="content-box">
        <h3 style="margin-top:0; font-size:1.6rem; color:#a5b4fc;">🧪 Prueba de Texto en Tiempo Real</h3>
        <p style="color:#cbd5e1; font-size:1.1rem;">
            Escribe cualquier mensaje o reseña para verificar cómo el pipeline realiza la traducción y la extracción JSON en directo.
        </p>
    </div>
    """,
      unsafe_allow_html=True,
  )

  user_text = st.text_area(
      "Ingresa la reseña a analizar:",
      value=(
          "Deseo solicitar la reprogramación de mi cita médica con el"
          " cardiólogo por inconvenientes personales."
      ),
      height=130,
  )

  if st.button("🔍 Analizar Texto Individual", type="primary"):
    with st.spinner("Procesando consulta con la API..."):
      try:
        response = requests.post(
            f"{API_URL}/api/analyze",
            params={"optent_tokens": optent_tokens},
            json={"text": user_text},
        )

        if response.status_code == 200:
          result = response.json()
          c1, c2 = st.columns(2)

          with c1:
            st.markdown("#### 📝 Recuento de Tokens")
            st.info(f"🔢 **Tokens en Español:** {result['original_tokens']}")
            if result.get("translated_text"):
              st.markdown("#### 🌐 Traducción Generada")
              st.success(result["translated_text"])

          with c2:
            st.markdown("#### ⚙️ Optimización & Extracción")
            if result.get("optimized_tokens"):
              st.info(
                  f"🔢 **Tokens en Inglés:** {result['optimized_tokens']}"
              )

            st.markdown("#### 📊 Resultado de Extracción")
            extracted_data = result.get("extracted_data", {})
            if isinstance(extracted_data, dict):
              # Convertir respuesta individual en un DataFrame de 1 fila
              df_single = pd.json_normalize(extracted_data)
              st.dataframe(df_single, use_container_width=True, hide_index=True)
            else:
              st.write(extracted_data)
        else:
          st.error("Error al procesar el texto en la API.")

      except Exception as e:
        st.error(f"Error de conexión: {e}")