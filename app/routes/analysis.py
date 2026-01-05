import os
from pathlib import Path
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from app.models.schemas import AudioAnalysisResponse, TextAnalysisResponse
from app.services.azure_language import analyze_text
from app.services.azure_speech import analyze_audio
from app.services.aws_rekognition import analyze_image as analyze_image_aws
from app.models.schemas import ImageAnalysisResponse
from config import Config

# Crear el router
router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze/text", response_model=TextAnalysisResponse)
async def analyze_text_endpoint(text: str = Form(...)):
    """
    Endpoint para analizar texto.
    
    Recibe:
        - text: Texto de la reseña del cliente
    
    Devuelve:
        - Sentimiento (positivo/negativo/neutral)
        - Emociones específicas
        - Entidades mencionadas
        - Frases clave
    """
    try:
        # Validar que el texto no esté vacío
        if not text or text.strip() == "":
            raise HTTPException(status_code=400, detail="El texto no puede estar vacío")
        
        # Validar longitud (Azure tiene límite de ~5000 caracteres por documento)
        if len(text) > 5000:
            raise HTTPException(
                status_code=400, 
                detail="El texto es demasiado largo. Máximo 5000 caracteres."
            )
        
        # Llamar al servicio de Azure Language
        result = analyze_text(text)
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        # Capturar cualquier otro error
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar el texto: {str(e)}"
        )


@router.post("/analyze/audio", response_model=AudioAnalysisResponse)
async def analyze_audio_endpoint(file: UploadFile = File(...)):
    """
    Endpoint para analizar audio.
    
    Recibe:
        - file: Archivo de audio (MP3, WAV, OGG, M4A)
    
    Devuelve:
        - Transcripción del audio
        - Análisis completo del texto transcrito
    """
    try:
        # Validar extensión del archivo
        file_ext = Path(file.filename).suffix.lower().replace('.', '')
        
        if file_ext not in Config.ALLOWED_AUDIO_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Formato de audio no permitido. Use: {', '.join(Config.ALLOWED_AUDIO_EXTENSIONS)}"
            )
        
        # Validar tamaño (el tamaño se valida en Config.MAX_FILE_SIZE)
        contents = await file.read()
        if len(contents) > Config.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"El archivo es demasiado grande. Máximo {Config.MAX_FILE_SIZE / (1024*1024):.0f}MB"
            )
        
        # Guardar archivo temporalmente
        upload_path = Path(Config.UPLOAD_FOLDER) / file.filename
        with open(upload_path, 'wb') as f:
            f.write(contents)
        
        try:
            # Analizar audio
            result = analyze_audio(str(upload_path), file.filename)
            return result
        
        finally:
            # Limpiar archivo temporal
            if upload_path.exists():
                os.remove(upload_path)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar el audio: {str(e)}"
        )
    
@router.post("/analyze/image", response_model=ImageAnalysisResponse)
async def analyze_image_endpoint(file: UploadFile = File(...)):
    """
    Endpoint para analizar imagen.
    
    Recibe:
        - file: Archivo de imagen (JPG, PNG)
    
    Devuelve:
        - Rostros detectados y emociones
        - Objetos/productos identificados
        - Texto detectado (OCR)
    """
    try:
        # Validar extensión
        file_ext = Path(file.filename).suffix.lower().replace('.', '')
        
        if file_ext not in Config.ALLOWED_IMAGE_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Formato no permitido. Use: {', '.join(Config.ALLOWED_IMAGE_EXTENSIONS)}"
            )
        
        # Leer archivo
        contents = await file.read()
        if len(contents) > Config.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"Archivo muy grande. Máximo {Config.MAX_FILE_SIZE / (1024*1024):.0f}MB"
            )
        
        # Guardar temporalmente
        upload_path = Path(Config.UPLOAD_FOLDER) / file.filename
        with open(upload_path, 'wb') as f:
            f.write(contents)
        
        try:
            # Analizar imagen
            result = analyze_image_aws(str(upload_path), file.filename)
            return result
        finally:
            # Limpiar
            if upload_path.exists():
                os.remove(upload_path)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar la imagen: {str(e)}"
        )