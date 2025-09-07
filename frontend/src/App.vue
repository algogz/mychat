<template>
  <div id="app" class="d-flex vh-100">
    <!-- Sidebar -->
    <div class="sidebar bg-dark text-white d-flex flex-column" style="width: 260px;">
      <!-- Header -->
      <div class="p-3 border-bottom border-secondary">
        <h5 class="mb-0">MyChat</h5>
      </div>
      
      <!-- New Chat Button -->
      <div class="p-3">
        <button 
          class="btn btn-outline-light w-100 d-flex align-items-center justify-content-center"
          @click="startNewChat"
        >
          <i class="bi bi-plus me-2"></i>
          New chat
        </button>
      </div>
      
      <!-- Navigation -->
      <nav class="flex-grow-1 px-3">
        <ul class="nav nav-pills flex-column">
          <li class="nav-item mb-2">
            <router-link 
              to="/chat" 
              class="nav-link text-white"
              :class="{ active: $route.path === '/chat' }"
            >
              <i class="bi bi-chat-dots me-2"></i>
              Chat
            </router-link>
          </li>
          <li class="nav-item mb-2">
            <router-link 
              to="/translate" 
              class="nav-link text-white"
              :class="{ active: $route.path === '/translate' }"
            >
              <i class="bi bi-translate me-2"></i>
              Translate
            </router-link>
          </li>
          <li class="nav-item mb-2">
            <router-link 
              to="/email" 
              class="nav-link text-white"
              :class="{ active: $route.path === '/email' }"
            >
              <i class="bi bi-envelope me-2"></i>
              Email
            </router-link>
          </li>
          <li class="nav-item mb-2">
            <router-link 
              to="/knowledge" 
              class="nav-link text-white"
              :class="{ active: $route.path === '/knowledge' }"
            >
              <i class="bi bi-book me-2"></i>
              Knowledge
            </router-link>
          </li>
        </ul>
      </nav>
      
      <!-- Chat History -->
      <div class="flex-grow-1 px-3 overflow-auto" v-if="$route.path === '/chat'">
        <h6 class="text-muted small mb-2">Recent Chats</h6>
        <div 
          v-for="session in chatSessions" 
          :key="session.session_id"
          class="chat-history-item p-2 rounded mb-1 cursor-pointer"
          :class="{ active: currentSessionId === session.session_id }"
          @click="loadChatSession(session.session_id)"
        >
          <div class="small text-truncate">{{ session.title }}</div>
        </div>
      </div>
    </div>
    
    <!-- Main Content -->
    <div class="flex-grow-1 d-flex flex-column bg-light">
      <router-view />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useChatStore } from './stores/chat'

const router = useRouter()
const chatStore = useChatStore()

const chatSessions = ref([])
const currentSessionId = ref('')

const startNewChat = () => {
  chatStore.startNewSession()
  router.push('/chat')
}

const loadChatSession = (sessionId: string) => {
  currentSessionId.value = sessionId
  chatStore.loadSession(sessionId)
}

onMounted(async () => {
  // Load chat sessions if on chat page
  if (router.currentRoute.value.path === '/chat') {
    await chatStore.loadSessions()
    chatSessions.value = chatStore.sessions
  }
})
</script>

<style scoped>
.sidebar {
  min-height: 100vh;
}

.nav-link {
  border-radius: 8px;
  transition: all 0.2s;
}

.nav-link:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.nav-link.active {
  background-color: #0d6efd;
}

.chat-history-item {
  cursor: pointer;
  transition: all 0.2s;
  background-color: rgba(255, 255, 255, 0.05);
}

.chat-history-item:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.chat-history-item.active {
  background-color: rgba(13, 110, 253, 0.3);
}

#app {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}
</style>
