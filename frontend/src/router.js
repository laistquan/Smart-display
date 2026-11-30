import { createRouter, createWebHistory } from 'vue-router';
import Display from './views/Display.vue';
import Admin from './views/Admin.vue';
import Login from './views/Login.vue';
import api from './api';

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/display' },
    { path: '/display', component: Display },
    { path: '/login', component: Login },
    { path: '/admin', component: Admin, meta: { requiresAuth: true } }
  ]
});

router.beforeEach(async (to, from, next) => {
  if (to.meta.requiresAuth) {
    const isAuthenticated = sessionStorage.getItem('auth_user');
    if (!isAuthenticated) return next('/login');

    try {
      // Asynchronously verify credentials with backend
      await api.checkAuth();
      next();
    } catch (error) {
      console.error('Auth verification failed:', error);
      sessionStorage.removeItem('auth_user');
      sessionStorage.removeItem('auth_pass');
      next('/login');
    }
  } else {
    next();
  }
});

export default router;