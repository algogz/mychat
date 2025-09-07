<template>
  <div class="email-container h-100 p-4">
    <div class="container-fluid h-100">
      <div class="row h-100">
        <div class="col-12">
          <div class="card h-100">
            <div class="card-header bg-success text-white">
              <h5 class="mb-0">
                <i class="bi bi-envelope me-2"></i>
                Email Composer
              </h5>
            </div>
            <div class="card-body">
              <form @submit.prevent="sendEmail">
                <!-- Recipients -->
                <div class="row mb-3">
                  <div class="col-md-6">
                    <label class="form-label">To *</label>
                    <input
                      v-model="emailData.to"
                      type="email"
                      class="form-control"
                      placeholder="recipient@example.com"
                      required
                      multiple
                    >
                    <div class="form-text">Separate multiple emails with commas</div>
                  </div>
                  <div class="col-md-3">
                    <label class="form-label">CC</label>
                    <input
                      v-model="emailData.cc"
                      type="email"
                      class="form-control"
                      placeholder="cc@example.com"
                      multiple
                    >
                  </div>
                  <div class="col-md-3">
                    <label class="form-label">BCC</label>
                    <input
                      v-model="emailData.bcc"
                      type="email"
                      class="form-control"
                      placeholder="bcc@example.com"
                      multiple
                    >
                  </div>
                </div>
                
                <!-- Subject -->
                <div class="mb-3">
                  <label class="form-label">Subject *</label>
                  <input
                    v-model="emailData.subject"
                    type="text"
                    class="form-control"
                    placeholder="Email subject"
                    required
                  >
                </div>
                
                <!-- Template Selection -->
                <div class="mb-3">
                  <label class="form-label">Template</label>
                  <div class="d-flex gap-2">
                    <select v-model="selectedTemplate" class="form-select">
                      <option value="">Select a template...</option>
                      <option v-for="template in templates" :key="template.name" :value="template">
                        {{ template.name }}
                      </option>
                    </select>
                    <button 
                      type="button" 
                      class="btn btn-outline-primary"
                      @click="applyTemplate"
                      :disabled="!selectedTemplate"
                    >
                      Apply
                    </button>
                  </div>
                </div>
                
                <!-- Email Body -->
                <div class="mb-3">
                  <label class="form-label">Message *</label>
                  <textarea
                    v-model="emailData.body"
                    class="form-control"
                    rows="12"
                    placeholder="Type your email message here..."
                    required
                    style="resize: vertical;"
                  ></textarea>
                </div>
                
                <!-- Action Buttons -->
                <div class="d-flex justify-content-between">
                  <div>
                    <button 
                      type="button" 
                      class="btn btn-outline-secondary me-2"
                      @click="clearForm"
                    >
                      <i class="bi bi-x-circle me-2"></i>
                      Clear
                    </button>
                    <button 
                      type="button" 
                      class="btn btn-outline-info"
                      @click="validateEmails"
                    >
                      <i class="bi bi-check-circle me-2"></i>
                      Validate Emails
                    </button>
                  </div>
                  <button 
                    type="submit" 
                    class="btn btn-success"
                    :disabled="isSending || !isFormValid"
                  >
                    <span v-if="isSending" class="spinner-border spinner-border-sm me-2"></span>
                    <i v-else class="bi bi-send me-2"></i>
                    {{ isSending ? 'Sending...' : 'Send Email' }}
                  </button>
                </div>
              </form>
              
              <!-- Status Messages -->
              <div v-if="statusMessage" class="mt-3">
                <div 
                  class="alert"
                  :class="{
                    'alert-success': statusType === 'success',
                    'alert-danger': statusType === 'error',
                    'alert-info': statusType === 'info'
                  }"
                >
                  {{ statusMessage }}
                </div>
              </div>
              
              <!-- Email Validation Results -->
              <div v-if="validationResults" class="mt-3">
                <div class="card">
                  <div class="card-header">
                    <h6 class="mb-0">Email Validation Results</h6>
                  </div>
                  <div class="card-body">
                    <div v-if="validationResults.valid.length > 0" class="mb-2">
                      <strong class="text-success">Valid emails ({{ validationResults.total_valid }}):</strong>
                      <ul class="mb-0">
                        <li v-for="email in validationResults.valid" :key="email">{{ email }}</li>
                      </ul>
                    </div>
                    <div v-if="validationResults.invalid.length > 0">
                      <strong class="text-danger">Invalid emails ({{ validationResults.total_invalid }}):</strong>
                      <ul class="mb-0">
                        <li v-for="email in validationResults.invalid" :key="email">{{ email }}</li>
                      </ul>
                    </div>
                  </div>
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
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

