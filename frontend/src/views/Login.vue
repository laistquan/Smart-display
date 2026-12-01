<template>
  <div class="login-page">
    <section class="login-visual">
      <div class="visual-orb orb-one" aria-hidden="true"></div>
      <div class="visual-orb orb-two" aria-hidden="true"></div>

      <header class="visual-brand">
        <span class="visual-mark" aria-hidden="true">✦</span>
        <span>Smart Enterprise</span>
      </header>

      <div class="visual-copy">
        <p class="eyebrow">Workplace display platform</p>
        <h1>Make your workplace<br /><span>feel alive.</span></h1>
        <p class="lede">
          Company stories, live city data and team moments — together on one bright,
          welcoming screen.
        </p>
      </div>

      <div class="visual-cards" aria-hidden="true">
        <div class="visual-card card-weather">
          <span class="visual-icon">☀️</span>
          <strong>Live city</strong>
          <small>Weather &amp; transit</small>
        </div>
        <div class="visual-card card-culture">
          <span class="visual-icon">✦</span>
          <strong>Culture</strong>
          <small>Stories that connect</small>
        </div>
        <div class="visual-card card-people">
          <span class="visual-icon">💬</span>
          <strong>People</strong>
          <small>News &amp; celebrations</small>
        </div>
      </div>

      <p class="visual-foot">Designed for welcoming, connected offices.</p>
    </section>

    <section class="login-panel">
      <div class="login-card">
        <p class="eyebrow">Admin access</p>
        <h2>Welcome back</h2>
        <p class="login-sub">Sign in to manage screens, playlists and announcements.</p>

        <form @submit.prevent="handleLogin">
          <div class="input-group">
            <label for="username">Username</label>
            <input
              id="username"
              v-model="username"
              type="text"
              autocomplete="username"
              placeholder="Your username"
              required
              :disabled="isLoading"
            />
          </div>
          <div class="input-group">
            <label for="password">Password</label>
            <input
              id="password"
              v-model="password"
              type="password"
              autocomplete="current-password"
              placeholder="Your password"
              required
              :disabled="isLoading"
            />
          </div>

          <div v-if="errorMsg" class="error-msg" role="alert">{{ errorMsg }}</div>

          <button type="submit" class="btn-login" :disabled="isLoading">
            {{ isLoading ? 'Verifying…' : 'Login to dashboard' }}
          </button>
        </form>

        <p class="login-hint">Credentials stay in this browser tab only.</p>
      </div>
    </section>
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
.login-page {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(420px, 0.92fr);
  min-height: 100vh;
}

