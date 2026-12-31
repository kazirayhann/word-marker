import { CATEGORY_LIST, DEFAULT_SETTINGS, GEMINI_MODELS } from '../shared/constants.js';

const els = {
  statusBadge: document.getElementById('status-badge'),
  statusText: document.getElementById('status-text'),
  greetingText: document.getElementById('greeting-text'),
  openOptionsBtn: document.getElementById('open-options-btn'),
  setupBanner: document.getElementById('setup-banner'),
  setupTitle: document.getElementById('setup-title'),
  setupDesc: document.getElementById('setup-desc'),
  setupCtaBtn: document.getElementById('setup-cta-btn'),
  toggleEnabled: document.getElementById('toggle-enabled'),
  modeDemo: document.getElementById('mode-demo'),
  modeGemini: document.getElementById('mode-gemini'),
  metaModel: document.getElementById('meta-model'),
  metaKeyBtn: document.getElementById('meta-key-btn'),
  filterSvo: document.getElementById('filter-svo'),
  filterAll: document.getElementById('filter-all'),
  chipGrid: document.getElementById('chip-grid'),
  analyzeNowBtn: document.getElementById('analyze-now-btn'),
  clearPageBtn: document.getElementById('clear-page-btn'),
  openDemoBtn: document.getElementById('open-demo-btn'),
  inlineFeedback: document.getElementById('inline-feedback'),
  statsBar: document.getElementById('stats-bar'),
  footerPrefsBtn: document.getElementById('footer-prefs-btn')
};

let currentSettings = { ...DEFAULT_SETTINGS };

function openOptions(welcome = false) {
  if (welcome) {
    chrome.tabs.create({ url: chrome.runtime.getURL('src/options/options.html?welcome=1') });
  } else {
    chrome.runtime.openOptionsPage();
  }
}

function showInlineError(msg) {
  els.inlineFeedback.textContent = msg;
  els.inlineFeedback.classList.remove('hidden');
  setTimeout(() => els.inlineFeedback.classList.add('hidden'), 3200);
}

function maskApiKey(key) {
  const clean = (key || '').trim();
  if (!clean) return null;
  if (clean.length <= 6) return 'Saved';
  return `••••${clean.slice(-4)}`;
}

function renderStatus() {
  const on = Boolean(currentSettings.enabled);
  els.statusBadge.classList.toggle('on', on);
  els.statusText.textContent = on ? 'ON' : 'OFF';
  els.toggleEnabled.checked = on;

  const name = (currentSettings.userName || '').trim();
  els.greetingText.textContent = name
    ? `Hi, ${name} · IELTS Grammar Assistant`
    : 'Personal IELTS Grammar Assistant';

  const isGemini = currentSettings.mode === 'gemini';
  els.modeDemo.classList.toggle('active', !isGemini);
  els.modeGemini.classList.toggle('active', isGemini);

  const modelObj = GEMINI_MODELS.find((m) => m.id === currentSettings.model) || GEMINI_MODELS[0];
  els.metaModel.textContent = isGemini ? modelObj.name : 'Demo Preview';

  const masked = maskApiKey(currentSettings.apiKey);
  if (masked) {
    els.metaKeyBtn.textContent = `${masked} · Ready`;
    els.metaKeyBtn.classList.add('ready');
  } else {
    els.metaKeyBtn.textContent = 'Add Key →';
    els.metaKeyBtn.classList.remove('ready');
  }

  // Show setup banner if first-run not completed OR Gemini selected without key
  if (!currentSettings.onboardingComplete) {
    els.setupTitle.textContent = 'Quick Setup';
    els.setupDesc.textContent = 'Add your name and free Gemini API key to get started.';
    els.setupBanner.classList.remove('hidden');
  } else if (isGemini && !masked) {
    els.setupTitle.textContent = 'Add Your API Key';
    els.setupDesc.textContent = 'Paste your free Google AI Studio key to start analyzing.';
    els.setupBanner.classList.remove('hidden');
  } else {
    els.setupBanner.classList.add('hidden');
  }

  const total = currentSettings.stats?.totalAnalyses || 0;
  const cached = currentSettings.stats?.cacheHits || 0;
  els.statsBar.textContent = `${total} analyses · ${cached} cached (0 tokens)`;
}

