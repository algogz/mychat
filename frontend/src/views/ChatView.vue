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
               :class="message.role === 'user' ? 'bg-primary text-white' : 'bg-white border text-dark'">
            <div class="message-content" v-html="renderMarkdown(message.content)"></div>
            <div v-if="getAttachments(message.content).length" class="attachments mt-2">
              <div
                v-for="att in getAttachments(message.content)"
                :key="att.filename + att.code.slice(0,20)"
                class="attachment border rounded p-2 bg-light"
              >
                <div class="d-flex justify-content-between align-items-center mb-2">
                  <strong>{{ att.filename }}</strong>
                  <div>
                    <button class="btn btn-sm btn-outline-secondary me-2" @click="copyCode(att.code)">Copy</button>
                    <button class="btn btn-sm btn-outline-primary" @click="downloadAttachment(att)">Download</button>
                  </div>
                </div>
                <pre class="code-block"><code>{{ att.code }}</code></pre>
              </div>
            </div>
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
import { marked } from 'marked'
import hljs from 'highlight.js'
import 'highlight.js/styles/github-dark.css'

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

const parseTimestamp = (ts: string) => {
  if (!ts) return new Date()
  // If timestamp lacks timezone info, treat it as UTC to fix incorrect local rendering
  if (/([Zz]|[+\-]\d{2}:\d{2})$/.test(ts)) {
    return new Date(ts)
  }
  return new Date(ts + 'Z')
}

const formatTime = (timestamp: string) => {
  const dt = parseTimestamp(timestamp)
  return dt.toLocaleTimeString([], { 
    hour: '2-digit', 
    minute: '2-digit' 
  })
}

interface Attachment {
  filename: string
  language: string | null
  code: string
}

const attachmentRegex = /File:\s*([^\n\r]+)[\r\n]+```([\w+-]+)?[\r\n]+([\s\S]*?)```/g

const extractAttachments = (content: string): Attachment[] => {
  const out: Attachment[] = []
  if (!content) return out
  let match: RegExpExecArray | null
  while ((match = attachmentRegex.exec(content)) !== null) {
    out.push({
      filename: (match[1] || 'file.txt').trim(),
      language: (match[2] || '').trim() || null,
      code: (match[3] || '').replace(/\s+$/, '')
    })
  }
  return out
}

const getAttachments = (content: string): Attachment[] => extractAttachments(content)

const getMessageText = (content: string): string => {
  if (!content) return ''
  return content.replace(attachmentRegex, '').trim()
}

const renderMarkdown = (content: string) => {
  const rawHtml = marked.parse(getMessageText(content))
  const template = document.createElement('template')
  template.innerHTML = rawHtml.trim()
  template.content.querySelectorAll('pre').forEach((pre) => {
    const code = pre.querySelector('code')
    if (code) {
      hljs.highlightElement(code as HTMLElement)
      const copyButton = document.createElement('button')
      copyButton.className = 'copy-btn'
      copyButton.innerText = 'Copy'
      copyButton.onclick = () => copyCode(code.innerText)
      pre.appendChild(copyButton)
    }
  })
  return template.innerHTML
}

const downloadAttachment = (att: Attachment) => {
  const blob = new Blob([att.code], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = att.filename || 'file.txt'
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

const copyCode = async (code: string) => {
  try {
    await navigator.clipboard.writeText(code)
  } catch (e) {
    console.error('Failed to copy code:', e)
  }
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

/* Readability improvements */
.message-bubble {
  line-height: 1.5;
  white-space: pre-wrap; /* preserve line breaks in AI responses */
}

/* Ensure high-contrast text for assistant bubbles on white */
.message-bubble.bg-white,
.message-bubble.border,
.message-bubble.text-dark {
  color: #212529;
}

/* Inherit color and keep default weight for good legibility */
.message-content {
  color: inherit;
}

/* Make timestamps readable in both themes */
.message-bubble .message-time {
  opacity: 1 !important; /* override Bootstrap .opacity-75 utility */
  color: #6c757d;        /* readable on white backgrounds */
}

.message-bubble.bg-primary .message-time {
  color: rgba(255, 255, 255, 0.85); /* readable on primary background */
}

/* Attachments and code blocks */
.attachment {
  background-color: #f8f9fa;
}
.attachment .code-block {
  background-color: #f8f9fa;
  padding: 12px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 0;
  position: relative;
}

.message-content :deep(pre) {
  position: relative;
}

.message-content :deep(.copy-btn) {
  position: absolute;
  top: 8px;
  right: 8px;
  background-color: #6c757d;
  color: white;
  border: none;
  padding: 4px 8px;
  border-radius: 4px;
  cursor: pointer;
  opacity: 0;
  transition: opacity 0.2s;
}

.message-content :deep(pre:hover .copy-btn) {
  opacity: 1;
}

.attachment .code-block .copy-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  background-color: #6c757d;
  color: white;
  border: none;
  padding: 4px 8px;
  border-radius: 4px;
  cursor: pointer;
  opacity: 0;
  transition: opacity 0.2s;
}

.attachment .code-block:hover .copy-btn {
  opacity: 1;
}
</style>
