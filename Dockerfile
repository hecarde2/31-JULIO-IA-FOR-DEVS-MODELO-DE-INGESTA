# Dockerfile de ejemplo (entorno de desarrollo / demo)
# Construye una imagen que ejecuta FastAPI (uvicorn) y Streamlit para pruebas locales.

FROM python:3.10-slim

# Variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copiar archivos de proyecto
COPY . /app

# Instalar dependencias
RUN pip install --upgrade pip \
    && pip install --no-cache-dir fastapi uvicorn pandas openpyxl requests tiktoken deep_translator pydantic python-dotenv streamlit faker

# Exponer puertos (FastAPI y Streamlit)
EXPOSE 8000 8501

# Comando de arranque: arranca uvicorn y streamlit en primer plano (ejemplo simple para demo)
# NOTA: En producción se recomienda separar servicios (docker-compose) y no ejecutar múltiples procesos en un contenedor.
CMD ["/bin/sh", "-c", "uvicorn main:app --host 0.0.0.0 --port 8000 & streamlit run app_ui.py --server.port 8501 --server.address 0.0.0.0"]
