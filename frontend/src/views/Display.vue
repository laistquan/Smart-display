<template>
  <div class="display-layout" role="main" aria-label="Smart Enterprise Information Display">
    <!-- Top Global Status Bar -->
    <header class="top-bar">
      <div class="brand">
        <span class="logo-icon" aria-hidden="true">◈</span>
        <span class="brand-name">Smart Enterprise Portal</span>
      </div>
      <div class="status-indicator" :class="{ offline: online === false, checking: online === null }" aria-live="polite">
        <span class="dot" aria-hidden="true"></span>
        <span>{{ statusLabel }}</span>
      </div>
    </header>

    <!-- Main Content Area -->
    <main class="main-grid">
      <CultureScreen class="area-culture" aria-label="Corporate Culture Display" />
      <ServiceScreen class="area-service" aria-label="Live Enterprise Services" />
      <AdScreen class="area-ad" aria-label="Advertisement Display" />
    </main>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue';
import CultureScreen from '../components/CultureScreen.vue';
import ServiceScreen from '../components/ServiceScreen.vue';
import AdScreen from '../components/AdScreen.vue';
import api from '../api';

const online = ref(null);
const statusLabel = computed(() => {
  if (online.value === true) return 'System Online';
  if (online.value === false) return 'System Offline · Retrying';
  return 'Connecting…';
});

let healthTimer = null;
let stopped = false;

async function probeHealth() {
  try {
    const response = await api.checkHealth();
    if (!stopped) online.value = response.data?.status === 'ok';
  } catch (error) {
    if (!stopped) online.value = false;
  }
}

onMounted(() => {
  probeHealth();
  healthTimer = setInterval(probeHealth, 30000);
});

onUnmounted(() => {
  stopped = true;
  clearInterval(healthTimer);
});
</script>

<style scoped>
.display-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #0f111a; /* Deep dark blue/grey */
  color: #fff;
  padding: 16px;
  gap: 16px;
  overflow: hidden;
}

/* Top Bar */
.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
  height: 40px;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 1px;
}
.logo-icon { color: #4fc3f7; font-size: 24px; }
.brand-name { color: #e2e8f0; }

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #8892b0;
}
.dot {
  width: 8px;
  height: 8px;
  background-color: #10b981;
  border-radius: 50%;
  box-shadow: 0 0 8px #10b981;
  transition: background-color 0.3s ease, box-shadow 0.3s ease;
}

.status-indicator.checking .dot {
  background-color: #f59e0b;
  box-shadow: 0 0 8px #f59e0b;
}

.status-indicator.offline .dot {
  background-color: #ef4444;
  box-shadow: 0 0 8px #ef4444;
}

.status-indicator.offline {
  color: #fca5a5;
}

/* Grid Layout */
.main-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  grid-template-rows: 1.2fr 1fr;
  gap: 16px;
  flex: 1;
  min-height: 0;
}

.area-culture { grid-column: 1 / 2; grid-row: 1 / 3; }
.area-service { grid-column: 2 / 3; grid-row: 1 / 2; }
.area-ad { grid-column: 2 / 3; grid-row: 2 / 3; }
</style>