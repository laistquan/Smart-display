<template>
  <div class="admin-container">
    <header class="admin-header">
      <div class="header-content">
        <div>
          <h1>Admin Dashboard</h1>
          <p>Manage culture media and advertisements. The display refreshes within 60 seconds.</p>
        </div>
        <button @click="handleLogout" class="btn-logout">Logout</button>
      </div>
    </header>

    <div v-if="notice" :class="['notice', notice.type]" role="status">
      <span>{{ notice.text }}</span>
      <button class="notice-close" aria-label="Dismiss" @click="notice = null">×</button>
    </div>

    <div class="tabs">
      <button :class="['tab-btn', { active: currentTab === 'content' }]" @click="currentTab = 'content'">
        Content Management
      </button>
      <button :class="['tab-btn', { active: currentTab === 'ad' }]" @click="currentTab = 'ad'">
        Ad Management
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
          <input
            id="content-file"
            ref="contentFileRef"
            type="file"
            accept=".jpg,.jpeg,.png,.gif,.mp4,image/jpeg,image/png,image/gif,video/mp4"
            @change="handleContentFile"
          />
        </div>
        <button class="btn-primary" :disabled="isUploadingContent" @click="uploadContent">
          {{ isUploadingContent ? 'Uploading…' : 'Upload Culture Media' }}
        </button>
        <p class="form-hint">
          Images display for 6 seconds; videos play to the end. JPG, PNG, GIF or MP4 accepted.
          Per-zone assignment arrives with the split-screen release.
        </p>
      </div>

      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Title</th>
              <th>Type</th>
              <th>Screen</th>
              <th>Original file</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in contents" :key="c.id">
              <td>{{ c.id }}</td>
              <td>{{ c.title }}</td>
              <td>{{ formatType(c.type) }}</td>
              <td>{{ formatScreen(c.screen_type) }}</td>
              <td class="filename" :title="c.original_name || c.file_path">
                {{ c.original_name || c.file_path }}
              </td>
              <td><button class="btn-danger" @click="deleteContent(c.id)">Delete</button></td>
            </tr>
            <tr v-if="contents.length === 0">
              <td colspan="6" class="empty-state">No content available.</td>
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
          <input
            id="ad-file"
            ref="adFileRef"
            type="file"
            accept=".jpg,.jpeg,.png,.gif,image/jpeg,image/png,image/gif"
            @change="handleAdFile"
          />
        </div>
        <button class="btn-primary" :disabled="isUploadingAd" @click="uploadAd">
          {{ isUploadingAd ? 'Uploading…' : 'Upload Ad' }}
        </button>
        <p class="form-hint">
          Images only. Each ad is shown for 8 seconds in the advertisement zone.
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
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import api from '../api';

const router = useRouter();

const currentTab = ref('content');
const contents = ref([]);
const ads = ref([]);
const contentForm = ref({ title: '', file: null });
const adForm = ref({ title: '', file: null });
const contentFileRef = ref(null);
const adFileRef = ref(null);
const notice = ref(null);

const isUploadingContent = ref(false);
const isUploadingAd = ref(false);

