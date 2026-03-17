const BACKEND_URL = "http://localhost:8000/generate";

const contentEl    = document.getElementById("content");
const constraintEl = document.getElementById("constraint");
const btnGenerate  = document.getElementById("btn-generate");
const btnAuto      = document.getElementById("btn-auto");
const btnManual    = document.getElementById("btn-manual");
const hintEl       = document.getElementById("content-hint");
const statusEl     = document.getElementById("status");

// ── source toggle ─────────────────────────────────────────────────────────────

let isAutoMode = true;

function setMode(auto) {
  isAutoMode = auto;
  btnAuto.classList.toggle("active", auto);
  btnManual.classList.toggle("active", !auto);
  contentEl.readOnly = auto;
  hintEl.textContent = auto
    ? "Extracted from the current page"
    : "Enter content manually";

  if (auto) {
    fetchPageText();
  } else {
    contentEl.value = "";
    contentEl.placeholder = "Paste or type your content here…";
    contentEl.focus();
  }
}

btnAuto.addEventListener("click", () => setMode(true));
btnManual.addEventListener("click", () => setMode(false));

// ── auto-extract page text ────────────────────────────────────────────────────

async function fetchPageText() {
  contentEl.value = "";
  contentEl.placeholder = "Extracting page content…";

  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const response = await chrome.tabs.sendMessage(tab.id, { action: "getPageText" });

    if (response?.text) {
      contentEl.value = response.text;
      contentEl.placeholder = "";
    } else {
      contentEl.placeholder = "Could not extract content — switch to Manual mode.";
    }
  } catch {
    contentEl.placeholder = "Could not extract content — switch to Manual mode.";
  }
}

// ── status helpers ────────────────────────────────────────────────────────────

function setStatus(text, type = "") {
  statusEl.textContent = text;
  statusEl.className = `status ${type}`;
}

// ── generate + download ───────────────────────────────────────────────────────

async function generate() {
  const content    = contentEl.value.trim();
  const constraint = constraintEl.value.trim();

  if (!content) {
    setStatus("Content is empty — extract a page or switch to Manual mode.", "error");
    return;
  }

  // Lock UI
  btnGenerate.disabled = true;
  btnGenerate.textContent = "Generating…";
  setStatus("Sending to backend…", "loading");

  try {
    const res = await fetch(BACKEND_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content, constraint: constraint || "default" }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || "Unknown server error");
    }

    // Determine filename from Content-Disposition header, fallback to content-type
    let filename = "output.pptx";
    const disposition = res.headers.get("Content-Disposition");
    if (disposition) {
      const match = disposition.match(/filename="?([^"]+)"?/);
      if (match) filename = match[1];
    } else {
      const ct = res.headers.get("Content-Type") || "";
      if (ct.includes("pdf")) filename = "output.pdf";
    }

    // Convert response to blob and trigger browser download
    const blob = await res.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement("a");
    a.href     = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);

    setStatus(`Downloaded ${filename}`, "success");
  } catch (err) {
    setStatus(`Error: ${err.message}`, "error");
  } finally {
    btnGenerate.disabled = false;
    btnGenerate.textContent = "Generate";
  }
}

btnGenerate.addEventListener("click", generate);

// ── init ──────────────────────────────────────────────────────────────────────

contentEl.readOnly = true;
fetchPageText();
