import { createRouter, createWebHistory } from 'vue-router'

import { TOKEN_STORAGE_KEY } from '../lib/api'
import DashboardView from '../views/DashboardView.vue'
import ItineraryView from '../views/ItineraryView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: LoginView,
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView,
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: DashboardView,
      meta: { requiresAuth: true },
    },
    {
      path: '/trips/:tripId',
      name: 'trip-detail',
      component: ItineraryView,
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach((to) => {
  const hasToken = Boolean(localStorage.getItem(TOKEN_STORAGE_KEY))

  if (to.meta.requiresAuth && !hasToken) {
    return { name: 'login' }
  }

  if (hasToken && (to.name === 'login' || to.name === 'register' || to.name === 'home')) {
    return { name: 'dashboard' }
  }

  if (to.name === 'home') {
    return hasToken ? { name: 'dashboard' } : { name: 'login' }
  }

  return true
})

export default router
