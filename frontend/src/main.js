import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import './styles/theme.css';

const app = createApp(App);
app.use(router);
app.mount('#app');

if (import.meta.env.PROD && 'serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch((error) => {
      console.warn('[app] service worker registration failed:', error.message);
    });
  });
}