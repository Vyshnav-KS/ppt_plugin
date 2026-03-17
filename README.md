# Slide Generator — Chrome Extension

A Chrome extension that turns any webpage (or manual text input) into a `.pptx` or `.pdf` file using an AI agent running locally.

## How it works

1. Open the extension on any webpage — it auto-extracts the page text
2. Optionally edit the content and add a constraint (e.g. "3 slides", "make it a PDF")
3. Click **Generate** — the backend runs an LangChain agent that picks the right tool and builds the file
4. The file downloads automatically

## Stack

| Layer     | Technology                     |
|-----------|--------------------------------|
| Extension | HTML / CSS / JS (Manifest V3)  |
| Backend   | Python, FastAPI                |
| Agent     | LangChain + Groq API         |
| Slides    | `python-pptx`                  |
| PDF       | `fpdf2`                        |

## Project structure

```
ppt_plugin/
├── extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.js
│   ├── popup.css
│   └── content.js
└── backend/
    ├── main.py           # FastAPI app — POST /generate
    ├── agent.py          # LangChain agent
    ├── tools/
    │   ├── slide_creator.py
    │   └── pdf_generator.py
    └── requirements.txt
```

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `backend/.env`:

```
GROQ_API_KEY=your_key_here
```

Start the server:

```bash
uvicorn main:app --reload
```

The API runs at `http://localhost:8000`.

### Chrome Extension

1. Go to `chrome://extensions`
2. Enable **Developer mode**
3. Click **Load unpacked** and select the `extension/` folder

## Usage

- Default output: `.pptx`, 1 slide
- Specify slide count in the constraint: `"3 slides"`
- Request a PDF: include `"pdf"` anywhere in the constraint

## API

```
POST http://localhost:8000/generate
Content-Type: application/json

{
  "content": "text to summarize",
  "constraint": "2 slides about key points"
}
```

Returns a binary file (`.pptx` or `.pdf`).
