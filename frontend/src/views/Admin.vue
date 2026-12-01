<template>
  <div class="admin-container">
    <header class="admin-header">
      <div class="header-content">
        <div class="brand-lockup">
          <span class="brand-mark" aria-hidden="true">✦</span>
          <div>
            <p class="eyebrow">Smart Screen Studio</p>
            <h1>Admin Dashboard</h1>
            <p class="header-copy">
              Manage media, announcements, layouts, displays and per-zone playlists. Players
              refresh within 60 seconds.
            </p>
          </div>
        </div>
        <button class="btn-logout" @click="handleLogout">Logout</button>
      </div>
    </header>

    <div v-if="notice" :class="['notice', notice.type]" role="status">
      <span>{{ notice.text }}</span>
      <button class="notice-close" aria-label="Dismiss" @click="notice = null">×</button>
    </div>

    <div class="tabs">
      <button :class="['tab-btn', { active: currentTab === 'content' }]" @click="currentTab = 'content'">
        Content Library
      </button>
      <button :class="['tab-btn', { active: currentTab === 'ad' }]" @click="currentTab = 'ad'">
        Ad Library
      </button>
      <button
        :class="['tab-btn', { active: currentTab === 'announcement' }]"
        @click="currentTab = 'announcement'"
      >
        Announcements
      </button>
      <button :class="['tab-btn', { active: currentTab === 'display' }]" @click="currentTab = 'display'">
        Displays
      </button>
      <button :class="['tab-btn', { active: currentTab === 'layout' }]" @click="currentTab = 'layout'">
        Layouts
      </button>
    </div>

    <section v-if="currentTab === 'content'" class="module-section">
      <div class="form-card">
        <div class="form-group">
          <label for="content-title">Title</label>
          <input id="content-title" v-model="contentForm.title" placeholder="e.g. Company Culture" />
        </div>
        <div class="form-group">
          <label for="content-file">File (max 10MB)</label>
          <label class="file-picker" :class="{ 'has-file': contentForm.file }">
            <input
              id="content-file"
              ref="contentFileRef"
              type="file"
              accept=".jpg,.jpeg,.png,.gif,.mp4,image/jpeg,image/png,image/gif,video/mp4"
              @change="handleContentFile"
            />
            <span class="file-picker-button">{{ contentForm.file ? 'Change file' : 'Choose file' }}</span>
            <span class="file-picker-name">
              {{ contentForm.file?.name || 'JPG, PNG, GIF or MP4 · up to 10MB' }}
            </span>
          </label>
        </div>
        <button class="btn-primary" :disabled="isUploadingContent" @click="uploadContent">
          {{ isUploadingContent ? 'Uploading…' : 'Upload Media' }}
        </button>
        <p class="form-hint">
          Images display for their per-zone duration; videos play to the end. JPG, PNG, GIF or MP4
          accepted. Assign media to zones in the Displays tab.
        </p>
      </div>

      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Title</th>
              <th>Type</th>
              <th>Original file</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in contents" :key="c.id">
              <td>{{ c.id }}</td>
              <td>{{ c.title }}</td>
              <td>{{ formatType(c.type) }}</td>
              <td class="filename" :title="c.original_name || c.file_path">
                {{ c.original_name || c.file_path }}
              </td>
              <td><button class="btn-danger" @click="deleteContent(c.id)">Delete</button></td>
            </tr>
            <tr v-if="contents.length === 0">
              <td colspan="5" class="empty-state">No content available.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section v-if="currentTab === 'ad'" class="module-section">
      <div class="form-card">
        <div class="form-group">
          <label for="ad-title">Ad Campaign Name</label>
          <input id="ad-title" v-model="adForm.title" placeholder="e.g. Partner Promotion" />
        </div>
        <div class="form-group">
          <label for="ad-file">Ad Image (max 10MB)</label>
          <label class="file-picker" :class="{ 'has-file': adForm.file }">
            <input
              id="ad-file"
              ref="adFileRef"
              type="file"
              accept=".jpg,.jpeg,.png,.gif,image/jpeg,image/png,image/gif"
              @change="handleAdFile"
            />
            <span class="file-picker-button">{{ adForm.file ? 'Change image' : 'Choose image' }}</span>
            <span class="file-picker-name">
              {{ adForm.file?.name || 'JPG, PNG or GIF · up to 10MB' }}
            </span>
          </label>
        </div>
        <button class="btn-primary" :disabled="isUploadingAd" @click="uploadAd">
          {{ isUploadingAd ? 'Uploading…' : 'Upload Ad' }}
        </button>
        <p class="form-hint">
          Images only. Ads can be assigned to any media zone in the Displays tab.
        </p>
      </div>

      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Ad Name</th>
              <th>Original file</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in ads" :key="a.id">
              <td>{{ a.id }}</td>
              <td>{{ a.title }}</td>
              <td class="filename" :title="a.original_name || a.file_path">
                {{ a.original_name || a.file_path }}
              </td>
              <td><button class="btn-danger" @click="deleteAd(a.id)">Delete</button></td>
            </tr>
            <tr v-if="ads.length === 0">
              <td colspan="4" class="empty-state">No ads available.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section v-if="currentTab === 'announcement'" class="module-section">
      <div class="form-card announcement-form">
        <div class="form-row">
          <div class="form-group">
            <label for="announcement-title">Title</label>
            <input
              id="announcement-title"
              v-model="announcementForm.title"
              maxlength="120"
              placeholder="e.g. Office closed on Friday"
            />
          </div>
          <div class="form-group">
            <label for="announcement-kind">Type</label>
            <select id="announcement-kind" v-model="announcementForm.kind">
              <option value="notice">Notice</option>
              <option value="birthday">Birthday</option>
              <option value="event">Event</option>
              <option value="welcome">Welcome</option>
            </select>
          </div>
          <div class="form-group">
            <label for="announcement-priority">Priority</label>
            <input
              id="announcement-priority"
              v-model.number="announcementForm.priority"
              type="number"
              min="-10"
              max="10"
            />
          </div>
        </div>

        <div class="form-group">
          <label for="announcement-body">Message</label>
          <textarea
            id="announcement-body"
            v-model="announcementForm.body"
            maxlength="500"
            rows="2"
            placeholder="Short message shown in the ticker"
          ></textarea>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="announcement-start">Starts</label>
            <input id="announcement-start" v-model="announcementForm.startsAt" type="datetime-local" />
          </div>
          <div class="form-group">
            <label for="announcement-end">Ends</label>
            <input id="announcement-end" v-model="announcementForm.endsAt" type="datetime-local" />
          </div>
          <label class="checkbox-field">
            <input v-model="announcementForm.active" type="checkbox" />
            Active
          </label>
        </div>

        <div class="form-actions">
          <button class="btn-primary" :disabled="savingAnnouncement" @click="saveAnnouncement">
            {{ savingAnnouncement ? 'Saving…' : editingAnnouncementId ? 'Update Announcement' : 'Publish Announcement' }}
          </button>
          <button v-if="editingAnnouncementId" class="btn-secondary" @click="cancelAnnouncementEdit">
            Cancel
          </button>
        </div>
        <p class="form-hint">
          Leave the dates empty for an always-on message. All displays in this deployment show the
          same ticker; active messages appear within 60 seconds.
        </p>
      </div>

      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>Status</th>
              <th>Type</th>
              <th>Message</th>
              <th>Window</th>
              <th>Priority</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in announcements" :key="a.id">
              <td>
                <span :class="['status-pill', announcementStatus(a).toLowerCase()]">
                  {{ announcementStatus(a) }}
                </span>
              </td>
              <td>{{ kindLabel(a.kind) }}</td>
              <td class="announcement-cell">
                <strong>{{ a.title }}</strong>
                <div v-if="a.body" class="announcement-body">{{ a.body }}</div>
              </td>
              <td class="announcement-window">{{ formatAnnouncementWindow(a) }}</td>
              <td>{{ a.priority }}</td>
              <td class="action-buttons">
                <button class="btn-secondary" @click="editAnnouncement(a)">Edit</button>
                <button class="btn-danger" @click="deleteAnnouncement(a)">Delete</button>
              </td>
            </tr>
            <tr v-if="announcements.length === 0">
              <td colspan="6" class="empty-state">No announcements yet.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section v-if="currentTab === 'display'" class="module-section">
      <div class="form-card device-form">
        <div class="form-group">
          <label for="device-key">Device key</label>
          <input id="device-key" v-model="deviceForm.key" placeholder="e.g. branch-paris" />
        </div>
        <div class="form-group">
          <label for="device-name">Display name</label>
          <input id="device-name" v-model="deviceForm.name" placeholder="e.g. Paris Branch" />
        </div>
        <div class="form-group">
          <label for="device-location">Location</label>
          <input id="device-location" v-model="deviceForm.location" placeholder="e.g. Level 2" />
        </div>
        <div class="form-group">
          <label for="device-layout">Layout</label>
          <select id="device-layout" v-model.number="deviceForm.layoutId">
            <option v-for="layout in layouts" :key="layout.id" :value="layout.id">
              {{ layout.name }} ({{ layout.columns }}×{{ layout.rows }})
            </option>
          </select>
        </div>
        <button class="btn-primary" :disabled="isCreatingDevice" @click="createDevice">
          {{ isCreatingDevice ? 'Creating…' : 'Add Display' }}
        </button>
        <p class="form-hint">
          Each display has its own URL. Open <code>/display?device=KEY</code> on that screen.
        </p>
      </div>

      <div v-if="devices.length" class="table-container">
        <table>
          <thead>
            <tr>
              <th>Display</th>
              <th>Key</th>
              <th>Location</th>
              <th>Layout</th>
              <th>Player URL</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="device in devices" :key="device.id">
              <td>{{ device.name }}</td>
              <td><code>{{ device.key }}</code></td>
              <td>{{ device.location || '—' }}</td>
              <td>
                <select
                  class="inline-select"
                  :value="device.layoutId"
                  @change="updateDeviceLayout(device, $event)"
                >
                  <option v-for="layout in layouts" :key="layout.id" :value="layout.id">
                    {{ layout.name }}
                  </option>
                </select>
              </td>
              <td>
                <a :href="displayUrl(device)" target="_blank" rel="noopener">Open player</a>
              </td>
              <td>
                <button
                  class="btn-danger"
                  :disabled="device.key === 'lobby-main'"
                  :title="device.key === 'lobby-main' ? 'The default display cannot be deleted.' : ''"
                  @click="deleteDevice(device)"
                >
                  Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="selectedDevice" class="zone-editor">
        <div class="zone-editor-header">
          <div>
            <h2>{{ selectedDevice.name }} · {{ selectedLayout?.name }}</h2>
            <p>
              Edit the playlist of each media zone. Service zones render weather, metro and clock
              automatically.
            </p>
          </div>
          <select v-model.number="selectedDeviceId" class="inline-select" @change="syncZoneDrafts">
            <option v-for="device in devices" :key="device.id" :value="device.id">
              {{ device.name }} ({{ device.key }})
            </option>
          </select>
        </div>

        <div class="service-settings">
          <div class="service-settings-header">
            <div>
              <h3>Service settings</h3>
              <p>Weather location, metro lines, time zone and display language for this device.</p>
            </div>
            <button
              class="btn-primary small"
              :disabled="savingService"
              @click="saveServiceSettings"
            >
              {{ savingService ? 'Saving…' : 'Save service settings' }}
            </button>
          </div>

          <div class="settings-grid">
            <label class="field">
              <span>Weather location label</span>
              <input v-model="serviceForm.weatherLocation" placeholder="Paris, France" />
            </label>
            <label class="field">
              <span>Latitude</span>
              <input v-model="serviceForm.weatherLat" type="number" step="any" placeholder="48.8566" />
            </label>
            <label class="field">
              <span>Longitude</span>
              <input v-model="serviceForm.weatherLon" type="number" step="any" placeholder="2.3522" />
            </label>
            <label class="field">
              <span>Metro station</span>
              <input v-model="serviceForm.transitStation" placeholder="Gare de Lyon or stop_area:IDFM:71364" />
            </label>
            <label class="field">
              <span>Station label on screen</span>
              <input v-model="serviceForm.transitStationName" placeholder="Gare de Lyon" />
            </label>
            <label class="field">
              <span>Time zone</span>
              <input v-model="serviceForm.timezone" list="timezone-options" placeholder="Europe/Paris" />
              <datalist id="timezone-options">
                <option value="Europe/Paris"></option>
                <option value="Europe/London"></option>
                <option value="Europe/Brussels"></option>
                <option value="Europe/Madrid"></option>
                <option value="Europe/Berlin"></option>
                <option value="America/New_York"></option>
                <option value="Asia/Shanghai"></option>
                <option value="UTC"></option>
              </datalist>
            </label>
            <label class="field">
              <span>Display language</span>
              <select v-model="serviceForm.locale">
                <option value="en-GB">English</option>
                <option value="fr-FR">Français</option>
                <option value="zh-CN">中文</option>
                <option value="de-DE">Deutsch</option>
                <option value="es-ES">Español</option>
              </select>
            </label>
          </div>
          <p class="form-hint">
            Latitude and longitude must be set together. Leave both empty to use the server default.
          </p>

          <div class="line-picker">
            <div class="line-picker-header">
              <div>
                <strong>Metro lines to display</strong>
                <span>Select none to show the next departures for all lines.</span>
              </div>
              <button class="btn-secondary small" :disabled="loadingLines" @click="loadAvailableLines">
                {{ loadingLines ? 'Loading…' : 'Load lines' }}
              </button>
            </div>
            <p v-if="linesError" class="line-error">{{ linesError }}</p>
            <div v-else-if="availableLines.length" class="line-options">
              <label v-for="line in availableLines" :key="line.value" class="line-option">
                <input v-model="serviceForm.transitLines" type="checkbox" :value="line.value" />
                <span>{{ line.label }}</span>
                <em v-if="line.mode">{{ line.mode }}</em>
              </label>
            </div>
            <p v-else class="form-hint">
              Click “Load lines” to discover the lines serving this station. Demo mode lists Line 1,
              Line 14 and RER A.
            </p>
          </div>
        </div>

        <p v-if="mediaZones.length === 0" class="empty-state">
          This layout has no media zones. Pick another layout for the device.
        </p>

        <div v-for="zone in mediaZones" :key="zone.id" class="zone-card">
          <div class="zone-card-header">
            <div>
              <h3>{{ zone.name }}</h3>
              <span class="zone-meta">
                {{ zone.key }} · grid {{ zone.grid.columnStart }}/{{ zone.grid.columnEnd }} ×
                {{ zone.grid.rowStart }}/{{ zone.grid.rowEnd }}
              </span>
            </div>
            <button
              class="btn-primary small"
              :disabled="savingZone === zone.id"
              @click="saveZone(zone.id)"
            >
              {{ savingZone === zone.id ? 'Saving…' : 'Save zone' }}
            </button>
          </div>

          <ul v-if="(zoneDrafts[zone.id] || []).length" class="playlist-list">
            <li v-for="(item, itemIndex) in zoneDrafts[zone.id]" :key="`${zone.id}-${itemIndex}`">
              <span class="order">{{ itemIndex + 1 }}</span>
              <span class="media-meta">
                <strong>{{ item.title || 'Untitled' }}</strong>
                <em>{{ formatType(item.type) }}{{ item.source === 'ad' ? ' · Ad' : '' }}</em>
              </span>
              <label class="duration-field">
                <span>seconds</span>
                <input v-model.number="item.durationSeconds" type="number" min="3" max="300" />
              </label>
              <div class="item-actions">
                <button :disabled="itemIndex === 0" @click="moveItem(zone.id, itemIndex, -1)">↑</button>
                <button
                  :disabled="itemIndex === zoneDrafts[zone.id].length - 1"
                  @click="moveItem(zone.id, itemIndex, 1)"
                >
                  ↓
                </button>
                <button class="btn-danger" @click="removeItem(zone.id, itemIndex)">Remove</button>
              </div>
            </li>
          </ul>
          <p v-else class="empty-state small">This zone is empty. Add media below.</p>

          <div class="zone-add">
            <select v-model="addSelection[zone.id]" @change="addItem(zone.id)">
              <option value="">Add media to this zone…</option>
              <optgroup label="Content">
                <option v-for="c in contents" :key="`c-${c.id}`" :value="`content:${c.id}`">
                  {{ c.title || 'Untitled' }} ({{ formatType(c.type) }})
                </option>
              </optgroup>
              <optgroup v-if="ads.length" label="Advertisements">
                <option v-for="a in ads" :key="`a-${a.id}`" :value="`ad:${a.id}`">
                  {{ a.title || 'Untitled ad' }} (Ad)
                </option>
              </optgroup>
            </select>
          </div>
        </div>
      </div>
    </section>

    <section v-if="currentTab === 'layout'" class="module-section">
      <LayoutEditor :layouts="layouts" @refresh="fetchDisplays" @notice="handleChildNotice" />
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import api from '../api';
import LayoutEditor from '../components/LayoutEditor.vue';