.login-visual {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 100vh;
  padding: clamp(28px, 5vw, 64px);
  overflow: hidden;
  border-right: 1px solid rgba(255, 255, 255, 0.8);
  background:
    radial-gradient(520px 440px at 8% 10%, rgba(255, 255, 255, 0.55), transparent 70%),
    radial-gradient(480px 420px at 92% 92%, rgba(172, 221, 255, 0.5), transparent 70%),
    linear-gradient(148deg, #ffd8c5 0%, #ffe7c8 48%, #e5f5ef 100%);
}

.visual-orb {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}

.orb-one {
  top: -80px;
  right: 12%;
  width: 220px;
  height: 220px;
  background: rgba(255, 255, 255, 0.34);
  filter: blur(2px);
}

.orb-two {
  bottom: 8%;
  left: -60px;
  width: 180px;
  height: 180px;
  background: rgba(255, 141, 112, 0.18);
  filter: blur(6px);
}

.visual-brand {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 17px;
  font-weight: 750;
  letter-spacing: -0.02em;
}

.visual-mark {
  display: grid;
  width: 40px;
  height: 40px;
  place-items: center;
  border-radius: 14px;
  background: linear-gradient(145deg, var(--coral), var(--apricot));
  box-shadow: 0 14px 28px -14px rgba(255, 107, 74, 0.8);
  color: #fff;
  font-size: 19px;
}

.visual-copy {
  position: relative;
  max-width: 620px;
  margin: 30px 0;
}

.eyebrow {
  margin: 0 0 12px;
  color: var(--coral-deep);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.2em;
  text-transform: uppercase;
}

.visual-copy h1 {
  margin: 0;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: clamp(44px, 6.1vw, 82px);
  font-weight: 780;
  letter-spacing: -0.06em;
  line-height: 0.96;
}

.visual-copy h1 span {
  color: var(--coral-deep);
}

.lede {
  max-width: 450px;
  margin: 22px 0 0;
  color: rgba(32, 36, 48, 0.68);
  font-size: clamp(14px, 1.25vw, 17px);
  line-height: 1.65;
}

.visual-cards {
  position: relative;
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.visual-card {
  display: flex;
  flex: 0 1 158px;
  flex-direction: column;
  gap: 3px;
  padding: 15px 16px;
  border: 1px solid rgba(255, 255, 255, 0.84);
  border-radius: 20px;
  box-shadow: var(--shadow-md);
  backdrop-filter: blur(14px);
}

.card-weather {
  background: rgba(255, 247, 227, 0.72);
}

.card-culture {
  background: rgba(255, 231, 224, 0.72);
}

.card-people {
  background: rgba(226, 248, 242, 0.72);
}

.visual-icon {
  margin-bottom: 5px;
  font-size: 20px;
}

.visual-card strong {
  color: var(--ink);
  font-size: 13px;
  font-weight: 750;
}

.visual-card small {
  color: var(--muted);
  font-size: 11px;
}

.visual-foot {
  position: relative;
  margin: 26px 0 0;
  color: rgba(32, 36, 48, 0.55);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.login-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  padding: clamp(24px, 4vw, 56px);
  background: rgba(255, 253, 249, 0.54);
  backdrop-filter: blur(22px);
}

.login-card {
  width: 100%;
  max-width: 420px;
  padding: clamp(26px, 3vw, 40px);
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-xl);
  background: rgba(255, 253, 249, 0.88);
  box-shadow: var(--shadow-xl);
}

.login-card h2 {
  margin: 0 0 8px;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: clamp(30px, 3vw, 38px);
  font-weight: 760;
  letter-spacing: -0.045em;
  line-height: 1.05;
}

.login-sub {
  margin: 0 0 28px;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.6;
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 17px;
}

.input-group label {
  color: var(--ink-soft);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.01em;
}

.input-group input {
  width: 100%;
  height: 50px;
  padding: 0 16px;
  border: 1px solid #e7ded1;
  border-radius: var(--radius-sm);
  background: #fffdf9;
  color: var(--ink);
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.input-group input::placeholder {
  color: #a9a294;
}

.input-group input:focus {
  border-color: rgba(255, 107, 74, 0.65);
  box-shadow: 0 0 0 4px rgba(255, 107, 74, 0.1);
}

.input-group input:disabled {
  background: #f6f0e7;
  cursor: not-allowed;
}

.error-msg {
  margin-bottom: 16px;
  padding: 11px 13px;
  border: 1px solid #ffd1c7;
  border-radius: var(--radius-xs);
  background: #fff2ee;
  color: #b8432f;
  font-size: 12px;
  line-height: 1.5;
}

.btn-login {
  width: 100%;
  height: 52px;
  border: 0;
  border-radius: var(--radius-sm);
  background: linear-gradient(135deg, var(--coral) 0%, #ff9567 100%);
  box-shadow: 0 18px 30px -18px rgba(255, 107, 74, 0.9);
  color: #fff;
  font-size: 14px;
  font-weight: 750;
  letter-spacing: 0.01em;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
}

.btn-login:hover {
  box-shadow: 0 22px 36px -18px rgba(255, 107, 74, 0.95);
  filter: saturate(1.05);
  transform: translateY(-1px);
}

.btn-login:active {
  transform: translateY(0);
}

.btn-login:disabled {
  background: #d8d0c4;
  box-shadow: none;
  cursor: not-allowed;
  transform: none;
}

.login-hint {
  margin: 18px 0 0;
  color: #9b9488;
  font-size: 11px;
  text-align: center;
}

@media (max-width: 900px) {
  .login-page {
    grid-template-columns: 1fr;
  }

  .login-visual {
    min-height: auto;
    padding: 28px 24px 34px;
    border-right: 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.8);
  }

  .visual-copy {
    margin: 34px 0 26px;
  }

  .visual-copy h1 {
    font-size: clamp(42px, 10vw, 66px);
  }

  .visual-cards {
    display: none;
  }

  .visual-foot {
    display: none;
  }

  .login-panel {
    min-height: auto;
    padding: 28px 20px 48px;
  }
}
</style>