function renderChips() {
  els.chipGrid.innerHTML = '';
  CATEGORY_LIST.forEach((cat) => {
    const isOn = Boolean(currentSettings.enabledCategories[cat.id]);
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = `chip${isOn ? '' : ' off'}`;
    btn.style.background = cat.bg;
    btn.style.color = cat.text;
    btn.style.borderColor = cat.border;
    btn.textContent = cat.label;
    btn.title = `${cat.description} — click to toggle`;
    btn.addEventListener('click', async () => {
      currentSettings.enabledCategories[cat.id] = !currentSettings.enabledCategories[cat.id];
      await chrome.storage.local.set({ enabledCategories: currentSettings.enabledCategories });
      renderChips();
    });
    els.chipGrid.appendChild(btn);
  });
}

async function init() {
  const stored = await chrome.storage.local.get(Object.keys(DEFAULT_SETTINGS));
  currentSettings = {
    ...DEFAULT_SETTINGS,
    ...stored,
    enabledCategories: {
      ...DEFAULT_SETTINGS.enabledCategories,
      ...(stored.enabledCategories || {})
    },
    stats: {
      ...DEFAULT_SETTINGS.stats,
      ...(stored.stats || {})
    }
  };

  renderStatus();
  renderChips();

  // Events
  els.openOptionsBtn.addEventListener('click', () => openOptions(false));
  els.footerPrefsBtn.addEventListener('click', () => openOptions(false));
  els.metaKeyBtn.addEventListener('click', () => openOptions(false));
  els.setupCtaBtn.addEventListener('click', () => openOptions(!currentSettings.onboardingComplete));

  els.toggleEnabled.addEventListener('change', async () => {
    currentSettings.enabled = els.toggleEnabled.checked;
    await chrome.storage.local.set({ enabled: currentSettings.enabled });
    renderStatus();
  });

  [els.modeDemo, els.modeGemini].forEach((btn) => {
    btn.addEventListener('click', async () => {
      currentSettings.mode = btn.dataset.mode;
      await chrome.storage.local.set({ mode: currentSettings.mode });
      renderStatus();
    });
  });

  els.filterSvo.addEventListener('click', async () => {
    CATEGORY_LIST.forEach((c) => {
      currentSettings.enabledCategories[c.id] =
        c.id === 'subject' || c.id === 'verb' || c.id === 'object';
    });
    await chrome.storage.local.set({ enabledCategories: currentSettings.enabledCategories });
    renderChips();
  });

  els.filterAll.addEventListener('click', async () => {
    CATEGORY_LIST.forEach((c) => {
      currentSettings.enabledCategories[c.id] = true;
    });
    await chrome.storage.local.set({ enabledCategories: currentSettings.enabledCategories });
    renderChips();
  });

  els.analyzeNowBtn.addEventListener('click', async () => {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab?.id) return;
    chrome.tabs.sendMessage(tab.id, { type: 'WM_TRIGGER_ANALYZE_SELECTION' }, (res) => {
      if (chrome.runtime.lastError || !res?.ok) {
        showInlineError('Open a webpage (or IELTS Demo) and select text first.');
        return;
      }
      window.close();
    });
  });

  els.clearPageBtn.addEventListener('click', async () => {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab?.id) return;
    chrome.tabs.sendMessage(tab.id, { type: 'WM_CLEAR_HIGHLIGHTS' }, () => {
      if (chrome.runtime.lastError) {
        showInlineError('No active highlights found on this tab.');
        return;
      }
      window.close();
    });
  });

  els.openDemoBtn.addEventListener('click', () => {
    chrome.tabs.create({ url: chrome.runtime.getURL('demo/ielts-demo.html') });
  });
}

init();
