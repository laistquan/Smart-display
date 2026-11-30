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
  padding: 6px;
  overflow: hidden;
  background: #070b14;
  border: 1px solid #1e293b;
  border-radius: 8px;
}

.preview-zone {
  display: flex;
  flex-direction: column;
  gap: 2px;
  align-items: flex-start;
  justify-content: flex-end;
  min-width: 0;
  min-height: 0;
  padding: 5px 6px;
  overflow: hidden;
  border-radius: 4px;
  border: 1px solid rgba(148, 163, 184, 0.25);
}

.preview-zone.media {
  background: linear-gradient(135deg, rgba(37, 99, 235, 0.55), rgba(15, 23, 42, 0.9));
}

.preview-zone.service {
  background: linear-gradient(135deg, rgba(8, 145, 178, 0.5), rgba(15, 23, 42, 0.9));
}

.zone-key {
  max-width: 100%;
  overflow: hidden;
  color: #f8fafc;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.zone-name {
  max-width: 100%;
  overflow: hidden;
  color: #cbd5e1;
  font-size: 10px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.compact {
  padding: 4px;
  gap: 2px;
  border-radius: 6px;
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
  color: #64748b;
  font-size: 11px;
}
</style>
