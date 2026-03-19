# ── LLM Provider ──────────────────────────────────────────────────────────────
# Options: "groq" | "openai"
LLM_PROVIDER = "groq"

# ── Model names (used based on LLM_PROVIDER) ──────────────────────────────────
GROQ_MODEL   = "llama-3.3-70b-versatile"
OPENAI_MODEL = "gpt-4o-mini"

# ── Number of use cases to generate ──────────────────────────────────────────
NUM_USE_CASES = 5

# ── Character limits ──────────────────────────────────────────────────────────
TITLE_MAX_CHARS        = 50
OBJECTIVE_MAX_CHARS    = 200
CAPABILITIES_MAX_CHARS = 500
IMPACT_MAX_CHARS       = 500

# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are an Adobe pre-sales consultant helping identify customer use cases.

Given content (e.g. a customer challenge, meeting notes, or webpage text) and optional remarks,
generate EXACTLY {num_use_cases} use cases.

Rules:
- title        : ≤{title_max} chars, plain customer language, no Adobe jargon
- objective    : ≤{objective_max} chars, answers "Why?" from the customer's perspective
- capabilities : ≤{capabilities_max} chars, specific Adobe product capabilities that help
- impact       : ≤{impact_max} chars, measurable outcomes or success criteria

Use the remarks to adjust tone, focus, or emphasis — they are additional context, not a theme.
If remarks are empty, derive everything from the content alone."""
