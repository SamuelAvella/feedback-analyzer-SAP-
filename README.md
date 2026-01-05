# 📊 Feedback Analyzer

Aplicación web para el **análisis automatizado de reseñas de clientes** mediante servicios de **Inteligencia Artificial en la nube**.

El sistema procesa **una reseña por solicitud** (texto o audio) y muestra los resultados en un **dashboard dinámico**, permitiendo extraer información relevante sobre la percepción del usuario.

> ⚠️ Estado actual: implementado **análisis de texto** y **transcripción de audio**.  
> El análisis de imágenes se añadirá en futuras versiones.

---

## 🚀 Funcionalidades implementadas

### ✍️ Análisis de Texto
- Análisis de sentimiento global (positivo, negativo, neutral o mixto)
- Identificación de **emociones específicas por aspecto** mediante *Opinion Mining*
- Extracción de entidades relevantes
- Extracción de frases clave

### 🎤 Análisis de Audio
- Transcripción de audio a texto (*Speech-to-Text*)
- Análisis automático del texto transcrito
- Reutilización del pipeline de análisis de texto

> El sistema está configurado actualmente para **idioma español (es-ES)**.

---

## 🧠 Flujo de funcionamiento

```text
Usuario envía reseña (texto o audio)
        ↓
Si es audio → Speech-to-Text (Azure Speech)
        ↓
Análisis de texto (Azure AI Language)
        ↓
Sentimiento + emociones por aspecto
        ↓
Entidades y frases clave
        ↓
Visualización en dashboard web
````

Cada nueva reseña **reemplaza el contenido del dashboard**, mostrando únicamente los resultados de la última solicitud.

---

## 🛠️ Tecnologías utilizadas

### Backend

* Python
* FastAPI
* Azure AI Language (Text Analytics)
* Azure Speech-to-Text

### Frontend

* HTML
* Tailwind CSS
* JavaScript (Fetch API)

---

## ▶️ Ejecución del proyecto

### 1️⃣ Instalación de dependencias

```bash
pip install -r requirements.txt
```

### 2️⃣ Configuración de variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```env
AZURE_LANGUAGE_KEY=tu_api_key
AZURE_LANGUAGE_ENDPOINT=tu_endpoint

AZURE_SPEECH_KEY=tu_speech_key
AZURE_SPEECH_REGION=tu_region
```

### 3️⃣ Ejecución de la aplicación

```bash
uvicorn app.main:app --reload
```

### 4️⃣ Acceso

* Dashboard: [http://localhost:8000](http://localhost:8000)
* Documentación API (Swagger): [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📡 Endpoints disponibles

### 🔹 Análisis de texto

```http
POST /api/analyze/text
```

**Entrada**

* Texto de la reseña

**Salida**

* Sentimiento general
* Emociones específicas por aspecto
* Entidades detectadas
* Frases clave

---


## 🎭 Sobre las emociones específicas

Las emociones específicas se obtienen mediante **Opinion Mining**, que permite identificar la polaridad emocional asociada a aspectos concretos del texto.
A partir de estas opiniones se infieren emociones implícitas como satisfacción, frustración o decepción.

---

## 🚧 Estado del proyecto

Proyecto **en desarrollo**.
Funcionalidades previstas para próximas versiones:

* Análisis de imágenes (detección de rostros y emociones)
* Detección de objetos/productos en imágenes
* Integración de múltiples proveedores cloud
* Persistencia de resultados históricos
* Mejoras visuales del dashboard

---

## 📄 Notas

Este README es **provisional** y será ampliado conforme se completen el resto de implementaciones del sistema.
