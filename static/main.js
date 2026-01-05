// =====================================================
// TAB NAVIGATION
// =====================================================
const tabBtns = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

function activateTab(tabName) {
    // Botones
    tabBtns.forEach(b => {
        b.classList.remove('active', 'bg-blue-600', 'text-white');
        b.classList.add('text-slate-400', 'hover:text-slate-200');
    });

    const activeBtn = document.querySelector(`[data-tab="${tabName}"]`);
    activeBtn.classList.add('active', 'bg-blue-600', 'text-white');
    activeBtn.classList.remove('text-slate-400', 'hover:text-slate-200');

    // Contenidos
    tabContents.forEach(content => content.classList.add('hidden'));
    document.getElementById(`${tabName}-content`).classList.remove('hidden');
}

tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        activateTab(btn.dataset.tab);
    });
});

activateTab('text');


// =====================================================
// HELPERS
// =====================================================

// Obtener elemento por ID, con scope opcional
function el(id, scope = '') {
    return document.getElementById(scope ? `${scope}-${id}` : id);
}

// Manejar estado de carga en formularios
function setLoading(form, isLoading, textClass, loadingClass) {
    form.querySelector(textClass).classList.toggle('hidden', isLoading);
    form.querySelector(loadingClass).classList.toggle('hidden', !isLoading);
    form.querySelector('button[type="submit"]').disabled = isLoading;
}

// Mostrar mensaje de error en un scope específico
function showScopedError(message, scope = '') {
    const box = el('error-message', scope);
    const p = box.querySelector('p');

    p.textContent = `❌ ${message}`;
    box.classList.remove('hidden');
    box.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

// Renderizar si el array tiene datos, sino ocultar la card
function renderIfArray(data, renderFn, cardId, scope = '') {
    const card = el(cardId, scope);

    if (Array.isArray(data) && data.length > 0) {
        renderFn(data, scope);
    } else {
        card.classList.add('hidden');
    }
}

// =====================================================
// TEXT ANALYSIS
// =====================================================
const textInput = el('text-input');
const charCounter = el('char-counter');
const textForm = el('text-form');
const textResults = el('text-results');

textInput.addEventListener('input', () => {
    const len = textInput.value.length;
    charCounter.textContent = `${len} / 5000 caracteres`;
    charCounter.classList.toggle('text-red-500', len > 5000);
});

textForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    el('error-message').classList.add('hidden');
    textResults.classList.add('hidden');

    const text = textInput.value.trim();
    if (!text) return showScopedError('Por favor, ingresa un texto para analizar');
    if (text.length > 5000) return showScopedError('Máximo 5000 caracteres');

    setLoading(textForm, true, '.btn-text', '.btn-loading');

    try {
        const fd = new FormData();
        fd.append('text', text);

        const res = await fetch('/api/analyze/text', { method: 'POST', body: fd });
        if (!res.ok) throw new Error((await res.json()).detail);

        const data = await res.json();
        displayTextResults(data);
    } catch (err) {
        showScopedError(err.message);
    } finally {
        setLoading(textForm, false, '.btn-text', '.btn-loading');
    }
});

// Mostrar resultados de análisis de texto
function displayTextResults(data) {
    textResults.classList.remove('hidden');

    displaySentiment(data.sentiment);

    renderIfArray(data.sentiment.opinions, displayOpinions, 'opinions-card');
    renderIfArray(data.entities, displayEntities, 'entities-card');
    renderIfArray(data.key_phrases, displayKeyPhrases, 'keyphrases-card');
    renderIfArray(data.categories, displayCategories, 'categories-card');
    renderIfArray(data.recommendations, displayRecommendations, 'recommendations-card');

    textResults.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// =====================================================
// AUDIO ANALYSIS
// =====================================================
const audioInput = el('audio-input');
const audioFilename = el('audio-filename');
const audioForm = el('audio-form');
const audioResults = el('audio-results');

audioInput.addEventListener('change', e => {
    const f = e.target.files[0];
    audioFilename.textContent = f ? `Archivo: ${f.name}` : '';
});

audioForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    el('error-message', 'audio').classList.add('hidden');
    audioResults.classList.add('hidden');

    const file = audioInput.files[0];
    if (!file) return showScopedError('Selecciona un archivo', 'audio');
    if (file.size > 10 * 1024 * 1024) return showScopedError('Máx. 10MB', 'audio');

    setLoading(audioForm, true, '.audio-btn-text', '.audio-btn-loading');

    try {
        const fd = new FormData();
        fd.append('file', file);

        const res = await fetch('/api/analyze/audio', { method: 'POST', body: fd });
        if (!res.ok) throw new Error((await res.json()).detail);

        const data = await res.json();
        displayAudioResults(data);
    } catch (err) {
        showScopedError(err.message, 'audio');
    } finally {
        setLoading(audioForm, false, '.audio-btn-text', '.audio-btn-loading');
    }
});


