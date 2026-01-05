from pydantic import BaseModel
from typing import Any, List, Optional, Dict


# ============================================
# MODELOS PARA ANÁLISIS DE TEXTO
# ============================================

class SentimentResult(BaseModel):
    """Resultado del análisis de sentimiento"""
    sentiment: str  # "positive", "negative", "neutral", "mixed"
    confidence_scores: Dict[str, float]  # {"positive": 0.8, "negative": 0.1, "neutral": 0.1}
    opinions: Optional[List[Dict]] = []  # Emociones específicas sobre aspectos del producto


class Entity(BaseModel):
    """Entidad extraída del texto"""
    text: str
    category: str  # "Person", "Location", "Organization", "Product", etc.
    confidence: float


class KeyPhrase(BaseModel):
    """Frase clave extraída"""
    text: str


class TextAnalysisResponse(BaseModel):
    """Respuesta completa del análisis de texto"""
    original_text: str
    sentiment: SentimentResult
    entities: List[Entity]
    key_phrases: List[KeyPhrase]
    categories: List[str] = []
    recommendations: List[str] = []

# ============================================
# MODELOS PARA ANÁLISIS DE AUDIO
# ============================================

class AudioAnalysisResponse(BaseModel):
    """Respuesta completa del análisis de audio"""
    filename: str
    transcription: str  # Texto transcrito del audio
    text_analysis: Optional[TextAnalysisResponse] = None  # Análisis del texto transcrito

# ============================================
# MODELOS PARA ANÁLISIS DE IMAGEN
# ============================================

class FaceEmotion(BaseModel):
    """Emoción detectada en un rostro"""
    type: str  # HAPPY, SAD, ANGRY, CONFUSED, DISGUSTED, SURPRISED, CALM, FEAR
    confidence: float


class DetectedFace(BaseModel):
    """Información de un rostro detectado"""
    bounding_box: Dict[str, float]  # Coordenadas del rostro
    confidence: float
    emotions: List[FaceEmotion]
    age_range: Optional[Dict[str, int]] = None  # {"Low": 20, "High": 30}
    gender: Optional[Dict[str, Any]] = None  # {"Value": "Male", "Confidence": 0.95}
    smile: Optional[bool] = None


class DetectedLabel(BaseModel):
    """Objeto/producto detectado"""
    name: str  # "Smartphone", "Laptop", "Person", etc.
    confidence: float
    categories: Optional[List[str]] = []  # Categorías del objeto


class DetectedText(BaseModel):
    """Texto detectado en la imagen (OCR)"""
    text: str
    confidence: float
    type: str  # "LINE" o "WORD"


class ImageAnalysisResponse(BaseModel):
    """Respuesta completa del análisis de imagen"""
    filename: str
    
    # Análisis de rostros
    faces_count: int
    faces: List[DetectedFace]
    
    # Análisis de objetos/productos
    labels_count: int
    labels: List[DetectedLabel]
    
    # Texto detectado (OCR)
    text_detected: Optional[str] = None
    detected_texts: Optional[List[DetectedText]] = []