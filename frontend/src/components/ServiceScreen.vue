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
  display: flex;
  flex-direction: column;
  gap: 12px;
  height: 100%;
  min-height: 0;
}

.service-section {
  position: relative;
  display: flex;
  flex: 1;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: var(--radius-lg);
  padding: 17px 19px;
  box-shadow: var(--shadow-lg);
}

.weather-section {
  background:
    radial-gradient(150px 120px at 100% 0%, rgba(255, 255, 255, 0.5), transparent 70%),
    linear-gradient(145deg, #fff2d2 0%, #ffe3c9 54%, #ffd4c4 100%);
}

.weather-section::after {
  position: absolute;
  top: -46px;
  right: -36px;
  width: 134px;
  height: 134px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.28);
  content: "";
}

.metro-section {
  background: rgba(255, 253, 249, 0.88);
  backdrop-filter: blur(16px);
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 9px;
}

.label {
  color: var(--muted-strong);
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.17em;
  text-transform: uppercase;
}

.demo-badge {
  padding: 2px 7px;
  border: 1px solid rgba(200, 128, 20, 0.22);
  border-radius: var(--radius-pill);
  background: rgba(255, 252, 240, 0.72);
  color: #a86614;
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.1em;
}

.icon {
  display: grid;
  width: 33px;
  height: 33px;
  margin-left: auto;
  place-items: center;
  border: 1px solid rgba(255, 255, 255, 0.68);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.42);
  font-size: 17px;
}

.station-name {
  margin: -5px 0 7px;
  overflow: hidden;
  color: var(--muted);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.03em;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.weather-content {
  display: flex;
  flex: 1;
  flex-direction: column;
  justify-content: center;
  min-height: 0;
}

.temp-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.temp {
  color: var(--ink);
  font-family: var(--font-display);
  font-size: clamp(48px, 5.2vw, 68px);
  font-weight: 750;
  letter-spacing: -0.07em;
  line-height: 0.92;
}

.desc {
  max-width: 120px;
  color: var(--ink-soft);
  font-size: 14px;
  font-weight: 600;
  line-height: 1.25;
  text-align: right;
}

.humidity {
  margin-top: 9px;
  color: rgba(65, 72, 87, 0.72);
  font-size: 11px;
  font-weight: 600;
}

.clock-section {
  display: flex;
  flex: 0 0 auto;
  flex-direction: column;
  align-items: flex-end;
  padding: 0 3px;
}

.time {
  color: var(--ink);
  font-family: var(--font-display);
  font-size: clamp(40px, 4vw, 54px);
  font-weight: 750;
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.055em;
  line-height: 1;
}

.date {
  margin-top: 3px;
  color: var(--muted);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.14em;
}

.metro-list {
  display: flex;
  flex: 1;
  flex-direction: column;
  justify-content: space-around;
  gap: 5px;
  min-height: 0;
}

.metro-line {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 3px 0;
}

.line-name {
  width: 52px;
  flex-shrink: 0;
  color: var(--ink);
  font-size: 12px;
  font-weight: 750;
  letter-spacing: -0.01em;
}

.line-bar {
  flex: 1;
  height: 7px;
  overflow: hidden;
  border-radius: var(--radius-pill);
  background: #f0e9df;
}

.line-fill {
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--coral) 0%, var(--apricot) 100%);
  transition: width 0.6s cubic-bezier(0.22, 1, 0.36, 1);
}

.line-time {
  width: 34px;
  flex-shrink: 0;
  color: var(--coral-deep);
  font-size: 12px;
  font-weight: 750;
  font-variant-numeric: tabular-nums;
  text-align: right;
}

.data-empty {
  display: flex;
  flex: 1;
  align-items: center;
  justify-content: center;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.55;
  text-align: center;
}
</style>