// Mostrar resultados de análisis de audio
function displayAudioResults(data) {
    audioResults.classList.remove('hidden');
    el('audio-transcription').textContent = data.transcription;

    const ta = data.text_analysis;
    if (!ta) return;

    displaySentiment(ta.sentiment, 'audio');

    renderIfArray(ta.sentiment.opinions, displayOpinions, 'opinions-card', 'audio');
    renderIfArray(ta.entities, displayEntities, 'entities-card', 'audio');
    renderIfArray(ta.key_phrases, displayKeyPhrases, 'keyphrases-card', 'audio');
    renderIfArray(ta.categories, displayCategories, 'categories-card', 'audio');
    renderIfArray(ta.recommendations, displayRecommendations, 'recommendations-card', 'audio');

    audioResults.scrollIntoView({ behavior: 'smooth' });
}

// =====================================================
// RENDER FUNCTIONS (UNIFICADAS)
// =====================================================

// Mostrar sentimiento general
function displaySentiment(sentiment, scope = '') {
    const c = el('sentiment-general', scope);

    const colors = {
        positive: 'bg-green-600',
        negative: 'bg-red-600',
        neutral: 'bg-yellow-600',
        mixed: 'bg-blue-600'
    };

    const labels = {
        positive: 'Positivo',
        negative: 'Negativo',
        neutral: 'Neutral',
        mixed: 'Mixto'
    };

    const emojis = {
        positive: '😊',
        negative: '😞',
        neutral: '😐',
        mixed: '🤔'
    };

    c.innerHTML = `
        <div class="inline-block px-5 py-2 rounded-full text-white ${colors[sentiment.sentiment]}">
            ${emojis[sentiment.sentiment]} ${labels[sentiment.sentiment]}
        </div>
        <div class="space-y-3 mt-4">
            ${confidenceBar('Positivo', sentiment.confidence_scores.positive, 'bg-green-500')}
            ${confidenceBar('Negativo', sentiment.confidence_scores.negative, 'bg-red-500')}
            ${confidenceBar('Neutral', sentiment.confidence_scores.neutral, 'bg-yellow-500')}
        </div>
    `;
}

// Barra de confianza
function confidenceBar(label, value, color) {
    const pct = (value * 100).toFixed(1);
    return `
        <div>
            <div class="flex justify-between text-sm text-slate-400 mb-1">
                <span>${label}</span><span>${pct}%</span>
            </div>
            <div class="w-full bg-slate-700 rounded-full h-2">
                <div class="${color} h-full rounded-full" style="width:${pct}%"></div>
            </div>
        </div>
    `;
}

// Mostrar opiniones extraídas
function displayOpinions(opinions, scope = '') {
    const card = el('opinions-card', scope);
    const list = el('opinions-list', scope);

    card.classList.remove('hidden');

    const colors = {
        positive: 'border-green-600 bg-green-900/20',
        negative: 'border-red-600 bg-red-900/20',
        neutral: 'border-yellow-600 bg-yellow-900/20'
    };

    const emojis = { positive: '😊', negative: '😞', neutral: '😐' };

    list.innerHTML = opinions.map(o => `
        <div class="p-4 rounded-lg border ${colors[o.sentiment] || 'border-slate-600'}">
            ${emojis[o.sentiment] || '📊'} 
            <span class="text-blue-400">"${o.aspect}"</span> →
            <em class="text-slate-300">"${o.opinion}"</em>
        </div>
    `).join('');
}

// Mostrar entidades extraídas
function displayEntities(entities, scope = '') {
    const card = el('entities-card', scope);
    const list = el('entities-list', scope);

    card.classList.remove('hidden');

    list.innerHTML = entities.map(e => `
        <span class="px-3 py-1 bg-blue-600 text-white rounded-full text-sm">
            ${e.text} <span class="opacity-75">(${e.category})</span>
        </span>
    `).join('');
}

// Mostrar frases clave extraídas
function displayKeyPhrases(phrases, scope = '') {
    const card = el('keyphrases-card', scope);
    const list = el('keyphrases-list', scope);

    card.classList.remove('hidden');

    list.innerHTML = phrases.map(p => `
        <span class="px-3 py-1 bg-slate-700 border border-slate-600 rounded-full text-sm">
            ${p.text}
        </span>
    `).join('');
}

// Mostrar categorías extraídas
function displayCategories(categories, scope = '') {
    const card = el('categories-card', scope);
    const list = el('categories-list', scope);

    card.classList.remove('hidden');

    list.innerHTML = categories.map(c => `
        <span class="px-3 py-1 bg-indigo-600 text-white rounded-full text-sm">
            ${c}
        </span>
    `).join('');
}

// Mostrar recomendaciones generadas
function displayRecommendations(recs, scope = '') {
    const card = el('recommendations-card', scope);
    const list = el('recommendations-list', scope);

    card.classList.remove('hidden');
    list.innerHTML = recs.map(r => `<li>${r}</li>`).join('');
}


