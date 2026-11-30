import { onMounted, onUnmounted } from 'vue';

/**
 * Run an async task immediately and then every `intervalMs`.
 * A slow request never overlaps the next tick, and the timer is cleared when
 * the component unmounts (kiosk pages can stay open for weeks).
 */
export function usePolling(task, intervalMs) {
  let timer = null;
  let stopped = false;
  let running = false;

  async function tick() {
    if (stopped || running) return;
    running = true;
    try {
      await task();
    } catch (error) {
      console.error('[polling] task failed:', error);
    } finally {
      running = false;
      if (!stopped) timer = setTimeout(tick, intervalMs);
    }
  }

  onMounted(tick);
  onUnmounted(() => {
    stopped = true;
    clearTimeout(timer);
  });
}
