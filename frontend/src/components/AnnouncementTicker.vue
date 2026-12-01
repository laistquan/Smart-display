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
  flex: 0 0 54px;
  align-items: center;
  gap: 14px;
  padding: 0 16px;
  overflow: hidden;
  border: 1px solid rgba(79, 195, 247, 0.28);
  border-radius: 10px;
  background: linear-gradient(90deg, rgba(26, 115, 232, 0.22), rgba(79, 195, 247, 0.04));
}

.ticker-label {
  flex: 0 0 auto;
  padding-right: 12px;
  border-right: 1px solid rgba(255, 255, 255, 0.12);
  color: #4fc3f7;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.2em;
}

.ticker-kind {
  flex: 0 0 auto;
  padding: 4px 8px;
  border-radius: 999px;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.kind-notice {
  background: rgba(79, 195, 247, 0.14);
  color: #81d4fa;
}

.kind-birthday {
  background: rgba(255, 183, 77, 0.16);
  color: #ffb74d;
}

.kind-event {
  background: rgba(186, 104, 200, 0.16);
  color: #ce93d8;
}

.kind-welcome {
  background: rgba(129, 199, 132, 0.16);
  color: #a5d6a7;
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
  color: #fff;
  font-size: 15px;
  text-overflow: ellipsis;
}

.ticker-body {
  overflow: hidden;
  color: #b0bec5;
  font-size: 14px;
  text-overflow: ellipsis;
}

.ticker-dots {
  display: flex;
  flex: 0 0 auto;
  gap: 6px;
  align-items: center;
}

.ticker-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.24);
}

.ticker-dot.active {
  background: #4fc3f7;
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
