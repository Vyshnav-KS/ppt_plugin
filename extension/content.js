/**
 * Content script — runs in the page context.
 * Listens for a "getPageText" message from the popup and
 * responds with the visible text of the page.
 */

const MAX_CHARS = 4000;

function extractPageText() {
  // Remove script/style/nav/footer noise before reading innerText
  const SKIP_TAGS = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "NAV", "FOOTER", "HEADER"]);

  function walk(node) {
    if (node.nodeType === Node.TEXT_NODE) return node.textContent;
    if (SKIP_TAGS.has(node.tagName)) return "";
    return Array.from(node.childNodes).map(walk).join(" ");
  }

  const raw = walk(document.body);

  // Collapse whitespace and trim
  return raw
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, MAX_CHARS);
}

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message.action === "getPageText") {
    sendResponse({ text: extractPageText() });
  }
  return true; // keep the message channel open for async response
});
