import boto3
from config import Config
from app.models.schemas import (
    ImageAnalysisResponse,
    DetectedFace,
    FaceEmotion,
    DetectedLabel,
    DetectedText
)
from typing import List


def get_rekognition_client():
    """
    Crea y retorna el cliente de AWS Rekognition.
    """
    client = boto3.client(
        'rekognition',
        aws_access_key_id=Config.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=Config.AWS_SECRET_ACCESS_KEY,
        region_name=Config.AWS_REGION
    )
    return client


def detect_faces(image_path: str) -> List[DetectedFace]:
    """
    Detecta rostros y analiza emociones faciales en la imagen.
    
    Args:
        image_path: Ruta de la imagen
    
    Returns:
        Lista de rostros detectados con sus emociones
    """
    try:
        print(f"👤 Detectando rostros...")
        
        client = get_rekognition_client()
        
        # Leer imagen
        with open(image_path, 'rb') as image_file:
            image_bytes = image_file.read()
        
        # Llamar a AWS Rekognition
        response = client.detect_faces(
            Image={'Bytes': image_bytes},
            Attributes=['ALL']  # Incluir edad, género, emociones, etc.
        )
        
        faces = []
        
        for face_detail in response['FaceDetails']:
            # Extraer emociones
            emotions = [
                FaceEmotion(
                    type=emotion['Type'],
                    confidence=emotion['Confidence']
                )
                for emotion in face_detail.get('Emotions', [])
            ]
            
            # Ordenar emociones por confianza (mayor primero)
            emotions.sort(key=lambda x: x.confidence, reverse=True)
            
            # Crear objeto DetectedFace
            face = DetectedFace(
                bounding_box={
                    'width': face_detail['BoundingBox']['Width'],
                    'height': face_detail['BoundingBox']['Height'],
                    'left': face_detail['BoundingBox']['Left'],
                    'top': face_detail['BoundingBox']['Top']
                },
                confidence=face_detail['Confidence'],
                emotions=emotions,
                age_range={
                    'Low': face_detail.get('AgeRange', {}).get('Low', 0),
                    'High': face_detail.get('AgeRange', {}).get('High', 0)
                } if 'AgeRange' in face_detail else None,
                gender={
                    'Value': face_detail.get('Gender', {}).get('Value', 'Unknown'),
                    'Confidence': face_detail.get('Gender', {}).get('Confidence', 0)
                } if 'Gender' in face_detail else None,
                smile=face_detail.get('Smile', {}).get('Value', False)
            )
            
            faces.append(face)
        
        print(f"✅ Rostros detectados: {len(faces)}")
        return faces
    
    except Exception as e:
        print(f"❌ Error detectando rostros: {str(e)}")
        raise


def detect_labels(image_path: str, max_labels: int = 20) -> List[DetectedLabel]:
    """
    Detecta objetos, productos y escenas en la imagen.
    
    Args:
        image_path: Ruta de la imagen
        max_labels: Número máximo de etiquetas a detectar
    
    Returns:
        Lista de objetos/productos detectados
    """
    try:
        print(f"🏷️  Detectando objetos y productos...")
        
        client = get_rekognition_client()
        
        # Leer imagen
        with open(image_path, 'rb') as image_file:
            image_bytes = image_file.read()
        
        # Llamar a AWS Rekognition
        response = client.detect_labels(
            Image={'Bytes': image_bytes},
            MaxLabels=max_labels,
            MinConfidence=60  # Mínimo 60% de confianza
        )
        
        labels = []
        
        for label in response['Labels']:
            # Extraer categorías del label
            categories = [
                parent['Name'] 
                for parent in label.get('Parents', [])
            ]
            
            detected_label = DetectedLabel(
                name=label['Name'],
                confidence=label['Confidence'],
                categories=categories
            )
            
            labels.append(detected_label)
        
        # Ordenar por confianza
        labels.sort(key=lambda x: x.confidence, reverse=True)
        
        print(f"✅ Objetos detectados: {len(labels)}")
        return labels
    
    except Exception as e:
        print(f"❌ Error detectando objetos: {str(e)}")
        raise


def detect_text(image_path: str) -> tuple[str, List[DetectedText]]:
    """
    Detecta texto en la imagen (OCR).
    
    Args:
        image_path: Ruta de la imagen
    
    Returns:
        Tupla: (texto_completo, lista_de_textos_detectados)
    """
    try:
        print(f"📝 Detectando texto (OCR)...")
        
        client = get_rekognition_client()
        
        # Leer imagen
        with open(image_path, 'rb') as image_file:
            image_bytes = image_file.read()
        
        # Llamar a AWS Rekognition
        response = client.detect_text(
            Image={'Bytes': image_bytes}
        )
        
        detected_texts = []
        lines = []
        
        for text_detection in response['TextDetections']:
            detected_text = DetectedText(
                text=text_detection['DetectedText'],
                confidence=text_detection['Confidence'],
                type=text_detection['Type']
            )
            
            detected_texts.append(detected_text)
            
            # Acumular solo líneas completas
            if text_detection['Type'] == 'LINE':
                lines.append(text_detection['DetectedText'])
        
        # Unir todo el texto detectado
        full_text = " ".join(lines) if lines else None
        
        print(f"✅ Texto detectado: {len(lines)} líneas")
        return full_text, detected_texts
    
    except Exception as e:
        print(f"⚠️  Error detectando texto (puede que no haya texto): {str(e)}")
        # No es error crítico si no hay texto
        return None, []


def analyze_image(image_path: str, filename: str) -> ImageAnalysisResponse:
    """
    Análisis completo de imagen con AWS Rekognition
    
    Args:
        image_path: Ruta de la imagen guardada
        filename: Nombre original del archivo
    
    Returns:
        ImageAnalysisResponse con todos los análisis
    """
    try:
        print(f"\n{'='*70}")
        print(f"ANÁLISIS DE IMAGEN: {filename}")
        print(f"{'='*70}\n")
        
        # 1. DETECTAR ROSTROS Y EMOCIONES
        print(f"{'='*70}")
        print(f"PASO 1/3: DETECCIÓN DE ROSTROS")
        print(f"{'='*70}")
        
        faces = detect_faces(image_path)
        
        # 2. DETECTAR OBJETOS/PRODUCTOS
        print(f"\n{'='*70}")
        print(f"PASO 2/3: DETECCIÓN DE OBJETOS")
        print(f"{'='*70}")
        
        labels = detect_labels(image_path)
        
        # 3. DETECTAR TEXTO (OCR)
        print(f"\n{'='*70}")
        print(f"PASO 3/3: DETECCIÓN DE TEXTO")
        print(f"{'='*70}")
        
        full_text, detected_texts = detect_text(image_path)
        
        print(f"\n✅ Análisis de imagen completado")
        print(f"{'='*70}\n")
        
        # Construir respuesta
        return ImageAnalysisResponse(
            filename=filename,
            faces_count=len(faces),
            faces=faces,
            labels_count=len(labels),
            labels=labels,
            text_detected=full_text,
            detected_texts=detected_texts
        )
    
    except Exception as e:
        print(f"\n❌ Error en análisis de imagen: {str(e)}")
        print(f"{'='*70}\n")
        raise
