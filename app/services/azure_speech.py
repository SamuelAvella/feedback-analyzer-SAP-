import azure.cognitiveservices.speech as speechsdk
from config import Config
from app.services.azure_language import analyze_text
from app.models.schemas import AudioAnalysisResponse
from pydub import AudioSegment
import time
import os
import shutil
import uuid
from pathlib import Path
import subprocess

FFMPEG_PATH = Path(__file__).resolve().parents[2] / "bin" / "ffmpeg.exe"

BASE_DIR = Path(__file__).resolve().parents[2]

def copy_to_temp_file(original_path: str) -> str:
    """
    Copia el archivo a un MP3 temporal dentro de static/uploads
    usando rutas absolutas seguras.
    """
    # Convertir a Path
    original_path = Path(original_path)

    # Si llega ruta relativa (static/uploads/...)
    if not original_path.is_absolute():
        original_path = BASE_DIR / original_path

    if not original_path.exists():
        raise FileNotFoundError(f"No existe el archivo: {original_path}")

    temp_path = original_path.parent / f"_tmp_{uuid.uuid4().hex}.mp3"

    shutil.copy2(original_path, temp_path)

    return str(temp_path)

def convert_mp3_to_wav(mp3_path: str) -> str:
    """
    Convierte MP3 a WAV compatible con Azure Speech usando ffmpeg directo.
    """
    mp3_path = Path(mp3_path).resolve()
    wav_path = mp3_path.with_suffix(".wav")

    if not mp3_path.exists():
        raise FileNotFoundError(f"No existe el archivo MP3: {mp3_path}")

    command = [
        str(FFMPEG_PATH),
        "-y",
        "-i", str(mp3_path),
        "-ac", "1",          # mono
        "-ar", "16000",      # 16 kHz
        "-acodec", "pcm_s16le",
        str(wav_path)
    ]

    try:
        subprocess.run(
            command,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            check=True
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(
            f"ffmpeg falló:\n{e.stderr.decode(errors='ignore')}"
        )

    if not wav_path.exists():
        raise RuntimeError("No se generó el archivo WAV")

    return str(wav_path)


def get_speech_config():
    """
    Crea y retorna la configuración de Azure Speech.
    """
    speech_config = speechsdk.SpeechConfig(
        subscription=Config.AZURE_SPEECH_KEY,
        region=Config.AZURE_SPEECH_REGION
    )
    
    # Configurar idioma (español)
    speech_config.speech_recognition_language = "es-ES"
    
    return speech_config


def transcribe_audio(audio_path: str) -> str:
    """
    Transcribe un archivo de audio a texto usando Azure Speech-to-Text.
    
    Usa reconocimiento CONTINUO para capturar TODO el audio,
    incluso con pausas y silencios.
    
    Args:
        audio_path: Ruta del archivo de audio (WAV o MP3)
    
    Returns:
        Texto transcrito completo del audio
    
    Raises:
        Exception: Si hay error en la transcripción
    """
    wav_path = None
    temp_mp3 = None

    try:
        # 1: Convertir a WAV si es MP3 (copia segura primero)
        file_ext = audio_path.lower()

        if file_ext.endswith(".mp3"):
            # Blindaje Windows: copiar a archivo temporal
            temp_mp3 = copy_to_temp_file(audio_path)

            wav_path = convert_mp3_to_wav(temp_mp3)

        elif file_ext.endswith(".wav"):
            wav_path = audio_path
        else:
            raise Exception("Solo se aceptan archivos WAV o MP3")

        
        # 2: Configurar Speech, entrada de audio desde archivo y crear speech recognizer
        speech_config = get_speech_config()
        
        audio_config = speechsdk.audio.AudioConfig(filename=wav_path)
        
        speech_recognizer = speechsdk.SpeechRecognizer(
            speech_config=speech_config,
            audio_config=audio_config
        )
        
        print(f"🎤 Iniciando transcripción continua...")
        
        # Variable para acumular todo el texto
        all_text = []
        done = False
        has_error = False
        error_message = ""
        
        def recognized_handler(evt):
            """Se llama cada vez que se reconoce una frase"""
            if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
                if evt.result.text:  # Si hay texto reconocido
                    all_text.append(evt.result.text)
                    print(f"   ✓ Reconocido: {evt.result.text[:60]}...")
        
        def canceled_handler(evt):
            """Se llama si hay error o cancelación"""
            nonlocal done, has_error, error_message
            print(f"⚠️  Evento cancelado: {evt.reason}")
            
            if evt.reason == speechsdk.CancellationReason.Error:
                has_error = True
                error_message = evt.error_details
                print(f"❌ Error: {evt.error_details}")
            
            done = True
        
        def stopped_handler(evt):
            """Se llama cuando termina el procesamiento del audio"""
            nonlocal done
            print(f"🏁 Sesión finalizada")
            done = True
        
        # Conectar eventos
        speech_recognizer.recognized.connect(recognized_handler)
        speech_recognizer.canceled.connect(canceled_handler)
        speech_recognizer.session_stopped.connect(stopped_handler)
        
        # 5: Iniciar reconocimiento continuo, esperar hasta que termine y detenerlo
        speech_recognizer.start_continuous_recognition()
        
        timeout = 60  # Máximo 60 segundos
        start_time = time.time()
        
        while not done:
            time.sleep(0.1)
            # Timeout por seguridad
            if time.time() - start_time > timeout:
                print(f"⏱️  Timeout alcanzado")
                break
        
        speech_recognizer.stop_continuous_recognition()
        
        # 6: Verificar errores
        if has_error:
            raise Exception(f"Error de Azure Speech: {error_message}")
        
        if not all_text:
            raise Exception("No se detectó voz en el audio. Verifica que contenga voz humana clara.")
        
        # 7: Unir todo el texto reconocido
        full_text = " ".join(all_text)
        
        print(f"✅ Transcripción completa: {len(full_text)} caracteres")
        return full_text
    
    except Exception as e:
        print(f"❌ Error en transcripción: {str(e)}")
        raise
    
    finally:
         # Limpiar WAV temporal
        if wav_path and wav_path != audio_path and os.path.exists(wav_path):
            try:
                os.remove(wav_path)
                print("🧹 WAV temporal eliminado")
            except:
                pass

        # Limpiar MP3 temporal
        if temp_mp3 and os.path.exists(temp_mp3):
            try:
                os.remove(temp_mp3)
                print("🧹 MP3 temporal eliminado")
            except:
                pass


def analyze_audio(audio_path: str, filename: str) -> AudioAnalysisResponse:
    """
    Análisis completo de audio

    Args:
        audio_path: Ruta del archivo de audio guardado
        filename: Nombre original del archivo
    
    Returns:
        AudioAnalysisResponse con transcripción y análisis
    
    Raises:
        Exception: Si hay error en transcripción o análisis
    """
    try:
        # 1. TRANSCRIBIR AUDIO
        print(f"\n{'='*60}")
        print(f"PASO 1: Transcribiendo audio")
        print(f"{'='*60}")
        
        transcription = transcribe_audio(audio_path)
        
        if not transcription or transcription.strip() == "":
            raise Exception("La transcripción está vacía")
        
        # 2. ANALIZAR EL TEXTO TRANSCRITO
        print(f"\n{'='*60}")
        print(f"PASO 2: Analizando texto transcrito")
        print(f"{'='*60}")
        
        text_analysis = analyze_text(transcription)
        
        print(f"✅ Análisis completado")
        
        # 3. CONSTRUIR RESPUESTA
        return AudioAnalysisResponse(
            filename=filename,
            transcription=transcription,
            text_analysis=text_analysis
        )
    
    except Exception as e:
        print(f"❌ Error en análisis de audio: {str(e)}")
        raise