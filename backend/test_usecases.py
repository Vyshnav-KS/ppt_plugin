"""
Automated tests for the use case generation pipeline.

Unit tests  — test the agent directly (no HTTP server needed).
HTTP tests  — test via the FastAPI endpoint (requires: uvicorn main:app running on :8000).

Run unit tests only:
    pytest test_usecases.py -k "unit" -v

Run all tests (server must be running):
    pytest test_usecases.py -v
"""

import os
import sys

import pytest
import requests

# ── shared fixture content ────────────────────────────────────────────────────

SAMPLE_CONTENT = (
    "A team at Fidelity did not register to attend the New Email Editor webinar "
    "we scheduled back in December and would like to learn more about it. "
    "To provide this recording my understanding is an accelerator is needed. "
    "Customer Objectives: Optimise marketing effectiveness and customer engagement."
)

SAMPLE_REMARKS = "Focus on email marketing and personalisation"


# ═════════════════════════════════════════════════════════════════════════════
# UNIT TESTS — agent called directly
# ═════════════════════════════════════════════════════════════════════════════

class TestUseCaseAgentUnit:
    """Tests that call generate_use_cases() directly, no HTTP involved."""

    @pytest.fixture(autouse=True)
    def require_groq_key(self):
        if "GROQ_API_KEY" not in os.environ:
            pytest.skip("GROQ_API_KEY not set — skipping live LLM tests")

    @pytest.fixture(scope="class")
    def use_cases(self):
        sys.path.insert(0, os.path.dirname(__file__))
        from use_case_agent import generate_use_cases
        return generate_use_cases(SAMPLE_CONTENT, SAMPLE_REMARKS)

    def test_returns_exactly_5(self, use_cases):
        assert len(use_cases) == 5, f"Expected 5 use cases, got {len(use_cases)}"

    def test_all_have_required_keys(self, use_cases):
        required = {"title", "objective", "capabilities", "impact"}
        for i, uc in enumerate(use_cases):
            missing = required - uc.keys()
            assert not missing, f"Use case {i} missing keys: {missing}"

    def test_title_max_50_chars(self, use_cases):
        for i, uc in enumerate(use_cases):
            assert len(uc["title"]) <= 50, (
                f"Use case {i} title too long ({len(uc['title'])} chars): {uc['title']!r}"
            )

    def test_objective_max_200_chars(self, use_cases):
        for i, uc in enumerate(use_cases):
            assert len(uc["objective"]) <= 200, (
                f"Use case {i} objective too long ({len(uc['objective'])} chars)"
            )

    def test_capabilities_max_500_chars(self, use_cases):
        for i, uc in enumerate(use_cases):
            assert len(uc["capabilities"]) <= 500, (
                f"Use case {i} capabilities too long ({len(uc['capabilities'])} chars)"
            )

    def test_impact_max_500_chars(self, use_cases):
        for i, uc in enumerate(use_cases):
            assert len(uc["impact"]) <= 500, (
                f"Use case {i} impact too long ({len(uc['impact'])} chars)"
            )

    def test_titles_are_non_empty(self, use_cases):
        for i, uc in enumerate(use_cases):
            assert uc["title"].strip(), f"Use case {i} has empty title"

    def test_works_without_remarks(self):
        sys.path.insert(0, os.path.dirname(__file__))
        from use_case_agent import generate_use_cases
        result = generate_use_cases(SAMPLE_CONTENT, "")
        assert len(result) == 5


# ═════════════════════════════════════════════════════════════════════════════
# HTTP INTEGRATION TESTS — requires the FastAPI server running on :8000
# ═════════════════════════════════════════════════════════════════════════════

BASE_URL = os.environ.get("TEST_BASE_URL", "http://localhost:8000")


def server_is_up():
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=2)
        return r.status_code == 200
    except Exception:
        return False


@pytest.mark.skipif(not server_is_up(), reason="FastAPI server not running on :8000")
class TestUseCaseEndpointHTTP:

    def test_health_endpoint(self):
        r = requests.get(f"{BASE_URL}/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

    def test_generate_usecases_returns_200(self):
        r = requests.post(
            f"{BASE_URL}/generate-usecases",
            json={"content": SAMPLE_CONTENT, "remarks": SAMPLE_REMARKS},
            timeout=30,
        )
        assert r.status_code == 200

    def test_response_has_use_cases_key(self):
        r = requests.post(
            f"{BASE_URL}/generate-usecases",
            json={"content": SAMPLE_CONTENT, "remarks": SAMPLE_REMARKS},
            timeout=30,
        )
        body = r.json()
        assert "use_cases" in body, f"Response missing 'use_cases' key: {body}"

    def test_response_has_5_use_cases(self):
        r = requests.post(
            f"{BASE_URL}/generate-usecases",
            json={"content": SAMPLE_CONTENT, "remarks": SAMPLE_REMARKS},
            timeout=30,
        )
        uc = r.json()["use_cases"]
        assert len(uc) == 5, f"Expected 5, got {len(uc)}"

    def test_empty_content_returns_error(self):
        r = requests.post(
            f"{BASE_URL}/generate-usecases",
            json={"content": "", "remarks": ""},
            timeout=30,
        )
        # FastAPI validates that content is non-empty string — should fail gracefully
        # Either 422 (validation) or 500 (agent error) is acceptable
        assert r.status_code in (422, 500)

    def test_missing_remarks_is_optional(self):
        r = requests.post(
            f"{BASE_URL}/generate-usecases",
            json={"content": SAMPLE_CONTENT},
            timeout=30,
        )
        assert r.status_code == 200
        assert len(r.json()["use_cases"]) == 5
