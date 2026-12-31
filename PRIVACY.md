# Privacy Policy — Word Marker

**Effective Date:** December 31, 2026  
**Last Updated:** December 31, 2026  
**Extension:** Word Marker — IELTS Grammar & POS Highlighter  
**Chrome Web Store Item ID:** `bdpflpbaafmbgigaocbheefoogpnkkhk`

## 1. Overview
Word Marker — IELTS Grammar & POS Highlighter ("Word Marker") is a Chrome browser extension that helps English and IELTS learners highlight Subject, Verb, Object, and Parts of Speech on webpages strictly on demand.

We do not operate any backend servers and we do not collect, log, sell, or share your personal information, browsing history, or API keys.

## 2. Information Stored Locally on Your Device
Word Marker stores the following user-provided preferences locally in your browser via Chrome's `chrome.storage.local` API:

- **Display name (optional):** Used solely to personalize the greeting in the extension popup.
- **Google Gemini API key (optional):** Only stored if you choose to enable Live Gemini mode with your own API key.
- **Extension settings and filters:** Master on/off toggle, analysis mode (`Offline Demo` or `Gemini Free API`), selected Gemini model, grammar category filter toggles, and onboarding status.
- **Local usage counters:** Total analysis count and local cache-hit count displayed in the popup footer.

All of this data stays on your device in local browser storage and is never transmitted to the developer.

Word Marker also keeps a temporary **in-memory cache** (up to 60 recent text analyses) inside the browser's background service worker solely to prevent duplicate API calls for the same selected text. This in-memory cache is never written to disk or sent anywhere and clears automatically when the browser closes or the service worker resets.

## 3. Website Content & Third-Party Processing
- **Strictly on-demand:** Word Marker is **OFF by default** and never automatically reads, scrapes, or transmits webpage content in the background.
- **Offline Demo mode:** Processes selected text completely locally inside your browser and makes **zero** network requests.
- **Live Gemini mode (Bring Your Own Key):** Only when you explicitly select text on a webpage and trigger an analysis (by clicking the **Analyze Grammar** pill, clicking **Analyze Selected Text** in the popup, pressing `Alt+Shift+A`, or choosing the right-click context menu item) is that selected text snippet (up to 2,200 characters) sent directly from your browser to Google's Gemini API (`https://generativelanguage.googleapis.com`) using your own API key in the request header.
- **API Key Verification:** When you save a Gemini API key on the Setup/Options page, Word Marker sends a single short test request (`"Reply with OK"`) directly to Google's Gemini API to verify that your key works.
- **Google's Policies:** Text sent to Google's Gemini API under your API key is governed by Google's Privacy Policy ([https://policies.google.com/privacy](https://policies.google.com/privacy)) and the Gemini API Additional Terms of Service ([https://ai.google.dev/gemini-api/terms](https://ai.google.dev/gemini-api/terms)).

## 4. Data Sharing, Sale, and Analytics
- Word Marker does **not** use cookies, third-party analytics, telemetry, or advertising trackers.
- Word Marker does **not** sell, rent, trade, or transfer user data to any third parties.
- The only external transmission occurs directly between your browser and Google's Gemini API when you actively initiate a grammar analysis (or verify your key) in Live Gemini mode.

## 5. Browser Permissions Explained
- **`storage`:** Saves your local preferences, filter toggles, and optional API key in `chrome.storage.local`.
- **`activeTab`:** Applies and clears grammar highlights on the currently active tab when you trigger an action.
- **`contextMenus`:** Adds the right-click menu item *"Word Marker: Analyze Grammar & POS"* for selected text.
- **Host permission (`https://generativelanguage.googleapis.com/*`):** Allows your browser to send selected text directly to Google's Gemini API when you request a Live Gemini analysis.
- **Content scripts on webpages:** Displays the on-demand selection button, grammar highlights, hover tooltips, and S-V-O breakdown panel on webpages you choose to analyze.

## 6. Data Retention and Deletion
- Local settings and your optional API key remain stored on your device until you change or remove them.
- You can update or remove your display name and Gemini API key at any time from Word Marker's **Preferences / Setup** page (leave the API key field blank and save to remove it).
- Uninstalling the Word Marker extension permanently deletes all data stored in `chrome.storage.local`.

## 7. Changes to This Privacy Policy
If our privacy practices change, we will update this page and revise the "Last Updated" date at the top. Material changes will be reflected before or alongside the corresponding extension update on the Chrome Web Store.

## 8. Contact
If you have any questions or privacy requests regarding Word Marker, please contact the developer:

- **Email:** [rayhanbd4400@gmail.com](mailto:rayhanbd4400@gmail.com)
- **GitHub Issues:** [https://github.com/kazirayhann/word-marker/issues](https://github.com/kazirayhann/word-marker/issues)
- **Chrome Web Store Support:** Support tab on the Word Marker Chrome Web Store listing (`bdpflpbaafmbgigaocbheefoogpnkkhk`)
