<template>
  <div :class="['media-zone', `variant-${variant}`]">
    <div v-if="failed" class="zone-empty">
      <div class="empty-icon" aria-hidden="true">⚠️</div>
      <p>{{ t(locale, 'mediaUnavailable') }}</p>
      <span>{{ t(locale, 'mediaRetry') }}</span>
    </div>

    <div v-else-if="items.length === 0" class="zone-empty">
      <div class="empty-icon" aria-hidden="true">🖼️</div>
      <p>{{ t(locale, 'noMedia') }}</p>
      <span>{{ t(locale, 'noMediaHint') }}</span>
    </div>

    <div v-else class="media-frame">
      <video
        v-if="isVideo"
        :key="`${current.id}-video`"
        :src="fileBaseUrl + current.url"
        autoplay
        muted
        playsinline
        preload="metadata"
        @ended="next"
        @error="handleMediaError"
      >
        <track kind="captions" src="/captions.vtt" srclang="en" label="English captions" default />
      </video>
      <img
        v-else
        :key="`${current.id}-image`"
        :src="fileBaseUrl + current.url"
        :alt="current.title || zone.name || 'Zone media'"
        @error="handleMediaError"
      />

      <div v-if="variant === 'ad'" class="ad-badge">{{ t(locale, 'advertisement') }}</div>
      <div v-if="current.title && variant !== 'ad'" class="media-caption">
        <h2>{{ current.title }}</h2>
      </div>
      <div v-if="items.length > 1" class="progress" aria-hidden="true">
        <span
          v-for="(item, itemIndex) in items"
          :key="item.id"
          :class="['progress-dot', { active: itemIndex === index }]"
        ></span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { t } from '../i18n';

const props = defineProps({
  items: { type: Array, default: () => [] },
  zone: { type: Object, default: () => ({}) },
  variant: { type: String, default: 'default' },
  locale: { type: String, default: 'en-GB' }
});

const fileBaseUrl = import.meta.env.VITE_UPLOADS_BASE_URL || '';
const index = ref(0);
const failed = ref(false);

const current = computed(() => props.items[index.value] || {});
const isVideo = computed(() => current.value.type === 'video');

let slideTimer = null;
let lastSignature = '';

function signatureOf(items) {
  return items
    .map((item) => `${item.id}:${item.source}:${item.url}:${item.title || ''}:${item.durationSeconds}`)
    .join('|');
}

function clearSlideTimer() {
  if (slideTimer) {
    clearTimeout(slideTimer);
    slideTimer = null;
  }
}

function next() {
  if (props.items.length === 0) return;
  index.value = (index.value + 1) % props.items.length;
}

function scheduleNext() {
  clearSlideTimer();
  if (!props.items.length || isVideo.value || failed.value) return;

  const seconds = Number(current.value.durationSeconds);
  const delay = (Number.isFinite(seconds) && seconds >= 3 ? seconds : 6) * 1000;
  slideTimer = setTimeout(next, delay);
}

function handleMediaError() {
  console.warn(`[media-zone] failed to render ${current.value.url || 'media'}`);
  if (props.items.length > 1) {
    next();
  } else {
    failed.value = true;
  }
}

function syncItems() {
  const nextSignature = signatureOf(props.items);
  if (nextSignature !== lastSignature) {
    lastSignature = nextSignature;
    index.value = 0;
    failed.value = false;
    scheduleNext();
  }
}

watch(() => props.items, syncItems);
watch(index, scheduleNext);

onMounted(syncItems);
onUnmounted(clearSlideTimer);
</script>

<style scoped>
.media-zone {
  position: relative;
  height: 100%;
  min-height: 0;
  overflow: hidden;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.05);
  background: #1a1f3a;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.media-frame {
  position: relative;
  width: 100%;
  height: 100%;
  background: #0b0e14;
}

.media-frame img,
.media-frame video {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: contain;
  background: #0b0e14;
}

.variant-ad .media-frame img {
  object-fit: contain;
}

.media-caption {
  position: absolute;
  inset: auto 0 0 0;
  padding: 40px 24px 24px;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.9) 0%, rgba(0, 0, 0, 0) 100%);
}

.media-caption h2 {
  margin: 0;
  font-size: 28px;
  font-weight: 600;
  letter-spacing: 1px;
  color: #fff;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
}

.variant-default .media-caption h2 {
  font-size: 20px;
}

.ad-badge {
  position: absolute;
  top: 14px;
  right: 14px;
  padding: 5px 10px;
  border: 1px solid rgba(255, 255, 255, 0.4);
  border-radius: 4px;
  background: rgba(0, 0, 0, 0.45);
  color: #e2e8f0;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 1.5px;
}

.progress {
  position: absolute;
  right: 14px;
  bottom: 14px;
  display: flex;
  gap: 6px;
}

.progress-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
}

.progress-dot.active {
  background: #4fc3f7;
  box-shadow: 0 0 6px #4fc3f7;
}

.zone-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 24px;
  text-align: center;
  color: #8892b0;
}

.empty-icon {
  margin-bottom: 12px;
  font-size: 40px;
  opacity: 0.5;
}

.zone-empty p {
  margin: 0 0 8px;
  font-size: 18px;
  color: #e2e8f0;
}

.zone-empty span {
  font-size: 13px;
}
</style>