function setNotice(type, text) {
  notice.value = { type, text };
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

function formatScreen(value) {
  return value === 'service' ? 'Service (legacy)' : 'Culture';
}

const handleLogout = () => {
  sessionStorage.removeItem('auth_user');
  sessionStorage.removeItem('auth_pass');
  router.push('/login');
};

const fetchContents = async () => {
  try {
    const res = await api.getContent();
    contents.value = Array.isArray(res.data) ? res.data : [];
  } catch (error) {
    console.error('Failed to fetch contents:', error);
    setNotice('error', `Could not load content: ${errorMessage(error)}`);
  }
};

const fetchAds = async () => {
  try {
    const res = await api.getAds();
    ads.value = Array.isArray(res.data) ? res.data : [];
  } catch (error) {
    console.error('Failed to fetch ads:', error);
    setNotice('error', `Could not load advertisements: ${errorMessage(error)}`);
  }
};

const handleContentFile = (e) => {
  contentForm.value.file = e.target.files?.[0] || null;
};

const handleAdFile = (e) => {
  adForm.value.file = e.target.files?.[0] || null;
};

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

const uploadContent = async () => {
  const validationError = validateFile(contentForm.value.file, 'content');
  if (validationError) {
    setNotice('error', validationError);
    return;
  }

  isUploadingContent.value = true;
  const fd = new FormData();
  fd.append('title', contentForm.value.title.trim() || 'Untitled');
  fd.append('file', contentForm.value.file);

  try {
    await api.uploadContent(fd);
    contentForm.value = { title: '', file: null };
    if (contentFileRef.value) contentFileRef.value.value = '';
    setNotice('success', 'Content uploaded. The display picks it up within 60 seconds.');
    await fetchContents();
  } catch (error) {
    console.error('Upload content error:', error);
    setNotice('error', `Upload failed: ${errorMessage(error)}`);
  } finally {
    isUploadingContent.value = false;
  }
};

const uploadAd = async () => {
  const validationError = validateFile(adForm.value.file, 'ad');
  if (validationError) {
    setNotice('error', validationError);
    return;
  }

  isUploadingAd.value = true;
  const fd = new FormData();
  fd.append('title', adForm.value.title.trim() || 'Untitled Ad');
  fd.append('file', adForm.value.file);

  try {
    await api.uploadAd(fd);
    adForm.value = { title: '', file: null };
    if (adFileRef.value) adFileRef.value.value = '';
    setNotice('success', 'Advertisement uploaded. The display picks it up within 60 seconds.');
    await fetchAds();
  } catch (error) {
    console.error('Upload ad error:', error);
    setNotice('error', `Upload failed: ${errorMessage(error)}`);
  } finally {
    isUploadingAd.value = false;
  }
};

const deleteContent = async (id) => {
  if (!confirm('Are you sure you want to delete this content?')) return;
  try {
    await api.deleteContent(id);
    setNotice('success', 'Content deleted.');
    await fetchContents();
  } catch (error) {
    console.error('Delete error:', error);
    setNotice('error', `Delete failed: ${errorMessage(error)}`);
  }
};

const deleteAd = async (id) => {
  if (!confirm('Are you sure you want to delete this ad?')) return;
  try {
    await api.deleteAd(id);
    setNotice('success', 'Advertisement deleted.');
    await fetchAds();
  } catch (error) {
    console.error('Delete error:', error);
    setNotice('error', `Delete failed: ${errorMessage(error)}`);
  }
};

onMounted(() => {
  fetchContents();
  fetchAds();
});
</script>

<style scoped>
.admin-container { max-width: 1100px; margin: 0 auto; padding: 40px 20px; font-family: 'Inter', 'Segoe UI', sans-serif; color: #333; }
.admin-header { margin-bottom: 30px; border-bottom: 2px solid #eaeaea; padding-bottom: 20px; }
.header-content { display: flex; justify-content: space-between; align-items: center; gap: 20px; }
.admin-header h1 { font-size: 28px; font-weight: 600; color: #1a1f3a; margin: 0 0 8px 0; }
.admin-header p { color: #555; margin: 0; }
.btn-logout { background: #ef5350; color: #fff; border: none; padding: 10px 20px; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; transition: background 0.2s; }
.btn-logout:hover { background: #e53935; }

.notice { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 12px 16px; border-radius: 8px; margin-bottom: 20px; font-size: 14px; }
.notice.error { background: #fdecea; color: #b71c1c; border: 1px solid #f5c6c0; }
.notice.success { background: #e8f5e9; color: #1b5e20; border: 1px solid #c8e6c9; }
.notice-close { background: none; border: none; font-size: 20px; line-height: 1; cursor: pointer; color: inherit; }

.tabs { display: flex; gap: 10px; border-bottom: 2px solid #eaeaea; margin-bottom: 30px; }
.tab-btn { padding: 12px 24px; background: none; border: none; font-size: 16px; font-weight: 500; color: #555; cursor: pointer; border-bottom: 3px solid transparent; margin-bottom: -2px; transition: color 0.2s ease, border-color 0.2s ease; }
.tab-btn:hover { color: #1a73e8; }
.tab-btn.active { color: #1a73e8; border-bottom-color: #1a73e8; }
.form-card { background: #f8f9fa; padding: 24px; border-radius: 12px; display: flex; gap: 20px; align-items: flex-end; flex-wrap: wrap; margin-bottom: 30px; border: 1px solid #eaeaea; }
.form-group { display: flex; flex-direction: column; gap: 8px; flex: 1; min-width: 200px; }
.form-group label { font-size: 14px; font-weight: 500; color: #555; }
.form-group input, .form-group select { padding: 10px 12px; border: 1px solid #ccc; border-radius: 6px; font-size: 14px; outline: none; transition: border-color 0.2s; }
.form-group input:focus, .form-group select:focus { border-color: #1a73e8; }
.form-hint { flex-basis: 100%; margin: 0; font-size: 13px; color: #777; line-height: 1.5; }
.btn-primary { padding: 10px 24px; background: #1a73e8; color: #fff; border: none; border-radius: 6px; font-size: 14px; font-weight: 500; cursor: pointer; height: 42px; transition: background 0.2s; }
.btn-primary:hover { background: #1557b0; }
.btn-primary:disabled { background: #b0bec5; cursor: not-allowed; }
.btn-danger { padding: 6px 12px; background: #ef5350; color: #fff; border: none; border-radius: 4px; font-size: 13px; cursor: pointer; transition: background 0.2s; }
.btn-danger:hover { background: #e53935; }
.table-container { background: #fff; border-radius: 8px; border: 1px solid #eaeaea; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: 16px; text-align: left; border-bottom: 1px solid #eaeaea; }
th { background: #fcfcfc; font-weight: 600; color: #555; font-size: 14px; white-space: nowrap; }
td { font-size: 14px; color: #333; }
.filename { max-width: 240px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.empty-state { text-align: center; color: #777; padding: 40px; font-style: italic; }
</style>
