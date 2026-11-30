<template>
  <div class="ad-card">
    <div class="ad-label">ADVERTISEMENT</div>

    <div v-if="ads.length > 0" class="ad-content">
      <img
        :key="current.id"
        :src="fileBaseUrl + current.file_path"
        :alt="current.title || 'Advertisement'"
        @error="handleMediaError"
      />
    </div>

    <div v-else class="empty">
      <div class="empty-icon" aria-hidden="true">📢</div>
      <p>{{ error ? 'Advertisements unavailable' : 'Advertisement Space' }}</p>
      <span>{{
        error ? 'Retrying automatically every 60 seconds.' : 'Upload an image from the admin panel.'
      }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue';
import api from '../api';
import { usePolling } from '../composables/usePolling';

const fileBaseUrl = import.meta.env.VITE_UPLOADS_BASE_URL || '';
const AD_DURATION_MS = 8000;

const ads = ref([]);
const index = ref(0);
const error = ref(false);
const current = computed(() => ads.value[index.value] || {});

let rotationTimer = null;
let lastSignature = '';

function advance() {
  if (ads.value.length > 1) {
    index.value = (index.value + 1) % ads.value.length;
  }
}

function handleMediaError() {
  console.warn(`[ad] failed to render ${current.value.file_path || 'image'}`);
  advance();
}

async function load() {
  try {
    const response = await api.getAds();
    const nextAds = Array.isArray(response.data) ? response.data : [];
    const signature = nextAds
      .map((item) => `${item.id}:${item.file_path}:${item.title || ''}`)
      .join('|');

    if (signature !== lastSignature) {
      lastSignature = signature;
      ads.value = nextAds;
      index.value = 0;
    }
    error.value = false;
  } catch (requestError) {
    error.value = true;
    console.error('[ad] failed to fetch advertisements:', requestError.message);
  }
}

onMounted(() => {
  rotationTimer = setInterval(advance, AD_DURATION_MS);
});

onUnmounted(() => {
  clearInterval(rotationTimer);
});

usePolling(load, 60000);
</script>

<style scoped>
.ad-card {
  background: #1a1f3a;
  border-radius: 12px;
  overflow: hidden;
  height: 100%;
  position: relative;
  border: 1px solid rgba(255, 255, 255, 0.05);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.ad-label {
  position: absolute;
  top: 14px;
  right: 16px;
  font-size: 10px;
  letter-spacing: 2px;
  color: #8892b0;
  background: rgba(0, 0, 0, 0.45);
  padding: 4px 8px;
  border-radius: 4px;
  z-index: 2;
}

.ad-content {
  width: 100%;
  height: 100%;
}

.ad-content img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: #0b0e14;
}

.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 24px;
  text-align: center;
  color: #8892b0;
}
.empty-icon { font-size: 40px; margin-bottom: 14px; opacity: 0.5; }
.empty p { font-size: 18px; margin: 0 0 8px; color: #e2e8f0; }
.empty span { font-size: 13px; }
</style>
