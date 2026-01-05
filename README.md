# 📊 Feedback Analyzer

**Feedback Analyzer** es una aplicación web que permite analizar **texto, audio e imágenes** utilizando servicios de **IA** para extraer información relevante como:

* sentimiento general
* opiniones por aspecto
* entidades y frases clave
* categorías temáticas
* recomendaciones automáticas
* transcripción de audio
* detección de rostros, emociones, objetos y texto en imágenes

El proyecto está orientado a **análisis de reseñas y feedback de usuarios**, pero es fácilmente extensible a otros dominios.

---

## 🚀 Funcionalidades

### ✍️ Análisis de texto

* Análisis de sentimiento (positivo, negativo, neutral, mixto)
* Confianza por tipo de sentimiento
* Opiniones asociadas a aspectos concretos
* Entidades detectadas (personas, productos, organizaciones…)
* Frases clave
* Clasificación por categorías
* Generación de recomendaciones automáticas

---

### 🎤 Análisis de audio

* Subida de archivos de audio (MP3, WAV)
* Transcripción automática del contenido
* Análisis semántico del texto transcrito:

  * Sentimiento
  * Opiniones
  * Entidades
  * Frases clave
  * Categorías
  * Recomendaciones

---

### 📷 Análisis de imagen

* Detección de rostros
* Emociones predominantes por rostro
* Estimación de edad y género (si está disponible)
* Detección de objetos y productos
* Reconocimiento de texto en imágenes (OCR)

---

## 🧱 Arquitectura del proyecto

### Backend

* **Python**
* **FastAPI**
* **Pydantic** para validación de datos
* Servicios de **IA en la nube** (Azure / AWS según configuración)
* API REST modular (`/api/analyze/text`, `/audio`, `/image`)

### Frontend

* **HTML5**
* **Tailwind CSS**
* **JavaScript Vanilla**
* Interfaz basada en **tabs** (Texto / Audio / Imagen)
* Renderizado dinámico de resultados sin recargar la página

---

## 📂 Estructura del proyecto (simplificada)

```text
feedback-analyzer/
│
├── app/
│   ├── main.py                # Entrada principal FastAPI
│   ├── api/
│   │   └── analyze.py         # Endpoints de análisis
│   ├── services/
│   │   ├── text_service.py
│   │   ├── audio_service.py
│   │   └── image_service.py
│   ├── models/
│   │   └── schemas.py         # Modelos Pydantic
│
├── static/
│   └── main.js                # Lógica frontend
│
├── templates/
│   └── index.html             # Interfaz principal
│
├── uploads/                   # Archivos temporales
├── requirements.txt
└── README.md
```

---

## 🔁 Flujo de funcionamiento

1. El usuario selecciona el tipo de análisis (Texto / Audio / Imagen)
2. El frontend envía los datos al backend mediante `fetch`
3. El backend procesa el contenido usando servicios de IA
4. El resultado se devuelve en formato JSON
5. El frontend renderiza dinámicamente los resultados en tarjetas

---

## 🧠 Estructura de respuestas (ejemplo)

### Texto / Audio

```json
{
  "sentiment": {...},
  "entities": [...],
  "key_phrases": [...],
  "categories": [...],
  "recommendations": [...]
}
```

> En audio, este análisis se encuentra dentro de `text_analysis` tras la transcripción.

---

### Imagen

```json
{
  "faces": [...],
  "labels": [...],
  "text_detected": "..."
}
```

---

## ▶️ Instalación y ejecución

### 1️⃣ Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/feedback-analyzer.git
cd feedback-analyzer
```

### 2️⃣ Crear entorno virtual (opcional pero recomendado)

```bash
python -m venv venv
source venv/bin/activate  # Linux / macOS
venv\Scripts\activate     # Windows
```

### 3️⃣ Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4️⃣ Configurar variables de entorno

Configura tus claves de los servicios de IA (por ejemplo Azure):

```env
AZURE_SPEECH_KEY=...
AZURE_SPEECH_REGION=...
AZURE_LANGUAGE_KEY=...
AZURE_LANGUAGE_ENDPOINT=...
```

---

### 5️⃣ Ejecutar la aplicación

```bash
uvicorn app.main:app --reload
```

Abre en el navegador:

```
http://127.0.0.1:8000
```

---

## 🎨 Interfaz de usuario

* Diseño oscuro profesional
* Componentes visuales claros
* Feedback inmediato de errores
* Indicadores de carga
* Animaciones suaves
* Totalmente responsive

---

## 🛠️ Tecnologías utilizadas

* **FastAPI**
* **Python**
* **Pydantic**
* **JavaScript Vanilla**
* **Tailwind CSS**
* **Servicios de IA (NLP, Speech, Vision)**

---

## 📈 Posibles mejoras futuras

* Autenticación de usuarios
* Historial de análisis
* Descarga de resultados en PDF / CSV
* Análisis en tiempo real
* Internacionalización (i18n)
* Dashboard estadístico
* Soporte para vídeo

---

## 👨‍🎓 Contexto académico

Este proyecto ha sido desarrollado con fines **educativos**, demostrando:

* Integración frontend–backend
* Consumo de APIs REST
* Uso práctico de IA
* Diseño de interfaces modernas
* Buenas prácticas de organización y mantenimiento de código

---

## 🏁 Conclusión

**Feedback Analyzer** es una aplicación completa, modular y escalable que demuestra cómo integrar servicios de inteligencia artificial en un entorno web moderno, manteniendo una arquitectura limpia y una experiencia de usuario cuidada.
