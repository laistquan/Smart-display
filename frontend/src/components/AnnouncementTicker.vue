<template>
  <div v-if="current" class="ticker" role="status" aria-live="polite">
    <span class="ticker-label">{{ t(locale, 'announcements') }}</span>
    <span :class="['ticker-kind', `kind-${current.kind}`]">{{ kindLabel(current.kind) }}</span>
    <div :key="current.id" class="ticker-text">
      <strong class="ticker-title">{{ current.title }}</strong>
      <span v-if="current.body" class="ticker-body">{{ current.body }}</span>
    </div>
    <div v-if="items.length > 1" class="ticker-dots" aria-hidden="true">
      <span
        v-for="(item, i) in items"
        :key="item.id"
        :class="['ticker-dot', { active: i === index }]"
      ></span>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { t } from '../i18n';

const props = defineProps({
  items: { type: Array, default: () => [] },
  locale: { type: String, default: 'en-GB' }
});

const index = ref(0);
let timer = null;

const current = computed(() => props.items[index.value] || null);

const signature = computed(() =>
  props.items.map((item) => `${item.id}:${item.title}:${item.body}`).join('|')
);

function stop() {
  if (timer) {
    clearInterval(timer);
    timer = null;
  }
}

function start() {
  stop();
  if (props.items.length > 1) {
    timer = setInterval(() => {
      index.value = (index.value + 1) % props.items.length;
    }, 8000);
  }
}

function kindLabel(kind) {
  const key = {
    notice: 'kindNotice',
    birthday: 'kindBirthday',
    event: 'kindEvent',
    welcome: 'kindWelcome'
  }[kind];
  return t(props.locale, key || 'kindNotice');
}

watch(signature, () => {
  index.value = 0;
  start();
});

onMounted(start);
onUnmounted(stop);
</script>

<style scoped>
.ticker {
  display: flex;
  flex: 0 0 58px;
  align-items: center;
  gap: 13px;
  padding: 0 18px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-md);
  background: rgba(255, 253, 249, 0.78);
  box-shadow: var(--shadow-md);
  backdrop-filter: blur(18px);
}

.ticker-label {
  flex: 0 0 auto;
  padding-right: 13px;
  border-right: 1px solid var(--line);
  color: var(--coral-deep);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.18em;
}

.ticker-kind {
  flex: 0 0 auto;
  padding: 5px 10px;
  border-radius: var(--radius-pill);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.kind-notice {
  background: var(--sky-soft);
  color: #2368a8;
}

.kind-birthday {
  background: var(--butter);
  color: #966013;
}

.kind-event {
  background: var(--violet-soft);
  color: #5b4bc4;
}

.kind-welcome {
  background: var(--mint-soft);
  color: #16745b;
}

.ticker-text {
  display: flex;
  flex: 1;
  align-items: baseline;
  gap: 10px;
  min-width: 0;
  overflow: hidden;
  white-space: nowrap;
  animation: ticker-in 0.35s ease;
}

.ticker-title {
  flex: 0 0 auto;
  max-width: 55%;
  overflow: hidden;
  color: var(--ink);
  font-size: 14px;
  font-weight: 700;
  letter-spacing: -0.01em;
  text-overflow: ellipsis;
}

.ticker-body {
  overflow: hidden;
  color: var(--muted-strong);
  font-size: 13px;
  text-overflow: ellipsis;
}

.ticker-dots {
  display: flex;
  flex: 0 0 auto;
  align-items: center;
  gap: 5px;
}

.ticker-dot {
  width: 5px;
  height: 5px;
  border-radius: var(--radius-pill);
  background: rgba(32, 36, 48, 0.18);
}

.ticker-dot.active {
  width: 15px;
  background: var(--coral);
}

@keyframes ticker-in {
  from {
    opacity: 0;
    transform: translateY(4px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 900px) {
  .ticker-body {
    display: none;
  }
}
</style>
