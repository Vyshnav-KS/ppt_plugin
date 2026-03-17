"""
Slide Creator tool
------------------
Input:  list of slide dicts  →  [{"title": str, "bullets": [str, ...]}, ...]
        optional theme string (e.g. "yellow", "red", "green")
Output: path to a temporary .pptx file
"""

import tempfile
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt


# ── colour palettes ───────────────────────────────────────────────────────────

def _rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTES: dict[str, dict[str, str]] = {
    "default": {
        "bg":     "#1E1E2E",
        "title":  "#CBD3FF",
        "accent": "#89B4FA",
        "bullet": "#CDD6F4",
    },
    "yellow": {
        "bg":     "#1C1A00",
        "title":  "#FFE135",
        "accent": "#FFC107",
        "bullet": "#FFF176",
    },
    "red": {
        "bg":     "#1A0000",
        "title":  "#FF6B6B",
        "accent": "#FF1744",
        "bullet": "#FFCDD2",
    },
    "green": {
        "bg":     "#001A0A",
        "title":  "#69FF47",
        "accent": "#00C853",
        "bullet": "#B9F6CA",
    },
    "purple": {
        "bg":     "#1A0030",
        "title":  "#CE93D8",
        "accent": "#AB47BC",
        "bullet": "#E1BEE7",
    },
    "orange": {
        "bg":     "#1A0D00",
        "title":  "#FF9800",
        "accent": "#FF6D00",
        "bullet": "#FFE0B2",
    },
    "blue": {
        "bg":     "#00111A",
        "title":  "#40C4FF",
        "accent": "#0091EA",
        "bullet": "#B3E5FC",
    },
    "white": {
        "bg":     "#FFFFFF",
        "title":  "#212121",
        "accent": "#1565C0",
        "bullet": "#424242",
    },
}

def _resolve_palette(theme: str) -> dict[str, str]:
    """Match the theme string (case-insensitive) to a palette, fallback to default."""
    key = theme.lower().strip() if theme else "default"
    for name in PALETTES:
        if name in key:
            return PALETTES[name]
    return PALETTES["default"]


# ── helpers ───────────────────────────────────────────────────────────────────

def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _style_text(run, color: RGBColor, size_pt: int, bold: bool = False) -> None:
    run.font.color.rgb = color
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.name = "Calibri"


# ── main function ─────────────────────────────────────────────────────────────

def create_pptx(slides_data: list[dict[str, Any]], theme: str = "default") -> str:
    """
    Build a .pptx from structured slide data and return the temp file path.

    Args:
        slides_data: list of {"title": str, "bullets": [str, ...]}
        theme: colour theme name (e.g. "yellow", "red", "green"); defaults to dark blue
    """
    palette = _resolve_palette(theme)
    bg_color     = _rgb(palette["bg"])
    title_color  = _rgb(palette["title"])
    accent_color = _rgb(palette["accent"])
    bullet_color = _rgb(palette["bullet"])

    prs = Presentation()
    prs.slide_width  = Inches(13.33)
    prs.slide_height = Inches(7.5)

    for slide_data in slides_data:
        slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout
        _set_bg(slide, bg_color)

        title_text = slide_data.get("title", "")
        bullets    = slide_data.get("bullets", [])

        # title box
        title_box = slide.shapes.add_textbox(
            Inches(0.6), Inches(0.4), Inches(12.0), Inches(1.1)
        )
        tf = title_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = title_text
        _style_text(run, title_color, 36, bold=True)

        # accent line under title
        line = slide.shapes.add_shape(
            1,  # MSO_SHAPE_TYPE.RECTANGLE
            Inches(0.6), Inches(1.55),
            Inches(12.0), Emu(40000),
        )
        line.fill.solid()
        line.fill.fore_color.rgb = accent_color
        line.line.fill.background()

        # bullets box
        body_box = slide.shapes.add_textbox(
            Inches(0.6), Inches(1.8), Inches(12.0), Inches(5.4)
        )
        tf = body_box.text_frame
        tf.word_wrap = True

        for i, bullet in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_before = Pt(6)
            run = p.add_run()
            run.text = f"•  {bullet}"
            _style_text(run, bullet_color, 20)

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pptx")
    prs.save(tmp.name)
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
        path = create_pptx(sample, theme=t)
        print(f"{t:10s} → {path}")
