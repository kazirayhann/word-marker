import { DEFAULT_SETTINGS, GEMINI_MODELS } from '../shared/constants.js';
import { runDemoAnalysis } from '../shared/demo-analyzer.js';

const INTERACTIONS_ENDPOINT = 'https://generativelanguage.googleapis.com/v1beta/interactions';
const API_REVISION = '2026-05-20';
const MAX_CACHE_ENTRIES = 60;

// In-memory LRU cache to guarantee 0 duplicate tokens for repeated text
const analysisCache = new Map();

function getCacheKey(text, mode, model) {
  return `${mode}::${model}::${text.trim()}`;
}

function setCache(key, value) {
  if (analysisCache.has(key)) {
    analysisCache.delete(key);
  } else if (analysisCache.size >= MAX_CACHE_ENTRIES) {
    const oldestKey = analysisCache.keys().next().value;
    analysisCache.delete(oldestKey);
  }
  analysisCache.set(key, value);
}

async function getSettings() {
  const stored = await chrome.storage.local.get(Object.keys(DEFAULT_SETTINGS));
  return {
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
}

async function updateStats(isCacheHit) {
  const settings = await getSettings();
  const stats = {
    totalAnalyses: (settings.stats?.totalAnalyses || 0) + 1,
    cacheHits: (settings.stats?.cacheHits || 0) + (isCacheHit ? 1 : 0)
  };
  await chrome.storage.local.set({ stats });
}

const GRAMMAR_RESPONSE_SCHEMA = {
  type: 'object',
  properties: {
    spans: {
      type: 'array',
      description: 'Ordered list of non-overlapping exact substrings from the input text, tagged with their grammatical function or part of speech.',
      items: {
        type: 'object',
        properties: {
          text: {
            type: 'string',
            description: 'Exact verbatim substring as it appears in the input text (case-sensitive, no extra punctuation unless part of the phrase).'
          },
          category: {
            type: 'string',
            enum: [
              'subject',
              'verb',
              'object',
              'adjective',
              'adverb',
              'preposition',
              'conjunction',
              'clause'
            ],
            description: 'Primary grammatical category for color highlighting.'
          },
          grammarRole: {
            type: 'string',
            description: 'Precise grammatical label, e.g., "Main Subject (Noun Phrase)", "Passive Verb", "Direct Object", "Subordinating Conjunction", "Relative Clause".'
          },
          explanation: {
            type: 'string',
            description: 'Brief 1-sentence human-friendly English explanation of why this phrase plays this role.'
          }
        },
        required: ['text', 'category', 'grammarRole', 'explanation']
      }
    },
    sentences: {
      type: 'array',
      description: 'Sentence-by-sentence core S-V-O skeleton and IELTS comprehension/writing tip.',
      items: {
        type: 'object',
        properties: {
          sentence: { type: 'string', description: 'The original sentence.' },
          subject: { type: 'string', description: 'Core subject of the main clause.' },
          verb: { type: 'string', description: 'Core verb phrase of the main clause.' },
          object: { type: 'string', description: 'Core object or complement (or "—" if intransitive).' },
          ieltsTip: { type: 'string', description: 'One concise IELTS reading/writing takeaway about the sentence structure.' }
        },
        required: ['sentence', 'subject', 'verb', 'object', 'ieltsTip']
      }
    }
  },
  required: ['spans', 'sentences']
};

function buildSystemInstruction() {
  return [
    'You are a warm, friendly human IELTS tutor helping a student understand English sentences naturally.',
    'Analyze the selected English text sentence by sentence in English ONLY.',
    'Rules:',
    '1. Return spans in exact reading order from start to end of the input text.',
    '2. Every span.text MUST be an EXACT verbatim substring of the input text (never alter spelling or case).',
    '3. Spans must NOT overlap. Group natural, meaningful chunks (e.g., full verb phrases like "have been rapidly increasing", clear subjects, objects, connectors, prepositions, adjectives, adverbs, and clauses).',
    '4. Write 100% natural, human-sounding English — like a real person explaining clearly, NEVER like a stiff textbook or robot. Avoid heavy linguistics jargon.',
    '5. For every span, write a short, crystal-clear everyday English "explanation" (1 simple sentence).',
    '6. For each sentence in "sentences", give the core Subject, Verb, Object, and a practical, human-friendly "ieltsTip" in plain English.'
  ].join('\n');
}

function extractTextFromInteraction(data) {
  if (typeof data?.output_text === 'string' && data.output_text.trim()) {
    return data.output_text;
  }
  if (Array.isArray(data?.steps)) {
    for (let i = data.steps.length - 1; i >= 0; i--) {
      const step = data.steps[i];
      if (step?.type === 'model_output' && Array.isArray(step.content)) {
        const textPart = step.content.find((c) => c?.type === 'text' && typeof c.text === 'string');
        if (textPart) return textPart.text;
      }
    }
  }
  if (Array.isArray(data?.outputs)) {
    for (let i = data.outputs.length - 1; i >= 0; i--) {
      const out = data.outputs[i];
      if (out?.type === 'text' && typeof out.text === 'string') return out.text;
    }
  }
  return null;
}

async function callGeminiInteractions({ apiKey, model, text }) {
  const response = await fetch(INTERACTIONS_ENDPOINT, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'x-goog-api-key': apiKey,
      'Api-Revision': API_REVISION
    },
    body: JSON.stringify({
      model,
      system_instruction: buildSystemInstruction(),
      input: `Analyze the following English text for IELTS grammar structure and parts of speech:\n\n"""\n${text}\n"""`,
      response_format: {
        type: 'text',
        mime_type: 'application/json',
        schema: GRAMMAR_RESPONSE_SCHEMA
      }
    })
  });

  if (!response.ok) {
    let errDetail = `HTTP ${response.status}`;
    try {
      const errJson = await response.json();
      errDetail = errJson?.error?.message || errJson?.message || errDetail;
    } catch {
      // ignore json parse failure
    }
    if (response.status === 401 || response.status === 403) {
      throw new Error(`Invalid or unauthorized Gemini API key (${errDetail}). Please check your key in Word Marker settings.`);
    }
    if (response.status === 429) {
      throw new Error(`Free Tier rate limit reached (${errDetail}). Wait a few seconds or switch to Gemini 3.5 Flash-Lite in settings.`);
    }
    throw new Error(`Gemini API error: ${errDetail}`);
  }

  const data = await response.json();
  const rawJsonText = extractTextFromInteraction(data);
  if (!rawJsonText) {
    throw new Error('Gemini returned an empty response. Please try again.');
  }

  let parsed;
  try {
    parsed = JSON.parse(rawJsonText);
  } catch {
    throw new Error('Could not parse structured JSON from Gemini response.');
  }

  return {
    source: 'gemini',
    model,
    spans: Array.isArray(parsed.spans) ? parsed.spans : [],
    sentences: Array.isArray(parsed.sentences) ? parsed.sentences : []
  };
}

