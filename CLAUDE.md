# Use Case Assistant — Chrome Extension + FastAPI Backend

## Product Overview
A Chrome extension that takes pasted content and optional remarks, sends them to a local FastAPI backend, and uses an AI agent to generate **5 Use Cases** displayed in the popup. Selecting a use case immediately injects the title + all generated detail fields into the corresponding input fields on the active Adobe webpage.

---

## User Flow

1. **User opens the extension popup**
   - Pastes content (any text: meeting notes, challenge description, webpage context, etc.)
   - Optionally adds **remarks** — additional context that influences generation (not a theme; just supplementary input)

2. **User clicks Generate**
   - Backend receives `{ content, remarks }` and generates **5 Use Cases**
   - Each use case has a **title/shorthand** (≤50 chars, written in customer language)

3. **Use cases are displayed in the popup as a selectable list**

4. **User clicks a use case → immediate action:**
   - Injects the use case title into the **Use Case Title** field on the active website
   - Sets the radio button to **"Yes - Include in Artifact Generation"**
   - Generates and injects the 3 detail fields:
     - **Use Case Objective — Why?** (≤200 chars)
     - **Adobe Capabilities** (≤500 chars)
     - **Measured Impact / Success Criteria** (≤500 chars)

---

## Architecture

### Frontend — Chrome Extension (Manifest V3)
- **Popup UI** (`popup.html` / `popup.js` / `popup.css`)
  - Content textarea — user pastes any relevant context
  - Remarks textarea — optional additional context to influence generation
  - Generate button → POSTs `{ content, remarks }` to `http://localhost:8000/generate-usecases`
  - Renders 5 use case cards (clickable)
  - On click: sends selected use case + its detail fields to the content script for injection

- **Content Script** (`content.js`)
  - Listens for messages from popup
  - Injects title, objective, capabilities, and impact into target fields on the active page
  - Field selectors are sourced from `field_selectors.js` (constants file — see below)

- **Field Selectors Constants** (`field_selectors.js`)
  - Single file listing all CSS selectors / element IDs for target fields on the Adobe website
  - Easy to update when the website changes without touching logic

### Backend — Python + FastAPI (localhost:8000)

- **Endpoint**: `POST /generate-usecases`
  - Request body: `{ "content": str, "remarks": str }`
  - Response: JSON array of 5 use case objects:
    ```json
    [
      {
        "title": "...",           // ≤50 chars
        "objective": "...",       // ≤200 chars
        "capabilities": "...",    // ≤500 chars
        "impact": "..."           // ≤500 chars
      },
      ...
    ]
    ```

- **LangChain agent** (Claude API)
  - Reads content + remarks
  - Generates all 5 use cases with all 4 fields in a single pass
  - Enforces character limits per field in the prompt

> **Note**: PPTX/PDF generation code (`tools/slide_creator.py`, `tools/pdf_generator.py`) is retained but not active. Do not delete it.

---

## Field Injection Targets (test.html mirrors real Adobe form)

| Field | Selector (in `field_selectors.js`) |
|---|---|
| Use Case Title/Shorthand | `#uc-title-1` |
| Radio — Yes Include | `input[name="add_uc_1"][value="yes_include"]` |
| Use Case Objective | `#uc-objective-1` |
| Adobe Capabilities | `#uc-capabilities-1` |
| Measured Impact | `#uc-impact-1` |

> IDs are added to `test.html` for local testing. The constants file maps logical field names to their selectors so they can be updated without touching injection logic.

---

## Behaviour Rules
- Always generate exactly 5 use cases
- Titles must be ≤50 chars and written in customer language (no internal jargon)
- Selecting a use case triggers generation + injection immediately — no second button press
- Radio is always set to "Yes - Include in Artifact Generation" on inject
- Remarks influence tone and relevance of output but are not shown as output themselves
- No authentication required (localhost only)

---

## Tech Stack
| Layer      | Technology                        |
|------------|-----------------------------------|
| Extension  | HTML / CSS / JS (Manifest V3)     |
| Backend    | Python, FastAPI                   |
| Agent      | LangChain + Claude API            |
| LLM        | Claude (via Anthropic SDK)        |
| Slides     | `python-pptx` (retained, inactive)|
| PDF        | `reportlab` / `fpdf2` (retained, inactive) |

---

## Project Structure
```
ppt_plugin/
├── CLAUDE.md
├── test.html                  # Local dummy of the Adobe form for testing
├── extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.js
│   ├── popup.css
│   ├── content.js             # Injects values into active page fields
│   └── field_selectors.js     # Constants: CSS selectors for all target fields
└── backend/
    ├── main.py                # FastAPI app + /generate-usecases endpoint
    ├── agent.py               # LangChain agent — generates 5 use cases
    ├── tools/
    │   ├── slide_creator.py   # Retained, not active
    │   └── pdf_generator.py   # Retained, not active
    └── requirements.txt
```

---

## Key Decisions
- All 4 fields (title + 3 detail fields) are generated in a **single backend call** per "Generate" click — no lazy loading per use case
- Field selectors live in a dedicated constants file so the website DOM can change without touching injection logic
- Selecting a use case is the only trigger needed — no separate "Fill" button
- `test.html` adds IDs to the form fields to enable local testing without the real Adobe site
