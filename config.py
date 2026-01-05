import os
from dotenv import load_dotenv

# Cargar variables de entorno del archivo .env
load_dotenv()


class Config:
    """
    Configuración centralizada de la aplicación.
    Carga todas las variables de entorno necesarias.
    """
    
    # Azure Language Service
    AZURE_LANGUAGE_KEY = os.getenv("AZURE_LANGUAGE_KEY")
    AZURE_LANGUAGE_ENDPOINT = os.getenv("AZURE_LANGUAGE_ENDPOINT")
    
    # Azure Speech Service
    AZURE_SPEECH_KEY = os.getenv("AZURE_SPEECH_KEY")
    AZURE_SPEECH_REGION = os.getenv("AZURE_SPEECH_REGION")
    
    # AWS Rekognition
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")  # Valor por defecto
    
    # Configuración de uploads
    UPLOAD_FOLDER = "static/uploads"
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_AUDIO_EXTENSIONS = {'mp3', 'wav', 'ogg', 'm4a'}
    ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png'}
    
    @classmethod
    def validate(cls):
        """
        Valida que todas las variables críticas estén configuradas.
        Llama esto al iniciar la app para detectar problemas temprano.
        """
        required = [
            ("AZURE_LANGUAGE_KEY", cls.AZURE_LANGUAGE_KEY),
            ("AZURE_LANGUAGE_ENDPOINT", cls.AZURE_LANGUAGE_ENDPOINT),
            ("AZURE_SPEECH_KEY", cls.AZURE_SPEECH_KEY),
            ("AZURE_SPEECH_REGION", cls.AZURE_SPEECH_REGION),
            ("AWS_ACCESS_KEY_ID", cls.AWS_ACCESS_KEY_ID),
            ("AWS_SECRET_ACCESS_KEY", cls.AWS_SECRET_ACCESS_KEY),
        ]
        
        missing = [name for name, value in required if not value]
        
        if missing:
            raise ValueError(
                f"Faltan variables de entorno: {', '.join(missing)}\n"
                f"Verifica tu archivo .env"
            )
        
        return True