const router = useRouter();

const currentTab = ref('content');
const contents = ref([]);
const ads = ref([]);
const devices = ref([]);
const layouts = ref([]);
const announcements = ref([]);
const contentForm = ref({ title: '', file: null });
const adForm = ref({ title: '', file: null });
const deviceForm = ref({ key: '', name: '', location: '', layoutId: null });
const announcementForm = ref(emptyAnnouncementForm());
const editingAnnouncementId = ref(null);
const contentFileRef = ref(null);
const adFileRef = ref(null);
const notice = ref(null);

const isUploadingContent = ref(false);
const isUploadingAd = ref(false);
const isCreatingDevice = ref(false);
const savingAnnouncement = ref(false);
const savingZone = ref(null);
const selectedDeviceId = ref(null);
const zoneDrafts = ref({});
const addSelection = reactive({});
const serviceForm = ref(emptyServiceForm());
const availableLines = ref([]);
const linesError = ref('');
const loadingLines = ref(false);
const savingService = ref(false);

const selectedDevice = computed(
  () => devices.value.find((device) => device.id === selectedDeviceId.value) || null
);

const selectedLayout = computed(
  () => layouts.value.find((layout) => layout.id === selectedDevice.value?.layoutId) || null
);

const mediaZones = computed(
  () => (selectedLayout.value?.zones || []).filter((zone) => zone.kind === 'media')
);

