<template>
  <div class="culture-card">
    <div v-if="items.length === 0" class="empty">
      <div class="empty-icon" aria-hidden="true">🖼️</div>
      <p>{{ error ? 'Content unavailable' : 'No content available' }}</p>
      <span>{{
        error
          ? 'Retrying automatically every 60 seconds.'
          : 'Please upload media from the admin panel.'
      }}</span>
    </div>

    <div v-else class="media-container">
      <video
        v-if="isVideo"
        :key="current.id"
        :src="fileBaseUrl + current.file_path"
        autoplay
        muted
        playsinline
        preload="metadata"
        @ended="next"
        @error="handleMediaError"
      >
        <track kind="captions" src="/captions.vtt" srclang="en" label="English captions" default />
        <track kind="descriptions" src="/descriptions.vtt" srclang="en" label="English descriptions" />
      </video>
      <img
        v-else
        :key="current.id"
        :src="fileBaseUrl + current.file_path"
        :alt="current.title || 'Corporate culture'"
        @error="handleMediaError"
      />

      <div v-if="current.title" class="overlay">
        <h2 class="media-title">{{ current.title }}</h2>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue';
import api from '../api';
import { usePolling } from '../composables/usePolling';

const fileBaseUrl = import.meta.env.VITE_UPLOADS_BASE_URL || '';
const IMAGE_DURATION_MS = 6000;

const items = ref([]);
const index = ref(0);
const error = ref(false);
const current = computed(() => items.value[index.value] || {});
const isVideo = computed(() => current.value.type === 'video');

let slideTimer = null;
let lastSignature = '';

function next() {
  if (items.value.length === 0) return;
  index.value = (index.value + 1) % items.value.length;
}

function clearSlideTimer() {
  if (slideTimer) {
    clearTimeout(slideTimer);
    slideTimer = null;
  }
}

// Each item owns its own timer: images wait 6s, videos wait for @ended.
function scheduleNext() {
  clearSlideTimer();
  if (!items.value.length) return;
  if (isVideo.value) return;
  slideTimer = setTimeout(next, IMAGE_DURATION_MS);
}

watch([items, index], scheduleNext, { flush: 'post' });

function handleMediaError() {
  console.warn(`[culture] failed to render ${current.value.file_path || 'media'}`);
  if (items.value.length > 1) next();
}

async function load() {
  try {
    const response = await api.getContentByScreen('culture');
    const nextItems = Array.isArray(response.data) ? response.data : [];
    const signature = nextItems
      .map((item) => `${item.id}:${item.file_path}:${item.title || ''}`)
      .join('|');

    if (signature !== lastSignature) {
      lastSignature = signature;
      items.value = nextItems;
      index.value = 0;
    }
    error.value = false;
  } catch (requestError) {
    error.value = true;
    console.error('[culture] failed to fetch content:', requestError.message);
  }
}

usePolling(load, 60000);
</script>

<style scoped>
.culture-card {
  background: #1a1f3a;
  border-radius: 12px;
  overflow: hidden;
  position: relative;
  height: 100%;
  border: 1px solid rgba(255, 255, 255, 0.05);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.media-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.media-container img,
.media-container video {
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: #0b0e14;
}

.overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.9) 0%, rgba(0, 0, 0, 0) 100%);
  padding: 40px 24px 24px;
}

.media-title {
  margin: 0;
  font-size: 28px;
  font-weight: 600;
  color: #fff;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
  letter-spacing: 1px;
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
.empty-icon { font-size: 48px; margin-bottom: 16px; opacity: 0.5; }
.empty p { font-size: 20px; margin: 0 0 8px; color: #e2e8f0; }
.empty span { font-size: 14px; }
</style>
