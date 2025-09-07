<template>
  <div class="knowledge-container h-100 p-4">
    <div class="container-fluid h-100">
      <div class="row h-100">
        <!-- Left Panel - Document List -->
        <div class="col-md-4">
          <div class="card h-100">
            <div class="card-header bg-info text-white d-flex justify-content-between align-items-center">
              <h6 class="mb-0">
                <i class="bi bi-book me-2"></i>
                Knowledge Base
              </h6>
              <button class="btn btn-sm btn-light" @click="showCreateModal = true">
                <i class="bi bi-plus"></i>
              </button>
            </div>
            <div class="card-body p-0">
              <!-- Search -->
              <div class="p-3 border-bottom">
                <div class="input-group">
                  <input
                    v-model="searchQuery"
                    type="text"
                    class="form-control"
                    placeholder="Search documents..."
                    @keyup.enter="searchDocuments"
                  >
                  <button class="btn btn-outline-secondary" @click="searchDocuments">
                    <i class="bi bi-search"></i>
                  </button>
                </div>
              </div>
              
              <!-- Category Filter -->
              <div class="p-3 border-bottom">
                <select v-model="selectedCategory" @change="loadDocuments" class="form-select form-select-sm">
                  <option value="">All Categories</option>
                  <option v-for="category in categories" :key="category" :value="category">
                    {{ category }}
                  </option>
                </select>
              </div>
              
              <!-- Document List -->
              <div class="overflow-auto" style="max-height: calc(100vh - 300px);">
                <div v-if="isLoading" class="text-center p-3">
                  <div class="spinner-border text-info" role="status">
                    <span class="visually-hidden">Loading...</span>
                  </div>
                </div>
                <div v-else-if="documents.length === 0" class="text-center text-muted p-3">
                  No documents found
                </div>
                <div v-else>
                  <div
                    v-for="doc in documents"
                    :key="doc.id"
                    class="document-item p-3 border-bottom cursor-pointer"
                    :class="{ active: selectedDocument?.id === doc.id }"
                    @click="selectDocument(doc)"
                  >
                    <div class="d-flex justify-content-between align-items-start">
                      <div class="flex-grow-1">
                        <h6 class="mb-1">{{ doc.title }}</h6>
                        <small class="text-muted">{{ doc.category }}</small>
                        <div class="small text-muted mt-1">
                          {{ formatDate(doc.updated_at) }}
                        </div>
                      </div>
                      <div class="dropdown">
                        <button
                          class="btn btn-sm btn-outline-secondary dropdown-toggle"
                          type="button"
                          :id="`dropdown-${doc.id}`"
                          data-bs-toggle="dropdown"
                        >
                          <i class="bi bi-three-dots"></i>
                        </button>
                        <ul class="dropdown-menu">
                          <li>
                            <a class="dropdown-item" href="#" @click.prevent="editDocument(doc)">
                              <i class="bi bi-pencil me-2"></i>Edit
                            </a>
                          </li>
                          <li>
                            <a class="dropdown-item text-danger" href="#" @click.prevent="deleteDocument(doc.id)">
                              <i class="bi bi-trash me-2"></i>Delete
                            </a>
                          </li>
                        </ul>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Right Panel - Document Content -->
        <div class="col-md-8">
          <div class="card h-100">
            <div class="card-header bg-info text-white">
              <h6 class="mb-0">
                <i class="bi bi-file-text me-2"></i>
                {{ selectedDocument ? selectedDocument.title : 'Select a document' }}
              </h6>
            </div>
            <div class="card-body">
              <div v-if="!selectedDocument" class="text-center text-muted mt-5">
                <i class="bi bi-file-text display-1 opacity-25"></i>
                <h5 class="mt-3">Select a document to view</h5>
                <p>Choose a document from the list or create a new one</p>
                <button class="btn btn-info" @click="showCreateModal = true">
                  <i class="bi bi-plus me-2"></i>
                  Create New Document
                </button>
              </div>
              <div v-else>
                <div class="mb-3">
                  <span class="badge bg-secondary">{{ selectedDocument.category }}</span>
                  <small class="text-muted ms-2">
                    Created: {{ formatDate(selectedDocument.created_at) }}
                  </small>
                </div>
                <div class="document-content">
                  <pre class="bg-light p-3 rounded" style="white-space: pre-wrap;">{{ selectedDocument.content }}</pre>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Create/Edit Modal -->
    <div class="modal fade" :class="{ show: showCreateModal }" :style="{ display: showCreateModal ? 'block' : 'none' }">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              {{ editingDocument ? 'Edit Document' : 'Create New Document' }}
            </h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="saveDocument">
              <div class="mb-3">
                <label class="form-label">Title *</label>
                <input
                  v-model="documentForm.title"
                  type="text"
                  class="form-control"
                  required
                >
              </div>
              <div class="mb-3">
                <label class="form-label">Category</label>
                <input
                  v-model="documentForm.category"
                  type="text"
                  class="form-control"
                  placeholder="e.g., tutorial, reference, guide"
                >
              </div>
              <div class="mb-3">
                <label class="form-label">Content *</label>
                <textarea
                  v-model="documentForm.content"
                  class="form-control"
                  rows="15"
                  required
                ></textarea>
              </div>
            </form>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeModal">Cancel</button>
            <button type="button" class="btn btn-info" @click="saveDocument" :disabled="isSaving">
              <span v-if="isSaving" class="spinner-border spinner-border-sm me-2"></span>
              {{ isSaving ? 'Saving...' : 'Save' }}
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Modal Backdrop -->
    <div v-if="showCreateModal" class="modal-backdrop fade show"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

