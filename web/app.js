const tierButtons = document.querySelectorAll('.tier-switch button');

function setTier(tier) {
  document.documentElement.dataset.tier = tier;
  try {
    localStorage.setItem('emfl-tier', tier);
  } catch (err) {
    // localStorage unavailable; mode still applies for this session
  }
  tierButtons.forEach((btn) => {
    if (btn.dataset.tier === tier) {
      btn.classList.add('active');
    } else {
      btn.classList.remove('active');
    }
  });
}

tierButtons.forEach((btn) => {
  btn.addEventListener('click', () => setTier(btn.dataset.tier));
});

const savedTier = (() => {
  try {
    return localStorage.getItem('emfl-tier') || 'basic';
  } catch (err) {
    return 'basic';
  }
})();
setTier(savedTier);

async function api(path, options = {}) {
  let res;
  try {
    res = await fetch(path, options);
  } catch (err) {
    throw new Error('Network request failed: ' + err.message);
  }
  let data = null;
  try {
    data = await res.json();
  } catch (err) {
    data = null;
  }
  if (!res.ok) {
    throw new Error(formatApiError(data) || ('Request failed with status ' + res.status));
  }
  return data;
}

function formatApiError(data) {
  if (!data) return null;
  if (typeof data === 'string') return data;
  if (typeof data === 'object') {
    if (data.detail) {
      if (Array.isArray(data.detail)) {
        return data.detail
          .map((d) => (d && d.msg ? d.msg : String(d)))
          .join('; ');
      }
      return String(data.detail);
    }
    if (data.error) return String(data.error);
  }
  return JSON.stringify(data);
}

function showToast(message, isError) {
  const el = document.getElementById('toast');
  if (!el) return;
  el.textContent = message;
  el.className = 'toast' + (isError ? ' error' : '');
  el.style.display = 'block';
  if (showToast._timer) {
    clearTimeout(showToast._timer);
  }
  showToast._timer = setTimeout(() => {
    el.style.display = 'none';
  }, 4000);
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

async function loadHealth() {
  try {
    const health = await api('/api/health');
    const pill = document.getElementById('hardware-pill');
    if (pill && health.profile) pill.textContent = health.profile;
    const profilePill = document.getElementById('profile-pill');
    if (profilePill && health.profile) profilePill.textContent = health.profile;
  } catch (err) {
    console.warn(err);
    showToast('Health check failed: ' + err.message, true);
  }
}

async function loadProviders() {
  try {
    const providers = await api('/api/providers');
    const list = document.getElementById('provider-list');
    if (list) {
      list.innerHTML = providers
        .map((p) => '<li>' + escapeHtml(p.name) + ' — ' + escapeHtml(p.status) + ' — ' + escapeHtml(p.cost) + '</li>')
        .join('');
    }
  } catch (err) {
    console.warn(err);
  }
}

async function loadJobs() {
  try {
    const jobs = await api('/api/jobs');
    const list = document.getElementById('jobs-list');
    if (list) {
      list.innerHTML = jobs.length
        ? jobs.map((j) => '<li>' + escapeHtml(j.id) + ' — ' + escapeHtml(j.kind) + ' — ' + escapeHtml(j.status) + '</li>').join('')
        : '<li>No jobs yet</li>';
    }
  } catch (err) {
    console.warn(err);
  }
}

function collectBrief() {
  return {
    topic: document.getElementById('topic') ? document.getElementById('topic').value : '',
    language: document.getElementById('language') ? document.getElementById('language').value : 'English',
    format: document.getElementById('format') ? document.getElementById('format').value : 'Both',
    style: document.getElementById('style') ? document.getElementById('style').value : ''
  };
}

async function createProjectFromBrief() {
  const brief = collectBrief();
  await api('/api/projects', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(brief)
  });
}

document.getElementById('btn-animatic')?.addEventListener('click', async () => {
  try {
    await createProjectFromBrief();
    await api('/api/jobs/animatic', { method: 'POST' });
    await loadJobs();
    showToast('Animatic job queued');
  } catch (err) {
    showToast('Error: ' + err.message, true);
  }
});

document.getElementById('btn-render')?.addEventListener('click', async () => {
  try {
    await api('/api/jobs/render', { method: 'POST' });
    await loadJobs();
    showToast('Render job queued');
  } catch (err) {
    showToast('Error: ' + err.message, true);
  }
});

document.getElementById('btn-download')?.addEventListener('click', () => {
  showToast('Download requested: no file available yet');
});

document.querySelectorAll('[data-shot-regenerate]').forEach((btn) => {
  btn.addEventListener('click', async () => {
    const shotId = btn.dataset.shotRegenerate;
    if (!shotId) return;
    btn.textContent = 'Regenerating…';
    try {
      await api('/api/shots/' + encodeURIComponent(shotId) + '/regenerate', { method: 'POST' });
      btn.textContent = 'Regenerate';
      showToast('Scene ' + shotId + ' regenerated');
    } catch (err) {
      btn.textContent = 'Regenerate';
      showToast('Error: ' + err.message, true);
    }
  });
});

document.getElementById('btn-profile')?.addEventListener('click', () => {
  const profilePill = document.getElementById('profile-pill');
  const hardwarePill = document.getElementById('hardware-pill');
  if (!profilePill || !hardwarePill) return;
  const current = (profilePill.textContent || '').trim() || 'OFFICE_CPU';
  const next = current === 'OFFICE_CPU' ? 'STUDIO_4070' : 'OFFICE_CPU';
  profilePill.textContent = next;
  hardwarePill.textContent = next;
  const btn = document.getElementById('btn-profile');
  if (btn) {
    btn.textContent = next === 'OFFICE_CPU' ? 'Switch to Studio' : 'Switch to Office';
  }
});

document.querySelectorAll('.pipe-step').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.pipe-step').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
  });
});

function isEditableTarget(target) {
  if (!target) return false;
  const tag = target.tagName;
  return tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA';
}

document.addEventListener('keydown', (e) => {
  if (isEditableTarget(e.target)) return;
  if (e.code === 'Space') {
    e.preventDefault();
    const preview = document.getElementById('video-preview');
    if (preview) {
      if (preview.classList.contains('playing')) {
        preview.classList.remove('playing');
        preview.textContent = 'No video yet';
      } else {
        preview.classList.add('playing');
        preview.textContent = 'Video playing';
      }
    }
  } else if (e.key === 'r' || e.key === 'R') {
    const first = document.querySelector('[data-shot-regenerate]');
    if (first) first.click();
  } else if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    const renderBtn = document.getElementById('btn-render');
    if (renderBtn) renderBtn.click();
  }
});

loadHealth();
loadProviders();
loadJobs();
