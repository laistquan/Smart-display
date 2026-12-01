<template>
  <div class="display-layout" role="main" aria-label="Smart Enterprise Information Display">
    <header class="top-bar">
      <div class="brand">
        <span class="logo-icon" aria-hidden="true">◈</span>
        <span class="brand-name">Smart Enterprise Portal</span>
        <span v-if="config?.device" class="device-chip">{{ config.device.name }}</span>
      </div>
      <div
        class="status-indicator"
        :class="{ offline: online === false || configError, checking: online === null }"
        aria-live="polite"
      >
        <span class="dot" aria-hidden="true"></span>
        <span>{{ statusLabel }}</span>
      </div>
    </header>

    <main
      v-if="config"
      class="main-grid"
      :style="gridStyle"
      :aria-label="`${config.layout.name} layout`"
    >
      <template v-for="zone in config.layout.zones" :key="zone.id">
        <ServiceScreen
          v-if="zone.kind === 'service'"
          :settings="config.service"
          :style="zoneStyle(zone)"
          aria-label="Live Enterprise Services"
        />
        <MediaZone
          v-else
          :items="zone.playlist?.items || []"
          :zone="zone"
          :variant="zoneVariant(zone)"
          :locale="config.service?.locale || 'en-GB'"
          :style="zoneStyle(zone)"
          :aria-label="zone.name"
        />
      </template>
    </main>

    <AnnouncementTicker
      v-if="config && (config.messages || []).length"
      :items="config.messages"
      :locale="locale"
    />

    <div v-if="!config && loading" class="screen-state">
      <span class="spinner" aria-hidden="true"></span>
      <p>{{ t(locale, 'loadingDisplay') }}</p>
    </div>

    <div v-if="!config && !loading" class="screen-state error">
      <div class="state-icon" aria-hidden="true">⚠️</div>
      <p>{{ t(locale, 'displayUnavailable') }}</p>
      <span>{{ errorDetail }} {{ t(locale, 'retrying') }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import MediaZone from '../components/MediaZone.vue';
import ServiceScreen from '../components/ServiceScreen.vue';
import AnnouncementTicker from '../components/AnnouncementTicker.vue';
import api from '../api';
import { usePolling } from '../composables/usePolling';
import { t } from '../i18n';

const CACHE_PREFIX = 'smart-screen:config:';
const route = useRoute();

const config = ref(null);
const loading = ref(true);
const configError = ref(false);
const errorDetail = ref('The configured device may not exist.');
const online = ref(null);

let healthTimer = null;
let stopped = false;

function normalizeKey(value) {
  const raw = Array.isArray(value) ? value[0] : value;
  if (typeof raw !== 'string') return 'lobby-main';
  const key = raw.trim().toLowerCase();
  return /^[a-z0-9][a-z0-9-]{1,63}$/.test(key) ? key : 'lobby-main';
}

const deviceKey = computed(() => normalizeKey(route.query.device));
const locale = computed(() => config.value?.service?.locale || 'en-GB');

function cacheKey(key) {
  return `${CACHE_PREFIX}${key}`;
}

function restoreCached(key) {
  try {
    const raw = localStorage.getItem(cacheKey(key));
    if (!raw) return false;
    const cached = JSON.parse(raw);
    if (!cached?.layout?.zones) return false;
    config.value = cached;
    loading.value = false;
    return true;
  } catch (error) {
    console.warn('[display] could not read cached configuration:', error.message);
    return false;
  }
}

function saveCached(key, value) {
  try {
    localStorage.setItem(cacheKey(key), JSON.stringify(value));
  } catch (error) {
    console.warn('[display] could not cache configuration:', error.message);
  }
}

const statusLabel = computed(() => {
  if (configError.value) return t(locale.value, 'displayOffline');
  if (online.value === true) return t(locale.value, 'systemOnline');
  if (online.value === false) return t(locale.value, 'systemOffline');
  return t(locale.value, 'connecting');
});

const gridStyle = computed(() => {
  const layout = config.value?.layout;
  if (!layout) return {};
  const rows = layout.name === 'classic' ? '1.2fr 1fr' : `repeat(${layout.rows}, minmax(0, 1fr))`;
  return {
    gridTemplateColumns: `repeat(${layout.columns}, minmax(0, 1fr))`,
    gridTemplateRows: rows
  };
});

function zoneStyle(zone) {
  return {
    gridColumn: `${zone.grid.columnStart} / ${zone.grid.columnEnd}`,
    gridRow: `${zone.grid.rowStart} / ${zone.grid.rowEnd}`
  };
}

function zoneVariant(zone) {
  if (zone.key === 'ads') return 'ad';
  if (zone.key === 'culture') return 'feature';
  return 'default';
}

async function loadConfig() {
  const key = deviceKey.value;
  try {
    const response = await api.getDisplayConfig(key);
    config.value = response.data;
    configError.value = false;
    errorDetail.value = '';
    saveCached(key, response.data);
  } catch (error) {
    configError.value = true;
    if (error.response?.status === 404) {
      errorDetail.value = `Device "${key}" is unknown or inactive.`;
    } else if (!error.response) {
      errorDetail.value = 'Cannot reach the server.';
    } else {
      errorDetail.value = `The server returned HTTP ${error.response.status}.`;
    }
    console.error('[display] failed to load configuration:', error.message);
  } finally {
    loading.value = false;
  }
}

async function probeHealth() {
  try {
    const response = await api.checkHealth();
    if (!stopped) online.value = response.data?.status === 'ok';
  } catch (error) {
    if (!stopped) online.value = false;
  }
}

watch(deviceKey, (key) => {
  loading.value = true;
  config.value = null;
  configError.value = false;
  restoreCached(key);
  loadConfig();
});

restoreCached(deviceKey.value);

onMounted(() => {
  probeHealth();
  healthTimer = setInterval(probeHealth, 30000);
});

onUnmounted(() => {
  stopped = true;
  clearInterval(healthTimer);
});

usePolling(loadConfig, 60000);
</script>

<style scoped>
.display-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #0f111a;
  color: #fff;
  padding: 16px;
  gap: 16px;
  overflow: hidden;
}

.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
  height: 40px;
  flex: 0 0 40px;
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

.logo-icon {
  color: #4fc3f7;
  font-size: 24px;
}

.brand-name {
  color: #e2e8f0;
}

.device-chip {
  padding: 3px 8px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 4px;
  color: #8892b0;
  font-size: 11px;
  font-weight: 500;
  letter-spacing: 0.5px;
}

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

.main-grid {
  display: grid;
  gap: 16px;
  flex: 1;
  min-height: 0;
}

.screen-state {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-radius: 12px;
  border: 1px dashed rgba(255, 255, 255, 0.08);
  color: #8892b0;
}

.screen-state p {
  margin: 0;
  font-size: 18px;
  color: #e2e8f0;
}

.screen-state span {
  font-size: 13px;
}

.state-icon {
  font-size: 40px;
  opacity: 0.6;
}

.spinner {
  width: 28px;
  height: 28px;
  border: 3px solid rgba(79, 195, 247, 0.2);
  border-top-color: #4fc3f7;
  border-radius: 50%;
  animation: spin 0.9s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