function setNotice(type, text) {
  notice.value = { type, text };
}

function handleChildNotice(type, text) {
  setNotice(type, text);
}

function errorMessage(error) {
  const serverMessage = error.response?.data?.error;
  if (serverMessage) return serverMessage;
  if (error.code === 'ECONNABORTED') return 'The server took too long to respond.';
  if (!error.response) return 'Cannot reach the server. Check that the backend is running.';
  return `Request failed (HTTP ${error.response.status}).`;
}

function formatType(value) {
  return value === 'video' ? 'Video' : 'Image';
}

function displayUrl(device) {
  return `${window.location.origin}/display?device=${encodeURIComponent(device.key)}`;
}

const handleLogout = () => {
  sessionStorage.removeItem('auth_user');
  sessionStorage.removeItem('auth_pass');
  router.push('/login');
};

async function fetchContents() {
  try {
    const res = await api.getContent();
    contents.value = Array.isArray(res.data) ? res.data : [];
  } catch (error) {
    console.error('Failed to fetch contents:', error);
    setNotice('error', `Could not load content: ${errorMessage(error)}`);
  }
}

async function fetchAds() {
  try {
    const res = await api.getAds();
    ads.value = Array.isArray(res.data) ? res.data : [];
  } catch (error) {
    console.error('Failed to fetch ads:', error);
    setNotice('error', `Could not load advertisements: ${errorMessage(error)}`);
  }
}

function emptyAnnouncementForm() {
  return {
    title: '',
    body: '',
    kind: 'notice',
    priority: 0,
    startsAt: '',
    endsAt: '',
    active: true
  };
}

function toLocalInput(value) {
  if (!value) return '';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '';
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 16);
}

function formatAnnouncementDate(value) {
  if (!value) return '';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '';
  return new Intl.DateTimeFormat('en-GB', {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit'
  }).format(date);
}

function formatAnnouncementWindow(announcement) {
  const start = formatAnnouncementDate(announcement.startsAt);
  const end = formatAnnouncementDate(announcement.endsAt);
  if (!start && !end) return 'Always on';
  if (start && !end) return `From ${start}`;
  if (!start && end) return `Until ${end}`;
  return `${start} → ${end}`;
}

function announcementStatus(announcement) {
  if (!announcement.active) return 'Disabled';
  const now = Date.now();
  if (announcement.startsAt && now < new Date(announcement.startsAt).getTime()) return 'Scheduled';
  if (announcement.endsAt && now > new Date(announcement.endsAt).getTime()) return 'Expired';
  return 'Live';
}

function kindLabel(kind) {
  const labels = {
    notice: 'Notice',
    birthday: 'Birthday',
    event: 'Event',
    welcome: 'Welcome'
  };
  return labels[kind] || 'Notice';
}

async function fetchAnnouncements() {
  try {
    const res = await api.getAnnouncements();
    announcements.value = Array.isArray(res.data) ? res.data : [];
  } catch (error) {
    console.error('Failed to fetch announcements:', error);
    setNotice('error', `Could not load announcements: ${errorMessage(error)}`);
  }
}

function editAnnouncement(announcement) {
  editingAnnouncementId.value = announcement.id;
  announcementForm.value = {
    title: announcement.title || '',
    body: announcement.body || '',
    kind: announcement.kind || 'notice',
    priority: Number(announcement.priority) || 0,
    startsAt: toLocalInput(announcement.startsAt),
    endsAt: toLocalInput(announcement.endsAt),
    active: Boolean(announcement.active)
  };
}

function cancelAnnouncementEdit() {
  editingAnnouncementId.value = null;
  announcementForm.value = emptyAnnouncementForm();
}

