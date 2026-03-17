# PPT Plugin — Chrome Extension + FastAPI Backend

## Product Overview
A Chrome extension that takes webpage content (or manual input) and a user-defined constraint/theme, sends it to a local FastAPI backend, and downloads a generated `.pptx` or `.pdf` file directly in the browser.

---

## Architecture

### Frontend — Chrome Extension (Manifest V3)
- **Popup UI** (`popup.html` / `popup.js` / `popup.css`)
  - On open: auto-extracts visible text from the active tab via a content script
  - User can manually edit or replace the extracted content
  - Constraint/theme input field (free text)
  - Generate button → POSTs to `http://localhost:8000/generate`
  - Response is a binary file download (`.pptx` or `.pdf`) saved to the user's Downloads folder
- **Content Script** (`content.js`): extracts `document.body.innerText` from the active page and sends it to the popup

### Backend — Python + FastAPI (localhost:8000)
- **Single endpoint**: `POST /generate`
  - Request body: `{ "content": str, "constraint": str }`
  - Response: `FileResponse` — either `.pptx` or `.pdf`
- **LangChain agent** (Claude API)
  - Summarizes content to fit the target number of slides
  - Reads constraint to decide output format and slide count
  - Selects the appropriate tool
- **Tool 1 — Slide Creator** (default)
  - Library: `python-pptx`
  - Output: `.pptx`
- **Tool 2 — PDF Generator**
  - Library: `reportlab` or `fpdf2`
  - Triggered only when user explicitly mentions "pdf" in constraint or content input
  - Output: `.pdf`

---

## Behaviour Rules
- Default output: `.pptx`
- Default slide count: **1 slide** (content summarized to fit)
- If user specifies a number in the constraint (e.g., "3 slides"), generate that many
- If user mentions "pdf" anywhere in the constraint or input, switch to PDF tool
- No authentication required (localhost only for now)

---

## Tech Stack
| Layer      | Technology                        |
|------------|-----------------------------------|
| Extension  | HTML / CSS / JS (Manifest V3)     |
| Backend    | Python, FastAPI                   |
| Agent      | LangChain + Claude API            |
| Slides     | `python-pptx`                     |
| PDF        | `reportlab` or `fpdf2`            |
| LLM        | Claude (via Anthropic SDK)        |

---

## Project Structure (planned)
```
ppt_plugin/
├── CLAUDE.md
├── extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.js
│   ├── popup.css
│   └── content.js
└── backend/
    ├── main.py          # FastAPI app + /generate endpoint
    ├── agent.py         # LangChain agent setup
    ├── tools/
    │   ├── slide_creator.py
    │   └── pdf_generator.py
    └── requirements.txt
```

---

## Key Decisions
- File is generated on the backend and returned as a binary `FileResponse`; the extension triggers a browser download on the client side
- Agent decides tool selection by reading the constraint text — no separate format toggle in the UI
- Slide count is inferred from the constraint; defaults to 1