const emailData = ref({
  to: '',
  cc: '',
  bcc: '',
  subject: '',
  body: ''
})

const templates = ref([])
const selectedTemplate = ref(null)
const isSending = ref(false)
const statusMessage = ref('')
const statusType = ref('')
const validationResults = ref(null)

const isFormValid = computed(() => {
  return emailData.value.to.trim() && 
         emailData.value.subject.trim() && 
         emailData.value.body.trim()
})

const sendEmail = async () => {
  if (!isFormValid.value) return
  
  isSending.value = true
  statusMessage.value = ''
  
  try {
    // Parse email addresses
    const toEmails = emailData.value.to.split(',').map(email => email.trim()).filter(email => email)
    const ccEmails = emailData.value.cc ? emailData.value.cc.split(',').map(email => email.trim()).filter(email => email) : []
    const bccEmails = emailData.value.bcc ? emailData.value.bcc.split(',').map(email => email.trim()).filter(email => email) : []
    
    const payload = {
      to: toEmails,
      subject: emailData.value.subject,
      body: emailData.value.body,
      cc: ccEmails.length > 0 ? ccEmails : undefined,
      bcc: bccEmails.length > 0 ? bccEmails : undefined
    }
    
    const response = await axios.post(`${API_BASE_URL}/email/send`, payload)
    
    statusMessage.value = response.data.message
    statusType.value = 'success'
    
    // Clear form after successful send
    setTimeout(() => {
      clearForm()
    }, 2000)
    
  } catch (error) {
    console.error('Email sending failed:', error)
    statusMessage.value = error.response?.data?.detail || 'Failed to send email. Please try again.'
    statusType.value = 'error'
  } finally {
    isSending.value = false
  }
}

const loadTemplates = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/email/templates`)
    templates.value = response.data
  } catch (error) {
    console.error('Failed to load templates:', error)
  }
}

const applyTemplate = () => {
  if (selectedTemplate.value) {
    emailData.value.subject = selectedTemplate.value.subject
    emailData.value.body = selectedTemplate.value.body
  }
}

const clearForm = () => {
  emailData.value = {
    to: '',
    cc: '',
    bcc: '',
    subject: '',
    body: ''
  }
  selectedTemplate.value = null
  statusMessage.value = ''
  validationResults.value = null
}

const validateEmails = async () => {
  const allEmails = [
    ...emailData.value.to.split(',').map(email => email.trim()).filter(email => email),
    ...emailData.value.cc.split(',').map(email => email.trim()).filter(email => email),
    ...emailData.value.bcc.split(',').map(email => email.trim()).filter(email => email)
  ]
  
  if (allEmails.length === 0) {
    statusMessage.value = 'No email addresses to validate'
    statusType.value = 'info'
    return
  }
  
  try {
    const response = await axios.post(`${API_BASE_URL}/email/validate`, allEmails)
    validationResults.value = response.data
    
    if (response.data.total_invalid > 0) {
      statusMessage.value = `Found ${response.data.total_invalid} invalid email address(es)`
      statusType.value = 'error'
    } else {
      statusMessage.value = 'All email addresses are valid'
      statusType.value = 'success'
    }
  } catch (error) {
    console.error('Email validation failed:', error)
    statusMessage.value = 'Failed to validate email addresses'
    statusType.value = 'error'
  }
}

onMounted(() => {
  loadTemplates()
})
</script>

<style scoped>
.email-container {
  background-color: #f8f9fa;
}

.form-control:focus {
  border-color: #198754;
  box-shadow: 0 0 0 0.2rem rgba(25, 135, 84, 0.25);
}

.btn:disabled {
  opacity: 0.6;
}

.alert {
  border-radius: 8px;
}
</style>
