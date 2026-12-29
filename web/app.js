const tierButtons = document.querySelectorAll('.tier-switch button');

function setTier(tier) {
  document.documentElement.dataset.tier = tier;
  localStorage.setItem('emfl-tier', tier);
  tierButtons.forEach((btn) => {
    if (btn.dataset.tier === tier) btn.classList.add('active');
  });
}

tierButtons.forEach((btn) => {
  btn.addEventListener('click', () => setTier(btn.dataset.tier));
});

const savedTier = localStorage.getItem('emfl-tier') || 'basic';
setTier(savedTier);

async function api(path, options = {}) {
  const res = await fetch(path, options);
  let data;
  try {
    data = await res.json();
  } catch {
    data = await res.text();
  }
  if (!res.ok) {
    throw new Error(formatApiError(data));
  }
  return data;
}

function formatApiError(data) {
  if (!data) return 'Unknown error';
  if (data.detail) {
    if (Array.isArray(data.detail)) {
      return data.detail.map((d) => d.msg || JSON.stringify(d)).join('; ');
    }
    return String(data.detail);
  }
  return JSON.stringify(data);
}

async function loadHealth() {
  try {
    const health = await api('/api/health');
    const pill = document.getElementById('hardware-pill');
    if (pill && health.profile) pill.textContent = health.profile;
  } catch (err) {
    console.warn(err);
  }
}

async function loadProviders() {
  try {
    const providers = await api('/api/providers');
    const list = document.getElementById('provider-list');
    if (!list) return;
    list.innerHTML = providers
      .map((p) => `<li>${p.name} — ${p.status} — ${p.cost}</li>`)
      .join('');
  } catch (err) {
    console.warn(err);
  }
}

async function loadJobs() {
  try {
    const jobs = await api('/api/jobs');
    const list = document.getElementById('jobs-list');
    if (!list) return;
    list.innerHTML = jobs.length
      ? jobs.map((j) => `<li>${j.id} — ${j.kind} — ${j.status}</li>`).join('')
      : '<li>No jobs yet</li>';
  } catch (err) {
    console.warn(err);
  }
}

async function loadSceneRegenerates() {
  const buttons = document.querySelectorAll('[data-shot-regenerate]');
  buttons.forEach((btn) => {
    btn.addEventListener('click', async () => {
      const shotId = btn.dataset.shotRegenerate;
      if (!shotId) return;
      btn.textContent = 'Regenerating…';
      try {
        await api(`/api/shots/${shotId}/regenerate`, { method: 'POST' });
        btn.textContent = 'Regenerate';
      } catch (err) {
        console.warn(err);
        btn.textContent = 'Regenerate';
      }
    });
  });
}

document.getElementById('btn-animatic')?.addEventListener('click', async () => {
  try {
    await api('/api/jobs/animatic', { method: 'POST' });
    await loadJobs();
  } catch (err) {
    console.warn(err);
  }
});

document.getElementById('btn-render')?.addEventListener('click', async () => {
  try {
    await api('/api/jobs/render', { method: 'POST' });
    await loadJobs();
  } catch (err) {
    console.warn(err);
  }
});

loadHealth();
loadProviders();
loadJobs();
loadSceneRegenerates();
