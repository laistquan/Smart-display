<template>
  <div
    class="layout-preview"
    :class="{ compact }"
    :style="gridStyle"
    role="img"
    :aria-label="`${layout.name}: ${zones.length} zones`"
  >
    <div
      v-for="zone in zones"
      :key="zone.id"
      class="preview-zone"
      :class="zone.kind"
      :style="zoneStyle(zone)"
    >
      <span class="zone-key">{{ zone.key }}</span>
      <span v-if="!compact" class="zone-name">{{ zone.name }}</span>
    </div>
    <div v-if="zones.length === 0" class="preview-empty">No zones</div>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  layout: { type: Object, required: true },
  compact: { type: Boolean, default: false }
});

const zones = computed(() => props.layout?.zones || []);

const gridStyle = computed(() => {
  const columns = props.layout?.columns || 1;
  const rows = props.layout?.rows || 1;
  return {
    gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))`,
    gridTemplateRows: `repeat(${rows}, minmax(0, 1fr))`,
    aspectRatio: `${columns} / ${rows}`
  };
});

function zoneStyle(zone) {
  return {
    gridColumn: `${zone.grid.columnStart} / ${zone.grid.columnEnd}`,
    gridRow: `${zone.grid.rowStart} / ${zone.grid.rowEnd}`
  };
}
</script>

<style scoped>
.layout-preview {
  display: grid;
  gap: 4px;
  width: 100%;
  padding: 7px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-sm);
  background:
    radial-gradient(180px 140px at 15% 8%, rgba(255, 255, 255, 0.7), transparent 70%),
    #f2ebe1;
}

.preview-zone {
  display: flex;
  flex-direction: column;
  gap: 2px;
  align-items: flex-start;
  justify-content: flex-end;
  min-width: 0;
  min-height: 0;
  padding: 6px 7px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.7);
  border-radius: 7px;
}

.preview-zone.media {
  background: linear-gradient(135deg, #b8dcff 0%, #dcecff 100%);
}

.preview-zone.service {
  background: linear-gradient(135deg, #bff1e2 0%, #ddfaf0 100%);
}

.zone-key {
  max-width: 100%;
  overflow: hidden;
  color: var(--ink);
  font-size: 9px;
  font-weight: 750;
  letter-spacing: 0.02em;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.zone-name {
  max-width: 100%;
  overflow: hidden;
  color: var(--muted-strong);
  font-size: 9px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.compact {
  padding: 4px;
  gap: 2px;
  border-radius: var(--radius-xs);
}

.compact .preview-zone {
  padding: 2px 3px;
}

.compact .zone-key {
  font-size: 7px;
}

.preview-empty {
  display: grid;
  grid-column: 1 / -1;
  grid-row: 1 / -1;
  place-items: center;
  color: var(--muted);
  font-size: 10px;
}
</style>
