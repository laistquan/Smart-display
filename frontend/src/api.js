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
  getAnnouncements: () => api.get('/announcements', { timeout: 8000 }),
  createAnnouncement: (payload) => api.post('/announcements', payload),
  updateAnnouncement: (id, payload) => api.put(`/announcements/${id}`, payload),
  deleteAnnouncement: (id) => api.delete(`/announcements/${id}`),
  getWeather: (params = {}) => api.get('/data/weather', { params, timeout: 5000 }),
  getMetro: (params = {}) => api.get('/data/metro', { params, timeout: 5000 }),
  getTransitLines: (params = {}) =>
    api.get('/data/metro/lines', { params, timeout: 8000 }),
  getDisplayConfig: (deviceKey) =>
    api.get(deviceKey ? `/display/${encodeURIComponent(deviceKey)}` : '/display', {
      timeout: 8000
    }),
  getDevices: () => api.get('/devices', { timeout: 8000 }),
  createDevice: (payload) => api.post('/devices', payload),
  updateDevice: (id, payload) => api.put(`/devices/${id}`, payload),
  deleteDevice: (id) => api.delete(`/devices/${id}`),
  getLayouts: () => api.get('/layouts', { timeout: 8000 }),
  createLayout: (payload) => api.post('/layouts', payload),
  updateLayout: (id, payload) => api.put(`/layouts/${id}`, payload),
  deleteLayout: (id) => api.delete(`/layouts/${id}`),
  createZone: (layoutId, payload) => api.post(`/layouts/${layoutId}/zones`, payload),
  updateZone: (id, payload) => api.put(`/zones/${id}`, payload),
  deleteZone: (id) => api.delete(`/zones/${id}`),
  saveZonePlaylist: (zoneId, items) => api.put(`/zones/${zoneId}/playlist`, { items }),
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