const documents = ref([])
const categories = ref([])
const selectedDocument = ref(null)
const selectedCategory = ref('')
const searchQuery = ref('')
const isLoading = ref(false)
const showCreateModal = ref(false)
const editingDocument = ref(null)
const isSaving = ref(false)

const documentForm = ref({
  title: '',
  category: '',
  content: ''
})

const loadDocuments = async () => {
  isLoading.value = true
  try {
    const params = new URLSearchParams()
    if (selectedCategory.value) {
      params.append('category', selectedCategory.value)
    }
    
    const response = await axios.get(`${API_BASE_URL}/knowledge/documents?${params}`)
    documents.value = response.data
  } catch (error) {
    console.error('Failed to load documents:', error)
  } finally {
    isLoading.value = false
  }
}

const loadCategories = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/knowledge/categories`)
    categories.value = response.data.categories
  } catch (error) {
    console.error('Failed to load categories:', error)
  }
}

const searchDocuments = async () => {
  if (!searchQuery.value.trim()) {
    loadDocuments()
    return
  }
  
  isLoading.value = true
  try {
    const response = await axios.post(`${API_BASE_URL}/knowledge/search`, {
      query: searchQuery.value,
      category: selectedCategory.value || undefined
    })
    documents.value = response.data.documents
  } catch (error) {
    console.error('Search failed:', error)
  } finally {
    isLoading.value = false
  }
}

const selectDocument = (doc) => {
  selectedDocument.value = doc
}

const editDocument = (doc) => {
  editingDocument.value = doc
  documentForm.value = {
    title: doc.title,
    category: doc.category,
    content: doc.content
  }
  showCreateModal.value = true
}

const saveDocument = async () => {
  if (!documentForm.value.title.trim() || !documentForm.value.content.trim()) {
    return
  }
  
  isSaving.value = true
  try {
    if (editingDocument.value) {
      // Update existing document
      const response = await axios.put(
        `${API_BASE_URL}/knowledge/documents/${editingDocument.value.id}`,
        documentForm.value
      )
      selectedDocument.value = response.data
    } else {
      // Create new document
      await axios.post(`${API_BASE_URL}/knowledge/documents`, documentForm.value)
    }
    
    closeModal()
    await loadDocuments()
    await loadCategories()
  } catch (error) {
    console.error('Failed to save document:', error)
  } finally {
    isSaving.value = false
  }
}

const deleteDocument = async (docId) => {
  if (!confirm('Are you sure you want to delete this document?')) {
    return
  }
  
  try {
    await axios.delete(`${API_BASE_URL}/knowledge/documents/${docId}`)
    
    if (selectedDocument.value?.id === docId) {
      selectedDocument.value = null
    }
    
    await loadDocuments()
    await loadCategories()
  } catch (error) {
    console.error('Failed to delete document:', error)
  }
}

const closeModal = () => {
  showCreateModal.value = false
  editingDocument.value = null
  documentForm.value = {
    title: '',
    category: '',
    content: ''
  }
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString()
}

const createSampleDocuments = async () => {
  try {
    await axios.post(`${API_BASE_URL}/knowledge/documents/bulk`)
    await loadDocuments()
    await loadCategories()
  } catch (error) {
    console.error('Failed to create sample documents:', error)
  }
}

onMounted(async () => {
  await loadDocuments()
  await loadCategories()
  
  // Create sample documents if none exist
  if (documents.value.length === 0) {
    await createSampleDocuments()
  }
})
</script>

<style scoped>
.knowledge-container {
  background-color: #f8f9fa;
}

.document-item {
  cursor: pointer;
  transition: background-color 0.2s;
}

.document-item:hover {
  background-color: #f8f9fa;
}

.document-item.active {
  background-color: #e3f2fd;
  border-left: 4px solid #0dcaf0;
}

.document-content {
  max-height: calc(100vh - 250px);
  overflow-y: auto;
}

.modal.show {
  display: block !important;
}

.form-control:focus {
  border-color: #0dcaf0;
  box-shadow: 0 0 0 0.2rem rgba(13, 202, 240, 0.25);
}
</style>
