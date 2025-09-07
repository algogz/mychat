import { createRouter, createWebHistory } from 'vue-router'
import ChatView from '../views/ChatView.vue'
import TranslateView from '../views/TranslateView.vue'
import EmailView from '../views/EmailView.vue'
import KnowledgeView from '../views/KnowledgeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/chat'
    },
    {
      path: '/chat',
      name: 'chat',
      component: ChatView
    },
    {
      path: '/translate',
      name: 'translate',
      component: TranslateView
    },
    {
      path: '/email',
      name: 'email',
      component: EmailView
    },
    {
      path: '/knowledge',
      name: 'knowledge',
      component: KnowledgeView
    }
  ]
})

export default router
