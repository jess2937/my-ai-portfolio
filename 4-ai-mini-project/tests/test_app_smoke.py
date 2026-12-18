"""End-to-end Streamlit AppTest smoke test for app.py."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_tc18_streamlit_app_end_to_end_smoke() -> None:
    """TC-18: App boots cleanly, loads sample CSV, recalculates buffer, and generates fallback drafts."""
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception
    assert len(at.tabs) == 5

    # Load sample CSV
    at.sidebar.button(key="btn_load_sample_csv").click().run()
    assert not at.exception
    assert at.session_state["analysis"] is not None
    assert at.session_state["analysis"].kpis.total_skus == 75

    # Adjust safety buffer slider and verify recalculation updates units
    at.sidebar.slider(key="slider_safety_buffer").set_value(9).run()
    assert not at.exception
    assert at.session_state["analysis"].kpis.safety_stock_days == 9
    assert at.session_state["analysis"].kpis.total_reorder_units > 1848

    # Generate emails + summary via main action button (falls back gracefully when no key)
    at.button(key="btn_generate_ai_all").click().run()
    assert not at.exception
    assert at.session_state["ai_summary_result"] is not None
    assert len(at.session_state["supplier_email_drafts"]) == 6
