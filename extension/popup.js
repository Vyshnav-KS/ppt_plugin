const BACKEND_URL = "http://localhost:8000/generate-usecases";

const remarksEl = document.getElementById("remarks");
const btnGenerate = document.getElementById("btn-generate");
const statusEl = document.getElementById("status");
const ucListEl = document.getElementById("uc-list");
const ucCardsEl = document.getElementById("uc-cards");

// ── status helpers ────────────────────────────────────────────────────────────

function setStatus(text, type = "") {
  statusEl.textContent = text;
  statusEl.className = `status ${type}`;
}

// ── render use case cards ─────────────────────────────────────────────────────

function renderCards(useCases) {
  ucCardsEl.innerHTML = "";

  useCases.forEach((uc, i) => {
    const li = document.createElement("li");
    li.className = "uc-card";
    li.setAttribute("data-index", i);
    li.textContent = uc.title;
    li.addEventListener("click", () => selectUseCase(uc, li));
    ucCardsEl.appendChild(li);
  });

  ucListEl.hidden = false;
}

// ── extract page content via executeScript ────────────────────────────────────

/**
 * Runs inside the page. Returns innerText of the root element if found,
 * otherwise falls back to the full page body text.
 */
function pageExtractContent(rootSelector) {
  const root = rootSelector ? document.querySelector(rootSelector) : null;
  return (root || document.body).innerText.trim();
}

// ── inject selected use case into the active tab ──────────────────────────────

/**
 * Runs directly inside the page via executeScript — no content script needed.
 */
function pageInjectFn(useCase, selectors) {
  function setFieldValue(selector, value) {
    const el = document.querySelector(selector);
    if (!el) return false;
    const proto =
      el.tagName === "TEXTAREA"
        ? window.HTMLTextAreaElement.prototype
        : window.HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, "value").set.call(el, value);
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    return true;
  }

  const results = {
    title: setFieldValue(selectors.TITLE, useCase.title),
    objective: setFieldValue(selectors.OBJECTIVE, useCase.objective),
    capabilities: setFieldValue(selectors.CAPABILITIES, useCase.capabilities),
    impact: setFieldValue(selectors.IMPACT, useCase.impact),
  };

  const failed = Object.entries(results)
    .filter(([, ok]) => !ok)
    .map(([f]) => f);
  return { success: failed.length === 0, failed };
}

async function selectUseCase(uc, cardEl) {
  document
    .querySelectorAll(".uc-card")
    .forEach((c) => c.classList.remove("selected"));
  cardEl.classList.add("selected");

  setStatus("Injecting into form…", "loading");

  try {
    const [tab] = await chrome.tabs.query({
      active: true,
      currentWindow: true,
    });

    const [result] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: pageInjectFn,
      args: [uc, FIELD_SELECTORS],
    });

    if (result?.result?.success) {
      setStatus("Injected successfully.", "success");
    } else {
      const missed = result?.result?.failed?.join(", ") || "unknown fields";
      setStatus(`Partial inject — could not find: ${missed}`, "error");
    }
  } catch (err) {
    setStatus(`Injection failed: ${err.message}`, "error");
  }
}

// ── generate use cases ────────────────────────────────────────────────────────

async function generate() {
  const remarks = remarksEl.value.trim();

  // Lock UI
  btnGenerate.disabled = true;
  btnGenerate.textContent = "Generating…";
  ucListEl.hidden = true;
  setStatus("Reading page content…", "loading");

  try {
    // Step 1: extract content from the active tab
    const [tab] = await chrome.tabs.query({
      active: true,
      currentWindow: true,
    });

    const [extracted] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: pageExtractContent,
      args: [FIELD_SELECTORS.CONTENT_ROOT || null],
    });

    const content = extracted?.result || "";
    if (!content) {
      setStatus("Could not read page content.", "error");
      return;
    }

    // Step 2: send to backend
    setStatus("Sending to backend…", "loading");

    const res = await fetch(BACKEND_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content, remarks }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || "Unknown server error");
    }

    const data = await res.json();
    renderCards(data.use_cases);
    setStatus("Select a use case below to inject it.", "success");
  } catch (err) {
    setStatus(`Error: ${err.message}`, "error");
  } finally {
    btnGenerate.disabled = false;
    btnGenerate.textContent = "Generate Use Cases";
  }
}

btnGenerate.addEventListener("click", generate);