async function handleAnalyzeText(text) {
  const settings = await getSettings();
  const cleaned = (text || '').trim();
  if (!cleaned) {
    throw new Error('Please select some English text first.');
  }
  if (cleaned.length > settings.maxChars) {
    throw new Error(
      `Selected text is too long (${cleaned.length} chars). Keep it under ${settings.maxChars} chars to save Free Tier tokens.`
    );
  }

  const activeMode = settings.mode === 'gemini' ? 'gemini' : 'demo';
  const activeModel = settings.model || GEMINI_MODELS[0].id;
  const cacheKey = getCacheKey(cleaned, activeMode, activeModel);

  if (analysisCache.has(cacheKey)) {
    await updateStats(true);
    return { ...analysisCache.get(cacheKey), cached: true };
  }

  let result;
  if (activeMode === 'demo') {
    result = runDemoAnalysis(cleaned);
  } else {
    if (!settings.apiKey || !settings.apiKey.trim()) {
      throw new Error('No Gemini API key saved yet. Click Settings in Word Marker to add your own Free Tier API key.');
    }
    result = await callGeminiInteractions({
      apiKey: settings.apiKey.trim(),
      model: activeModel,
      text: cleaned
    });
  }

  setCache(cacheKey, result);
  await updateStats(false);
  return { ...result, cached: false };
}

async function handleTestApiKey(apiKey, model) {
  const trimmed = (apiKey || '').trim();
  if (!trimmed) {
    throw new Error('Please paste your Gemini API key first.');
  }
  const response = await fetch(INTERACTIONS_ENDPOINT, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'x-goog-api-key': trimmed,
      'Api-Revision': API_REVISION
    },
    body: JSON.stringify({
      model: model || GEMINI_MODELS[0].id,
      input: 'Reply with OK'
    })
  });

  if (!response.ok) {
    let errDetail = `HTTP ${response.status}`;
    try {
      const errJson = await response.json();
      errDetail = errJson?.error?.message || errJson?.message || errDetail;
    } catch {
      // ignore
    }
    throw new Error(errDetail);
  }
  return { ok: true };
}

// Install / Startup: initialize default settings (strictly OFF by default) + context menu + first-run onboarding
chrome.runtime.onInstalled.addListener(async (details) => {
  const existing = await chrome.storage.local.get(null);
  if (Object.keys(existing).length === 0) {
    await chrome.storage.local.set(DEFAULT_SETTINGS);
  }
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: 'word-marker-analyze',
      title: 'Word Marker: Analyze Grammar & POS',
      contexts: ['selection']
    });
  });

  if (details.reason === 'install') {
    chrome.tabs.create({ url: chrome.runtime.getURL('src/options/options.html?welcome=1') });
  }
});

// Right-click context menu triggers analysis explicitly on demand
chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === 'word-marker-analyze' && tab?.id) {
    chrome.tabs.sendMessage(tab.id, {
      type: 'WM_TRIGGER_ANALYZE_SELECTION',
      fallbackText: info.selectionText || ''
    }).catch(() => {});
  }
});

// Keyboard shortcut (Alt+Shift+A) triggers analysis explicitly on demand
chrome.commands.onCommand.addListener(async (command) => {
  if (command === 'analyze-selection') {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (tab?.id) {
      chrome.tabs.sendMessage(tab.id, { type: 'WM_TRIGGER_ANALYZE_SELECTION' }).catch(() => {});
    }
  }
});

// Message router
chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (!message || !message.type) return false;

  if (message.type === 'WM_GET_SETTINGS') {
    getSettings().then((settings) => sendResponse({ ok: true, settings }));
    return true;
  }

  if (message.type === 'WM_ANALYZE_TEXT') {
    handleAnalyzeText(message.text)
      .then((data) => sendResponse({ ok: true, data }))
      .catch((err) => sendResponse({ ok: false, error: err.message || 'Analysis failed.' }));
    return true;
  }

  if (message.type === 'WM_TEST_API_KEY') {
    handleTestApiKey(message.apiKey, message.model)
      .then(() => sendResponse({ ok: true }))
      .catch((err) => sendResponse({ ok: false, error: err.message || 'Key test failed.' }));
    return true;
  }

  if (message.type === 'WM_CLEAR_CACHE') {
    analysisCache.clear();
    sendResponse({ ok: true });
    return false;
  }

  return false;
});
