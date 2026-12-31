import { DEFAULT_SETTINGS } from '../shared/constants.js';

const els = {
  form: document.getElementById('setup-form'),
  userName: document.getElementById('user-name'),
  apiKey: document.getElementById('api-key'),
  toggleKeyVis: document.getElementById('toggle-key-vis'),
  saveBtn: document.getElementById('save-btn'),
  statusMsg: document.getElementById('status-msg'),
  openDemoBtn: document.getElementById('open-demo-btn')
};

function setStatus(msg, type = '') {
  els.statusMsg.textContent = msg;
  els.statusMsg.className = `status-msg ${type}`;
}

async function init() {
  const stored = await chrome.storage.local.get(['userName', 'apiKey']);
  els.userName.value = stored.userName || '';
  els.apiKey.value = stored.apiKey || '';
}

els.toggleKeyVis.addEventListener('click', () => {
  const isPass = els.apiKey.type === 'password';
  els.apiKey.type = isPass ? 'text' : 'password';
  els.toggleKeyVis.textContent = isPass ? 'Hide' : 'Show';
});

els.form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const userName = els.userName.value.trim();
  const apiKey = els.apiKey.value.trim();

  if (!userName) {
    setStatus('Please enter your name.', 'err');
    els.userName.focus();
    return;
  }

  els.saveBtn.disabled = true;

  // If user provided an API key, verify it quickly before saving
  if (apiKey) {
    setStatus('Checking your API key...', '');
    chrome.runtime.sendMessage(
      { type: 'WM_TEST_API_KEY', apiKey, model: DEFAULT_SETTINGS.model },
      async (res) => {
        els.saveBtn.disabled = false;
        if (chrome.runtime.lastError) {
          setStatus('Something went wrong. Please try again.', 'err');
          return;
        }
        if (!res?.ok) {
          setStatus(`That API key didn't work: ${res?.error || 'Please check and try again.'}`, 'err');
          return;
        }

        await chrome.storage.local.set({
          onboardingComplete: true,
          userName,
          apiKey,
          mode: 'gemini'
        });
        chrome.runtime.sendMessage({ type: 'WM_CLEAR_CACHE' }).catch(() => {});
        setStatus(`All set, ${userName}! Your key is verified and ready.`, 'ok');
      }
    );
  } else {
    // Allow continuing in Demo mode if they don't paste a key yet
    await chrome.storage.local.set({
      onboardingComplete: true,
      userName,
      apiKey: '',
      mode: 'demo'
    });
    els.saveBtn.disabled = false;
    setStatus(`Saved, ${userName}! You can try Demo Mode now and add a key anytime.`, 'ok');
  }
});

els.openDemoBtn.addEventListener('click', () => {
  chrome.tabs.create({ url: chrome.runtime.getURL('demo/ielts-demo.html') });
});

init();
