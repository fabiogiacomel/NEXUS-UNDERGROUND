import { createRouter, createWebHistory } from 'vue-router'
import Terminal from '../components/Terminal.vue'

// Basic routes
const routes = [
  {
    path: '/',
    name: 'Home',
    component: Terminal
  },
  {
      path: '/library',
      name: 'Library',
      component: { template: '<div>Nexus Alexandria (Coming Soon)</div>' } // Placeholder
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
