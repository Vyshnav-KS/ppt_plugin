"""
Generation pipeline
-------------------
Uses structured output (not tool calling) to reliably extract a typed
GenerationPlan from the LLM, then calls the correct generator directly.

Avoids "Failed to call a function" errors that occur when the model
produces a malformed tool-call payload.
"""

import os
import sys
from typing import Literal

from dotenv import load_dotenv

load_dotenv()

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

from tools.pdf_generator import create_pdf
from tools.slide_creator import create_pptx


# ── output schema ─────────────────────────────────────────────────────────────

class Slide(BaseModel):
    title: str = Field(description="Short heading for the slide")
    bullets: list[str] = Field(description="3-5 concise bullet points")

class GenerationPlan(BaseModel):
    format: Literal["pptx", "pdf"] = Field(
        description=(
            "Output format. Use 'pdf' ONLY if the user explicitly mentions 'pdf'. "
            "Use 'pptx' in all other cases."
        )
    )
    theme: str = Field(
        default="default",
        description=(
            "Colour theme extracted from the constraint. "
            "Supported values: yellow, red, green, blue, purple, orange, white, default. "
            "Use 'default' if no colour is mentioned."
        ),
    )
    slides: list[Slide] = Field(
        description=(
            "Structured slide content. ALWAYS produce exactly 1 slide unless the user "
            "explicitly states a number (e.g. '2 slides', '3 pages'). Never infer."
        )
    )


# ── prompt ────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a presentation generation assistant.

Given content and a constraint, produce a GenerationPlan:

- format : "pptx" by default. Switch to "pdf" ONLY if the user explicitly says "pdf".
- theme  : extract a colour word from the constraint (yellow/red/green/blue/purple/orange/white).
           Use "default" if no colour is mentioned.
- slides : ALWAYS exactly 1 slide unless the user explicitly states a number.
           Each slide has a short title and 3-5 bullet points.
           Summarize the content aggressively to fit the slide budget."""


def _build_chain():
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.environ["GROQ_API_KEY"],
    )
    structured_llm = llm.with_structured_output(GenerationPlan)

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Content:\n{content}\n\nConstraint:\n{constraint}"),
    ])

    # prompt is passed to llm here 
    return prompt | structured_llm


# ── public entry point ────────────────────────────────────────────────────────

def run_agent(content: str, constraint: str) -> str:
    """
    Returns the path to the generated .pptx or .pdf file.
    """
    chain = _build_chain()
    plan: GenerationPlan = chain.invoke({"content": content, "constraint": constraint})

    # model_dump -> converting pydantic obj to dict
    slides_dicts = [s.model_dump() for s in plan.slides]

    if plan.format == "pdf":
        return create_pdf(slides_dicts, theme=plan.theme)
    return create_pptx(slides_dicts, theme=plan.theme)


# ── quick standalone test ─────────────────────────────────────────────────────

if __name__ == "__main__":
    if "GROQ_API_KEY" not in os.environ:
        print("ERROR: set GROQ_API_KEY before running.")
        sys.exit(1)

    tests = [
        ("1 slide, yellow theme", {
            "content": (
                "Artificial intelligence is transforming industries worldwide. "
                "In healthcare, AI models can detect diseases earlier than human doctors. "
                "In finance, algorithms execute trades in microseconds."
            ),
            "constraint": "yellow theme",
        }),
        ("pdf, 2 slides, red theme", {
            "content": "Climate change is driven by greenhouse gas emissions from industry and transport.",
            "constraint": "red pdf, 2 slides",
        }),
        ("1 slide, default theme", {
            "content": "Python is a high-level programming language known for readability.",
            "constraint": "professional",
        }),
        ("Chinese mountain cat, red pdf", {
            "content": (
                "The Chinese mountain cat (Felis bieti), also known as Chinese desert cat "
                "and Chinese steppe cat, is a small wild Felis species with sand-coloured fur, "
                "faint dark stripes on the face and legs and black tipped ears. It is endemic "
                "to the Tibetan Plateau of western China, where it lives in grassland above "
                "elevations of 2,500 m (8,200 ft). It has been listed as vulnerable on the "
                "IUCN Red List since 2002."
            ),
            "constraint": "red pdf",
        }),
    ]

    for label, kwargs in tests:
        print(f"\n=== {label} ===")
        path = run_agent(**kwargs)
        print(f"Output: {path}")