// =====================================================
// IMAGE ANALYSIS
// =====================================================
const imageInput = document.getElementById('image-input');
const imageFilename = document.getElementById('image-filename');
const imageForm = document.getElementById('image-form');
const imageResults = document.getElementById('image-results');
const imageErrorMessage = document.getElementById('image-error-message');
const imagePreview = document.getElementById('image-preview');
const imagePreviewWrapper = document.getElementById('image-preview-wrapper');
const imagePlaceholder = document.getElementById('image-placeholder');

let currentPreviewURL = null;

// Manejar selección de imagen y preview
imageInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (!file) return;

    imageFilename.textContent = `Archivo: ${file.name}`;

    // Limpiar preview anterior
    if (currentPreviewURL) {
        URL.revokeObjectURL(currentPreviewURL);
    }

    currentPreviewURL = URL.createObjectURL(file);
    imagePreview.src = currentPreviewURL;

    // Toggle visual
    imagePlaceholder.classList.add('hidden');
    imagePreviewWrapper.classList.remove('hidden');
});


imageForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    imageErrorMessage.classList.add('hidden');
    imageResults.classList.add('hidden');
    
    const file = imageInput.files[0];
    if (!file) {
        showImageError('Selecciona una imagen');
        return;
    }
    
    const btnText = document.querySelector('.image-btn-text');
    const btnLoading = document.querySelector('.image-btn-loading');
    const submitBtn = imageForm.querySelector('button[type="submit"]');
    
    btnText.classList.add('hidden');
    btnLoading.classList.remove('hidden');
    submitBtn.disabled = true;
    
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch('/api/analyze/image', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Error al procesar la imagen');
        }
        
        const data = await response.json();
        displayImageResults(data);
        
    } catch (error) {
        showImageError(error.message);
    } finally {
        btnText.classList.remove('hidden');
        btnLoading.classList.add('hidden');
        submitBtn.disabled = false;
    }
});

// Mostrar resultados de análisis de imagen
function displayImageResults(data) {
    imageResults.classList.remove('hidden');
    
    // Rostros
    displayFaces(data.faces, data.faces_count);
    
    // Objetos
    displayObjects(data.labels);
    
    // Texto OCR
    if (data.text_detected) {
        displayTextOCR(data.text_detected);
    } else {
        document.getElementById('text-ocr-card').classList.add('hidden');
    }
    
    imageResults.scrollIntoView({ behavior: 'smooth' });
}

// Mostrar rostros detectados
function displayFaces(faces, count) {
    const container = document.getElementById('faces-list');
    
    if (count === 0) {
        container.innerHTML = '<p class="text-slate-400">No se detectaron rostros</p>';
        return;
    }
    
    container.innerHTML = faces.map((face, i) => {
        const topEmotion = face.emotions[0];
        const emotionEmojis = {
            'HAPPY': '😊',
            'SAD': '😢',
            'ANGRY': '😠',
            'CONFUSED': '😕',
            'DISGUSTED': '🤢',
            'SURPRISED': '😲',
            'CALM': '😌',
            'FEAR': '😨'
        };
        
        return `
            <div class="mb-4 p-4 bg-slate-800 rounded-lg border border-slate-600">
                <p class="font-medium text-blue-400 mb-2">Rostro #${i + 1}</p>
                <div class="text-sm text-slate-300 space-y-1">
                    <p>• Emoción: ${emotionEmojis[topEmotion.type] || '😐'} ${topEmotion.type} (${topEmotion.confidence.toFixed(1)}%)</p>
                    ${face.age_range ? `<p>• Edad: ${face.age_range.Low}-${face.age_range.High} años</p>` : ''}
                    ${face.gender ? `<p>• Género: ${face.gender.Value} (${face.gender.Confidence.toFixed(1)}%)</p>` : ''}
                    <p>• Sonrisa: ${face.smile ? 'Sí' : 'No'}</p>
                </div>
            </div>
        `;
    }).join('');
}

// Mostrar objetos detectados
function displayObjects(labels) {
    const container = document.getElementById('objects-list');
    
    container.innerHTML = labels.slice(0, 15).map(label => `
        <span class="inline-block px-3 py-1 bg-blue-600 text-white rounded-full text-sm">
            ${label.name} <span class="opacity-75">${label.confidence.toFixed(0)}%</span>
        </span>
    `).join('');
}

// Mostrar texto detectado por OCR
function displayTextOCR(text) {
    const card = document.getElementById('text-ocr-card');
    const content = document.getElementById('text-ocr-content');
    
    card.classList.remove('hidden');
    content.textContent = text;
}

// Mostrar mensaje de error en análisis de imagen
function showImageError(msg) {
    const errorP = imageErrorMessage.querySelector('p');
    errorP.textContent = `❌ ${msg}`;
    imageErrorMessage.classList.remove('hidden');
    imageErrorMessage.scrollIntoView({ behavior: 'smooth' });
}