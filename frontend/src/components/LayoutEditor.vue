<template>
  <div class="layout-editor">
    <aside class="layout-list">
      <div class="list-head">
        <div>
          <h2>Layouts</h2>
          <p>Built-in presets are read-only. Duplicate one to customise it.</p>
        </div>
        <button class="btn-primary" @click="startCreate">New layout</button>
      </div>

      <button
        v-for="layout in layouts"
        :key="layout.id"
        type="button"
        :class="['layout-option', { active: layout.id === selectedId }]"
        @click="selectLayout(layout.id)"
      >
        <LayoutPreview :layout="layout" compact />
        <span class="option-meta">
          <strong>{{ layout.name }}</strong>
          <span>
            {{ layout.columns }}×{{ layout.rows }} · {{ layout.zones.length }} zones
            <em v-if="layout.isSystem">Built-in</em>
          </span>
        </span>
      </button>

      <p v-if="layouts.length === 0" class="empty-state">No layouts loaded.</p>
    </aside>

    <div class="layout-detail">
      <div v-if="creating" class="form-card">
        <h3>New layout</h3>
        <div class="field-grid">
          <label>
            Name
            <input v-model="createForm.name" maxlength="80" placeholder="e.g. lobby-4k" />
          </label>
          <label>
            Description
            <input v-model="createForm.description" maxlength="300" placeholder="Optional" />
          </label>
          <label>
            Columns
            <input v-model.number="createForm.columns" type="number" min="1" max="6" />
          </label>
          <label>
            Rows
            <input v-model.number="createForm.rows" type="number" min="1" max="6" />
          </label>
        </div>
        <div class="form-actions">
          <button class="btn-primary" :disabled="saving" @click="createLayout">
            {{ saving ? 'Creating…' : 'Create layout' }}
          </button>
          <button class="btn-secondary" @click="creating = false">Cancel</button>
        </div>
        <p class="form-hint">
          Grid cells are CSS Grid tracks. After creating the layout, add zones with start/end
          coordinates; coordinates are grid lines, so a 3-column layout uses columns 1–4.
        </p>
      </div>

      <div v-else-if="!selected" class="form-card empty-detail">
        <h3>Select a layout</h3>
        <p>Pick a layout on the left to inspect its zones and preview.</p>
      </div>

      <template v-else>
        <div class="detail-head">
          <div>
            <h2>{{ selected.name }}</h2>
            <p>
              {{ selected.columns }}×{{ selected.rows }} grid · {{ selected.zones.length }} zones
              <span v-if="selected.isSystem" class="badge">Built-in</span>
            </p>
          </div>
          <div class="head-actions">
            <button class="btn-secondary" :disabled="saving" @click="duplicateLayout">
              Duplicate
            </button>
            <button
              v-if="!selected.isSystem"
              class="btn-danger"
              :disabled="saving"
              @click="deleteLayout"
            >
              Delete layout
            </button>
          </div>
        </div>

        <div class="preview-wrap">
          <LayoutPreview :layout="selected" />
        </div>

        <div class="form-card">
          <h3>Layout details</h3>
          <div class="field-grid">
            <label>
              Name
              <input v-model="details.name" maxlength="80" :disabled="selected.isSystem" />
            </label>
            <label>
              Description
              <input
                v-model="details.description"
                maxlength="300"
                :disabled="selected.isSystem"
                placeholder="Optional"
              />
            </label>
          </div>
          <div class="form-actions">
            <button
              class="btn-primary"
              :disabled="saving || selected.isSystem"
              @click="saveDetails"
            >
              Save details
            </button>
            <span v-if="selected.isSystem" class="hint-inline">
              Duplicate this preset to edit its name or zones.
            </span>
          </div>
        </div>

        <div class="form-card">
          <div class="zone-head">
            <h3>Zones</h3>
            <button
              v-if="!selected.isSystem"
              class="btn-secondary"
              :disabled="selected.zones.length >= 12"
              @click="startAddZone"
            >
              Add zone
            </button>
          </div>

          <div v-if="selected.zones.length" class="table-container">
            <table>
              <thead>
                <tr>
                  <th>Key</th>
                  <th>Name</th>
                  <th>Kind</th>
                  <th>Grid (columns / rows)</th>
                  <th v-if="!selected.isSystem">Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="zone in selected.zones" :key="zone.id">
                  <td><code>{{ zone.key }}</code></td>
                  <td>{{ zone.name }}</td>
                  <td><span :class="['kind-pill', zone.kind]">{{ zone.kind }}</span></td>
                  <td class="coords">
                    C{{ zone.grid.columnStart }}–{{ zone.grid.columnEnd }} / R{{
                      zone.grid.rowStart
                    }}–{{ zone.grid.rowEnd }}
                  </td>
                  <td v-if="!selected.isSystem" class="row-actions">
                    <button class="btn-secondary small" @click="editZone(zone)">Edit</button>
                    <button class="btn-danger small" @click="deleteZone(zone)">Delete</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <p v-else class="empty-state">
            No zones yet. Add a media zone for playlists or a service zone for the clock/weather
            widget.
          </p>

          <div v-if="!selected.isSystem && zoneOpen" class="zone-form">
            <h4>{{ zoneForm.id ? 'Edit zone' : 'New zone' }}</h4>
            <div class="field-grid">
              <label>
                Key
                <input
                  v-model="zoneForm.key"
                  maxlength="32"
                  :disabled="Boolean(zoneForm.id)"
                  placeholder="e.g. main"
                />
              </label>
              <label>
                Name
                <input v-model="zoneForm.name" maxlength="80" placeholder="e.g. Main wall" />
              </label>
              <label>
                Kind
                <select v-model="zoneForm.kind" :disabled="Boolean(zoneForm.id)">
                  <option value="media">Media playlist</option>
                  <option value="service">Service widget</option>
                </select>
              </label>
              <label>
                Column start
                <input v-model.number="zoneForm.columnStart" type="number" min="1" :max="selected.columns + 1" />
              </label>
              <label>
                Column end
                <input v-model.number="zoneForm.columnEnd" type="number" min="2" :max="selected.columns + 1" />
              </label>
              <label>
                Row start
                <input v-model.number="zoneForm.rowStart" type="number" min="1" :max="selected.rows + 1" />
              </label>
              <label>
                Row end
                <input v-model.number="zoneForm.rowEnd" type="number" min="2" :max="selected.rows + 1" />
              </label>
            </div>
            <div class="form-actions">
              <button class="btn-primary" :disabled="saving" @click="saveZone">
                {{ saving ? 'Saving…' : zoneForm.id ? 'Save zone' : 'Add zone' }}
              </button>
              <button class="btn-secondary" @click="cancelZone">Cancel</button>
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue';
import api from '../api';
import LayoutPreview from './LayoutPreview.vue';

