<template>
  <div class="login-container">
    <div class="login-box">
      <h2>Admin Login</h2>
      <p>Please enter your credentials to access the dashboard.</p>
      
      <form @submit.prevent="handleLogin">
        <div class="input-group">
          <label for="username">Username</label>
          <input id="username" v-model="username" type="text" autocomplete="username" required :disabled="isLoading" />
        </div>
        <div class="input-group">
          <label for="password">Password</label>
          <input id="password" v-model="password" type="password" autocomplete="current-password" required :disabled="isLoading" />
        </div>
        
        <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
        
        <button type="submit" class="btn-login" :disabled="isLoading">
          {{ isLoading ? 'Verifying...' : 'Login' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import api from '../api';

const router = useRouter();
const username = ref('');
const password = ref('');
const errorMsg = ref('');
const isLoading = ref(false);

onMounted(async () => {
  if (!sessionStorage.getItem('auth_user') || !sessionStorage.getItem('auth_pass')) return;
  try {
    await api.checkAuth();
    router.replace('/admin');
  } catch {
    sessionStorage.removeItem('auth_user');
    sessionStorage.removeItem('auth_pass');
  }
});

const handleLogin = async () => {
  errorMsg.value = '';

  const trimmedUsername = username.value.trim();
  if (!trimmedUsername || !password.value) {
    errorMsg.value = 'Please enter both username and password.';
    return;
  }

  isLoading.value = true;

  // Temporarily save to session for the interceptor to pick up
  sessionStorage.setItem('auth_user', trimmedUsername);
  sessionStorage.setItem('auth_pass', password.value);

  try {
    // Send probe request to backend to verify
    await api.checkAuth();
    router.push('/admin');
  } catch (error) {
    console.error('Login failed:', error);
    if (error.response?.status === 401) {
      errorMsg.value = 'Invalid username or password.';
    } else if (error.code === 'ECONNABORTED') {
      errorMsg.value = 'The server took too long to respond. Please try again.';
    } else if (!error.response) {
      errorMsg.value = 'Cannot reach the server. Check that the backend is running.';
    } else {
      errorMsg.value = `Login failed (HTTP ${error.response.status}).`;
    }
    sessionStorage.removeItem('auth_user');
    sessionStorage.removeItem('auth_pass');
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.login-container { display: flex; justify-content: center; align-items: center; height: 100vh; background-color: #f0f2f5; }
.login-box { background: #fff; padding: 40px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1); width: 100%; max-width: 400px; }
h2 { margin-top: 0; color: #1a1f3a; text-align: center; }
p { color: #555; text-align: center; margin-bottom: 24px; font-size: 14px; }
.input-group { margin-bottom: 20px; display: flex; flex-direction: column; gap: 8px; }
.input-group label { font-size: 14px; font-weight: 500; color: #333; }
.input-group input { padding: 10px; border: 1px solid #ccc; border-radius: 6px; outline: none; }
.input-group input:focus { border-color: #1a73e8; }
.error-msg { color: #ef5350; font-size: 14px; margin-bottom: 16px; text-align: center; }
.btn-login { width: 100%; padding: 12px; background: #1a73e8; color: #fff; border: none; border-radius: 6px; font-size: 16px; font-weight: 600; cursor: pointer; transition: background 0.2s; }
.btn-login:hover { background: #1557b0; }
.btn-login:disabled { background: #b0bec5; cursor: not-allowed; }
</style>