<template>
  <div class="display-layout" role="main" aria-label="Smart Enterprise Information Display">
    <header class="top-bar">
      <div class="brand">
        <span class="logo-icon" aria-hidden="true">✦</span>
        <div class="brand-copy">
          <span class="brand-name">Smart Enterprise Portal</span>
          <span class="brand-tagline">Workplace intelligence</span>
        </div>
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
  position: relative;
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding: 22px 26px 20px;
  gap: 16px;
  overflow: hidden;
  color: var(--ink);
  background:
    radial-gradient(760px 520px at 4% -12%, rgba(255, 205, 166, 0.58), transparent 62%),
    radial-gradient(820px 620px at 104% 0%, rgba(190, 225, 255, 0.7), transparent 58%),
    radial-gradient(740px 540px at 56% 116%, rgba(202, 247, 229, 0.66), transparent 62%);
}

.display-layout::before {
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  content: "";
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.2), transparent 36%);
}

.display-layout > * {
  position: relative;
  z-index: 1;
}

.top-bar {
  display: flex;
  flex: 0 0 58px;
  align-items: center;
  justify-content: space-between;
  height: 58px;
  padding: 0 4px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}

.logo-icon {
  display: grid;
  flex: 0 0 auto;
  width: 46px;
  height: 46px;
  place-items: center;
  border-radius: 16px;
  background: linear-gradient(145deg, #ff7d56 0%, #ffb26b 100%);
  box-shadow: 0 16px 30px -16px rgba(255, 107, 74, 0.9);
  color: #fff;
  font-size: 23px;
  line-height: 1;
}

.brand-copy {
  display: flex;
  flex-direction: column;
  gap: 1px;
  min-width: 0;
}

.brand-name {
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 19px;
  font-weight: 750;
  letter-spacing: -0.025em;
  white-space: nowrap;
}

.brand-tagline {
  color: var(--muted);
  font-size: 10px;
  font-weight: 650;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.device-chip {
  flex: 0 0 auto;
  margin-left: 4px;
  padding: 7px 13px;
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: var(--radius-pill);
  background: rgba(255, 255, 255, 0.58);
  box-shadow: var(--shadow-sm);
  color: var(--muted-strong);
  font-size: 11px;
  font-weight: 650;
  letter-spacing: 0.04em;
  backdrop-filter: blur(14px);
}

.status-indicator {
  display: flex;
  flex: 0 0 auto;
  align-items: center;
  gap: 9px;
  padding: 9px 14px;
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: var(--radius-pill);
  background: rgba(255, 255, 255, 0.62);
  box-shadow: var(--shadow-sm);
  color: var(--muted-strong);
  font-size: 12px;
  font-weight: 600;
  backdrop-filter: blur(14px);
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #2fc98a;
  box-shadow: 0 0 0 4px rgba(47, 201, 138, 0.16);
  transition: background-color 0.3s ease, box-shadow 0.3s ease;
}

.status-indicator.checking .dot {
  background: #f0ac3e;
  box-shadow: 0 0 0 4px rgba(240, 172, 62, 0.16);
}

.status-indicator.offline {
  color: #b44a38;
}

.status-indicator.offline .dot {
  background: #ec6a52;
  box-shadow: 0 0 0 4px rgba(236, 106, 82, 0.16);
}

.main-grid {
  display: grid;
  flex: 1;
  gap: 18px;
  min-height: 0;
}

.screen-state {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  border: 1px dashed rgba(32, 36, 48, 0.16);
  border-radius: var(--radius-xl);
  background: rgba(255, 253, 249, 0.56);
  color: var(--muted);
  text-align: center;
  backdrop-filter: blur(12px);
}

.screen-state p {
  margin: 0;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 650;
  letter-spacing: -0.02em;
}

.screen-state span {
  max-width: 420px;
  font-size: 13px;
  line-height: 1.6;
}

.state-icon {
  display: grid;
  width: 58px;
  height: 58px;
  place-items: center;
  border-radius: 20px;
  background: var(--coral-soft);
  font-size: 27px;
}

.spinner {
  width: 30px;
  height: 30px;
  border: 3px solid rgba(255, 107, 74, 0.18);
  border-top-color: var(--coral);
  border-radius: 50%;
  animation: spin 0.9s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 900px) {
  .display-layout {
    padding: 14px;
  }

  .brand-tagline,
  .device-chip {
    display: none;
  }
}
</style>