const props = defineProps({
  layouts: { type: Array, default: () => [] }
});
const emit = defineEmits(['refresh', 'notice']);

const selectedId = ref(null);
const creating = ref(false);
const saving = ref(false);
const zoneOpen = ref(false);
const details = reactive({ name: '', description: '' });
const createForm = reactive({ name: '', description: '', columns: 2, rows: 2 });
const zoneForm = reactive({
  id: null,
  key: '',
  name: '',
  kind: 'media',
  columnStart: 1,
  columnEnd: 2,
  rowStart: 1,
  rowEnd: 2
});

const selected = computed(
  () => props.layouts.find((layout) => layout.id === selectedId.value) || null
);

watch(
  () => props.layouts,
  (layouts) => {
    if (!layouts.length) {
      selectedId.value = null;
      return;
    }
    if (!layouts.some((layout) => layout.id === selectedId.value)) {
      selectedId.value = layouts[0].id;
    }
  },
  { immediate: true }
);

watch(
  selected,
  (layout) => {
    if (!layout) return;
    details.name = layout.name;
    details.description = layout.description || '';
  },
  { immediate: true }
);

function notify(type, text) {
  emit('notice', type, text);
}

function errorMessage(error) {
  const serverMessage = error.response?.data?.error;
  if (serverMessage) return serverMessage;
  if (error.code === 'ECONNABORTED') return 'The server took too long to respond.';
  if (!error.response) return 'Cannot reach the server. Check that the backend is running.';
  return `Request failed (HTTP ${error.response.status}).`;
}

function selectLayout(id) {
  selectedId.value = id;
  creating.value = false;
  cancelZone();
}

