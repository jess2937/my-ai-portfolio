"""Streamlit AppTest UI, sidebar, and CSS/HTML verification suite."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

from components.styling import (
    SVG_ICONS,
    get_badge_markup,
    get_css_markup,
    get_empty_state_markup,
    get_hero_markup,
    get_kpi_tile_markup,
    html,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
APP_PATH = str(ROOT_DIR / "app.py")
STYLING_PATH = ROOT_DIR / "components" / "styling.py"


def test_ui_loads_with_no_key_no_data_and_sidebar_widgets(monkeypatch) -> None:
    """App loads cleanly with no key/data and exposes required sidebar widgets."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception
    assert at.session_state["analysis"] is None
    assert at.session_state["dataset_name"] is None
    assert len(at.tabs) == 5
    assert len(at.get("popover")) == 0

    # Sidebar widgets exist
    assert at.sidebar.button(key="btn_load_sample_csv") is not None
    assert at.sidebar.button(key="btn_reset_app") is not None
    slider = at.sidebar.slider(key="slider_safety_buffer")
    assert slider.value == 7


def test_ui_load_sample_template_emails_and_reset(monkeypatch) -> None:
    """Load sample CSV populates KPIs, Use template emails creates 6 drafts, and Reset clears state."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception

    # Click Load sample CSV in sidebar
    at.sidebar.button(key="btn_load_sample_csv").click().run()
    assert not at.exception
    analysis = at.session_state["analysis"]
    assert analysis is not None
    assert analysis.kpis is not None
    assert analysis.kpis.total_skus == 75
    assert analysis.kpis.products_requiring_reorder == 30

    md_text = "\n".join(m.value for m in at.markdown)
    assert "75" in md_text
    assert "30" in md_text
    assert "₹11,45,564.00" in md_text

    # Click Use template emails instead
    at.button(key="btn_use_template_emails").click().run()
    assert not at.exception
    drafts = at.session_state["supplier_email_drafts"]
    assert len(drafts) == len(analysis.supplier_groups) == 6
    assert at.session_state["ai_summary_result"] is not None

    # Click Reset app in sidebar
    at.sidebar.button(key="btn_reset_app").click().run()
    assert not at.exception
    assert at.session_state["analysis"] is None
    assert at.session_state["dataset_name"] is None
    assert at.session_state["supplier_email_drafts"] == {}
    assert at.session_state["ai_summary_result"] is None


def test_custom_html_has_no_4space_indents_or_blank_lines() -> None:
    """No custom HTML/CSS line starts with >=4 spaces or is blank."""
    samples = [
        get_css_markup(),
        get_hero_markup(
            "Inventory Reorder Advisor",
            "Subtitle",
            [("Dataset: Loaded", "#10B981")],
        ),
        get_kpi_tile_markup(
            "Total SKUs",
            "75",
            "75 valid",
            SVG_ICONS["box"],
            "linear-gradient(135deg, #3B82F6, #6366F1)",
        ),
        get_badge_markup("AI Generated", "blue"),
        get_empty_state_markup(SVG_ICONS["box"], "Empty", "Upload a CSV"),
        html("   <div>\n\n      <span>Test</span>\n   </div>  "),
    ]
    for snippet in samples:
        for line in snippet.splitlines():
            assert line.strip() != "", "Blank line found in HTML snippet"
            assert not line.startswith("    "), f"4+ leading spaces found: {line!r}"


def test_css_and_app_guardrails() -> None:
    """No st.popover in app.py, no negative z-index, and stHeader never hidden."""
    app_src = Path(APP_PATH).read_text(encoding="utf-8")
    assert "st.popover" not in app_src

    styling_src = STYLING_PATH.read_text(encoding="utf-8")
    assert "z-index: -" not in styling_src
    assert "z-index:-" not in styling_src

    css = get_css_markup()
    header_idx = css.find('[data-testid="stHeader"]')
    assert header_idx != -1
    header_rule = css[header_idx : css.find("}", header_idx) + 1].replace(" ", "").lower()
    assert "display:none" not in header_rule
    assert "visibility:hidden" not in header_rule
    assert "stExpandSidebarButton" in css
