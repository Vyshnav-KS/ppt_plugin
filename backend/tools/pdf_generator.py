"""
PDF Generator tool
------------------
Input:  list of slide dicts  →  [{"title": str, "bullets": [str, ...]}, ...]
        optional theme string (e.g. "yellow", "red", "green")
Output: path to a temporary .pdf file
"""

import tempfile
from typing import Any

from fpdf import FPDF


# ── colour palettes (mirrors slide_creator) ───────────────────────────────────

PALETTES: dict[str, dict[str, tuple]] = {
    "default": {
        "bg":     (0x1E, 0x1E, 0x2E),
        "title":  (0xCB, 0xD3, 0xFF),
        "accent": (0x89, 0xB4, 0xFA),
        "bullet": (0xCD, 0xD6, 0xF4),
    },
    "yellow": {
        "bg":     (0x1C, 0x1A, 0x00),
        "title":  (0xFF, 0xE1, 0x35),
        "accent": (0xFF, 0xC1, 0x07),
        "bullet": (0xFF, 0xF1, 0x76),
    },
    "red": {
        "bg":     (0x1A, 0x00, 0x00),
        "title":  (0xFF, 0x6B, 0x6B),
        "accent": (0xFF, 0x17, 0x44),
        "bullet": (0xFF, 0xCD, 0xD2),
    },
    "green": {
        "bg":     (0x00, 0x1A, 0x0A),
        "title":  (0x69, 0xFF, 0x47),
        "accent": (0x00, 0xC8, 0x53),
        "bullet": (0xB9, 0xF6, 0xCA),
    },
    "purple": {
        "bg":     (0x1A, 0x00, 0x30),
        "title":  (0xCE, 0x93, 0xD8),
        "accent": (0xAB, 0x47, 0xBC),
        "bullet": (0xE1, 0xBE, 0xE7),
    },
    "orange": {
        "bg":     (0x1A, 0x0D, 0x00),
        "title":  (0xFF, 0x98, 0x00),
        "accent": (0xFF, 0x6D, 0x00),
        "bullet": (0xFF, 0xE0, 0xB2),
    },
    "blue": {
        "bg":     (0x00, 0x11, 0x1A),
        "title":  (0x40, 0xC4, 0xFF),
        "accent": (0x00, 0x91, 0xEA),
        "bullet": (0xB3, 0xE5, 0xFC),
    },
    "white": {
        "bg":     (0xFF, 0xFF, 0xFF),
        "title":  (0x21, 0x21, 0x21),
        "accent": (0x15, 0x65, 0xC0),
        "bullet": (0x42, 0x42, 0x42),
    },
}


def _resolve_palette(theme: str) -> dict[str, tuple]:
    key = theme.lower().strip() if theme else "default"
    for name in PALETTES:
        if name in key:
            return PALETTES[name]
    return PALETTES["default"]


FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD    = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


class SlidePDF(FPDF):
    def __init__(self, palette: dict, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.palette = palette
        self.add_font("DejaVu", "",  FONT_REGULAR)
        self.add_font("DejaVu", "B", FONT_BOLD)

    def _draw_page(self, title: str, bullets: list[str]) -> None:
        p = self.palette
        self.add_page()

        # background
        self.set_fill_color(*p["bg"])
        self.rect(0, 0, self.w, self.h, "F")

        # title
        self.set_xy(15, 12)
        self.set_font("DejaVu", "B", 28)
        self.set_text_color(*p["title"])
        self.multi_cell(self.w - 30, 10, title, align="L")

        # accent line
        line_y = self.get_y() + 3
        self.set_draw_color(*p["accent"])
        self.set_line_width(0.8)
        self.line(15, line_y, self.w - 15, line_y)

        # bullets
        self.set_font("DejaVu", "", 14)
        self.set_text_color(*p["bullet"])
        cursor_y = line_y + 8

        for bullet in bullets:
            self.set_xy(15, cursor_y)
            self.multi_cell(self.w - 30, 8, f"\u2022  {bullet}", align="L")
            cursor_y = self.get_y() + 3


def create_pdf(slides_data: list[dict[str, Any]], theme: str = "default") -> str:
    """
    Build a .pdf from structured slide data and return the temp file path.

    Args:
        slides_data: list of {"title": str, "bullets": [str, ...]}
        theme: colour theme name (e.g. "yellow", "red", "green"); defaults to dark blue
    """
    palette = _resolve_palette(theme)
    pdf = SlidePDF(palette=palette, orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.set_margins(0, 0, 0)

    for slide_data in slides_data:
        pdf._draw_page(
            title=slide_data.get("title", ""),
            bullets=slide_data.get("bullets", []),
        )

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(tmp.name)
    tmp.close()
    return tmp.name


# ── quick standalone test ─────────────────────────────────────────────────────
if __name__ == "__main__":
    sample = [
        {
            "title": "AI in Healthcare",
            "bullets": [
                "Improves diagnostic accuracy by 40%",
                "Reduces administrative overhead",
                "Enables personalised treatment plans",
            ],
        }
    ]
    for t in ["default", "yellow", "red", "green"]:
        path = create_pdf(sample, theme=t)
        print(f"{t:10s} → {path}")
