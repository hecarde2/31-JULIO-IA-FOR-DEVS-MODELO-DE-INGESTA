# 31-JULIO-IA-FOR-DEVS-MODELO-DE-INGESTA

##streamlite##
#crear desde 0 entorno virtual si esta ocupado# 

rm -rf .venv
python3 -m venv .venv

#activa entorno virtual# 
source .venv/bin/activate

#Instala Streamlit e inicia la aplicación:#
pip install streamlit requests pandas
streamlit run app_ui.py

#Si el puerto quedó bloqueado y quieres reiniciarlo#
streamlit run app_ui.py


Markdown

## 🚀 Guía de Despliegue e Inicio Local

Esta sección detalla los pasos para levantar el servidor backend (FastAPI) y la interfaz de usuario (Streamlit).

---

### 1. Requisitos Previos

Asegúrate de contar con **Python 3.10+** instalado en tu sistema.

---

### 2. Configuración del Entorno Virtual e Instalación

Abre una terminal en la raíz del proyecto y ejecuta los siguientes comandos:

```bash
# 1. Crear el entorno virtual
python3 -m venv .venv

# 2. Activar el entorno virtual (Linux / macOS)
source .venv/bin/activate

# Nota (Windows PowerShell): .venv\Scripts\Activate.ps1

# 3. Instalar dependencias
pip install fastapi uvicorn pandas openpyxl requests tiktoken deep_translator pydantic python-dotenv streamlit

    Tip: Si cuentas con un archivo requirements.txt, puedes instalar todo con pip install -r requirements.txt.

3. Ejecución del Backend (FastAPI)

El backend expone la API para procesar archivos Excel, realizar la tokenización con o200k_base y calcular las métricas financieras.

    Abre una terminal y activa el entorno virtual:
    Bash

source .venv/bin/activate

Inicia el servidor ASGI con Uvicorn:
Bash

    uvicorn main:app --reload --port 8000

    Verificación:

        Servidor activo: http://127.0.0.1:8000

        Documentación Interactiva (Swagger UI): http://127.0.0.1:8000/docs

4. Ejecución del Frontend (Streamlit)

La interfaz gráfica te permite cargar datos, alternar configuraciones de optimización de tokens y previsualizar los resultados en tiempo real.

    Abre otra pestañas o ventana de terminal y activa el entorno virtual:
    Bash

source .venv/bin/activate

Ejecuta el dashboard visual:
Bash

    streamlit run app_ui.py

    Accede a la interfaz desde tu navegador en http://localhost:8501.

🛠️ Endpoints Principales de la API
Método	Ruta	Descripción
GET	/api/ingest	Procesa un archivo Excel local, analiza el consumo de tokens en español vs. inglés y retorna métricas de ahorro económico.
POST	/api/analyze	Recibe un texto individual en JSON para analizar tokens y simular la traducción y extracción estructurada en tiempo real.