async function saveAnnouncement() {
  const form = announcementForm.value;
  if (!form.title.trim()) {
    setNotice('error', 'Announcement title is required.');
    return;
  }
  if (form.startsAt && form.endsAt && new Date(form.endsAt) <= new Date(form.startsAt)) {
    setNotice('error', 'The end time must be after the start time.');
    return;
  }

  const payload = {
    title: form.title.trim(),
    body: form.body.trim(),
    kind: form.kind,
    priority: Number(form.priority) || 0,
    active: Boolean(form.active),
    startsAt: form.startsAt ? new Date(form.startsAt).toISOString() : null,
    endsAt: form.endsAt ? new Date(form.endsAt).toISOString() : null
  };

  savingAnnouncement.value = true;
  try {
    if (editingAnnouncementId.value) {
      await api.updateAnnouncement(editingAnnouncementId.value, payload);
      setNotice('success', 'Announcement updated. Players refresh within 60 seconds.');
    } else {
      await api.createAnnouncement(payload);
      setNotice('success', 'Announcement published. Players refresh within 60 seconds.');
    }
    cancelAnnouncementEdit();
    await fetchAnnouncements();
  } catch (error) {
    console.error('Save announcement error:', error);
    setNotice('error', `Could not save announcement: ${errorMessage(error)}`);
  } finally {
    savingAnnouncement.value = false;
  }
}

async function deleteAnnouncement(announcement) {
  if (!confirm(`Delete announcement “${announcement.title}”?`)) return;
  try {
    await api.deleteAnnouncement(announcement.id);
    if (editingAnnouncementId.value === announcement.id) cancelAnnouncementEdit();
    setNotice('success', 'Announcement deleted.');
    await fetchAnnouncements();
  } catch (error) {
    console.error('Delete announcement error:', error);
    setNotice('error', `Could not delete announcement: ${errorMessage(error)}`);
  }
}

async function fetchDisplays() {
  try {
    const [deviceResponse, layoutResponse] = await Promise.all([api.getDevices(), api.getLayouts()]);
    devices.value = Array.isArray(deviceResponse.data) ? deviceResponse.data : [];
    layouts.value = Array.isArray(layoutResponse.data) ? layoutResponse.data : [];

    if (!selectedDeviceId.value || !devices.value.some((d) => d.id === selectedDeviceId.value)) {
      selectedDeviceId.value = devices.value[0]?.id ?? null;
    }
    if (!deviceForm.value.layoutId) {
      deviceForm.value.layoutId = layouts.value[0]?.id ?? null;
    }
    syncZoneDrafts();
  } catch (error) {
    console.error('Failed to fetch displays:', error);
    setNotice('error', `Could not load displays: ${errorMessage(error)}`);
  }
}

function mapItems(items) {
  return (items || []).map((item) => ({
    contentId: item.contentId,
    adId: item.adId,
    title: item.title,
    type: item.type,
    source: item.source,
    durationSeconds: item.durationSeconds
  }));
}

function syncZoneDrafts() {
  const nextDrafts = {};
  for (const zone of mediaZones.value) {
    nextDrafts[zone.id] = mapItems(zone.playlist?.items);
  }
  zoneDrafts.value = nextDrafts;
  syncServiceForm();
}

function emptyServiceForm() {
  return {
    weatherLocation: '',
    weatherLat: '',
    weatherLon: '',
    transitStation: '',
    transitStationName: '',
    transitLines: [],
    timezone: 'Europe/Paris',
    locale: 'en-GB'
  };
}

function syncServiceForm() {
  const device = selectedDevice.value;
  const service = device?.service || {};
  serviceForm.value = {
    weatherLocation: service.weather?.location || '',
    weatherLat: service.weather?.lat ?? '',
    weatherLon: service.weather?.lon ?? '',
    transitStation: service.transit?.station || '',
    transitStationName: service.transit?.stationName || '',
    transitLines: [...(service.transit?.lines || [])],
    timezone: service.timezone || 'Europe/Paris',
    locale: service.locale || 'en-GB'
  };
  availableLines.value = [];
  linesError.value = '';
}

