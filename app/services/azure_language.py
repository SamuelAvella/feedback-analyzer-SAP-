from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
from config import Config
from app.models.schemas import (
    SentimentResult, 
    Entity, 
    KeyPhrase, 
    TextAnalysisResponse
)

# Categorías predefinidas para reseñas de productos
REVIEW_CATEGORIES = {
    "Producto": ["producto", "calidad", "material", "diseño", "pantalla", "batería"],
    "Precio": ["precio", "caro", "barato", "coste"],
    "Atención al cliente": ["atención", "soporte", "servicio", "cliente"],
    "Entrega": ["entrega", "envío", "retraso", "paquete", "empaque"],
    "Experiencia general": ["experiencia", "satisfecho", "recomendaría"]
}

# Recomendaciones basadas en categorías y sentimientos detectados
RECOMMENDATIONS = {
    "Producto": {
        "negative": "Revisar la calidad del producto o los materiales utilizados.",
        "positive": "Mantener el estándar actual del producto."
    },
    "Atención al cliente": {
        "negative": "Mejorar los tiempos de respuesta y la atención postventa.",
        "positive": "Seguir ofreciendo una atención al cliente de calidad."
    },
    "Entrega": {
        "negative": "Optimizar los procesos de envío y embalaje.",
        "positive": "Mantener la eficiencia en la entrega."
    }
}

def get_text_analytics_client():
    """
    Crea y retorna el cliente de Azure Text Analytics.
    """
    credential = AzureKeyCredential(Config.AZURE_LANGUAGE_KEY)
    client = TextAnalyticsClient(
        endpoint=Config.AZURE_LANGUAGE_ENDPOINT,
        credential=credential
    )
    return client


# Función para categorizar reseñas basadas en frases clave y opiniones detectadas
def categorize_review(key_phrases, opinions):
    scores = {cat: 0 for cat in REVIEW_CATEGORIES}

    texts = []
    texts += [kp.text.lower() for kp in key_phrases]
    texts += [op["aspect"].lower() for op in opinions]

    for category, keywords in REVIEW_CATEGORIES.items():
        for t in texts:
            for kw in keywords:
                if kw in t:
                    scores[category] += 1

    # Ordenar por relevancia
    sorted_categories = sorted(
        scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    # Filtrar las que tengan score > 0
    return [cat for cat, score in sorted_categories if score > 0]

def generate_recommendations(sentiment, opinions, categories):
    recs = []

    negative_aspects = {
        op["aspect"].lower()
        for op in opinions
        if op["sentiment"] == "negative"
    }

    for category in categories:
        if category in RECOMMENDATIONS:
            if any(kw in " ".join(negative_aspects) for kw in REVIEW_CATEGORIES[category]):
                recs.append(RECOMMENDATIONS[category]["negative"])
            else:
                recs.append(RECOMMENDATIONS[category]["positive"])

    # Recomendación global
    if sentiment.sentiment == "negative":
        recs.append("Se recomienda revisar la experiencia global del cliente.")
    elif sentiment.sentiment == "positive":
        recs.append("La experiencia general es positiva. Mantener las buenas prácticas.")

    return list(dict.fromkeys(recs))  # quitar duplicados


def analyze_text(text: str) -> TextAnalysisResponse:
    """
    Analiza un texto completo usando Azure Language Service.
    
    Args:
        text: El texto a analizar (reseña del cliente)
    
    Returns:
        TextAnalysisResponse con todos los análisis
    
    Raises:
        Exception: Si hay error en la comunicación con Azure
    """
    try:
        client = get_text_analytics_client()
        
        # 1. ANÁLISIS DE SENTIMIENTO + OPINION MINING (detección de opiniones sobre aspectos específicos)

        sentiment_response = client.analyze_sentiment(
            documents=[text],
            show_opinion_mining=True,
            language="es"  # Español para mayor precisión
        )[0]
        
        # Extraer sentimiento general (positivo/negativo/neutral)
        sentiment_result = SentimentResult(
            sentiment=sentiment_response.sentiment,
            confidence_scores={
                "positive": sentiment_response.confidence_scores.positive,
                "negative": sentiment_response.confidence_scores.negative,
                "neutral": sentiment_response.confidence_scores.neutral
            }
        )
        
        # Extraer opiniones específicas (emociones sobre aspectos del producto)
        opinions_detected = []
        if hasattr(sentiment_response, 'sentences'):
            for sentence in sentiment_response.sentences:
                if hasattr(sentence, 'mined_opinions'):
                    for opinion in sentence.mined_opinions:
                        # Aspecto mencionado (ej: "batería", "pantalla")
                        aspect = opinion.target.text
                        aspect_sentiment = opinion.target.sentiment
                        
                        # Opiniones sobre ese aspecto
                        for assessment in opinion.assessments:
                            opinions_detected.append({
                                "aspect": aspect,
                                "opinion": assessment.text,
                                "sentiment": aspect_sentiment,
                                "confidence": assessment.confidence_scores.__dict__
                            })
        
        # Guardar opiniones en el resultado (lo añadiremos al modelo)
        sentiment_result.opinions = opinions_detected
        
        # 2. EXTRACCIÓN DE ENTIDADES (productos, características mencionadas)
        entities_response = client.recognize_entities(documents=[text], language="es")[0]
        
        entities = [
            Entity(
                text=entity.text,
                category=entity.category,
                confidence=entity.confidence_score
            )
            for entity in entities_response.entities
        ]
        
        # 3. EXTRACCIÓN DE FRASES CLAVE (para categorización)
        key_phrases_response = client.extract_key_phrases(documents=[text], language="es")[0]
        
        key_phrases = [
            KeyPhrase(text=phrase)
            for phrase in key_phrases_response.key_phrases
        ]
        
        # 4. CATEGORIZACIÓN Y RECOMENDACIÓN DE LA RESEÑA
        categories = categorize_review(key_phrases, opinions_detected)
        recommendations = generate_recommendations(sentiment_result, opinions_detected, categories)

        # Retornar análisis completo
        return TextAnalysisResponse(
            original_text=text,
            sentiment=sentiment_result,
            entities=entities,
            key_phrases=key_phrases,
            categories=categories,
            recommendations=recommendations
        )
    
    except Exception as e:
        print(f"Error en análisis de texto: {str(e)}")
        raise
