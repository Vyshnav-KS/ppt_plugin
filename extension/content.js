/**
 * content.js — runs in the page context.
 *
 * Handles two messages from the popup:
 *   1. getPageText   → returns visible text of the current page
 *   2. injectUseCase → fills the Adobe use-case form fields with generated content
 *
 * FIELD_SELECTORS is defined in field_selectors.js, which is loaded first
 * (declared before content.js in manifest.json content_scripts).
 */

const MAX_CHARS = 10000;

// ── page text extraction ──────────────────────────────────────────────────────

function extractPageText() {
  const SKIP_TAGS = new Set([
    "SCRIPT",
    "STYLE",
    "NOSCRIPT",
    "NAV",
    "FOOTER",
    "HEADER",
  ]);

  function walk(node) {
    if (node.nodeType === Node.TEXT_NODE) return node.textContent;
    if (SKIP_TAGS.has(node.tagName)) return "";
    return Array.from(node.childNodes).map(walk).join(" ");
  }

  return walk(document.body).replace(/\s+/g, " ").trim().slice(0, MAX_CHARS);
}

// ── field injection helpers ───────────────────────────────────────────────────

/**
 * Sets the value of an <input> or <textarea> and fires input + change events
 * so that framework-managed fields (React, Vue, etc.) pick up the new value.
 */
function setFieldValue(selector, value) {
  const el = document.querySelector(selector);
  if (!el) return false;

  // Native setter trick to work with React's synthetic events
  const nativeInputValueSetter = Object.getOwnPropertyDescriptor(
    el.tagName === "TEXTAREA"
      ? window.HTMLTextAreaElement.prototype
      : window.HTMLInputElement.prototype,
    "value"
  ).set;
  nativeInputValueSetter.call(el, value);

  el.dispatchEvent(new Event("input", { bubbles: true }));
  el.dispatchEvent(new Event("change", { bubbles: true }));
  return true;
}

/**
 * Clicks a radio button and fires change event.
 */
function clickRadio(selector) {
  const el = document.querySelector(selector);
  if (!el) return false;
  el.checked = true;
  el.dispatchEvent(new Event("change", { bubbles: true }));
  return true;
}

// ── use-case injection ────────────────────────────────────────────────────────

function injectUseCase(useCase) {
  const results = {
    radio: clickRadio(FIELD_SELECTORS.RADIO_YES_INCLUDE),
    title: setFieldValue(FIELD_SELECTORS.TITLE, useCase.title),
    objective: setFieldValue(FIELD_SELECTORS.OBJECTIVE, useCase.objective),
    capabilities: setFieldValue(
      FIELD_SELECTORS.CAPABILITIES,
      useCase.capabilities
    ),
    impact: setFieldValue(FIELD_SELECTORS.IMPACT, useCase.impact),
  };

  const failed = Object.entries(results)
    .filter(([, ok]) => !ok)
    .map(([field]) => field);

  return { success: failed.length === 0, failed };
}

// ── message listener ──────────────────────────────────────────────────────────

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message.action === "getPageText") {
    sendResponse({ text: extractPageText() });
  }

  if (message.action === "injectUseCase") {
    const result = injectUseCase(message.useCase);
    sendResponse(result);
  }

  return true; // keep the channel open for async response
});