function startCreate() {
  creating.value = true;
  createForm.name = '';
  createForm.description = '';
  createForm.columns = 2;
  createForm.rows = 2;
}

async function createLayout() {
  const name = createForm.name.trim();
  if (!name) return notify('error', 'Layout name is required.');
  if (
    !Number.isInteger(createForm.columns) ||
    !Number.isInteger(createForm.rows) ||
    createForm.columns < 1 ||
    createForm.columns > 6 ||
    createForm.rows < 1 ||
    createForm.rows > 6
  ) {
    return notify('error', 'Columns and rows must be integers between 1 and 6.');
  }

  saving.value = true;
  try {
    const response = await api.createLayout({
      name,
      description: createForm.description,
      columns: createForm.columns,
      rows: createForm.rows
    });
    const created = response.data;
    selectedId.value = created.id;
    creating.value = false;
    emit('refresh');
    notify('success', `Layout "${created.name}" created. Add zones next.`);
  } catch (error) {
    notify('error', `Could not create layout: ${errorMessage(error)}`);
  } finally {
    saving.value = false;
  }
}

async function saveDetails() {
  if (!selected.value || selected.value.isSystem) return;
  const name = details.name.trim();
  if (!name) return notify('error', 'Layout name is required.');

  saving.value = true;
  try {
    const response = await api.updateLayout(selected.value.id, {
      name,
      description: details.description
    });
    selectedId.value = response.data.id;
    emit('refresh');
    notify('success', 'Layout details saved.');
  } catch (error) {
    notify('error', `Could not save layout: ${errorMessage(error)}`);
  } finally {
    saving.value = false;
  }
}

function uniqueName(base) {
  const names = new Set(props.layouts.map((layout) => layout.name));
  let name = `${base}-copy`.slice(0, 80);
  let index = 2;
  while (names.has(name)) {
    name = `${base}-copy-${index}`.slice(0, 80);
    index += 1;
  }
  return name;
}

async function duplicateLayout() {
  if (!selected.value) return;
  saving.value = true;
  try {
    const source = selected.value;
    const response = await api.createLayout({
      name: uniqueName(source.name),
      description: source.description || `Copy of ${source.name}`,
      columns: source.columns,
      rows: source.rows
    });
    const created = response.data;

    for (const zone of source.zones) {
      await api.createZone(created.id, {
        key: zone.key,
        name: zone.name,
        kind: zone.kind,
        columnStart: zone.grid.columnStart,
        columnEnd: zone.grid.columnEnd,
        rowStart: zone.grid.rowStart,
        rowEnd: zone.grid.rowEnd
      });
    }

    selectedId.value = created.id;
    emit('refresh');
    notify('success', `Duplicated as "${created.name}". Add media to its playlists.`);
  } catch (error) {
    notify('error', `Could not duplicate layout: ${errorMessage(error)}`);
  } finally {
    saving.value = false;
  }
}

async function deleteLayout() {
  if (!selected.value || selected.value.isSystem) return;
  if (!window.confirm(`Delete layout "${selected.value.name}" and its zones?`)) return;

  saving.value = true;
  try {
    const deletedName = selected.value.name;
    await api.deleteLayout(selected.value.id);
    selectedId.value = null;
    emit('refresh');
    notify('success', `Layout "${deletedName}" deleted.`);
  } catch (error) {
    notify('error', `Could not delete layout: ${errorMessage(error)}`);
  } finally {
    saving.value = false;
  }
}

function resetZoneForm() {
  zoneForm.id = null;
  zoneForm.key = '';
  zoneForm.name = '';
  zoneForm.kind = 'media';
  zoneForm.columnStart = 1;
  zoneForm.columnEnd = Math.min(2, (selected.value?.columns || 1) + 1);
  zoneForm.rowStart = 1;
  zoneForm.rowEnd = Math.min(2, (selected.value?.rows || 1) + 1);
}

function startAddZone() {
  resetZoneForm();
  zoneOpen.value = true;
}

