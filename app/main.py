import uvicorn
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from config import Config
import os

# Importar el router de análisis
from app.routes.analysis import router as analysis_router

# Validar configuración al inicio
try:
    Config.validate()
    print("Configuración validada correctamente")
except ValueError as e:
    print(f"Error en configuración: {e}")
    exit(1)

# Crear la aplicación FastAPI
app = FastAPI(
    title="Feedback Analyzer",
    description="Sistema de análisis multimodal de reseñas de clientes",
    version="1.0.0"
)

# Configurar archivos estáticos y templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Crear carpeta de uploads si no existe
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

# Registrar rutas de análisis
app.include_router(analysis_router)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Página principal - Dashboard de análisis
    """
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health_check():
    """
    Endpoint para verificar que el servicio está funcionando
    """
    return {
        "status": "healthy",
        "services": {
            "azure_language": "configured" if Config.AZURE_LANGUAGE_KEY else "not_configured",
            "azure_speech": "configured" if Config.AZURE_SPEECH_KEY else "not_configured",
            "aws_rekognition": "configured" if Config.AWS_ACCESS_KEY_ID else "not_configured"
        }
    }


if __name__ == "__main__":
    import uvicorn
    print("\nIniciando Feedback Analyzer...")
    print("Accede a: http://localhost:8000")
    print("Documentación API: http://localhost:8000/docs")
    print("\n")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)