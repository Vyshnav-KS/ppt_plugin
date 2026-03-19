/**
 * field_selectors.js
 * ------------------
 * THIS IS THE ONLY FILE YOU NEED TO UPDATE when pointing the extension
 * at a new website or when the live Adobe form changes its markup.
 *
 * HOW TO FIND THE RIGHT SELECTORS:
 *   1. Open the target page in Chrome
 *   2. Right-click a field → Inspect
 *   3. In DevTools, look for:
 *        - id="..."        → use "#the-id"
 *        - name="..."      → use 'input[name="the-name"]'
 *        - class only      → use ".class-name" (less reliable if classes change)
 *   4. Paste the selector below and reload the extension
 *
 * CURRENT TARGET: test.html (local dummy form)
 * SWITCH TO PROD:  replace the selector values with the real Adobe site's selectors
 */

const FIELD_SELECTORS = {
  // ── Page content extraction ──────────────────────────────────────────────
  // Root element whose text content is sent to the backend as "content".
  // If this selector matches nothing, the extension falls back to full page text.
  // Example: "#main-content", ".request-section", "body"
  CONTENT_ROOT: "body",

  // ── Injection targets ────────────────────────────────────────────────────

  // Use Case Title/Shorthand input (≤50 chars)
  TITLE: "#usecase-title-input",

  // Use Case Objective — Why? (≤200 chars)
  OBJECTIVE: "#usecase-objective-text",

  // Adobe Capabilities (≤500 chars)
  CAPABILITIES: "#usecase-capabilities-text",

  // Measured Impact / Success Criteria (≤500 chars)
  IMPACT: "#usecase-impact-text",
};
