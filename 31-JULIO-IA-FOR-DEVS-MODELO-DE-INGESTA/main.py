import os
from pathlib import Path
from typing import List, Optional, Union
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
import pandas as pd
import tiktoken
from deep_translator import GoogleTranslator

app = FastAPI(
    title="Pipeline de Ingesta y Optimización de Tokens",
    version="1.0.0",
    description="API para procesar reseñas en Excel, optimizar tokens vía traducción y extraer errores técnicos."
)

# Inicializar tokenizador tiktoken con codificación o200k_base
TOKENIZER = tiktoken.get_encoding("o200k_base")
PRICE_PER_MILLION_TOKENS = 2.50

# --- Modelos Pydantic ---
class AnalysisRequest(BaseModel):
    text: str

class AnalysisResponse(BaseModel):
    original_text: str
    translated_text: Optional[str] = None
    original_tokens: int
    optimized_tokens: Optional[int] = None
    extracted_data: dict

class CostComparison(BaseModel):
    daily_reviews: int
    original_total_tokens: int
    optimized_total_tokens: int
    original_cost_usd: float
    optimized_cost_usd: float
    savings_usd: float

class IngestResponse(BaseModel):
    total_reviews_processed: int
    cost_analysis: CostComparison
    sample_results: List[dict]


# --- Funciones Auxiliares ---
def count_tokens(text: str) -> int:
    if not text:
        return 0
    return len(TOKENIZER.encode(text))

def mock_llm_extract(text: str) -> dict:
    """
    Simula la extracción estructurada del problema técnico con un LLM.
    """
    text_lower = text.lower()
    if "foto" in text_lower or "photo" in text_lower or "profile" in text_lower or "galería" in text_lower:
        return {"error_type": "crash", "component": "profile_picture_upload"}
    elif "cita" in text_lower or "appointment" in text_lower:
        return {"error_type": "scheduling_issue", "component": "appointment_booking"}
    else:
        return {"error_type": "general_error", "component": "unknown"}


# --- Endpoints ---

@app.post("/api/analyze", response_model=AnalysisResponse)
def analyze_review(request: AnalysisRequest, optent_tokens: bool = False):
    """
    Procesa una reseña individual. Traduce a inglés si optent_tokens es True.
    """
    text = request.text
    if not text.strip():
        raise HTTPException(status_code=400, detail="El texto de la reseña no puede estar vacío.")

    orig_tokens = count_tokens(text)
    translated_text = None
    opt_tokens = None

    if optent_tokens:
        # Traducción a inglés para optimización de tokens
        translated_text = GoogleTranslator(source='auto', target='en').translate(text)
        opt_tokens = count_tokens(translated_text)
        extracted = mock_llm_extract(translated_text)
    else:
        extracted = mock_llm_extract(text)

    return AnalysisResponse(
        original_text=text,
        translated_text=translated_text,
        original_tokens=orig_tokens,
        optimized_tokens=opt_tokens,
        extracted_data=extracted
    )


@app.get("/api/ingest", response_model=IngestResponse)
def ingest_excel(
    file_path: Optional[str] = Query(None, description="Ruta a un archivo .xlsx individual (Modo A)"),
    folder_path: Optional[str] = Query(None, description="Ruta a una carpeta con archivos .xlsx (Modo B)"),
    text_column: str = Query("mensaje_texto", description="Nombre de la columna con las reseñas"),
    optent_tokens: bool = Query(False, description="Activa la optimización previa de tokens vía traducción")
):
    """
    Modo A: Carga un archivo individual.
    Modo B: Consolida todos los archivos .xlsx de una carpeta.
    """
    files_to_process = []

    # Validación de entradas
    if file_path and folder_path:
        raise HTTPException(status_code=400, detail="Proporcione únicamente file_path O folder_path, no ambos.")
    if not file_path and not folder_path:
        raise HTTPException(status_code=400, detail="Debe especificar file_path (Modo A) o folder_path (Modo B).")

    # Modo A: Archivo único
    if file_path:
        p = Path(file_path)
        if not p.exists() or p.suffix != ".xlsx":
            raise HTTPException(status_code=404, detail="El archivo especificado no existe o no es un .xlsx.")
        files_to_process.append(p)

    # Modo B: Carpeta / Lote
    if folder_path:
        folder = Path(folder_path)
        if not folder.exists() or not folder.is_dir():
            raise HTTPException(status_code=404, detail="La carpeta especificada no existe.")
        files_to_process = list(folder.glob("*.xlsx"))
        if not files_to_process:
            raise HTTPException(status_code=404, detail="No se encontraron archivos .xlsx en la carpeta.")

    # Carga y consolidación con Pandas
    dfs = []
    for f in files_to_process:
        try:
            df_temp = pd.read_excel(f)
            if text_column not in df_temp.columns:
                continue  # Validar presencia de la columna
            dfs.append(df_temp[[text_column]])
        except Exception as e:
            continue

    if not dfs:
        raise HTTPException(status_code=400, detail=f"No se pudo extraer la columna '{text_column}' de los archivos.")

    df_total = pd.concat(dfs, ignore_index=True)
    # Limpieza de nulos y vacíos
    df_total = df_total.dropna(subset=[text_column])
    df_total = df_total[df_total[text_column].astype(str).str.strip() != ""]

    reviews = df_total[text_column].astype(str).tolist()

    # Cálculo de métricas y estimación económica para 10,000 reseñas/día
    sample_size = min(len(reviews), 50)  # Muestra para promedio
    sample_reviews = reviews[:sample_size]

    orig_tokens_sum = sum(count_tokens(r) for r in sample_reviews)
    avg_orig_tokens = orig_tokens_sum / sample_size

    # Estimación en inglés (traducción de la muestra)
    opt_tokens_sum = sum(
        count_tokens(GoogleTranslator(source='auto', target='en').translate(r)) 
        for r in sample_reviews
    )
    avg_opt_tokens = opt_tokens_sum / sample_size

    DAILY_VOLUME = 10000
    daily_orig_tokens = int(avg_orig_tokens * DAILY_VOLUME)
    daily_opt_tokens = int(avg_opt_tokens * DAILY_VOLUME)

    cost_orig = (daily_orig_tokens / 1_000_000) * PRICE_PER_MILLION_TOKENS
    cost_opt = (daily_opt_tokens / 1_000_000) * PRICE_PER_MILLION_TOKENS
    savings = cost_orig - cost_opt

    # Procesamiento de muestra rápida para la respuesta
    sample_results = []
    for r in sample_reviews[:3]:
        res = analyze_review(AnalysisRequest(text=r), optent_tokens=optent_tokens)
        sample_results.append(res.dict())

    return IngestResponse(
        total_reviews_processed=len(reviews),
        cost_analysis=CostComparison(
            daily_reviews=DAILY_VOLUME,
            original_total_tokens=daily_orig_tokens,
            optimized_total_tokens=daily_opt_tokens,
            original_cost_usd=round(cost_orig, 4),
            optimized_cost_usd=round(cost_opt, 4),
            savings_usd=round(savings, 4)
        ),
        sample_results=sample_results
    )