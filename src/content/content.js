(() => {
  if (window.__WORD_MARKER_LOADED__) return;
  window.__WORD_MARKER_LOADED__ = true;

  const CATEGORIES = {
    subject: { id: 'subject', label: 'Subject', short: 'S', bg: '#DBEAFE', border: '#2563EB', text: '#1E3A8A' },
    verb: { id: 'verb', label: 'Verb', short: 'V', bg: '#FFE4E6', border: '#E11D48', text: '#881337' },
    object: { id: 'object', label: 'Object', short: 'O', bg: '#D1FAE5', border: '#059669', text: '#064E3B' },
    adjective: { id: 'adjective', label: 'Adjective', short: 'Adj', bg: '#FEF3C7', border: '#D97706', text: '#78350F' },
    adverb: { id: 'adverb', label: 'Adverb', short: 'Adv', bg: '#F3E8FF', border: '#9333EA', text: '#581C87' },
    preposition: { id: 'preposition', label: 'Preposition', short: 'Prep', bg: '#CFFAFE', border: '#0891B2', text: '#164E63' },
    conjunction: { id: 'conjunction', label: 'Connector', short: 'Conj', bg: '#FFEDD5', border: '#EA580C', text: '#7C2D12' },
    clause: { id: 'clause', label: 'Clause', short: 'Cl', bg: '#E0E7FF', border: '#4F46E5', text: '#312E81' }
  };

  let state = {
    enabled: false,
    mode: 'demo',
    enabledCategories: Object.fromEntries(Object.keys(CATEGORIES).map((k) => [k, true])),
    isAnalyzing: false,
    pendingRange: null,
    pendingText: '',
    spanRegistry: new Map(), // id -> { span, el }
    activeAnalysis: null,
    activeTab: 'svo', // 'svo' | 'spans'
    panelCollapsed: false
  };

  // --- Shadow DOM UI Host ---
  const host = document.createElement('div');
  host.id = 'word-marker-shadow-host';
  host.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:2147483647;';
  const shadow = host.attachShadow({ mode: 'open' });

  shadow.innerHTML = `
    <style>
      *, *::before, *::after { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif; }

      .wm-pill {
        position: fixed;
        pointer-events: auto;
        display: none;
        align-items: center;
        gap: 7px;
        padding: 7px 13px;
        border-radius: 999px;
        background: #0f172a;
        color: #f8fafc;
        border: 1px solid rgba(148, 163, 184, 0.28);
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.35), 0 4px 10px -4px rgba(15, 23, 42, 0.25);
        font-size: 12.5px;
        font-weight: 600;
        cursor: pointer;
        user-select: none;
        transition: transform 0.14s ease, background 0.14s ease;
      }
      .wm-pill:hover { background: #1e293b; transform: translateY(-1px); }
      .wm-pill.visible { display: inline-flex; }
      .wm-pill .wm-dot {
        width: 8px; height: 8px; border-radius: 50%;
        background: linear-gradient(135deg, #60a5fa, #fb7185, #34d399);
        flex-shrink: 0;
      }
      .wm-pill .wm-mode-tag {
        font-size: 10px;
        padding: 1px 6px;
        border-radius: 999px;
        background: rgba(99, 102, 241, 0.25);
        color: #c7d2fe;
        font-weight: 600;
      }
      .wm-spinner {
        width: 13px; height: 13px;
        border: 2px solid rgba(255,255,255,0.28);
        border-top-color: #60a5fa;
        border-radius: 50%;
        animation: wmSpin 0.7s linear infinite;
      }
      @keyframes wmSpin { to { transform: rotate(360deg); } }

      .wm-tooltip {
        position: fixed;
        pointer-events: none;
        display: none;
        max-width: 310px;
        background: #0f172a;
        color: #f1f5f9;
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 10px;
        padding: 10px 12px;
        box-shadow: 0 16px 32px -8px rgba(15, 23, 42, 0.45);
        font-size: 12.5px;
        line-height: 1.45;
        z-index: 10;
      }
      .wm-tooltip.visible { display: block; }
      .wm-tt-head {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-bottom: 5px;
        flex-wrap: wrap;
      }
      .wm-tt-badge {
        font-size: 10.5px;
        font-weight: 700;
        padding: 2px 7px;
        border-radius: 999px;
        letter-spacing: 0.02em;
      }
      .wm-tt-role {
        font-size: 11.5px;
        font-weight: 600;
        color: #cbd5e1;
      }
      .wm-tt-exp { color: #e2e8f0; margin: 0; }
      .wm-tt-bn {
        margin-top: 6px;
        padding-top: 6px;
        border-top: 1px solid rgba(148, 163, 184, 0.18);
        color: #93c5fd;
        font-size: 12px;
      }

      .wm-toast {
        position: fixed;
        bottom: 20px;
        left: 50%;
        transform: translateX(-50%) translateY(16px);
        pointer-events: auto;
        background: #0f172a;
        color: #f8fafc;
        border: 1px solid rgba(148, 163, 184, 0.28);
        border-radius: 10px;
        padding: 10px 16px;
        font-size: 12.5px;
        font-weight: 500;
        box-shadow: 0 12px 30px rgba(15, 23, 42, 0.35);
        opacity: 0;
        transition: opacity 0.2s ease, transform 0.2s ease;
        max-width: 440px;
        text-align: center;
      }
      .wm-toast.visible { opacity: 1; transform: translateX(-50%) translateY(0); }
      .wm-toast.error { background: #7f1d1d; border-color: #f87171; }

      .wm-panel {
        position: fixed;
        right: 18px;
        bottom: 18px;
        width: 375px;
        max-width: calc(100vw - 28px);
        max-height: 74vh;
        pointer-events: auto;
        display: none;
        flex-direction: column;
        background: #ffffff;
        color: #0f172a;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        box-shadow: 0 20px 45px -10px rgba(15, 23, 42, 0.25), 0 6px 16px -4px rgba(15, 23, 42, 0.12);
        overflow: hidden;
      }
      .wm-panel.visible { display: flex; }
      .wm-panel.collapsed .wm-panel-body { display: none; }

      .wm-panel-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 11px 13px;
        background: #0f172a;
        color: #f8fafc;
        gap: 8px;
      }
      .wm-brand {
        display: flex;
        align-items: center;
        gap: 8px;
        min-width: 0;
      }
      .wm-brand-title {
        font-size: 13px;
        font-weight: 700;
        white-space: nowrap;
      }
      .wm-source-pill {
        font-size: 10px;
        font-weight: 600;
        padding: 2px 7px;
        border-radius: 999px;
        background: rgba(52, 211, 153, 0.18);
        color: #6ee7b7;
        white-space: nowrap;
      }
      .wm-source-pill.demo {
        background: rgba(251, 191, 36, 0.2);
        color: #fde68a;
      }
      .wm-source-pill.cached {
        background: rgba(96, 165, 250, 0.22);
        color: #bfdbfe;
      }
      .wm-header-actions {
        display: flex;
        align-items: center;
        gap: 4px;
      }
      .wm-icon-btn {
        background: rgba(255,255,255,0.1);
        color: #e2e8f0;
        border: none;
        border-radius: 7px;
        padding: 4px 8px;
        font-size: 11.5px;
        font-weight: 600;
        cursor: pointer;
        transition: background 0.14s ease;
      }
      .wm-icon-btn:hover { background: rgba(255,255,255,0.22); color: #fff; }

      .wm-panel-body {
        display: flex;
        flex-direction: column;
        overflow: hidden;
        max-height: calc(74vh - 46px);
      }

      .wm-filters {
        padding: 10px 12px 8px;
        border-bottom: 1px solid #f1f5f9;
        background: #f8fafc;
      }
      .wm-filters-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 7px;
      }
      .wm-filters-label {
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748b;
      }
      .wm-filter-quick {
        display: flex;
        gap: 6px;
      }
      .wm-link-btn {
        background: none;
        border: none;
        color: #2563eb;
        font-size: 11px;
        font-weight: 600;
        cursor: pointer;
        padding: 0;
      }
      .wm-link-btn:hover { text-decoration: underline; }

      .wm-chip-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
      }
      .wm-chip {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 3px 8px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 600;
        border: 1.5px solid transparent;
        cursor: pointer;
        user-select: none;
        transition: opacity 0.14s ease, transform 0.12s ease;
      }
      .wm-chip:hover { transform: translateY(-1px); }
      .wm-chip.off {
        opacity: 0.38;
        filter: grayscale(0.75);
      }
      .wm-chip-count {
        font-size: 10px;
        opacity: 0.8;
      }

      .wm-tabs {
        display: flex;
        border-bottom: 1px solid #e2e8f0;
        background: #fff;
      }
      .wm-tab {
        flex: 1;
        padding: 8px 10px;
        border: none;
        background: transparent;
        font-size: 12px;
        font-weight: 600;
        color: #64748b;
        cursor: pointer;
        border-bottom: 2px solid transparent;
      }
      .wm-tab.active {
        color: #0f172a;
        border-bottom-color: #2563eb;
      }

      .wm-scroll {
        overflow-y: auto;
        padding: 10px 12px 12px;
        display: flex;
        flex-direction: column;
        gap: 9px;
      }

      .wm-svo-card {
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 9px 10px;
        background: #ffffff;
      }
      .wm-svo-sent {
        font-size: 12px;
        color: #334155;
        line-height: 1.45;
        margin-bottom: 7px;
        font-style: italic;
      }
      .wm-svo-row {
        display: grid;
        grid-template-columns: 58px 1fr;
        gap: 6px;
        font-size: 11.5px;
        margin-bottom: 4px;
        align-items: start;
      }
      .wm-svo-tag {
        font-weight: 700;
        font-size: 10.5px;
        padding: 1px 6px;
        border-radius: 5px;
        text-align: center;
      }
      .wm-svo-val { color: #0f172a; font-weight: 500; line-height: 1.35; }
      .wm-svo-tip {
        margin-top: 6px;
        padding: 6px 8px;
        background: #f8fafc;
        border-left: 3px solid #6366f1;
        border-radius: 4px;
        font-size: 11px;
        color: #475569;
        line-height: 1.4;
      }

      .wm-span-item {
        display: flex;
        flex-direction: column;
        gap: 3px;
        padding: 7px 9px;
        border: 1px solid #e2e8f0;
        border-radius: 9px;
        cursor: pointer;
        transition: border-color 0.14s ease, background 0.14s ease;
      }
      .wm-span-item:hover {
        border-color: #94a3b8;
        background: #f8fafc;
      }
      .wm-span-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
      }
      .wm-span-text {
        font-size: 12.5px;
        font-weight: 700;
        color: #0f172a;
      }
      .wm-span-role {
        font-size: 10.5px;
        font-weight: 600;
        padding: 1px 6px;
        border-radius: 999px;
        white-space: nowrap;
      }
      .wm-span-desc { font-size: 11.5px; color: #475569; line-height: 1.35; }
      .wm-span-bn { font-size: 11px; color: #1d4ed8; }
    </style>

    <button class="wm-pill" id="wm-analyze-pill" type="button">
      <span class="wm-dot" id="wm-pill-dot"></span>
      <span id="wm-pill-label">Analyze Grammar</span>
      <span class="wm-mode-tag" id="wm-pill-mode">Demo</span>
    </button>

    <div class="wm-tooltip" id="wm-tooltip"></div>
    <div class="wm-toast" id="wm-toast"></div>

    <aside class="wm-panel" id="wm-panel">
      <div class="wm-panel-header">
        <div class="wm-brand">
          <span class="wm-brand-title">Word Marker</span>
          <span class="wm-source-pill" id="wm-source-pill">Gemini Free</span>
        </div>
        <div class="wm-header-actions">
          <button class="wm-icon-btn" id="wm-clear-btn" title="Remove highlights from page">Clear</button>
          <button class="wm-icon-btn" id="wm-collapse-btn" title="Collapse/Expand">−</button>
          <button class="wm-icon-btn" id="wm-close-btn" title="Close panel">✕</button>
        </div>
      </div>
      <div class="wm-panel-body">
        <div class="wm-filters">
          <div class="wm-filters-top">
            <span class="wm-filters-label">Highlight Filters</span>
            <div class="wm-filter-quick">
              <button class="wm-link-btn" id="wm-filter-svo">Only S+V+O</button>
              <button class="wm-link-btn" id="wm-filter-all">All</button>
            </div>
          </div>
          <div class="wm-chip-grid" id="wm-chip-grid"></div>
        </div>
        <div class="wm-tabs">
          <button class="wm-tab active" id="wm-tab-svo" data-tab="svo">S-V-O Breakdown</button>
          <button class="wm-tab" id="wm-tab-spans" data-tab="spans">All Tags</button>
        </div>
        <div class="wm-scroll" id="wm-scroll"></div>
      </div>
    </aside>
  `;

  document.documentElement.appendChild(host);

  const els = {
    pill: shadow.getElementById('wm-analyze-pill'),
    pillDot: shadow.getElementById('wm-pill-dot'),
    pillLabel: shadow.getElementById('wm-pill-label'),
    pillMode: shadow.getElementById('wm-pill-mode'),
    tooltip: shadow.getElementById('wm-tooltip'),
    toast: shadow.getElementById('wm-toast'),
    panel: shadow.getElementById('wm-panel'),
    sourcePill: shadow.getElementById('wm-source-pill'),
    clearBtn: shadow.getElementById('wm-clear-btn'),
    collapseBtn: shadow.getElementById('wm-collapse-btn'),
    closeBtn: shadow.getElementById('wm-close-btn'),
    filterSvoBtn: shadow.getElementById('wm-filter-svo'),
    filterAllBtn: shadow.getElementById('wm-filter-all'),
    chipGrid: shadow.getElementById('wm-chip-grid'),
    tabSvo: shadow.getElementById('wm-tab-svo'),
    tabSpans: shadow.getElementById('wm-tab-spans'),
    scroll: shadow.getElementById('wm-scroll')
  };

  let toastTimer = null;
  function showToast(msg, isError = false, duration = 3600) {
    els.toast.textContent = msg;
    els.toast.classList.toggle('error', isError);
    els.toast.classList.add('visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => els.toast.classList.remove('visible'), duration);
  }

  function escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function syncSettings() {
    chrome.runtime.sendMessage({ type: 'WM_GET_SETTINGS' }, (res) => {
      if (chrome.runtime.lastError || !res?.ok) return;
      state.enabled = Boolean(res.settings.enabled);
      state.mode = res.settings.mode || 'demo';
      if (res.settings.enabledCategories) {
        state.enabledCategories = { ...state.enabledCategories, ...res.settings.enabledCategories };
      }
      els.pillMode.textContent = state.mode === 'gemini' ? 'Gemini' : 'Demo';
      if (!state.enabled) {
        hidePill();
      }
    });
  }

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area !== 'local') return;
    if (changes.enabled) {
      state.enabled = Boolean(changes.enabled.newValue);
      if (!state.enabled) hidePill();
    }
    if (changes.mode) {
      state.mode = changes.mode.newValue || 'demo';
      els.pillMode.textContent = state.mode === 'gemini' ? 'Gemini' : 'Demo';
    }
    if (changes.enabledCategories?.newValue) {
      state.enabledCategories = { ...state.enabledCategories, ...changes.enabledCategories.newValue };
      applyCategoryVisibility();
      renderFilterChips();
    }
  });

  // --- Selection Pill Handling (Strictly on-demand when enabled) ---
  function hidePill() {
    if (state.isAnalyzing) return;
    els.pill.classList.remove('visible');
  }

  function positionPill(rect) {
    const pillWidth = 195;
    const pillHeight = 36;
    let left = rect.left + rect.width / 2 - pillWidth / 2;
    let top = rect.top - pillHeight - 10;

    if (left < 10) left = 10;
    if (left + pillWidth > window.innerWidth - 10) left = window.innerWidth - pillWidth - 10;
    if (top < 10) top = rect.bottom + 10;

    els.pill.style.left = `${Math.round(left)}px`;
    els.pill.style.top = `${Math.round(top)}px`;
    els.pill.classList.add('visible');
  }

  document.addEventListener('mouseup', (e) => {
    if (e.target === host || host.contains(e.target)) return;
    if (!state.enabled || state.isAnalyzing) return;

    setTimeout(() => {
      const sel = window.getSelection();
      if (!sel || sel.isCollapsed || sel.rangeCount === 0) {
        hidePill();
        return;
      }
      const text = sel.toString().trim();
      if (text.length < 4) {
        hidePill();
        return;
      }
      // Don't trigger inside editable inputs/textareas
      const anchorEl = sel.anchorNode?.nodeType === 3 ? sel.anchorNode.parentElement : sel.anchorNode;
      if (anchorEl && anchorEl.closest('input, textarea, [contenteditable="true"]')) {
        hidePill();
        return;
      }

      const range = sel.getRangeAt(0).cloneRange();
      const rect = range.getBoundingClientRect();
      if (!rect || (rect.width === 0 && rect.height === 0)) {
        hidePill();
        return;
      }
      state.pendingRange = range;
      state.pendingText = text;
      els.pillMode.textContent = state.mode === 'gemini' ? 'Gemini' : 'Demo';
      positionPill(rect);
    }, 10);
  });

  document.addEventListener('mousedown', (e) => {
    if (e.target === host || host.contains(e.target)) return;
    hidePill();
    hideTooltip();
  });

  els.pill.addEventListener('click', (e) => {
    e.stopPropagation();
    if (!state.pendingText || state.isAnalyzing) return;
    triggerAnalysis(state.pendingText, state.pendingRange);
  });

  // --- Safe DOM Highlighting & Cleanup ---
  function clearHighlights() {
    const marks = document.querySelectorAll('mark.wm-mark');
    const parents = new Set();
    marks.forEach((mark) => {
      const parent = mark.parentNode;
      if (!parent) return;
      parents.add(parent);
      while (mark.firstChild) {
        parent.insertBefore(mark.firstChild, mark);
      }
      parent.removeChild(mark);
    });
    parents.forEach((p) => p.normalize());
    state.spanRegistry.clear();
    hideTooltip();
  }

  function collectTextNodesInRange(range) {
    const root = range.commonAncestorContainer;
    if (root.nodeType === Node.TEXT_NODE) {
      return [
        {
          node: root,
          startOffset: range.startOffset,
          endOffset: range.endOffset
        }
      ];
    }

    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        const parent = node.parentElement;
        if (!parent) return NodeFilter.FILTER_REJECT;
        const tag = parent.tagName;
        if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEXTAREA', 'INPUT'].includes(tag)) {
          return NodeFilter.FILTER_REJECT;
        }
        if (parent.closest('#word-marker-shadow-host')) return NodeFilter.FILTER_REJECT;
        if (!range.intersectsNode(node)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });

    const segments = [];
    let current;
    while ((current = walker.nextNode())) {
      const startOffset = current === range.startContainer ? range.startOffset : 0;
      const endOffset = current === range.endContainer ? range.endOffset : current.nodeValue.length;
      if (endOffset > startOffset) {
        segments.push({ node: current, startOffset, endOffset });
      }
    }
    return segments;
  }

  function highlightRangeWithSpans(range, spans) {
    if (!range || !Array.isArray(spans) || spans.length === 0) return 0;

    let segments;
    try {
      segments = collectTextNodesInRange(range);
    } catch {
      return 0;
    }

    let segIdx = 0;
    let cursorOffset = segments[0]?.startOffset || 0;
    let highlightedCount = 0;

    for (let i = 0; i < spans.length; i++) {
      const span = spans[i];
      const needle = (span.text || '').trim();
      if (!needle) continue;
      const category = CATEGORIES[span.category] ? span.category : 'clause';

      let matched = false;
      for (let s = segIdx; s < segments.length; s++) {
        const seg = segments[s];
        const searchStart = s === segIdx ? cursorOffset : seg.startOffset;
        const slice = seg.node.nodeValue.slice(searchStart, seg.endOffset);
        let relIdx = slice.indexOf(needle);
        if (relIdx === -1) {
          relIdx = slice.toLowerCase().indexOf(needle.toLowerCase());
        }
        if (relIdx === -1) continue;

        const matchStart = searchStart + relIdx;
        const matchEnd = matchStart + needle.length;

        // Split the text node cleanly: [before][match][after]
        const originalNode = seg.node;
        const matchNode = originalNode.splitText(matchStart);
        const afterNode = matchNode.splitText(matchEnd - matchStart);

        const mark = document.createElement('mark');
        const id = `wm-${i}-${highlightedCount}`;
        mark.className = `wm-mark wm-cat-${category}`;
        if (!state.enabledCategories[category]) {
          mark.classList.add('wm-dimmed');
        }
        mark.dataset.wmId = id;
        mark.dataset.wmCategory = category;
        mark.textContent = matchNode.nodeValue;

        matchNode.parentNode.replaceChild(mark, matchNode);

        // Update segment to point to the remaining tail text node
        const remainingLength = seg.endOffset - matchEnd;
        seg.node = afterNode;
        seg.startOffset = 0;
        seg.endOffset = remainingLength;
        segIdx = s;
        cursorOffset = 0;

        const entry = { id, span: { ...span, category }, el: mark };
        state.spanRegistry.set(id, entry);
        attachMarkEvents(mark, entry);

        highlightedCount++;
        matched = true;
        break;
      }

      if (!matched) {
        // Still keep in registry without DOM element so user sees it in the panel
        const id = `wm-unmatched-${i}`;
        state.spanRegistry.set(id, { id, span: { ...span, category }, el: null });
      }
    }

    return highlightedCount;
  }

  // --- Tooltip Interactions ---
  function showTooltip(markEl, span) {
    const cat = CATEGORIES[span.category] || CATEGORIES.clause;
    els.tooltip.innerHTML = `
      <div class="wm-tt-head">
        <span class="wm-tt-badge" style="background:${cat.bg};color:${cat.text};border:1px solid ${cat.border}">${escapeHtml(cat.label)}</span>
        <span class="wm-tt-role">${escapeHtml(span.grammarRole || '')}</span>
      </div>
      <p class="wm-tt-exp">${escapeHtml(span.explanation || '')}</p>
    `;

    els.tooltip.classList.add('visible');
    const rect = markEl.getBoundingClientRect();
    const ttRect = els.tooltip.getBoundingClientRect();

    let left = rect.left + rect.width / 2 - ttRect.width / 2;
    let top = rect.top - ttRect.height - 8;

    if (left < 10) left = 10;
    if (left + ttRect.width > window.innerWidth - 10) {
      left = window.innerWidth - ttRect.width - 10;
    }
    if (top < 10) {
      top = rect.bottom + 8;
    }

    els.tooltip.style.left = `${Math.round(left)}px`;
    els.tooltip.style.top = `${Math.round(top)}px`;
  }

  function hideTooltip() {
    els.tooltip.classList.remove('visible');
  }

  function attachMarkEvents(mark, entry) {
    mark.addEventListener('mouseenter', () => {
      if (mark.classList.contains('wm-dimmed')) return;
      showTooltip(mark, entry.span);
    });
    mark.addEventListener('mouseleave', () => {
      hideTooltip();
    });
    mark.addEventListener('click', (e) => {
      if (mark.classList.contains('wm-dimmed')) return;
      e.stopPropagation();
      showTooltip(mark, entry.span);
    });
  }

  // --- Inspector Panel Rendering ---
  function applyCategoryVisibility() {
    document.querySelectorAll('mark.wm-mark').forEach((mark) => {
      const cat = mark.dataset.wmCategory;
      mark.classList.toggle('wm-dimmed', !state.enabledCategories[cat]);
    });
  }

  function renderFilterChips() {
    const counts = {};
    state.spanRegistry.forEach(({ span }) => {
      counts[span.category] = (counts[span.category] || 0) + 1;
    });

    els.chipGrid.innerHTML = '';
    Object.values(CATEGORIES).forEach((cat) => {
      const count = counts[cat.id] || 0;
      const isOn = Boolean(state.enabledCategories[cat.id]);
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `wm-chip${isOn ? '' : ' off'}`;
      btn.style.background = cat.bg;
      btn.style.color = cat.text;
      btn.style.borderColor = cat.border;
      btn.innerHTML = `<span>${cat.label}</span><span class="wm-chip-count">(${count})</span>`;
      btn.addEventListener('click', () => {
        state.enabledCategories[cat.id] = !state.enabledCategories[cat.id];
        applyCategoryVisibility();
        renderFilterChips();
      });
      els.chipGrid.appendChild(btn);
    });
  }

  function renderPanelBody() {
    const analysis = state.activeAnalysis;
    if (!analysis) return;

    els.scroll.innerHTML = '';
    if (state.activeTab === 'svo') {
      const sentences = analysis.sentences || [];
      if (sentences.length === 0) {
        els.scroll.innerHTML = '<div style="font-size:12px;color:#64748b;padding:8px;">No sentence breakdown available.</div>';
        return;
      }
      sentences.forEach((s) => {
        const card = document.createElement('div');
        card.className = 'wm-svo-card';
        card.innerHTML = `
          <div class="wm-svo-sent">"${escapeHtml(s.sentence)}"</div>
          <div class="wm-svo-row">
            <span class="wm-svo-tag" style="background:#DBEAFE;color:#1E3A8A;">Subject</span>
            <span class="wm-svo-val">${escapeHtml(s.subject)}</span>
          </div>
          <div class="wm-svo-row">
            <span class="wm-svo-tag" style="background:#FFE4E6;color:#881337;">Verb</span>
            <span class="wm-svo-val">${escapeHtml(s.verb)}</span>
          </div>
          <div class="wm-svo-row">
            <span class="wm-svo-tag" style="background:#D1FAE5;color:#064E3B;">Object</span>
            <span class="wm-svo-val">${escapeHtml(s.object)}</span>
          </div>
          ${s.ieltsTip ? `<div class="wm-svo-tip"><strong>IELTS Tip:</strong> ${escapeHtml(s.ieltsTip)}</div>` : ''}
        `;
        els.scroll.appendChild(card);
      });
    } else {
      state.spanRegistry.forEach(({ span, el }) => {
        const cat = CATEGORIES[span.category] || CATEGORIES.clause;
        const item = document.createElement('div');
        item.className = 'wm-span-item';
        item.innerHTML = `
          <div class="wm-span-top">
            <span class="wm-span-text">${escapeHtml(span.text)}</span>
            <span class="wm-span-role" style="background:${cat.bg};color:${cat.text};border:1px solid ${cat.border}">${escapeHtml(cat.label)}</span>
          </div>
          <div class="wm-span-desc"><strong>${escapeHtml(span.grammarRole || '')}:</strong> ${escapeHtml(span.explanation || '')}</div>
        `;
        if (el) {
          item.addEventListener('click', () => {
            el.scrollIntoView({ behavior: 'smooth', block: 'center' });
            el.classList.remove('wm-pulse');
            void el.offsetWidth;
            el.classList.add('wm-pulse');
            showTooltip(el, span);
          });
        }
        els.scroll.appendChild(item);
      });
    }
  }

  function showInspector(analysis) {
    state.activeAnalysis = analysis;
    state.panelCollapsed = false;
    els.panel.classList.remove('collapsed');
    els.collapseBtn.textContent = '−';

    els.sourcePill.className = 'wm-source-pill';
    if (analysis.cached) {
      els.sourcePill.textContent = 'Cached · 0 tokens';
      els.sourcePill.classList.add('cached');
    } else if (analysis.source === 'demo') {
      els.sourcePill.textContent = 'Demo Mode';
      els.sourcePill.classList.add('demo');
    } else {
      els.sourcePill.textContent = `Live · ${analysis.model}`;
    }

    renderFilterChips();
    renderPanelBody();
    els.panel.classList.add('visible');
  }

  // --- Panel Control Events ---
  els.clearBtn.addEventListener('click', () => {
    clearHighlights();
    els.panel.classList.remove('visible');
    showToast('Highlights cleared cleanly.');
  });

  els.collapseBtn.addEventListener('click', () => {
    state.panelCollapsed = !state.panelCollapsed;
    els.panel.classList.toggle('collapsed', state.panelCollapsed);
    els.collapseBtn.textContent = state.panelCollapsed ? '+' : '−';
  });

  els.closeBtn.addEventListener('click', () => {
    els.panel.classList.remove('visible');
  });

  els.filterSvoBtn.addEventListener('click', () => {
    Object.keys(CATEGORIES).forEach((k) => {
      state.enabledCategories[k] = k === 'subject' || k === 'verb' || k === 'object';
    });
    applyCategoryVisibility();
    renderFilterChips();
  });

  els.filterAllBtn.addEventListener('click', () => {
    Object.keys(CATEGORIES).forEach((k) => {
      state.enabledCategories[k] = true;
    });
    applyCategoryVisibility();
    renderFilterChips();
  });

  [els.tabSvo, els.tabSpans].forEach((tabBtn) => {
    tabBtn.addEventListener('click', () => {
      state.activeTab = tabBtn.dataset.tab;
      els.tabSvo.classList.toggle('active', state.activeTab === 'svo');
      els.tabSpans.classList.toggle('active', state.activeTab === 'spans');
      renderPanelBody();
    });
  });

  // --- Core Analyze Flow ---
  function setAnalyzingUI(loading) {
    state.isAnalyzing = loading;
    if (loading) {
      els.pillDot.className = 'wm-spinner';
      els.pillLabel.textContent = 'Analyzing...';
      els.pill.classList.add('visible');
    } else {
      els.pillDot.className = 'wm-dot';
      els.pillLabel.textContent = 'Analyze Grammar';
      els.pill.classList.remove('visible');
    }
  }

  function triggerAnalysis(text, range) {
    if (state.isAnalyzing) return;
    const cleaned = (text || '').trim();
    if (!cleaned) {
      showToast('Select a sentence or paragraph first.', true);
      return;
    }

    setAnalyzingUI(true);
    chrome.runtime.sendMessage({ type: 'WM_ANALYZE_TEXT', text: cleaned }, (res) => {
      setAnalyzingUI(false);
      if (chrome.runtime.lastError) {
        showToast('Extension reloaded — please refresh this tab and try again.', true);
        return;
      }
      if (!res?.ok) {
        showToast(res?.error || 'Analysis failed.', true, 4800);
        return;
      }

      clearHighlights();
      const count = highlightRangeWithSpans(range, res.data.spans || []);
      window.getSelection()?.removeAllRanges();
      showInspector(res.data);

      if (count > 0) {
        const suffix = res.data.cached ? ' (from cache · 0 tokens)' : '';
        showToast(`Highlighted ${count} grammar components${suffix}.`, false, 2600);
      } else {
        showToast('Analysis ready in the Word Marker panel.', false, 2600);
      }
    });
  }

  // --- Messages from Popup / Context Menu / Shortcut ---
  chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
    if (!message?.type) return false;

    if (message.type === 'WM_TRIGGER_ANALYZE_SELECTION') {
      const sel = window.getSelection();
      const text = (sel && sel.toString().trim()) || message.fallbackText || '';
      const range = sel && sel.rangeCount > 0 ? sel.getRangeAt(0).cloneRange() : null;
      triggerAnalysis(text, range);
      sendResponse({ ok: true });
      return false;
    }

    if (message.type === 'WM_CLEAR_HIGHLIGHTS') {
      clearHighlights();
      els.panel.classList.remove('visible');
      sendResponse({ ok: true });
      return false;
    }

    return false;
  });

  syncSettings();
})();
