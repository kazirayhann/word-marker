# Chrome Web Store Listing — Word Marker — IELTS Grammar & POS Highlighter

> Last Updated: 2026-12-31

## Store Listing

**Extension Name** [REQUIRED]
Word Marker — IELTS Grammar & POS Highlighter

**Short Description** [REQUIRED]
Highlight Subject, Verb, Object & Parts of Speech on any webpage on demand. Built for IELTS Reading, Writing & Listening.

**Detailed Description** [REQUIRED]
Highlight Subject, Verb, Object, and Parts of Speech on any English webpage on demand to master complex IELTS sentence structures faster.

FEATURES
• Instant S-V-O & Parts of Speech highlighting — color-codes Subjects, Verbs, Objects, Adjectives, Adverbs, Prepositions, Connectors, and Clauses directly on the page
• Interactive hover tooltips — hover or click any highlighted phrase for a plain-English explanation of its grammatical role
• Sentence-by-sentence breakdown panel — view the core Subject-Verb-Object skeleton and a practical IELTS Reading & Writing tip for every sentence
• Quick filter chips — switch between "Only S+V+O" or toggle individual grammar categories live
• Strictly on-demand — turned OFF by default and never scans pages automatically; trigger only when you select text and click Analyze, press Alt+Shift+A, or use the right-click menu
• Offline Demo & Free Gemini API modes — try the built-in offline demo immediately or connect your own free Google AI Studio Gemini API key

HOW TO USE
1. Click the Word Marker icon in your toolbar and turn on the On-Demand Selection Trigger (or use Alt+Shift+A / right-click anytime).
2. Highlight any English sentence or paragraph on a webpage (or open the included IELTS Demo page).
3. Click "Analyze Grammar" to see color-coded highlights, hover explanations, and the S-V-O breakdown panel.

PRIVACY
Word Marker operates no developer servers and never tracks your browsing history. Your name, filter settings, and optional Gemini API key are stored locally on your device. In Offline Demo mode, zero data leaves your browser. In Live Gemini mode, only the text snippet you explicitly select and ask to analyze is sent directly from your browser to Google's Gemini API using your own API key.

PERMISSIONS
• Storage — saves your preferences, highlight toggles, and optional API key locally on your device.
• Active Tab — applies and clears grammar highlights on the page you are reading when you trigger an analysis.
• Context Menus — adds the right-click "Word Marker: Analyze Grammar & POS" option for selected text.
• Google Gemini API access — sends your explicitly selected text directly to Google's Gemini API when using Live Gemini mode.

SUPPORT
Questions or feedback? Email rayhanbd4400@gmail.com, open an issue at https://github.com/kazirayhann/word-marker/issues, or use the Chrome Web Store Support tab.

Version 1.1.0 — Initial release with on-demand S-V-O & POS highlighting, interactive breakdown panel, Offline Demo mode, and Bring-Your-Own-Key Gemini mode.

**Category** [REQUIRED]
Education

**Single Purpose** [REQUIRED]
Highlights Subject, Verb, Object, and Parts of Speech on user-selected text on webpages to help English and IELTS learners analyze sentence grammar.

**Primary Language** [REQUIRED]
English

## Graphics & Assets

| Asset | Dimensions | Status | Filename |
|-------|-----------|--------|----------|
| Store Icon [REQUIRED] | 128×128 PNG | ✅ Ready | `store-assets/store-icon-128x128.png` |
| Screenshot 1 [REQUIRED] | 1280×800 | ✅ Ready | `store-assets/screenshot-1-highlights.png` |
| Screenshot 2 [RECOMMENDED] | 1280×800 | ✅ Ready | `store-assets/screenshot-2-svo-panel.png` |
| Screenshot 3 [RECOMMENDED] | 1280×800 | ✅ Ready | `store-assets/screenshot-3-popup-ui.png` |
| Small Promo Tile [RECOMMENDED] | 440×280 | ✅ Ready | `store-assets/promo-small-440x280.png` |
| Marquee Promo Tile | 1400×560 | ✅ Ready | `store-assets/promo-marquee-1400x560.png` |

## Permissions Justification