function editZone(zone) {
  zoneForm.id = zone.id;
  zoneForm.key = zone.key;
  zoneForm.name = zone.name;
  zoneForm.kind = zone.kind;
  zoneForm.columnStart = zone.grid.columnStart;
  zoneForm.columnEnd = zone.grid.columnEnd;
  zoneForm.rowStart = zone.grid.rowStart;
  zoneForm.rowEnd = zone.grid.rowEnd;
  zoneOpen.value = true;
}

function cancelZone() {
  zoneOpen.value = false;
  resetZoneForm();
}

function zoneValidationError() {
  if (!selected.value) return 'Select a layout first.';
  const key = zoneForm.key.trim().toLowerCase();
  const name = zoneForm.name.trim();
  if (!zoneForm.id && !/^[a-z0-9][a-z0-9-]{1,31}$/.test(key)) {
    return 'Zone key must be 2–32 lowercase letters, digits or hyphens.';
  }
  if (!name) return 'Zone name is required.';

  const values = [
    zoneForm.columnStart,
    zoneForm.columnEnd,
    zoneForm.rowStart,
    zoneForm.rowEnd
  ].map((value) => Number(value));
  if (values.some((value) => !Number.isInteger(value))) {
    return 'Zone coordinates must be integers.';
  }
  const [columnStart, columnEnd, rowStart, rowEnd] = values;
  if (columnStart >= columnEnd || rowStart >= rowEnd) {
    return 'A zone must span at least one column and one row.';
  }
  if (
    columnStart < 1 ||
    rowStart < 1 ||
    columnEnd > selected.value.columns + 1 ||
    rowEnd > selected.value.rows + 1
  ) {
    return `Zone is outside the ${selected.value.columns}×${selected.value.rows} grid.`;
  }

  const candidate = { columnStart, columnEnd, rowStart, rowEnd };
  const conflict = selected.value.zones.find(
    (zone) =>
      zone.id !== zoneForm.id &&
      candidate.columnStart < zone.grid.columnEnd &&
      zone.grid.columnStart < candidate.columnEnd &&
      candidate.rowStart < zone.grid.rowEnd &&
      zone.grid.rowStart < candidate.rowEnd
  );
  if (conflict) return `Zone overlaps "${conflict.key}".`;
  return null;
}

async function saveZone() {
  const error = zoneValidationError();
  if (error) return notify('error', error);

  saving.value = true;
  try {
    const payload = {
      key: zoneForm.key.trim().toLowerCase(),
      name: zoneForm.name.trim(),
      kind: zoneForm.kind,
      columnStart: Number(zoneForm.columnStart),
      columnEnd: Number(zoneForm.columnEnd),
      rowStart: Number(zoneForm.rowStart),
      rowEnd: Number(zoneForm.rowEnd)
    };
    if (zoneForm.id) {
      await api.updateZone(zoneForm.id, {
        name: payload.name,
        columnStart: payload.columnStart,
        columnEnd: payload.columnEnd,
        rowStart: payload.rowStart,
        rowEnd: payload.rowEnd
      });
      notify('success', `Zone "${payload.name}" updated.`);
    } else {
      await api.createZone(selected.value.id, payload);
      notify('success', `Zone "${payload.name}" added.`);
    }
    cancelZone();
    emit('refresh');
  } catch (error) {
    notify('error', `Could not save zone: ${errorMessage(error)}`);
  } finally {
    saving.value = false;
  }
}

async function deleteZone(zone) {
  if (!window.confirm(`Delete zone "${zone.name}" and its playlist items?`)) return;
  saving.value = true;
  try {
    await api.deleteZone(zone.id);
    if (zoneForm.id === zone.id) cancelZone();
    emit('refresh');
    notify('success', `Zone "${zone.name}" deleted.`);
  } catch (error) {
    notify('error', `Could not delete zone: ${errorMessage(error)}`);
  } finally {
    saving.value = false;
  }
}
</script>

<style scoped>
.form-card {
  padding: 18px;
  background: #0f172a;
  border: 1px solid #1e293b;
  border-radius: 10px;
}

.form-card h3 {
  margin: 0 0 12px;
  font-size: 16px;
}

.table-container {
  overflow-x: auto;
}

.table-container table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.table-container th,
.table-container td {
  padding: 9px 10px;
  text-align: left;
  border-bottom: 1px solid #1e293b;
}

