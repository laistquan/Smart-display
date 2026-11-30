import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 10000
});

// Interceptor: Dynamically attach Basic Auth credentials from sessionStorage
api.interceptors.request.use((config) => {
  const username = sessionStorage.getItem('auth_user');
  const password = sessionStorage.getItem('auth_pass');
  if (username && password) {
    config.auth = { username, password };
  }
  return config;
});

export default {
  checkAuth: () => api.get('/auth-check', { timeout: 5000 }),
  checkHealth: () => api.get('/health', { timeout: 3000 }),
  getContent: () => api.get('/content'),
  getContentByScreen: (type) => api.get(`/content/screen/${type}`, { timeout: 8000 }),
  deleteContent: (id) => api.delete(`/content/${id}`),
  getAds: () => api.get('/ad', { timeout: 8000 }),
  deleteAd: (id) => api.delete(`/ad/${id}`),
  getWeather: () => api.get('/data/weather', { timeout: 5000 }),
  getMetro: () => api.get('/data/metro', { timeout: 5000 }),
  uploadContent: (formData) =>
    api.post('/content', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000
    }),
  uploadAd: (formData) =>
    api.post('/ad', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000
    })
};
