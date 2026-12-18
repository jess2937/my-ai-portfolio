"""End-to-end Streamlit AppTest smoke test for app.py."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_tc18_streamlit_app_end_to_end_smoke() -> None:
    """TC-18: App boots cleanly, loads sample CSV, recalculates buffer, and navigates all sections."""
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception
    assert at.session_state["analysis"] is not None
    assert at.session_state["analysis"].kpis.total_skus == 75

    # Navigate across all sidebar sections
    nav_radio = at.sidebar.radio[0]
    for page_name in [
        "Inventory",
        "Reorder Analysis",
        "AI Purchase Requests",
        "Reports & Downloads",
        "About Project",
        "Dashboard",
    ]:
        nav_radio.set_value(page_name).run()
        assert not at.exception, f"Exception on page {page_name}: {at.exception}"

    # Verify AI Purchase Requests buttons work gracefully (fallback when no key is set)
    nav_radio.set_value("AI Purchase Requests").run()
    summary_btn = [b for b in at.button if "Priority Summary" in b.label][0]
    summary_btn.click().run()
    assert not at.exception
    assert at.session_state["ai_summary_result"] is not None

    email_btn = [b for b in at.button if "Supplier Purchase Emails" in b.label][0]
    email_btn.click().run()
    assert not at.exception
    assert len(at.session_state["supplier_email_drafts"]) == 6