.table-container th {
  color: #94a3b8;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.btn-primary,
.btn-danger {
  padding: 8px 14px;
  color: #fff;
  cursor: pointer;
  border: 0;
  border-radius: 6px;
}

.btn-primary {
  background: #2563eb;
}

.btn-primary:hover {
  background: #1d4ed8;
}

.btn-danger {
  background: rgba(220, 38, 38, 0.8);
}

.btn-danger:hover {
  background: #dc2626;
}

.btn-primary:disabled,
.btn-danger:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.empty-state {
  color: #94a3b8;
  font-size: 13px;
}

.layout-editor {
  display: grid;
  grid-template-columns: minmax(230px, 300px) minmax(0, 1fr);
  gap: 20px;
  align-items: start;
}

.layout-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 0;
}

.list-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 4px;
}

.list-head h2 {
  margin: 0;
  font-size: 18px;
}

.list-head p {
  margin: 4px 0 0;
  color: #94a3b8;
  font-size: 12px;
  line-height: 1.4;
}

.layout-option {
  display: grid;
  grid-template-columns: 118px minmax(0, 1fr);
  gap: 10px;
  align-items: center;
  width: 100%;
  padding: 8px;
  text-align: left;
  cursor: pointer;
  background: #0f172a;
  border: 1px solid #1e293b;
  border-radius: 10px;
}

.layout-option:hover {
  border-color: #3b82f6;
}

.layout-option.active {
  border-color: #60a5fa;
  box-shadow: 0 0 0 2px rgba(96, 165, 250, 0.2);
}

.option-meta {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-width: 0;
}

.option-meta strong {
  overflow: hidden;
  color: #f1f5f9;
  font-size: 13px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.option-meta span {
  color: #94a3b8;
  font-size: 11px;
}

.option-meta em,
.badge {
  padding: 1px 5px;
  color: #93c5fd;
  font-size: 10px;
  font-style: normal;
  background: rgba(37, 99, 235, 0.15);
  border: 1px solid rgba(96, 165, 250, 0.35);
  border-radius: 999px;
}

.layout-detail {
  display: flex;
  flex-direction: column;
  gap: 14px;
  min-width: 0;
}

.detail-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.detail-head h2 {
  margin: 0;
  font-size: 22px;
}

.detail-head p {
  margin: 4px 0 0;
  color: #94a3b8;
  font-size: 13px;
}

.head-actions,
.form-actions,
.row-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.preview-wrap {
  max-width: 640px;
}

.field-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
}

.field-grid label {
  display: flex;
  flex-direction: column;
  gap: 5px;
  color: #cbd5e1;
  font-size: 12px;
}

.field-grid input,
.field-grid select {
  width: 100%;
  padding: 8px 10px;
  color: #f8fafc;
  background: #0b1120;
  border: 1px solid #334155;
  border-radius: 6px;
}

.field-grid input:disabled,
.field-grid select:disabled {
  color: #94a3b8;
  background: #1e293b;
}

.zone-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.zone-head h3,
.form-card h3,
.zone-form h4 {
  margin: 0 0 10px;
}

.zone-form {
  padding-top: 14px;
  margin-top: 14px;
  border-top: 1px solid #1e293b;
}

.kind-pill {
  display: inline-block;
  padding: 2px 7px;
  font-size: 11px;
  border-radius: 999px;
}

.kind-pill.media {
  color: #bfdbfe;
  background: rgba(37, 99, 235, 0.2);
}

.kind-pill.service {
  color: #a5f3fc;
  background: rgba(8, 145, 178, 0.2);
}

.coords {
  color: #94a3b8;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 12px;
}

.btn-secondary.small,
.btn-danger.small {
  padding: 4px 8px;
  font-size: 11px;
}

.btn-secondary {
  padding: 8px 14px;
  color: #e2e8f0;
  cursor: pointer;
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 6px;
}

.btn-secondary:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.empty-detail {
  min-height: 180px;
  display: grid;
  place-content: center;
  text-align: center;
}

.empty-detail h3 {
  margin-bottom: 6px;
}

.hint-inline {
  color: #94a3b8;
  font-size: 12px;
}

@media (max-width: 960px) {
  .layout-editor {
    grid-template-columns: 1fr;
  }

  .layout-list {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  }

  .list-head {
    grid-column: 1 / -1;
  }
}
/* Bright studio theme */
.layout-editor {
  gap: 22px;
}

