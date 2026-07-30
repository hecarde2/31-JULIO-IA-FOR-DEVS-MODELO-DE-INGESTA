# 31-JULIO-IA-FOR-DEVS — Modelo de Ingesta y Optimización de Tokens

Proyecto que provee un pipeline para ingestar textos desde archivos Excel, analizar el consumo de tokens con la codificación `o200k_base`, proponer una optimización mediante traducción previa a inglés y estimar el ahorro económico asociado. Incluye una API (FastAPI) y una interfaz local (Streamlit) para operar y visualizar resultados.

## Resumen rápido
- Backend: FastAPI (endpoints `/api/analyze` y `/api/ingest`).
- Frontend: Streamlit (`app_ui.py`) que consume la API localmente.
- Objetivo: medir tokens originales vs tokens optimizados (traducción a inglés) y calcular costos proyectados.

---

## Stack
- Language(s): Python 3.10+
- Frameworks / runtime: FastAPI (backend) + Streamlit (frontend)
- Librerías clave: pandas, tiktoken, deep_translator, streamlit, uvicorn

## Estructura del proyecto

```
2-31-JULIO-IA-FOR-DEVS-MODELO-DE-INGESTA/
  app_ui.py                       # Interfaz Streamlit (dashboard)
  main.py                         # API FastAPI: /api/analyze y /api/ingest
  generate_citas.py               # Script para generar dataset de ejemplo (.xlsx)
  citas_medicas_solicitudes.xlsx  # Dataset de ejemplo (muestra)
  README.md                       # (este archivo)
  __pycache__/                    # caché de Python (omitible)
```

Cómo encaja:
- `main.py` contiene la lógica de tokenización (tiktoken), traducción (deep_translator) y cálculo de costos (constante PRICE_PER_MILLION_TOKENS). `mock_llm_extract` simula la extracción estructurada.
- `app_ui.py` ofrece un dashboard que llama a la API (`http://127.0.0.1:8000`) y muestra métricas y resultados.
- `generate_citas.py` crea un `.xlsx` de ejemplo con la columna `mensaje_texto` y otros campos.

---

## Requisitos
- Python 3.10+
- pip
- (Recomendado) virtualenv / venv

Instala dependencias (o usa `requirements.txt` incluido):

```bash
python3 -m venv .venv
source .venv/bin/activate    # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## Ejecutar localmente (modo rápido)
Desde la carpeta `2-31-JULIO-IA-FOR-DEVS-MODELO-DE-INGESTA`:

1) Levantar el backend (FastAPI):

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Verificar:
- API: http://127.0.0.1:8000
- Documentación interactiva (Swagger): http://127.0.0.1:8000/docs

2) En otra terminal iniciar el frontend (Streamlit):

```bash
streamlit run app_ui.py
```

Accede al dashboard en: http://localhost:8501

---

## Endpoints principales

### POST /api/analyze
Analiza un texto individual. Si `optent_tokens=true` se traduce a inglés antes de contar tokens.
- Body JSON: `{"text": "..."}`
- Query param opcional: `optent_tokens` (bool)
- Respuesta: conteo de tokens original/optimizado, texto traducido (si aplica) y extracción simulada.

Ejemplo curl:

```bash
curl -X POST "http://127.0.0.1:8000/api/analyze?optent_tokens=true" \
  -H "Content-Type: application/json" \
  -d '{"text":"Deseo reprogramar mi cita médica."}'
```

### GET /api/ingest
Procesa un archivo `.xlsx` o una carpeta de `.xlsx` y estima costos para un volumen diario (por defecto 10,000 reseñas).
- Query params:
  - `file_path` (ruta a archivo .xlsx) OR `folder_path` (ruta a carpeta con .xlsx)
  - `text_column` (por defecto `mensaje_texto`)
  - `optent_tokens` (bool)
- Respuesta: número total de filas procesadas, análisis de costo comparativo y una muestra de resultados.

Ejemplo curl (archivo):

```bash
curl -G "http://127.0.0.1:8000/api/ingest" \
  --data-urlencode "file_path=citas_medicas_solicitudes.xlsx" \
  --data-urlencode "text_column=mensaje_texto" \
  --data-urlencode "optent_tokens=true"
```

---

## Notas de implementación
- Tokenizador: `tiktoken.get_encoding("o200k_base")`. Cambiar encoding requiere editar `main.py`.
- Traducción: `deep_translator.GoogleTranslator(source='auto', target='en')`. No requiere clave, pero depende de una API pública que puede tener restricciones.
- Extracción: `mock_llm_extract` es una función de ejemplo que usa reglas por palabras clave. No hay integración real con LLMs en el repo por defecto.
- Costeo: valor por defecto `PRICE_PER_MILLION_TOKENS = 2.50` USD/millón de tokens (editable en `main.py`).
- Muestra usada para promedios: hasta 50 filas (por rendimiento).

---

## Recomendaciones y siguientes pasos
- Añadir `requirements.txt` (incluido) para reproducibilidad y/o fijar versiones.
- Añadir tests (pytest) para count_tokens, endpoints y lectura de `.xlsx`.
- Mejorar manejo de errores y logging en `main.py`.
- Evaluar reemplazar `mock_llm_extract` por una integración real con un LLM si buscas extracción robusta.
- Considerar docker-compose si quieres ejecutar frontend y backend en contenedores separados.

---

## Troubleshooting rápido
- Error de conexión desde Streamlit: verifica que uvicorn esté corriendo en `127.0.0.1:8000`.
- Problemas con tiktoken: asegúrate de tener una versión compatible de `tiktoken` y Python 3.10+.
- Al leer .xlsx: `openpyxl` es requerido por pandas `read_excel`.

---

## Licencia
Añade la licencia que prefieras (p. ej. MIT). Actualmente no hay archivo LICENSE en el repo.

---

Si quieres, puedo también:
- crear tests básicos con pytest,
- añadir un `docker-compose.yml` para ejecutar backend + frontend en contenedores separados,
- o reemplazar `mock_llm_extract` por un ejemplo con una llamada a un LLM concreto.
