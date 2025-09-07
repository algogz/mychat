import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

export interface ChatMessage {
  id: number
  content: string
  role: 'user' | 'assistant'
  timestamp: string
}

export interface ChatSession {
  id: number
  session_id: string
  title: string
  created_at: string
  updated_at: string
}

export const useChatStore = defineStore('chat', () => {
  const messages = ref<ChatMessage[]>([])
  const sessions = ref<ChatSession[]>([])
  const currentSessionId = ref<string>('')
  const isLoading = ref(false)

  const sendMessage = async (content: string) => {
    isLoading.value = true
    try {
      const response = await axios.post(`${API_BASE_URL}/chat/send`, {
        message: content,
        session_id: currentSessionId.value || undefined
      })
      
      messages.value = response.data.messages
      currentSessionId.value = response.data.session_id
      
      // Refresh sessions list
      await loadSessions()
      
      return response.data
    } catch (error) {
      console.error('Error sending message:', error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  const loadSessions = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/chat/sessions`)
      sessions.value = response.data
    } catch (error) {
      console.error('Error loading sessions:', error)
    }
  }

  const loadSession = async (sessionId: string) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/chat/sessions/${sessionId}/messages`)
      messages.value = response.data
      currentSessionId.value = sessionId
    } catch (error) {
      console.error('Error loading session:', error)
    }
  }

  const startNewSession = () => {
    messages.value = []
    currentSessionId.value = ''
  }

  const deleteSession = async (sessionId: string) => {
    try {
      await axios.delete(`${API_BASE_URL}/chat/sessions/${sessionId}`)
      await loadSessions()
      
      // If current session was deleted, start new session
      if (currentSessionId.value === sessionId) {
        startNewSession()
      }
    } catch (error) {
      console.error('Error deleting session:', error)
    }
  }

  return {
    messages,
    sessions,
    currentSessionId,
    isLoading,
    sendMessage,
    loadSessions,
    loadSession,
    startNewSession,
    deleteSession
  }
})