.list-head h2,
.detail-head h2,
.zone-head h3,
.form-card h3,
.zone-form h4 {
  color: var(--ink);
  font-family: var(--font-display);
  letter-spacing: -0.03em;
}

.list-head h2,
.detail-head h2 {
  font-weight: 750;
}

.list-head p,
.detail-head p {
  color: var(--muted);
  font-size: 11px;
  line-height: 1.6;
}

.layout-option {
  padding: 9px;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-md);
  background: rgba(255, 253, 249, 0.82);
  box-shadow: var(--shadow-sm);
  transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

.layout-option:hover {
  border-color: #ffc9ba;
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.layout-option.active {
  border-color: #ffab94;
  box-shadow: 0 0 0 3px rgba(255, 107, 74, 0.12), var(--shadow-md);
}

.option-meta strong {
  color: var(--ink);
  font-size: 12px;
}

.option-meta span {
  color: var(--muted);
  font-size: 10px;
}

.option-meta em,
.badge {
  border: 0;
  background: var(--coral-soft);
  color: var(--coral-deep);
}

.form-card {
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-lg);
  background: rgba(255, 253, 249, 0.84);
  box-shadow: var(--shadow-md);
}

.table-container th,
.table-container td {
  border-bottom: 1px solid #f1e9de;
}

.table-container th {
  color: var(--muted);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.table-container td {
  color: var(--ink-soft);
}

.field-grid label {
  color: var(--muted-strong);
  font-size: 10px;
  font-weight: 700;
}

.field-grid input,
.field-grid select {
  padding: 9px 11px;
  border: 1px solid #e7ded1;
  border-radius: var(--radius-xs);
  background: #fffdf9;
  color: var(--ink);
  font-size: 12px;
}

.field-grid input:focus,
.field-grid select:focus {
  border-color: rgba(255, 107, 74, 0.62);
  box-shadow: 0 0 0 4px rgba(255, 107, 74, 0.09);
  outline: none;
}

.field-grid input:disabled,
.field-grid select:disabled {
  background: #f6f0e7;
  color: var(--muted);
}

.zone-form {
  border-top: 1px solid #f0e8dd;
}

.kind-pill.media {
  background: var(--sky-soft);
  color: #2168a5;
}

.kind-pill.service {
  background: var(--mint-soft);
  color: #14745a;
}

.coords {
  color: var(--muted);
}

.btn-primary {
  padding: 9px 15px;
  border: 0;
  border-radius: var(--radius-xs);
  background: linear-gradient(135deg, var(--coral) 0%, #ff9567 100%);
  box-shadow: 0 12px 22px -14px rgba(255, 107, 74, 0.85);
  color: #fff;
  font-size: 11px;
  font-weight: 750;
  white-space: nowrap;
  flex: 0 0 auto;
  cursor: pointer;
}

.btn-primary:hover {
  filter: saturate(1.05);
}

.btn-danger {
  padding: 8px 13px;
  border: 1px solid #ffd2c9;
  border-radius: var(--radius-xs);
  background: #fff5f1;
  color: #b84531;
  font-size: 11px;
  font-weight: 700;
  white-space: nowrap;
  flex: 0 0 auto;
  cursor: pointer;
}

.btn-danger:hover {
  border-color: #ffb9a9;
  background: #ffeae3;
}

.btn-secondary {
  padding: 9px 13px;
  border: 1px solid #e2d8ca;
  border-radius: var(--radius-xs);
  background: #fffdf9;
  color: var(--ink-soft);
  font-size: 11px;
  font-weight: 700;
  white-space: nowrap;
  flex: 0 0 auto;
  cursor: pointer;
}

.btn-secondary:hover {
  border-color: #ffc6b7;
  background: #fff7f1;
}

.btn-secondary.small,
.btn-danger.small {
  padding: 5px 8px;
  font-size: 10px;
}

.hint-inline,
.empty-state {
  color: var(--muted);
  font-size: 11px;
}

.empty-detail h3 {
  color: var(--ink);
}

@media (max-width: 960px) {
  .layout-editor {
    grid-template-columns: 1fr;
  }
}
</style>
