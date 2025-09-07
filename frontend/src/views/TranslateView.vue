<template>
  <div class="translate-container h-100 p-4">
    <div class="container-fluid h-100">
      <div class="row h-100">
        <div class="col-12">
          <div class="card h-100">
            <div class="card-header bg-primary text-white">
              <h5 class="mb-0">
                <i class="bi bi-translate me-2"></i>
                Translation
              </h5>
            </div>
            <div class="card-body d-flex flex-column">
              <!-- Language Selection -->
              <div class="row mb-3">
                <div class="col-md-5">
                  <label class="form-label">From</label>
                  <select v-model="sourceLanguage" class="form-select">
                    <option value="auto">Auto-detect</option>
                    <option v-for="lang in languages" :key="lang.code" :value="lang.code">
                      {{ lang.name }}
                    </option>
                  </select>
                </div>
                <div class="col-md-2 d-flex align-items-end justify-content-center">
                  <button class="btn btn-outline-secondary" @click="swapLanguages">
                    <i class="bi bi-arrow-left-right"></i>
                  </button>
                </div>
                <div class="col-md-5">
                  <label class="form-label">To</label>
                  <select v-model="targetLanguage" class="form-select">
                    <option v-for="lang in languages" :key="lang.code" :value="lang.code">
                      {{ lang.name }}
                    </option>
                  </select>
                </div>
              </div>
              
              <!-- Translation Areas -->
              <div class="row flex-grow-1">
                <div class="col-md-6">
                  <label class="form-label">Original Text</label>
                  <textarea
                    v-model="originalText"
                    class="form-control h-100"
                    placeholder="Enter text to translate..."
                    style="min-height: 300px; resize: none;"
                  ></textarea>
                </div>
                <div class="col-md-6">
                  <label class="form-label">Translation</label>
                  <div class="position-relative h-100">
                    <textarea
                      v-model="translatedText"
                      class="form-control h-100"
                      placeholder="Translation will appear here..."
                      style="min-height: 300px; resize: none;"
                      readonly
                    ></textarea>
                    <div v-if="isTranslating" class="position-absolute top-50 start-50 translate-middle">
                      <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Translating...</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              
              <!-- Action Buttons -->
              <div class="row mt-3">
                <div class="col-12 d-flex justify-content-center gap-2">
                  <button 
                    class="btn btn-primary"
                    @click="translateText"
                    :disabled="!originalText.trim() || isTranslating"
                  >
                    <i class="bi bi-translate me-2"></i>
                    Translate
                  </button>
                  <button 
                    class="btn btn-outline-secondary"
                    @click="clearText"
                  >
                    <i class="bi bi-x-circle me-2"></i>
                    Clear
                  </button>
                  <button 
                    class="btn btn-outline-success"
                    @click="copyTranslation"
                    :disabled="!translatedText"
                  >
                    <i class="bi bi-clipboard me-2"></i>
                    Copy
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

const originalText = ref('')
const translatedText = ref('')
const sourceLanguage = ref('auto')
const targetLanguage = ref('en')
const isTranslating = ref(false)
const languages = ref([
  { code: 'en', name: 'English' },
  { code: 'zh', name: 'Chinese' },
  { code: 'es', name: 'Spanish' },
  { code: 'fr', name: 'French' },
  { code: 'de', name: 'German' },
  { code: 'ja', name: 'Japanese' },
  { code: 'ko', name: 'Korean' }
])

const translateText = async () => {
  if (!originalText.value.trim()) return
  
  isTranslating.value = true
  try {
    const response = await axios.post(`${API_BASE_URL}/translate/`, {
      text: originalText.value,
      source_lang: sourceLanguage.value,
      target_lang: targetLanguage.value
    })
    
    translatedText.value = response.data.translated_text
  } catch (error) {
    console.error('Translation failed:', error)
    translatedText.value = 'Translation failed. Please try again.'
  } finally {
    isTranslating.value = false
  }
}

const swapLanguages = () => {
  if (sourceLanguage.value === 'auto') return
  
  const temp = sourceLanguage.value
  sourceLanguage.value = targetLanguage.value
  targetLanguage.value = temp
  
  // Also swap the text
  const tempText = originalText.value
  originalText.value = translatedText.value
  translatedText.value = tempText
}

const clearText = () => {
  originalText.value = ''
  translatedText.value = ''
}

const copyTranslation = async () => {
  try {
    await navigator.clipboard.writeText(translatedText.value)
    // You could show a toast notification here
  } catch (error) {
    console.error('Failed to copy text:', error)
  }
}

const loadLanguages = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/translate/languages`)
    languages.value = response.data.languages
  } catch (error) {
    console.error('Failed to load languages:', error)
  }
}

// Auto-translate when text changes (with debounce)
let translateTimeout: number
watch(originalText, () => {
  if (translateTimeout) {
    clearTimeout(translateTimeout)
  }
  
  if (originalText.value.trim()) {
    translateTimeout = setTimeout(() => {
      translateText()
    }, 1000) // 1 second debounce
  } else {
    translatedText.value = ''
  }
})

onMounted(() => {
  loadLanguages()
})
</script>

<style scoped>
.translate-container {
  background-color: #f8f9fa;
}

.form-control:focus {
  border-color: #0d6efd;
  box-shadow: 0 0 0 0.2rem rgba(13, 110, 253, 0.25);
}

.btn:disabled {
  opacity: 0.6;
}
</style>
