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
      <img
        v-if="!isVideo"
        class="media-backdrop"
        :src="fileBaseUrl + current.url"
        alt=""
        aria-hidden="true"
      />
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
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-xl);
  background: #f0ebe2;
  box-shadow: var(--shadow-xl);
}

.media-frame {
  position: relative;
  width: 100%;
  height: 100%;
  background: transparent;
}

.media-frame img,
.media-frame video {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: transparent;
}

.media-frame .media-backdrop {
  position: absolute;
  inset: -26px;
  width: calc(100% + 52px);
  height: calc(100% + 52px);
  object-fit: cover;
  filter: blur(28px) saturate(1.15);
  opacity: 0.5;
  transform: scale(1.03);
}

.media-frame > img:not(.media-backdrop),
.media-frame > video {
  position: relative;
  z-index: 1;
}

.variant-ad .media-frame {
  background:
    radial-gradient(280px 200px at 78% 12%, rgba(255, 255, 255, 0.8), transparent 72%),
    linear-gradient(145deg, #e9f4ff, #f3ecff);
}

.media-caption {
  position: absolute;
  bottom: 20px;
  left: 20px;
  z-index: 2;
  max-width: min(72%, 620px);
  padding: 11px 18px;
  border: 1px solid rgba(255, 255, 255, 0.84);
  border-radius: 16px;
  background: rgba(255, 253, 249, 0.84);
  box-shadow: 0 16px 32px -22px rgba(34, 28, 24, 0.45);
  backdrop-filter: blur(18px);
}

.media-caption h2 {
  margin: 0;
  overflow: hidden;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: clamp(17px, 1.65vw, 24px);
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 1.12;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.variant-default .media-caption h2 {
  font-size: clamp(16px, 1.5vw, 21px);
}

.ad-badge {
  position: absolute;
  top: 16px;
  right: 16px;
  z-index: 2;
  padding: 7px 12px;
  border: 1px solid rgba(255, 255, 255, 0.92);
  border-radius: var(--radius-pill);
  background: rgba(255, 253, 249, 0.82);
  box-shadow: var(--shadow-sm);
  color: var(--ink-soft);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.14em;
  backdrop-filter: blur(12px);
}

.progress {
  position: absolute;
  right: 18px;
  bottom: 16px;
  z-index: 2;
  display: flex;
  gap: 6px;
  padding: 6px 8px;
  border-radius: var(--radius-pill);
  background: rgba(255, 253, 249, 0.66);
  backdrop-filter: blur(10px);
}

.progress-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: rgba(32, 36, 48, 0.24);
}

.progress-dot.active {
  width: 16px;
  border-radius: var(--radius-pill);
  background: var(--coral);
}

.zone-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 28px;
  color: var(--muted);
  text-align: center;
}

.empty-icon {
  display: grid;
  width: 58px;
  height: 58px;
  margin-bottom: 14px;
  place-items: center;
  border: 1px solid rgba(255, 255, 255, 0.84);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.5);
  font-size: 25px;
}

.zone-empty p {
  margin: 0 0 7px;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 17px;
  font-weight: 650;
  letter-spacing: -0.02em;
}

.zone-empty span {
  font-size: 12px;
  line-height: 1.6;
}
</style>
