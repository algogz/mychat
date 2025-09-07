<template>
  <div class="chat-container d-flex flex-column h-100">
    <!-- Chat Messages Area -->
    <div class="chat-messages flex-grow-1 overflow-auto p-4" ref="messagesContainer">
      <div v-if="messages.length === 0" class="text-center text-muted mt-5">
        <h4>Welcome to MyChat</h4>
        <p>Start a conversation by typing a message below.</p>
      </div>
      
      <div v-for="message in messages" :key="message.id" class="message-wrapper mb-4">
        <div class="d-flex" :class="message.role === 'user' ? 'justify-content-end' : 'justify-content-start'">
          <div class="message-bubble p-3 rounded-3 max-width-70" 
               :class="message.role === 'user' ? 'bg-primary text-white' : 'bg-white border'">
            <div class="message-content">{{ message.content }}</div>
            <div class="message-time small opacity-75 mt-1">
              {{ formatTime(message.timestamp) }}
            </div>
          </div>
        </div>
      </div>
      
      <!-- Loading indicator -->
      <div v-if="isLoading" class="d-flex justify-content-start mb-4">
        <div class="message-bubble p-3 rounded-3 bg-white border">
          <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Input Area -->
    <div class="chat-input-area border-top bg-white p-4">
      <div class="container-fluid">
        <div class="row">
          <div class="col">
            <div class="input-group">
              <textarea
                v-model="newMessage"
                @keydown.enter.prevent="handleEnter"
                class="form-control"
                placeholder="Type your message here..."
                rows="1"
                style="resize: none; max-height: 120px;"
                ref="messageInput"
                :disabled="isLoading"
              ></textarea>
              <button 
                class="btn btn-primary"
                @click="sendMessage"
                :disabled="!newMessage.trim() || isLoading"
              >
                <i class="bi bi-send"></i>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, onMounted, watch } from 'vue'
import { useChatStore } from '../stores/chat'

const chatStore = useChatStore()
const newMessage = ref('')
const messagesContainer = ref<HTMLElement>()
const messageInput = ref<HTMLTextAreaElement>()

const messages = computed(() => chatStore.messages)
const isLoading = computed(() => chatStore.isLoading)

const sendMessage = async () => {
  if (!newMessage.value.trim() || isLoading.value) return
  
  const message = newMessage.value.trim()
  newMessage.value = ''
  
  try {
    await chatStore.sendMessage(message)
    await scrollToBottom()
  } catch (error) {
    console.error('Failed to send message:', error)
    // You could show an error toast here
  }
}

const handleEnter = (event: KeyboardEvent) => {
  if (event.shiftKey) {
    // Allow new line with Shift+Enter
    return
  }
  sendMessage()
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const formatTime = (timestamp: string) => {
  return new Date(timestamp).toLocaleTimeString([], { 
    hour: '2-digit', 
    minute: '2-digit' 
  })
}

// Auto-resize textarea
const autoResize = () => {
  if (messageInput.value) {
    messageInput.value.style.height = 'auto'
    messageInput.value.style.height = messageInput.value.scrollHeight + 'px'
  }
}

// Watch for new messages and scroll to bottom
watch(messages, () => {
  scrollToBottom()
}, { deep: true })

// Watch for loading state changes
watch(isLoading, () => {
  scrollToBottom()
})

onMounted(() => {
  // Load existing sessions
  chatStore.loadSessions()
  
  // Focus on input
  if (messageInput.value) {
    messageInput.value.focus()
  }
})
</script>

<style scoped>
.chat-container {
  height: 100vh;
  background-color: #f8f9fa;
}

.chat-messages {
  background: linear-gradient(to bottom, #f8f9fa, #e9ecef);
}

.message-bubble {
  max-width: 70%;
  word-wrap: break-word;
}

.max-width-70 {
  max-width: 70%;
}

.chat-input-area {
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.1);
}

.form-control:focus {
  border-color: #0d6efd;
  box-shadow: 0 0 0 0.2rem rgba(13, 110, 253, 0.25);
}

/* Typing indicator animation */
.typing-indicator {
  display: flex;
  align-items: center;
  gap: 4px;
}

.typing-indicator span {
  height: 8px;
  width: 8px;
  background-color: #6c757d;
  border-radius: 50%;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) {
  animation-delay: -0.32s;
}

.typing-indicator span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes typing {
  0%, 80%, 100% {
    transform: scale(0.8);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

/* Custom scrollbar */
.chat-messages::-webkit-scrollbar {
  width: 6px;
}

.chat-messages::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>
