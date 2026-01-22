import { createRouter, createWebHistory } from 'vue-router'
import NexusRoot from '../views/NexusRoot.vue'
import ShadowDashboard from '../views/ShadowDashboard.vue'
import Uplink from '../views/Uplink.vue'
import GenesisDashboard from '../views/GenesisDashboard.vue'
import Library from '../views/Library.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: NexusRoot
  },
  {
    path: '/shadow-ops',
    name: 'ShadowDashboard',
    component: ShadowDashboard
  },
  {
    path: '/uplink',
    name: 'Uplink',
    component: Uplink
  },
  {
    path: '/dashboard',
    name: 'GenesisDashboard',
    component: GenesisDashboard
  },
  {
    path: '/library',
    name: 'Library',
    component: Library
  },
  {
    path: '/central-command',
    name: 'CentralCommand',
    component: () => import('../views/CentralCommand.vue')
  },
  {
    path: '/mission/:id',
    name: 'MissionView',
    component: () => import('../views/MissionView.vue')
  },
  {
    path: '/grimoire/:id',
    name: 'Grimoire',
    component: () => import('../views/Grimoire.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