function numberOrNull(value) {
  if (value === '' || value === null || value === undefined) return null;
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

async function loadAvailableLines() {
  loadingLines.value = true;
  linesError.value = '';
  try {
    const station = serviceForm.value.transitStation.trim();
    const response = await api.getTransitLines(station ? { station } : {});
    availableLines.value = Array.isArray(response.data?.lines) ? response.data.lines : [];
    if (!availableLines.value.length) {
      linesError.value = 'No lines found for this station. Check the station name or API key.';
    }
  } catch (error) {
    console.error('Load metro lines error:', error);
    linesError.value = `Could not load lines: ${errorMessage(error)}`;
  } finally {
    loadingLines.value = false;
  }
}

async function saveServiceSettings() {
  if (!selectedDevice.value) return;

  const latitude = numberOrNull(serviceForm.value.weatherLat);
  const longitude = numberOrNull(serviceForm.value.weatherLon);
  const latitudeText = String(serviceForm.value.weatherLat ?? '').trim();
  const longitudeText = String(serviceForm.value.weatherLon ?? '').trim();
  if ((latitudeText && latitude === null) || (longitudeText && longitude === null)) {
    setNotice('error', 'Latitude and longitude must be numbers.');
    return;
  }
  if ((latitude === null) !== (longitude === null)) {
    setNotice('error', 'Latitude and longitude must be provided together.');
    return;
  }
  if (latitude !== null && (latitude < -90 || latitude > 90)) {
    setNotice('error', 'Latitude must be between -90 and 90.');
    return;
  }
  if (longitude !== null && (longitude < -180 || longitude > 180)) {
    setNotice('error', 'Longitude must be between -180 and 180.');
    return;
  }

  savingService.value = true;
  try {
    await api.updateDevice(selectedDevice.value.id, {
      weatherLocation: serviceForm.value.weatherLocation.trim(),
      weatherLat: latitude,
      weatherLon: longitude,
      transitStation: serviceForm.value.transitStation.trim(),
      transitStationName: serviceForm.value.transitStationName.trim(),
      transitLines: serviceForm.value.transitLines,
      timezone: serviceForm.value.timezone.trim() || 'Europe/Paris',
      locale: serviceForm.value.locale
    });
    setNotice('success', 'Service settings saved. Players update within 60 seconds.');
    await fetchDisplays();
    await loadAvailableLines();
  } catch (error) {
    console.error('Save service settings error:', error);
    setNotice('error', `Could not save service settings: ${errorMessage(error)}`);
  } finally {
    savingService.value = false;
  }
}

function handleContentFile(event) {
  contentForm.value.file = event.target.files?.[0] || null;
}

function handleAdFile(event) {
  adForm.value.file = event.target.files?.[0] || null;
}

function validateFile(file, kind) {
  if (!file) return 'Please select a file.';
  if (file.size === 0) return 'The selected file is empty.';

  const extension = `.${(file.name.split('.').pop() || '').toLowerCase()}`;
  const allowed =
    kind === 'ad'
      ? ['.jpg', '.jpeg', '.png', '.gif']
      : ['.jpg', '.jpeg', '.png', '.gif', '.mp4'];

  if (!allowed.includes(extension)) {
    return kind === 'ad'
      ? 'Advertisements must be JPG, PNG or GIF images.'
      : 'Content must be JPG, PNG, GIF or MP4.';
  }
  if (file.size > 10 * 1024 * 1024) return 'File size exceeds the 10MB limit.';
  return null;
}

async function uploadContent() {
  const validationError = validateFile(contentForm.value.file, 'content');
  if (validationError) {
    setNotice('error', validationError);
    return;
  }

  isUploadingContent.value = true;
  const formData = new FormData();
  formData.append('title', contentForm.value.title.trim() || 'Untitled');
  formData.append('file', contentForm.value.file);

  try {
    await api.uploadContent(formData);
    contentForm.value = { title: '', file: null };
    if (contentFileRef.value) contentFileRef.value.value = '';
    setNotice('success', 'Media uploaded. Assign it to a zone in the Displays tab.');
    await fetchContents();
  } catch (error) {
    console.error('Upload content error:', error);
    setNotice('error', `Upload failed: ${errorMessage(error)}`);
  } finally {
    isUploadingContent.value = false;
  }
}

async function uploadAd() {
  const validationError = validateFile(adForm.value.file, 'ad');
  if (validationError) {
    setNotice('error', validationError);
    return;
  }

  isUploadingAd.value = true;
  const formData = new FormData();
  formData.append('title', adForm.value.title.trim() || 'Untitled Ad');
  formData.append('file', adForm.value.file);

  try {
    await api.uploadAd(formData);
    adForm.value = { title: '', file: null };
    if (adFileRef.value) adFileRef.value.value = '';
    setNotice('success', 'Advertisement uploaded. Assign it to a zone in the Displays tab.');
    await fetchAds();
  } catch (error) {
    console.error('Upload ad error:', error);
    setNotice('error', `Upload failed: ${errorMessage(error)}`);
  } finally {
    isUploadingAd.value = false;
  }
}

async function deleteContent(id) {
  if (!confirm('Are you sure you want to delete this content?')) return;
  try {
    await api.deleteContent(id);
    setNotice('success', 'Content deleted.');
    await fetchContents();
    await fetchDisplays();
  } catch (error) {
    console.error('Delete error:', error);
    setNotice('error', `Delete failed: ${errorMessage(error)}`);
  }
}

async function deleteAd(id) {
  if (!confirm('Are you sure you want to delete this ad?')) return;
  try {
    await api.deleteAd(id);
    setNotice('success', 'Advertisement deleted.');
    await fetchAds();
    await fetchDisplays();
  } catch (error) {
    console.error('Delete error:', error);
    setNotice('error', `Delete failed: ${errorMessage(error)}`);
  }
}

async function createDevice() {
  if (!deviceForm.value.key.trim() || !deviceForm.value.name.trim()) {
    setNotice('error', 'Device key and display name are required.');
    return;
  }

  isCreatingDevice.value = true;
  try {
    const response = await api.createDevice({
      key: deviceForm.value.key.trim().toLowerCase(),
      name: deviceForm.value.name.trim(),
      location: deviceForm.value.location.trim(),
      layoutId: deviceForm.value.layoutId
    });
    deviceForm.value = {
      key: '',
      name: '',
      location: '',
      layoutId: layouts.value[0]?.id ?? null
    };
    await fetchDisplays();
    selectedDeviceId.value = response.data.id;
    syncZoneDrafts();
    setNotice('success', `Display "${response.data.key}" created.`);
  } catch (error) {
    console.error('Create device error:', error);
    setNotice('error', `Could not create display: ${errorMessage(error)}`);
  } finally {
    isCreatingDevice.value = false;
  }
}

async function updateDeviceLayout(device, event) {
  const layoutId = Number(event.target.value);
  try {
    await api.updateDevice(device.id, { layoutId });
    setNotice('success', `Layout updated for ${device.name}.`);
    await fetchDisplays();
  } catch (error) {
    console.error('Update device error:', error);
    setNotice('error', `Could not update display: ${errorMessage(error)}`);
    event.target.value = device.layoutId;
  }
}

async function deleteDevice(device) {
  if (device.key === 'lobby-main') return;
  if (!confirm(`Delete display "${device.name}" (${device.key})?`)) return;
  try {
    await api.deleteDevice(device.id);
    setNotice('success', 'Display deleted.');
    await fetchDisplays();
  } catch (error) {
    console.error('Delete device error:', error);
    setNotice('error', `Could not delete display: ${errorMessage(error)}`);
  }
}

function addItem(zoneId) {
  const selection = addSelection[zoneId];
  if (!selection) return;

  const [source, rawId] = selection.split(':');
  const id = Number(rawId);
  const draft = zoneDrafts.value[zoneId] || [];
  const duplicate = draft.some((item) =>
    source === 'content' ? item.contentId === id : item.adId === id
  );
  if (duplicate) {
    setNotice('error', 'That media item is already in this playlist.');
    addSelection[zoneId] = '';
    return;
  }

  if (source === 'content') {
    const media = contents.value.find((item) => item.id === id);
    if (!media) return;
    draft.push({
      contentId: id,
      adId: null,
      title: media.title,
      type: media.type,
      source: 'content',
      durationSeconds: media.type === 'video' ? 6 : 6
    });
  } else {
    const media = ads.value.find((item) => item.id === id);
    if (!media) return;
    draft.push({
      contentId: null,
      adId: id,
      title: media.title,
      type: 'image',
      source: 'ad',
      durationSeconds: 8
    });
  }

  zoneDrafts.value[zoneId] = draft;
  addSelection[zoneId] = '';
}

function moveItem(zoneId, index, direction) {
  const draft = zoneDrafts.value[zoneId];
  const target = index + direction;
  if (!draft || target < 0 || target >= draft.length) return;
  const [item] = draft.splice(index, 1);
  draft.splice(target, 0, item);
  zoneDrafts.value[zoneId] = draft;
}

function removeItem(zoneId, index) {
  zoneDrafts.value[zoneId]?.splice(index, 1);
  zoneDrafts.value[zoneId] = [...(zoneDrafts.value[zoneId] || [])];
}

async function saveZone(zoneId) {
  const items = (zoneDrafts.value[zoneId] || []).map((item) => ({
    contentId: item.contentId || null,
    adId: item.adId || null,
    durationSeconds: Number(item.durationSeconds)
  }));

  savingZone.value = zoneId;
  try {
    const response = await api.saveZonePlaylist(zoneId, items);
    zoneDrafts.value[zoneId] = mapItems(response.data?.items);
    setNotice('success', 'Zone playlist saved. Players update within 60 seconds.');
  } catch (error) {
    console.error('Save playlist error:', error);
    setNotice('error', `Could not save playlist: ${errorMessage(error)}`);
  } finally {
    savingZone.value = null;
  }
}

onMounted(async () => {
  await Promise.all([fetchContents(), fetchAds(), fetchAnnouncements()]);
  await fetchDisplays();
});
</script>

<style scoped>
.admin-container {
  max-width: 1180px;
  margin: 0 auto;
  padding: 40px 20px 60px;
  font-family: 'Inter', 'Segoe UI', sans-serif;
  color: #333;
}

.admin-header {
  margin-bottom: 30px;
  border-bottom: 2px solid #eaeaea;
  padding-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
}

.admin-header h1 {
  margin: 0 0 8px;
  font-size: 28px;
  font-weight: 600;
  color: #1a1f3a;
}

.admin-header p {
  margin: 0;
  color: #555;
}

.btn-logout {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  background: #ef5350;
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-logout:hover {
  background: #e53935;
}

.notice {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 14px;
}

.notice.error {
  border: 1px solid #f5c6c0;
  background: #fdecea;
  color: #b71c1c;
}

.notice.success {
  border: 1px solid #c8e6c9;
  background: #e8f5e9;
  color: #1b5e20;
}

.notice-close {
  border: none;
  background: none;
  color: inherit;
  font-size: 20px;
  line-height: 1;
  cursor: pointer;
}

.tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 30px;
  border-bottom: 2px solid #eaeaea;
}

.tab-btn {
  padding: 12px 24px;
  border: none;
  border-bottom: 3px solid transparent;
  background: none;
  color: #555;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  margin-bottom: -2px;
  transition: color 0.2s ease, border-color 0.2s ease;
}

.tab-btn:hover {
  color: #1a73e8;
}

.tab-btn.active {
  border-bottom-color: #1a73e8;
  color: #1a73e8;
}

.form-card {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 20px;
  margin-bottom: 30px;
  border: 1px solid #eaeaea;
  border-radius: 12px;
  background: #f8f9fa;
  padding: 24px;
}

.device-form .form-group {
  min-width: 150px;
}

.form-group {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 8px;
  min-width: 180px;
}

.form-group label {
  color: #555;
  font-size: 14px;
  font-weight: 500;
}

.form-group input,
.form-group select {
  padding: 10px 12px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.form-group input:focus,
.form-group select:focus {
  border-color: #1a73e8;
}

.form-hint {
  flex-basis: 100%;
  margin: 0;
  color: #777;
  font-size: 13px;
  line-height: 1.5;
}

.form-hint code {
  padding: 1px 4px;
  border-radius: 3px;
  background: #eef1f5;
}

.btn-primary {
  height: 42px;
  padding: 10px 24px;
  border: none;
  border-radius: 6px;
  background: #1a73e8;
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #1557b0;
}

.btn-primary:disabled {
  background: #b0bec5;
  cursor: not-allowed;
}

.btn-primary.small {
  height: 34px;
  padding: 6px 14px;
  font-size: 13px;
}

.btn-danger {
  padding: 6px 12px;
  border: none;
  border-radius: 4px;
  background: #ef5350;
  color: #fff;
  font-size: 13px;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-danger:hover {
  background: #e53935;
}

.btn-danger:disabled {
  background: #e0e0e0;
  color: #999;
  cursor: not-allowed;
}

.table-container {
  overflow-x: auto;
  border: 1px solid #eaeaea;
  border-radius: 8px;
  background: #fff;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 16px;
  border-bottom: 1px solid #eaeaea;
  text-align: left;
}

th {
  background: #fcfcfc;
  color: #555;
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
}

td {
  color: #333;
  font-size: 14px;
}

.filename {
  max-width: 240px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.empty-state {
  padding: 30px;
  color: #777;
  text-align: center;
  font-style: italic;
}

.empty-state.small {
  padding: 14px;
  font-size: 13px;
}

.inline-select {
  padding: 6px 8px;
  border: 1px solid #ccc;
  border-radius: 4px;
  background: #fff;
  font-size: 13px;
}

.zone-editor {
  margin-top: 34px;
}

.zone-editor-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 18px;
}

.zone-editor-header h2 {
  margin: 0 0 6px;
  color: #1a1f3a;
  font-size: 20px;
}

.zone-editor-header p {
  margin: 0;
  color: #666;
  font-size: 13px;
}

.announcement-form {
  display: block;
}

.announcement-form .form-row {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 16px;
}

.announcement-form .form-group {
  min-width: 160px;
}

.announcement-form textarea {
  width: 100%;
  box-sizing: border-box;
  padding: 10px 12px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-family: inherit;
  font-size: 14px;
  line-height: 1.5;
  outline: none;
  resize: vertical;
}

.announcement-form textarea:focus {
  border-color: #1a73e8;
}

.checkbox-field {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 42px;
  color: #555;
  font-size: 14px;
  font-weight: 500;
}

.form-actions {
  display: flex;
  gap: 10px;
}

.status-pill {
  display: inline-block;
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.status-pill.live {
  background: #e6f4ea;
  color: #137333;
}

.status-pill.scheduled {
  background: #e8f0fe;
  color: #1a73e8;
}

.status-pill.expired,
.status-pill.disabled {
  background: #f1f3f4;
  color: #5f6368;
}

.announcement-cell {
  max-width: 420px;
}

.announcement-body {
  margin-top: 4px;
  overflow: hidden;
  color: #666;
  font-size: 13px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.announcement-window {
  color: #555;
  font-size: 13px;
  white-space: nowrap;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.service-settings {
  margin-bottom: 20px;
  padding: 18px;
  border: 1px solid #dfe5ec;
  border-radius: 10px;
  background: #f8fafc;
}

.service-settings-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 14px;
}

.service-settings-header h3 {
  margin: 0 0 4px;
  color: #1a1f3a;
  font-size: 16px;
}

.service-settings-header p {
  margin: 0;
  color: #666;
  font-size: 13px;
}

.settings-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 12px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
  color: #445;
}

.field input,
.field select {
  height: 38px;
  padding: 7px 9px;
  border: 1px solid #ccc;
  border-radius: 6px;
  background: #fff;
  font-size: 13px;
}

.line-picker {
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid #e3e8ee;
}

.line-picker-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 10px;
}

.line-picker-header strong {
  display: block;
  color: #1a1f3a;
  font-size: 14px;
  margin-bottom: 2px;
}

.line-picker-header span {
  color: #777;
  font-size: 12px;
}

.line-options {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.line-option {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  border: 1px solid #d4dce5;
  border-radius: 999px;
  background: #fff;
  font-size: 13px;
  cursor: pointer;
}

.line-option em {
  color: #8892a4;
  font-size: 11px;
  font-style: normal;
}

.line-error {
  margin: 0;
  color: #c62828;
  font-size: 13px;
}

.btn-secondary {
  padding: 8px 14px;
  border: 1px solid #c8d1dc;
  border-radius: 6px;
  background: #fff;
  color: #1a1f3a;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
}

.btn-secondary:hover {
  background: #eef3f9;
}

.btn-secondary:disabled {
  color: #999;
  cursor: not-allowed;
}

.btn-secondary.small {
  height: 34px;
  padding: 6px 12px;
}

.zone-card {
  margin-bottom: 18px;
  border: 1px solid #e2e6ea;
  border-radius: 10px;
  background: #fff;
  padding: 18px;
}

.zone-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 12px;
}

.zone-card-header h3 {
  margin: 0 0 4px;
  color: #1a1f3a;
  font-size: 16px;
}

.zone-meta {
  color: #888;
  font-size: 12px;
}

.playlist-list {
  margin: 0 0 12px;
  padding: 0;
  list-style: none;
}

.playlist-list li {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid #f0f2f5;
}

.order {
  display: grid;
  width: 24px;
  height: 24px;
  place-items: center;
  border-radius: 50%;
  background: #eef4ff;
  color: #1a73e8;
  font-size: 12px;
  font-weight: 600;
}

.media-meta {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
}

.media-meta strong {
  overflow: hidden;
  color: #222;
  font-size: 14px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.media-meta em {
  color: #888;
  font-size: 12px;
  font-style: normal;
}

.duration-field {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #777;
  font-size: 12px;
}

.duration-field input {
  width: 64px;
  padding: 6px 8px;
  border: 1px solid #ccc;
  border-radius: 4px;
  font-size: 13px;
}

.item-actions {
  display: flex;
  gap: 6px;
}

.item-actions button {
  padding: 5px 9px;
  border: 1px solid #d5dbe2;
  border-radius: 4px;
  background: #fff;
  color: #444;
  font-size: 12px;
  cursor: pointer;
}

.item-actions button:disabled {
  color: #bbb;
  cursor: not-allowed;
}

.zone-add select {
  width: 100%;
  max-width: 460px;
  padding: 9px 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
  background: #fff;
  font-size: 13px;
}

@media (max-width: 760px) {
  .zone-editor-header,
  .zone-card-header {
    flex-direction: column;
    align-items: stretch;
  }

  .playlist-list li {
    flex-wrap: wrap;
  }
}
/* Bright studio theme */
.admin-container {
  max-width: 1240px;
  padding: 34px 26px 76px;
  color: var(--ink);
  font-family: var(--font-sans);
}

.admin-header {
  position: relative;
  margin-bottom: 24px;
  padding: 30px 32px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-xl);
  background:
    radial-gradient(360px 260px at 92% -20%, rgba(255, 196, 153, 0.55), transparent 68%),
    radial-gradient(320px 240px at 8% 120%, rgba(196, 232, 255, 0.5), transparent 70%),
    rgba(255, 253, 249, 0.72);
  box-shadow: var(--shadow-xl);
  backdrop-filter: blur(18px);
}

.admin-header::after {
  position: absolute;
  top: -70px;
  right: 12%;
  width: 190px;
  height: 190px;
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: 50%;
  content: "";
}

.header-content {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 24px;
}

.brand-lockup {
  display: flex;
  align-items: flex-start;
  gap: 18px;
}

.brand-mark {
  display: grid;
  flex: 0 0 auto;
  width: 52px;
  height: 52px;
  place-items: center;
  border-radius: 18px;
  background: linear-gradient(145deg, var(--coral) 0%, var(--apricot) 100%);
  box-shadow: 0 18px 34px -18px rgba(255, 107, 74, 0.9);
  color: #fff;
  font-size: 24px;
}

.eyebrow {
  margin: 0 0 7px;
  color: var(--coral-deep);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.2em;
  text-transform: uppercase;
}

.admin-header h1 {
  margin: 0 0 7px;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: clamp(32px, 4vw, 44px);
  font-weight: 780;
  letter-spacing: -0.055em;
  line-height: 1;
}

.admin-header p {
  margin: 0;
  color: var(--muted);
  font-size: 13px;
}

.header-copy {
  max-width: 620px;
  line-height: 1.55;
}

.btn-logout {
  flex: 0 0 auto;
  padding: 11px 18px;
  border: 1px solid #ffd9d0;
  border-radius: var(--radius-pill);
  background: rgba(255, 255, 255, 0.64);
  box-shadow: var(--shadow-sm);
  color: #b94d38;
  font-size: 12px;
  font-weight: 750;
  white-space: nowrap;
  cursor: pointer;
  transition: background 0.2s ease, transform 0.2s ease;
}

.btn-logout:hover {
  background: #fff;
  transform: translateY(-1px);
}

.notice {
  margin-bottom: 18px;
  padding: 13px 16px;
  border-radius: var(--radius-md);
  font-size: 13px;
  font-weight: 600;
  box-shadow: var(--shadow-sm);
}

.notice.error {
  border: 1px solid #ffd1c7;
  background: #fff2ee;
  color: #a83d2a;
}

.notice.success {
  border: 1px solid #c8f0e1;
  background: #effcf6;
  color: #126c52;
}

.notice-close {
  color: inherit;
  font-size: 19px;
}

.tabs {
  display: inline-flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-bottom: 24px;
  padding: 6px;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-pill);
  background: rgba(255, 253, 249, 0.62);
  box-shadow: var(--shadow-md);
  backdrop-filter: blur(16px);
}

.tab-btn {
  margin: 0;
  padding: 10px 18px;
  border: 0;
  border-radius: var(--radius-pill);
  background: transparent;
  color: var(--muted);
  font-size: 12px;
  font-weight: 750;
  letter-spacing: 0.01em;
  cursor: pointer;
  transition: color 0.2s ease, background 0.2s ease, box-shadow 0.2s ease;
}

.tab-btn:hover {
  background: rgba(255, 255, 255, 0.66);
  color: var(--ink);
}

.tab-btn.active {
  border: 0;
  background: linear-gradient(135deg, var(--coral) 0%, #ff9567 100%);
  box-shadow: 0 12px 22px -12px rgba(255, 107, 74, 0.9);
  color: #fff;
}

.form-card {
  align-items: flex-end;
  gap: 18px;
  margin-bottom: 22px;
  padding: 24px;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-lg);
  background: rgba(255, 253, 249, 0.82);
  box-shadow: var(--shadow-lg);
}

.form-group {
  gap: 7px;
}

.form-group label {
  color: var(--ink-soft);
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0.02em;
}

.form-group input,
.form-group select,
.announcement-form textarea,
.field input,
.field select,
.inline-select,
.zone-add select {
  border: 1px solid #e7ded1;
  border-radius: var(--radius-sm);
  background: #fffdf9;
  color: var(--ink);
  font-size: 13px;
  outline: none;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.form-group input,
.form-group select {
  height: 44px;
  padding: 0 13px;
}

.form-group input:focus,
.form-group select:focus,
.announcement-form textarea:focus,
.field input:focus,
.field select:focus,
.inline-select:focus,
.zone-add select:focus {
  border-color: rgba(255, 107, 74, 0.62);
  box-shadow: 0 0 0 4px rgba(255, 107, 74, 0.09);
}

.form-group input::placeholder,
.announcement-form textarea::placeholder,
.field input::placeholder {
  color: #aaa294;
}

.form-hint {
  color: var(--muted);
  font-size: 11px;
  line-height: 1.65;
}

.form-hint code {
  background: #fffaf2;
}

.btn-primary {
  height: 44px;
  padding: 0 20px;
  border: 0;
  border-radius: var(--radius-sm);
  background: linear-gradient(135deg, var(--coral) 0%, #ff9567 100%);
  box-shadow: 0 14px 24px -15px rgba(255, 107, 74, 0.9);
  color: #fff;
  font-size: 12px;
  font-weight: 750;
  white-space: nowrap;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
}

.btn-primary:hover {
  box-shadow: 0 18px 28px -15px rgba(255, 107, 74, 0.95);
  filter: saturate(1.05);
  transform: translateY(-1px);
}

.btn-primary:disabled {
  background: #d9d1c5;
  box-shadow: none;
  cursor: not-allowed;
  transform: none;
}

.btn-primary.small {
  height: 36px;
  padding: 0 14px;
  font-size: 11px;
}

.btn-danger {
  padding: 7px 12px;
  border: 1px solid #ffd2c9;
  border-radius: var(--radius-xs);
  background: #fff5f1;
  color: #b84531;
  font-size: 11px;
  font-weight: 700;
  white-space: nowrap;
  cursor: pointer;
  transition: background 0.2s ease, border-color 0.2s ease;
}

.btn-danger:hover {
  border-color: #ffb9a9;
  background: #ffeae3;
}

.btn-danger:disabled {
  border-color: #eee7dc;
  background: #f7f2ea;
  color: #b9b0a2;
  cursor: not-allowed;
}

.btn-secondary {
  padding: 8px 14px;
  border: 1px solid #e2d8ca;
  border-radius: var(--radius-xs);
  background: #fffdf9;
  color: var(--ink-soft);
  font-size: 11px;
  font-weight: 700;
  white-space: nowrap;
  cursor: pointer;
  transition: background 0.2s ease, border-color 0.2s ease;
}

.btn-secondary:hover {
  border-color: #ffc6b7;
  background: #fff7f1;
}

.btn-secondary:disabled {
  color: #b9b0a2;
  cursor: not-allowed;
}

.btn-secondary.small {
  height: 34px;
  padding: 0 12px;
}

.table-container {
  overflow-x: auto;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-lg);
  background: rgba(255, 253, 249, 0.84);
  box-shadow: var(--shadow-lg);
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 15px 18px;
  border-bottom: 1px solid #f1e9de;
  text-align: left;
}

th {
  background: rgba(255, 250, 243, 0.7);
  color: var(--muted);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  white-space: nowrap;
}

td {
  color: var(--ink-soft);
  font-size: 12px;
}

tbody tr {
  transition: background 0.15s ease;
}

tbody tr:hover {
  background: rgba(255, 249, 241, 0.72);
}

tbody tr:last-child td {
  border-bottom: 0;
}

.filename {
  max-width: 230px;
  color: var(--muted);
  font-size: 11px;
}

.empty-state {
  padding: 34px;
  color: var(--muted);
  font-size: 12px;
  font-style: normal;
  text-align: center;
}

.empty-state.small {
  padding: 16px;
  font-size: 11px;
}

.inline-select {
  height: 34px;
  padding: 0 9px;
  font-size: 11px;
}

.zone-editor {
  margin-top: 26px;
}

.zone-editor-header {
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 16px;
  padding: 4px 2px;
}

.zone-editor-header h2 {
  margin: 0 0 5px;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 750;
  letter-spacing: -0.04em;
}

.zone-editor-header p {
  color: var(--muted);
  font-size: 12px;
}

.announcement-form {
  display: block;
}

.announcement-form .form-row {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  margin-bottom: 15px;
}

.announcement-form .form-group {
  min-width: 160px;
}

.announcement-form textarea {
  width: 100%;
  padding: 12px 13px;
  font-family: inherit;
  font-size: 13px;
  line-height: 1.6;
  resize: vertical;
}

.checkbox-field {
  height: 44px;
  color: var(--ink-soft);
  font-size: 12px;
  font-weight: 700;
}

.checkbox-field input {
  accent-color: var(--coral);
}

.form-actions {
  gap: 9px;
}

.status-pill {
  padding: 4px 10px;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.07em;
}

.status-pill.live {
  background: var(--mint-soft);
  color: #14745a;
}

.status-pill.scheduled {
  background: var(--sky-soft);
  color: #2168a5;
}

.status-pill.expired,
.status-pill.disabled {
  background: #f3eee6;
  color: #8c8477;
}

.announcement-cell {
  max-width: 420px;
}

.announcement-cell strong {
  color: var(--ink);
  font-size: 13px;
}

.announcement-body {
  margin-top: 3px;
  color: var(--muted);
  font-size: 11px;
}

.announcement-window {
  color: var(--muted);
  font-size: 11px;
}

.action-buttons {
  display: flex;
  gap: 7px;
}

.service-settings {
  margin-bottom: 20px;
  padding: 22px;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-lg);
  background:
    radial-gradient(280px 200px at 96% 0%, rgba(255, 219, 188, 0.38), transparent 70%),
    linear-gradient(145deg, rgba(232, 250, 244, 0.82), rgba(232, 245, 255, 0.76));
  box-shadow: var(--shadow-md);
}

.service-settings-header {
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 16px;
}

.service-settings-header h3 {
  margin: 0 0 4px;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 750;
  letter-spacing: -0.03em;
}

.service-settings-header p {
  color: var(--muted);
  font-size: 11px;
}

.settings-grid {
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 12px;
}

.field {
  gap: 6px;
  color: var(--muted-strong);
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.02em;
}

.field input,
.field select {
  height: 40px;
  padding: 0 11px;
  font-size: 12px;
  font-weight: 500;
}

.line-picker {
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid rgba(32, 36, 48, 0.08);
}

.line-picker-header strong {
  color: var(--ink);
  font-size: 12px;
}

.line-picker-header span {
  color: var(--muted);
  font-size: 11px;
}

.line-options {
  gap: 8px;
}

.line-option {
  padding: 7px 11px;
  border: 1px solid #e3dacc;
  border-radius: var(--radius-pill);
  background: rgba(255, 253, 249, 0.82);
  font-size: 11px;
  font-weight: 650;
}

.line-option:has(input:checked) {
  border-color: #ffc0ad;
  background: #fff2ea;
  color: var(--coral-deep);
}

.line-option input {
  accent-color: var(--coral);
}

.line-option em {
  color: var(--muted);
  font-size: 9px;
}

.line-error {
  color: #b8432f;
  font-size: 11px;
}

.zone-card {
  margin-bottom: 16px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: var(--radius-lg);
  background: rgba(255, 253, 249, 0.82);
  box-shadow: var(--shadow-md);
}

.zone-card-header {
  align-items: center;
  gap: 16px;
  margin-bottom: 12px;
}

.zone-card-header h3 {
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 750;
  letter-spacing: -0.03em;
}

.zone-meta {
  color: var(--muted);
  font-size: 10px;
}

.playlist-list {
  margin-bottom: 12px;
}

.playlist-list li {
  gap: 12px;
  padding: 11px 4px;
  border-bottom: 1px solid #f2ebe1;
}

.order {
  width: 26px;
  height: 26px;
  background: var(--coral-soft);
  color: var(--coral-deep);
  font-size: 11px;
  font-weight: 800;
}

.media-meta strong {
  color: var(--ink);
  font-size: 12px;
}

.media-meta em {
  color: var(--muted);
  font-size: 10px;
}

.duration-field {
  color: var(--muted);
  font-size: 10px;
}

.duration-field input {
  width: 62px;
  height: 32px;
  padding: 0 8px;
  border: 1px solid #e7ded1;
  border-radius: var(--radius-xs);
  background: #fffdf9;
  color: var(--ink);
  font-size: 11px;
}

.item-actions button {
  padding: 6px 9px;
  border: 1px solid #e4dbce;
  border-radius: 9px;
  background: #fffdf9;
  color: var(--ink-soft);
  font-size: 10px;
  font-weight: 650;
}

.item-actions button:hover {
  border-color: #ffc6b7;
  background: #fff7f1;
}

.item-actions button:disabled {
  color: #c2b9ab;
  cursor: not-allowed;
}

.zone-add select {
  max-width: 460px;
  height: 40px;
  padding: 0 11px;
  font-size: 12px;
}

.file-picker {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 48px;
  padding: 6px 8px;
  overflow: hidden;
  border: 1px dashed rgba(32, 36, 48, 0.18);
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.52);
  cursor: pointer;
  transition: border-color 0.2s ease, background 0.2s ease;
}

.file-picker:hover,
.file-picker:focus-within {
  border-color: rgba(255, 107, 74, 0.6);
  background: #fffaf6;
}

.file-picker.has-file {
  border-style: solid;
  border-color: #ffd2c2;
  background: #fffaf6;
}

.file-picker input[type="file"] {
  position: absolute;
  width: 1px;
  height: 1px;
  opacity: 0;
  pointer-events: none;
}

.file-picker-button {
  flex: 0 0 auto;
  padding: 10px 17px;
  border-radius: var(--radius-pill);
  background: var(--coral-soft);
  color: var(--coral-deep);
  font-size: 12px;
  font-weight: 750;
}

.file-picker-name {
  overflow: hidden;
  color: var(--muted);
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 760px) {
  .admin-container {
    padding: 20px 14px 52px;
  }

  .admin-header {
    padding: 22px;
  }

  .header-content {
    flex-direction: column;
  }

  .brand-lockup {
    gap: 13px;
  }

  .brand-mark {
    width: 44px;
    height: 44px;
    border-radius: 15px;
    font-size: 20px;
  }

  .tabs {
    display: flex;
    width: 100%;
    border-radius: var(--radius-lg);
  }

  .tab-btn {
    flex: 1 1 auto;
    padding: 9px 12px;
  }

  .form-card {
    padding: 18px;
  }

  .zone-editor-header,
  .zone-card-header,
  .service-settings-header {
    flex-direction: column;
    align-items: stretch;
  }

  .playlist-list li {
    flex-wrap: wrap;
  }
}
</style>
