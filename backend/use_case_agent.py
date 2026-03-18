"""
Use Case generation pipeline
-----------------------------
Given content + optional remarks, produces exactly 5 use cases
using structured output so the response is always well-typed.

Each use case has:
  - title        : ≤50 chars, written in customer language
  - objective    : ≤200 chars  (Why?)
  - capabilities : ≤500 chars  (Adobe Capabilities)
  - impact       : ≤500 chars  (Measured Impact / Success Criteria)
"""

import os
import sys

from dotenv import load_dotenv

load_dotenv()

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field


# ── output schema ─────────────────────────────────────────────────────────────

class UseCase(BaseModel):
    title: str = Field(
        description=(
            "Use case title in customer language. "
            "Must be ≤50 characters. No internal jargon."
        )
    )
    objective: str = Field(
        description=(
            "Why this use case matters to the customer. "
            "Must be ≤200 characters."
        )
    )
    capabilities: str = Field(
        description=(
            "Relevant Adobe capabilities that address this use case. "
            "Must be ≤500 characters."
        )
    )
    impact: str = Field(
        description=(
            "Measured impact or success criteria — how the customer knows it worked. "
            "Must be ≤500 characters."
        )
    )


class UseCaseList(BaseModel):
    use_cases: list[UseCase] = Field(
        description="Exactly 5 use cases. No more, no less."
    )


# ── prompt ────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an Adobe pre-sales consultant helping identify customer use cases.

Given content (e.g. a customer challenge, meeting notes, or webpage text) and optional remarks,
generate EXACTLY 5 use cases.

Rules:
- title        : ≤50 chars, plain customer language, no Adobe jargon
- objective    : ≤200 chars, answers "Why?" from the customer's perspective
- capabilities : ≤500 chars, specific Adobe product capabilities that help
- impact       : ≤500 chars, measurable outcomes or success criteria

Use the remarks to adjust tone, focus, or emphasis — they are additional context, not a theme.
If remarks are empty, derive everything from the content alone."""


def _build_chain():
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.environ["GROQ_API_KEY"],
    )
    structured_llm = llm.with_structured_output(UseCaseList)

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Content:\n{content}\n\nRemarks:\n{remarks}"),
    ])

    return prompt | structured_llm


# ── public entry point ────────────────────────────────────────────────────────

def generate_use_cases(content: str, remarks: str = "") -> list[dict]:
    """
    Returns a list of 5 dicts, each with keys:
    title, objective, capabilities, impact
    """
    chain = _build_chain()
    result: UseCaseList = chain.invoke({
        "content": content,
        "remarks": remarks or "None",
    })

    # Enforce character limits as a safety net after LLM generation
    trimmed = []
    for uc in result.use_cases:
        trimmed.append({
            "title":        uc.title[:50],
            "objective":    uc.objective[:200],
            "capabilities": uc.capabilities[:500],
            "impact":       uc.impact[:500],
        })

    return trimmed[:5]  # guarantee exactly 5


# ── quick standalone test ─────────────────────────────────────────────────────

if __name__ == "__main__":
    if "GROQ_API_KEY" not in os.environ:
        print("ERROR: set GROQ_API_KEY before running.")
        sys.exit(1)

    sample_content = (
        "A team at Fidelity did not register to attend the New Email Editor webinar "
        "we scheduled back in December and would like to learn more about it. "
        "To provide this recording my understanding is an accelerator is needed. "
        "As well it looks like the recording expired for users who registered as another "
        "team at Fidelity who attended and was able to see the recording couple of weeks "
        "ago are not able to now. Customer Objectives: Optimise marketing effectiveness "
        "and customer engagement."
    )
    sample_remarks = "Focus on email marketing and content personalisation"

    print("Generating use cases...\n")
    use_cases = generate_use_cases(sample_content, sample_remarks)

    for i, uc in enumerate(use_cases, 1):
        print(f"── Use Case {i} ──────────────────────────")
        print(f"  Title        ({len(uc['title']):>3}c): {uc['title']}")
        print(f"  Objective    ({len(uc['objective']):>3}c): {uc['objective']}")
        print(f"  Capabilities ({len(uc['capabilities']):>3}c): {uc['capabilities']}")
        print(f"  Impact       ({len(uc['impact']):>3}c): {uc['impact']}")
        print()
