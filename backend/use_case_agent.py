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
from pydantic import BaseModel, Field

import settings


# ── output schema ─────────────────────────────────────────────────────────────

class UseCase(BaseModel):
    title: str = Field(
        description=(
            f"Use case title in customer language. "
            f"Must be ≤{settings.TITLE_MAX_CHARS} characters. No internal jargon."
        )
    )
    objective: str = Field(
        description=(
            f"Why this use case matters to the customer. "
            f"Must be ≤{settings.OBJECTIVE_MAX_CHARS} characters."
        )
    )
    capabilities: str = Field(
        description=(
            f"Relevant Adobe capabilities that address this use case. "
            f"Must be ≤{settings.CAPABILITIES_MAX_CHARS} characters."
        )
    )
    impact: str = Field(
        description=(
            f"Measured impact or success criteria — how the customer knows it worked. "
            f"Must be ≤{settings.IMPACT_MAX_CHARS} characters."
        )
    )


class UseCaseList(BaseModel):
    use_cases: list[UseCase] = Field(
        description=f"Exactly {settings.NUM_USE_CASES} use cases. No more, no less."
    )


# ── LLM factory ───────────────────────────────────────────────────────────────

def _build_llm():
    provider = settings.LLM_PROVIDER.lower()
    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=settings.GROQ_MODEL,
            api_key=os.environ["GROQ_API_KEY"],
        )
    elif provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=os.environ["OPENAI_API_KEY"],
        )
    else:
        raise ValueError(
            f"Unknown LLM_PROVIDER '{settings.LLM_PROVIDER}'. "
            "Valid options: 'groq', 'openai'"
        )


def _build_chain():
    llm = _build_llm()
    structured_llm = llm.with_structured_output(UseCaseList)

    system_prompt = settings.SYSTEM_PROMPT.format(
        num_use_cases=settings.NUM_USE_CASES,
        title_max=settings.TITLE_MAX_CHARS,
        objective_max=settings.OBJECTIVE_MAX_CHARS,
        capabilities_max=settings.CAPABILITIES_MAX_CHARS,
        impact_max=settings.IMPACT_MAX_CHARS,
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "Content:\n{content}\n\nRemarks:\n{remarks}"),
    ])

    return prompt | structured_llm


# ── public entry point ────────────────────────────────────────────────────────

def generate_use_cases(content: str, remarks: str = "") -> list[dict]:
    """
    Returns a list of dicts, each with keys: title, objective, capabilities, impact
    """
    chain = _build_chain()
    result: UseCaseList = chain.invoke({
        "content": content,
        "remarks": remarks or "None",
    })

    trimmed = []
    for uc in result.use_cases:
        trimmed.append({
            "title":        uc.title[:settings.TITLE_MAX_CHARS],
            "objective":    uc.objective[:settings.OBJECTIVE_MAX_CHARS],
            "capabilities": uc.capabilities[:settings.CAPABILITIES_MAX_CHARS],
            "impact":       uc.impact[:settings.IMPACT_MAX_CHARS],
        })

    return trimmed[:settings.NUM_USE_CASES]


# ── quick standalone test ─────────────────────────────────────────────────────

if __name__ == "__main__":
    provider = settings.LLM_PROVIDER.lower()
    key_var  = "GROQ_API_KEY" if provider == "groq" else "OPENAI_API_KEY"

    if key_var not in os.environ:
        print(f"ERROR: set {key_var} before running.")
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

    print(f"Provider : {settings.LLM_PROVIDER}")
    print(f"Model    : {settings.GROQ_MODEL if provider == 'groq' else settings.OPENAI_MODEL}")
    print("Generating use cases...\n")

    use_cases = generate_use_cases(sample_content, sample_remarks)

    for i, uc in enumerate(use_cases, 1):
        print(f"── Use Case {i} ──────────────────────────")
        print(f"  Title        ({len(uc['title']):>3}c): {uc['title']}")
        print(f"  Objective    ({len(uc['objective']):>3}c): {uc['objective']}")
        print(f"  Capabilities ({len(uc['capabilities']):>3}c): {uc['capabilities']}")
        print(f"  Impact       ({len(uc['impact']):>3}c): {uc['impact']}")
        print()