| Permission | Type | Justification |
|------------|------|---------------|
| `storage` | permissions | Stores user preferences (master on/off toggle, analysis mode, selected Gemini model, grammar category filter toggles, optional display name, local usage counters) and the user's optional personal Gemini API key locally on their device. |
| `activeTab` | permissions | Allows applying and clearing grammar highlights on the currently active tab when the user clicks "Analyze Selected Text" or "Clear Page" in the popup, presses Alt+Shift+A, or uses the right-click context menu. |
| `contextMenus` | permissions | Adds the "Word Marker: Analyze Grammar & POS" right-click menu item when text is selected so users can trigger on-demand grammar analysis. |
| `https://generativelanguage.googleapis.com/*` | host_permissions | Allows the extension to send the user's explicitly selected text snippet directly from the browser to Google's Gemini API (using the user's own API key) when Live Gemini mode is selected, and to verify the user's API key on the Setup page. |
| `<all_urls>` (content script) | content_scripts | Enables the on-demand selection button, inline grammar highlighting, hover tooltips, and S-V-O breakdown panel on any webpage where a learner reads English passages (such as news articles, academic sites, or IELTS practice pages). Disabled by default until the user enables or triggers it. |

## Privacy & Data Use

### Data Collection

**Does the extension handle user data?** Yes (on-demand selected website content sent directly to Google's Gemini API in Live Gemini mode; optional user-supplied display name and Gemini API key stored locally in the browser).

| Data Type | Handled? | Transmitted Off-Device? | Purpose | Shared with Third Parties? |
|-----------|----------|------------------------|---------|---------------------------|
| Personally identifiable info | Optional display name only (local) | No | Personalizes popup greeting locally | No |
| Health info | No | No | — | No |
| Financial info | No | No | — | No |
| Authentication info | Optional user Gemini API key | Sent only in header to `generativelanguage.googleapis.com` to authenticate the user's own Gemini API requests | Authenticates user's own Gemini API calls | Sent only to Google Gemini API on user request |
| Personal communications | No | No | — | No |
| Location | No | No | — | No |
| Web history | No | No | — | No |
| User activity | No | No | — | No |
| Website content | Yes (selected text only, on demand) | Yes — in Live Gemini mode only, sent directly to `generativelanguage.googleapis.com` | Generates grammar & POS analysis for the selected text | Sent only to Google Gemini API on user request |

### Data Use Certification
- [x] Data is NOT sold to third parties
- [x] Data is NOT used for purposes unrelated to the extension's core functionality
- [x] Data is NOT used for creditworthiness or lending purposes

## Privacy Policy

**Privacy Policy URL** [REQUIRED]
`https://kazirayhann.github.io/word-marker/privacy.html`

> **Important:** Must point **directly** to the hosted privacy policy page (e.g. `.../privacy.html` or `.../privacy`), NOT to a personal homepage, portfolio root, or GitHub profile/repository root.

## Distribution

**Visibility**: Public
**Regions**: All regions

## Developer Info

**Publisher Name** [REQUIRED]
`[Your Chrome Web Store publisher name]`

**Contact Email** [REQUIRED]
`rayhanbd4400@gmail.com`

**Support URL / Email** [RECOMMENDED]
`https://github.com/kazirayhann/word-marker/issues`

**Homepage URL** [RECOMMENDED]
`https://github.com/kazirayhann/word-marker`

## Version History

| Version | Date | Changes | Status |
|---------|------|---------|--------|
| 1.1.0 | 2026-12-31 | Updated `PRIVACY.md` and added standalone `docs/privacy.html` to fix Purple Nickel rejection (Privacy policy link must lead directly to a valid privacy policy page, not an owner site). | Rejected (pending Privacy Policy URL update & resubmission) |
| 1.1.0 | 2026-12-20 | Initial submission (`dist/word-marker-v1.1.0.zip`). | Rejected (Purple Nickel) |

## Review Notes

### Rejection History

| Date | Reference ID | Reason | Fix Applied | Resubmitted |
|------|--------------|--------|-------------|-------------|
| 2026-12-31 | Purple Nickel (`udp-prominent-disclosure`) | Privacy policy link does not lead to a valid privacy policy (Owner sites are not considered valid privacy policies) | Created dedicated `docs/privacy.html` and expanded `PRIVACY.md` with full data/permission/third-party disclosures; host publicly at a direct URL and update the Privacy Policy URL field in Developer Dashboard before resubmitting. | Pending |
