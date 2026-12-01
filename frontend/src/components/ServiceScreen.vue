<template>
  <div class="service-card">
    <div class="service-section weather-section">
      <div class="section-header">
        <span class="label">{{ t(locale, 'weather') }}</span>
        <span v-if="weather?.demo" class="demo-badge">DEMO</span>
        <span class="icon" aria-hidden="true">☀️</span>
      </div>
      <div v-if="weather?.now" class="weather-content">
        <div class="temp-row">
          <div class="temp">{{ weather.now.temp }}°</div>
          <div class="desc">{{ weather.now.text }}</div>
        </div>
        <div class="humidity">{{ t(locale, 'humidity', { value: weather.now.humidity }) }}</div>
      </div>
      <div v-else class="data-empty">
        {{ weatherError ? t(locale, 'weatherUnavailable') : t(locale, 'loadingWeather') }}
      </div>
    </div>

    <div class="clock-section">
      <div class="time">{{ time }}</div>
      <div class="date">{{ date }}</div>
    </div>

    <div class="service-section metro-section">
      <div class="section-header">
        <span class="label">{{ t(locale, 'metro') }}</span>
        <span v-if="metro?.demo" class="demo-badge">DEMO</span>
        <span class="icon" aria-hidden="true">🚇</span>
      </div>
      <div v-if="stationLabel" class="station-name">{{ stationLabel }}</div>
      <div v-if="metro?.lines?.length" class="metro-list">
        <div v-for="line in metro.lines" :key="line.line" class="metro-line">
          <div class="line-name">{{ line.line }}</div>
          <div class="line-bar">
            <div class="line-fill" :style="{ width: lineWidth(lineMinutes(line)) }"></div>
          </div>
          <div class="line-time">{{ lineLabel(line) }}</div>
        </div>
      </div>
      <div v-else class="data-empty">
        {{
          metroError
            ? t(locale, 'metroUnavailable')
            : metro
              ? t(locale, 'noDepartures')
              : t(locale, 'loadingMetro')
        }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import api from '../api';
import { usePolling } from '../composables/usePolling';
import { t } from '../i18n';

const props = defineProps({
  settings: { type: Object, default: () => ({}) }
});

const time = ref('');
const date = ref('');
const weather = ref(null);
const metro = ref(null);
const weatherError = ref(false);
const metroError = ref(false);

const locale = computed(() => props.settings?.locale || 'en-GB');
const timezone = computed(() => props.settings?.timezone || 'Europe/Paris');
const stationLabel = computed(
  () => props.settings?.transit?.stationName || metro.value?.station || ''
);
const settingsSignature = computed(() => JSON.stringify(props.settings || {}));

function updateClock() {
  const now = new Date();
  time.value = new Intl.DateTimeFormat(locale.value, {
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
    timeZone: timezone.value
  }).format(now);
  date.value = new Intl.DateTimeFormat(locale.value, {
    weekday: 'long',
    month: 'short',
    day: 'numeric',
    timeZone: timezone.value
  })
    .format(now)
    .toUpperCase();
}

function lineMinutes(line) {
  const value = Number.parseInt(line?.minutes ?? line?.next, 10);
  return Number.isFinite(value) ? value : null;
}

function lineLabel(line) {
  const value = lineMinutes(line);
  return value === null ? '—' : `${value}m`;
}

function lineWidth(minutes) {
  const value = Number(minutes);
  if (!Number.isFinite(value)) return '5%';
  return `${Math.max(5, 100 - Math.min(value, 20) * 4)}%`;
}

function weatherParams() {
  const settings = props.settings?.weather || {};
  const lat = settings.lat === null || settings.lat === undefined ? null : Number(settings.lat);
  const lon = settings.lon === null || settings.lon === undefined ? null : Number(settings.lon);
  const params = {};
  if (Number.isFinite(lat) && Number.isFinite(lon)) {
    params.lat = lat;
    params.lon = lon;
  }
  if (settings.location) params.location = settings.location;
  return params;
}

function metroParams() {
  const settings = props.settings?.transit || {};
  const params = {};
  if (settings.station) params.station = settings.station;
  if (Array.isArray(settings.lines) && settings.lines.length) {
    params.lines = settings.lines.join(',');
  }
  return params;
}

async function loadWeather() {
  try {
    const response = await api.getWeather(weatherParams());
    weather.value = response.data;
    weatherError.value = false;
  } catch (requestError) {
    weatherError.value = true;
    console.error('[service] weather request failed:', requestError.message);
  }
}

async function loadMetro() {
  try {
    const response = await api.getMetro(metroParams());
    metro.value = response.data;
    metroError.value = false;
  } catch (requestError) {
    metroError.value = true;
    console.error('[service] metro request failed:', requestError.message);
  }
}

updateClock();
let clockTimer = null;

onMounted(() => {
  clockTimer = setInterval(updateClock, 1000);
});

onUnmounted(() => {
  clearInterval(clockTimer);
});

watch(settingsSignature, () => {
  updateClock();
  loadWeather();
  loadMetro();
});

usePolling(loadWeather, 5 * 60 * 1000);
usePolling(loadMetro, 5 * 60 * 1000);
</script>

<style scoped>
.service-card {
  background: #1a1f3a;
  border-radius: 12px;
  padding: 18px 22px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  height: 100%;
  border: 1px solid rgba(255, 255, 255, 0.05);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
  overflow: hidden;
}

.service-section {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 8px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.weather-section { flex: 1; }
.metro-section { flex: 1; }

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.label {
  font-size: 11px;
  letter-spacing: 1.5px;
  color: #8892b0;
  font-weight: 600;
}

.demo-badge {
  font-size: 9px;
  letter-spacing: 0.5px;
  color: #fbbf24;
  border: 1px solid rgba(251, 191, 36, 0.45);
  border-radius: 4px;
  padding: 1px 5px;
}

.icon {
  margin-left: auto;
  font-size: 18px;
}

.station-name {
  font-size: 10px;
  color: #8892b0;
  letter-spacing: 0.5px;
  margin: -4px 0 6px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.weather-content {
  display: flex;
  flex-direction: column;
  justify-content: center;
  flex: 1;
}

.temp-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.temp {
  font-size: 56px;
  font-weight: 700;
  line-height: 1;
  color: #e2e8f0;
}

.desc {
  font-size: 16px;
  color: #a8b2d1;
  text-align: right;
  max-width: 120px;
}

.humidity {
  margin-top: 8px;
  font-size: 13px;
  color: #8892b0;
}

.clock-section {
  text-align: right;
  padding: 0 4px;
  flex-shrink: 0;
}

.time {
  font-size: 48px;
  font-weight: 700;
  letter-spacing: 2px;
  line-height: 1.1;
  background: linear-gradient(180deg, #ffffff 0%, #a8b2d1 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.date {
  font-size: 12px;
  color: #8892b0;
  letter-spacing: 1px;
  margin-top: 2px;
}

.metro-list {
  display: flex;
  flex-direction: column;
  justify-content: space-around;
  flex: 1;
  gap: 8px;
}

.metro-line {
  display: flex;
  align-items: center;
  gap: 10px;
}

.line-name {
  font-size: 14px;
  color: #e2e8f0;
  width: 48px;
  flex-shrink: 0;
}

.line-bar {
  flex: 1;
  height: 6px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
  overflow: hidden;
}

.line-fill {
  height: 100%;
  border-radius: 3px;
  background: linear-gradient(90deg, #4a9eff, #64ffda);
  transition: width 0.6s ease;
}

.line-time {
  font-size: 13px;
  color: #64ffda;
  width: 32px;
  text-align: right;
  flex-shrink: 0;
}

.data-empty {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  font-size: 12px;
  color: #8892b0;
  line-height: 1.5;
}
</style>
