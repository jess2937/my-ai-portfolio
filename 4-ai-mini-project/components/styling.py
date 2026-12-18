"""Deep blue glass dashboard theme: navy wallpaper, frosted dark glass, glossy blue accents."""

from __future__ import annotations

import html as html_lib
import textwrap
from typing import TYPE_CHECKING

import pandas as pd
import streamlit as st

if TYPE_CHECKING:
    from core.calculations import InventoryKPIs

IOS_COLORS = {
    "critical": "#F43F5E",
    "high": "#F59E0B",
    "watch": "#EAB308",
    "ok": "#22C55E",
    "nosales": "#94A3B8",
    "error": "#A78BFA",
    "blue": "#3B82F6",
    "text_heading": "#FFFFFF",
    "text_body": "rgba(220, 233, 255, 0.88)",
    "text_secondary": "rgba(170, 200, 240, 0.65)",
}

SVG_ICONS = {
    "box": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg>',
    "alert": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>',
    "truck": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/></svg>',
    "rupee": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h12"/><path d="M6 8h12"/><path d="m6 13 8.5 8"/><path d="M6 13h3"/><path d="M9 13c6.667 0 6.667-10 0-10"/></svg>',
    "shield": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg>',
}


def html(snippet: str) -> str:
    """Normalize custom HTML/CSS into single-level lines with zero leading indentation."""
    dedented = textwrap.dedent(snippet).strip()
    lines = [line.strip() for line in dedented.splitlines() if line.strip()]
    return "\n".join(lines)


def format_inr(amount: float) -> str:
    """Format a numeric amount in Indian Rupee (INR) comma grouping."""
    negative = amount < 0
    val = abs(float(amount))
    integer_part, decimal_part = f"{val:.2f}".split(".")
    if len(integer_part) > 3:
        last_three = integer_part[-3:]
        rest = integer_part[:-3]
        groups: list[str] = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        formatted_int = ",".join(reversed(groups)) + "," + last_three
    else:
        formatted_int = integer_part
    prefix = "-₹" if negative else "₹"
    return f"{prefix}{formatted_int}.{decimal_part}"


def get_css_markup() -> str:
    """Return the deep blue glass stylesheet normalized via html()."""
    return html(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
        font-family: "Inter", -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", sans-serif !important;
        }

        [data-testid="stHeader"] { background: transparent !important; z-index: 999990 !important; }
        [data-testid="stToolbar"] { visibility: hidden !important; }
        [data-testid="stDecoration"], footer, [data-testid="stAppDeployButton"], [data-testid="stMainMenu"] { display: none !important; }

        [data-testid="stExpandSidebarButton"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapseButton"] {
        display: flex !important;
        visibility: visible !important;
        opacity: 1 !important;
        position: fixed !important;
        top: 14px !important;
        left: 14px !important;
        z-index: 999999 !important;
        width: 40px !important;
        height: 40px !important;
        border-radius: 999px !important;
        background: linear-gradient(180deg, rgba(120, 170, 255, 0.35), rgba(30, 64, 140, 0.45)) !important;
        border: 1px solid rgba(150, 190, 255, 0.55) !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.45), 0 6px 18px rgba(0, 20, 80, 0.55) !important;
        }

        [data-testid="stExpandSidebarButton"] svg,
        [data-testid="stSidebarCollapsedControl"] svg,
        [data-testid="collapsedControl"] svg,
        [data-testid="stSidebarCollapseButton"] svg { fill: #FFFFFF !important; color: #FFFFFF !important; }

        @keyframes orbFloatA { 0% { transform: translate(0,0) scale(1); } 50% { transform: translate(40px,28px) scale(1.06); } 100% { transform: translate(0,0) scale(1); } }
        @keyframes orbFloatB { 0% { transform: translate(0,0) scale(1); } 50% { transform: translate(-36px,-26px) scale(1.05); } 100% { transform: translate(0,0) scale(1); } }
        @keyframes iosFadeUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

        /* Deep navy wallpaper with light beam */
        [data-testid="stApp"] {
        background:
        linear-gradient(115deg, transparent 0%, rgba(56, 140, 255, 0.16) 36%, rgba(120, 190, 255, 0.10) 46%, transparent 58%),
        radial-gradient(at 12% 8%, rgba(37, 99, 235, 0.55) 0px, transparent 50%),
        radial-gradient(at 88% 12%, rgba(14, 165, 233, 0.32) 0px, transparent 48%),
        radial-gradient(at 80% 92%, rgba(29, 78, 216, 0.50) 0px, transparent 50%),
        radial-gradient(at 8% 90%, rgba(56, 189, 248, 0.20) 0px, transparent 50%),
        linear-gradient(160deg, #040A1C 0%, #071634 50%, #0A1F4A 100%) !important;
        background-attachment: fixed !important;
        }
        [data-testid="stApp"]::before, [data-testid="stApp"]::after {
        content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none; filter: blur(90px); opacity: 0.5;
        }
        [data-testid="stApp"]::before {
        background: radial-gradient(420px circle at 20% 25%, #2563EB, transparent 70%), radial-gradient(380px circle at 15% 85%, #0EA5E9, transparent 70%);
        animation: orbFloatA 44s ease-in-out infinite;
        }
        [data-testid="stApp"]::after {
        background: radial-gradient(440px circle at 85% 70%, #1D4ED8, transparent 70%);
        animation: orbFloatB 48s ease-in-out infinite;
        }

        [data-testid="stAppViewContainer"], [data-testid="stMain"], .main { background: transparent !important; position: relative; z-index: 1; }
        .block-container { max-width: 1200px !important; margin: 0 auto !important; padding: 58px 32px 36px 32px !important; position: relative; z-index: 1; }
        [data-testid="stVerticalBlock"] { gap: 1.5rem; }

        /* Typography */
        h1, h2, h3, h4, h5, h6 { color: #FFFFFF !important; font-weight: 700 !important; letter-spacing: -0.02em; }
        [data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label { color: #DCE9FF; }
        [data-testid="stMain"] [data-testid="stCaptionContainer"] { color: rgba(170, 200, 240, 0.70) !important; }
        [data-testid="stMain"] strong { color: #FFFFFF; }

        /* Sidebar: darker blue glass */
        section[data-testid="stSidebar"] {
        background-image: linear-gradient(115deg, rgba(120, 170, 255, 0.14) 0%, rgba(120, 170, 255, 0) 36%), linear-gradient(180deg, rgba(8, 22, 54, 0.88) 0%, rgba(6, 16, 42, 0.92) 100%) !important;
        background-color: rgba(6, 16, 42, 0.9) !important;
        backdrop-filter: blur(30px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(30px) saturate(160%) !important;
        border-right: 1px solid rgba(120, 170, 255, 0.28) !important;
        border-radius: 0 28px 28px 0 !important;
        box-shadow: inset -1px 0 0 rgba(150, 190, 255, 0.25), inset 0 1px 0 rgba(150, 190, 255, 0.35), 10px 0 40px rgba(0, 10, 50, 0.55) !important;
        position: relative; z-index: 2;
        }
        section[data-testid="stSidebar"][aria-expanded="true"] { width: 320px !important; min-width: 320px !important; }
        section[data-testid="stSidebar"] > div:first-child { padding: 64px 20px 20px 20px; }
        section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span:not(.ios-badge), section[data-testid="stSidebar"] small { color: #E6F0FF !important; }
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * { color: rgba(170, 200, 240, 0.75) !important; }

        section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(145deg, rgba(90, 140, 255, 0.16) 0%, rgba(30, 64, 140, 0.10) 100%) !important;
        border: 1px solid rgba(120, 170, 255, 0.26) !important;
        border-radius: 18px !important;
        box-shadow: inset 0 1px 0 rgba(170, 205, 255, 0.30), 0 8px 20px rgba(0, 10, 50, 0.35) !important;
        backdrop-filter: none !important; -webkit-backdrop-filter: none !important;
        padding: 16px !important; margin: 0 0 16px 0 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"]::before { display: none; }

        .ios-sidebar-brand { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
        .ios-sidebar-badge {
        width: 38px; height: 38px; border-radius: 12px; background: linear-gradient(135deg, #3B82F6, #1D4ED8);
        display: inline-flex; align-items: center; justify-content: center;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.5), 0 6px 16px rgba(37, 99, 235, 0.5);
        }
        .ios-sidebar-section { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: rgba(150, 190, 255, 0.75); margin: 8px 0 6px 2px; }

        /* Glass cards */
        [data-testid="stVerticalBlockBorderWrapper"] {
        position: relative;
        background: linear-gradient(135deg, rgba(70, 120, 230, 0.22) 0%, rgba(20, 45, 110, 0.20) 50%, rgba(40, 80, 170, 0.18) 100%) !important;
        backdrop-filter: blur(26px) saturate(170%) !important;
        -webkit-backdrop-filter: blur(26px) saturate(170%) !important;
        border: 1px solid rgba(120, 170, 255, 0.30) !important;
        border-radius: 24px !important;
        box-shadow: inset 0 1.5px 1px rgba(190, 220, 255, 0.40), inset 0 -1px 2px rgba(120, 170, 255, 0.12), inset 0 0 28px rgba(60, 120, 255, 0.10), 0 18px 48px rgba(0, 10, 50, 0.45) !important;
        padding: 20px !important; margin: 0 0 1.5rem 0 !important;
        animation: iosFadeUp 400ms ease both;
        }
        [data-testid="stVerticalBlockBorderWrapper"]::before,
        .ios-kpi-tile::after, .ios-hero::after, .ios-empty-card::after {
        content: ""; position: absolute; left: 0; right: 0; top: 0; height: 42%;
        border-radius: 24px 24px 50% 50% / 24px 24px 18% 18%;
        background: linear-gradient(180deg, rgba(190, 220, 255, 0.14) 0%, rgba(190, 220, 255, 0.03) 70%, rgba(190, 220, 255, 0) 100%);
        pointer-events: none;
        }
        .ios-kpi-tile, .ios-hero, .ios-empty-card { position: relative; }

        /* Hero */
        .ios-hero {
        background:
        linear-gradient(135deg, rgba(14, 34, 84, 0.78), rgba(10, 26, 66, 0.68)) padding-box,
        linear-gradient(135deg, rgba(59, 130, 246, 0.85), rgba(14, 165, 233, 0.55), rgba(99, 102, 241, 0.75)) border-box;
        border: 1.5px solid transparent;
        backdrop-filter: blur(26px) saturate(170%); -webkit-backdrop-filter: blur(26px) saturate(170%);
        border-radius: 24px;
        box-shadow: inset 0 1.5px 1px rgba(190, 220, 255, 0.35), inset 0 0 28px rgba(60, 120, 255, 0.12), 0 18px 48px rgba(0, 10, 50, 0.5);
        padding: 24px 26px; margin-bottom: 8px; animation: iosFadeUp 400ms ease both;
        }
        .ios-hero-title {
        font-size: 32px; font-weight: 700; letter-spacing: -0.02em; line-height: 1.15;
        background: linear-gradient(90deg, #FFFFFF 0%, #BFDBFE 55%, #7DD3FC 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0 0 6px 0;
        }
        .ios-hero-subtitle { font-size: 15px; color: rgba(200, 220, 250, 0.82); margin: 0 0 14px 0; }
        .ios-chip-row { display: flex; flex-wrap: wrap; gap: 8px; }
        .ios-chip {
        display: inline-flex; align-items: center; gap: 7px; padding: 6px 12px; border-radius: 999px;
        font-size: 12px; font-weight: 600; background: rgba(60, 110, 220, 0.25);
        border: 1px solid rgba(120, 170, 255, 0.40); color: #EAF2FF;
        box-shadow: inset 0 1px 0 rgba(190, 220, 255, 0.3);
        }
        .ios-chip-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }

        /* Tabs */
        [data-baseweb="tab-list"] {
        background: linear-gradient(180deg, rgba(70, 120, 230, 0.25), rgba(20, 45, 110, 0.25)) !important;
        border: 1px solid rgba(120, 170, 255, 0.30); border-radius: 16px; padding: 4px; gap: 4px;
        box-shadow: inset 0 1px 0 rgba(190, 220, 255, 0.30), 0 8px 24px rgba(0, 10, 50, 0.35);
        backdrop-filter: blur(24px) saturate(170%); -webkit-backdrop-filter: blur(24px) saturate(170%);
        }
        [data-baseweb="tab"] {
        border-radius: 12px !important; padding: 8px 16px !important; color: rgba(190, 215, 255, 0.75) !important;
        font-weight: 600 !important; font-size: 14px !important; background: transparent !important; border: none !important;
        transition: all 160ms ease !important;
        }
        [data-baseweb="tab"] p { color: inherit !important; }
        [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(180deg, #4F8DF7 0%, #2563EB 100%) !important; color: #FFFFFF !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.55), 0 6px 18px rgba(37, 99, 235, 0.55) !important;
        }
        [data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none !important; height: 0 !important; background: transparent !important; }

        /* Buttons */
        .stButton > button, [data-testid="stDownloadButton"] > button {
        border-radius: 14px !important; height: 42px !important; min-height: 42px !important;
        padding: 0 16px !important; font-weight: 600 !important; font-size: 14px !important; transition: all 160ms ease !important;
        }
        button p { color: inherit !important; }
        [data-testid="stBaseButton-primary"], .stButton > button[kind="primary"] {
        background-image: linear-gradient(180deg, rgba(255, 255, 255, 0.40) 0%, rgba(255, 255, 255, 0.06) 48%, rgba(255, 255, 255, 0) 50%), linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%) !important;
        color: #FFFFFF !important; border: 1px solid rgba(160, 200, 255, 0.55) !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.65), inset 0 -2px 4px rgba(10, 30, 120, 0.35), 0 10px 26px rgba(37, 99, 235, 0.50) !important;
        }
        [data-testid="stBaseButton-secondary"], .stButton > button[kind="secondary"], [data-testid="stDownloadButton"] > button {
        background-image: linear-gradient(180deg, rgba(150, 190, 255, 0.28) 0%, rgba(60, 100, 200, 0.14) 100%) !important;
        background-color: rgba(20, 45, 110, 0.35) !important;
        color: #EAF2FF !important; border: 1px solid rgba(120, 170, 255, 0.40) !important;
        box-shadow: inset 0 1px 0 rgba(190, 220, 255, 0.45), 0 6px 16px rgba(0, 10, 50, 0.35) !important;
        }
        .stButton > button:hover, [data-testid="stDownloadButton"] > button:hover { transform: translateY(-1px) !important; filter: brightness(1.12); }
        .stButton > button:active, [data-testid="stDownloadButton"] > button:active { transform: scale(0.97) !important; }
        .stButton > button:disabled, [data-testid="stDownloadButton"] > button:disabled { opacity: 0.40 !important; }

        /* Inputs and menus */
        [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="input"] > div, [data-baseweb="select"] > div, .stTextInput > div > div {
        background: rgba(8, 22, 60, 0.55) !important; background-color: rgba(8, 22, 60, 0.55) !important;
        border: 1px solid rgba(120, 170, 255, 0.30) !important; border-radius: 12px !important;
        box-shadow: inset 0 1px 0 rgba(170, 205, 255, 0.15), inset 0 2px 8px rgba(0, 5, 30, 0.35) !important;
        }
        input, [data-baseweb="select"] *, textarea { color: #EAF2FF !important; -webkit-text-fill-color: #EAF2FF !important; background-color: transparent !important; }
        input::placeholder { color: rgba(170, 200, 240, 0.50) !important; -webkit-text-fill-color: rgba(170, 200, 240, 0.50) !important; }
        [data-baseweb="select"] svg { fill: #EAF2FF !important; }
        [data-baseweb="input"]:focus-within, [data-baseweb="select"]:focus-within > div { border-color: #60A5FA !important; box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.30) !important; }
        [data-baseweb="tag"] { background: rgba(59, 130, 246, 0.30) !important; border: 1px solid rgba(96, 165, 250, 0.55) !important; border-radius: 8px !important; }
        [data-baseweb="tag"] span { color: #DBEAFE !important; }
        [data-baseweb="popover"] [data-baseweb="menu"], [role="listbox"] {
        background: rgba(8, 20, 52, 0.97) !important; border: 1px solid rgba(120, 170, 255, 0.30) !important;
        border-radius: 14px !important; box-shadow: 0 16px 40px rgba(0, 5, 30, 0.6) !important;
        }
        [role="option"], [role="option"] * { color: #EAF2FF !important; background: transparent !important; }
        [role="option"]:hover, [role="option"][aria-selected="true"] { background: rgba(59, 130, 246, 0.25) !important; }
        [data-testid="stSlider"] [role="slider"] { background-color: #3B82F6 !important; border: 2px solid #FFFFFF !important; box-shadow: 0 2px 12px rgba(59, 130, 246, 0.7) !important; }
        [data-testid="stSlider"] [data-testid="stTickBarMin"], [data-testid="stSlider"] [data-testid="stTickBarMax"] { color: rgba(170, 200, 240, 0.7) !important; }

        /* Uploader */
        [data-testid="stFileUploaderDropzone"] {
        min-height: 90px !important; padding: 14px 18px !important;
        background: linear-gradient(135deg, rgba(70, 120, 230, 0.20), rgba(20, 45, 110, 0.20)) !important;
        border: 1.5px dashed rgba(120, 170, 255, 0.45) !important; border-radius: 16px !important;
        box-shadow: inset 0 1px 0 rgba(190, 220, 255, 0.25) !important;
        }
        [data-testid="stFileUploaderDropzone"] small, [data-testid="stFileUploaderDropzone"] span, [data-testid="stFileUploaderDropzone"] p { color: rgba(210, 225, 255, 0.85) !important; }

        /* Alerts, expanders, code */
        [data-testid="stAlert"] {
        background: linear-gradient(135deg, rgba(70, 120, 230, 0.22), rgba(20, 45, 110, 0.22)) !important;
        border: 1px solid rgba(120, 170, 255, 0.30) !important; border-radius: 16px !important;
        backdrop-filter: blur(24px) saturate(170%); -webkit-backdrop-filter: blur(24px) saturate(170%);
        box-shadow: inset 0 1px 0 rgba(190, 220, 255, 0.30), 0 10px 28px rgba(0, 10, 50, 0.35) !important;
        }
        [data-testid="stAlert"] p, [data-testid="stAlert"] div, [data-testid="stAlert"] span { color: #EAF2FF !important; }
        div[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) { border-left: 4px solid #22C55E !important; }
        div[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) { border-left: 4px solid #F59E0B !important; }
        div[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) { border-left: 4px solid #F43F5E !important; }
        div[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) { border-left: 4px solid #3B82F6 !important; }

        [data-testid="stExpander"] {
        background: linear-gradient(135deg, rgba(70, 120, 230, 0.20), rgba(20, 45, 110, 0.20)) !important;
        border: 1px solid rgba(120, 170, 255, 0.28) !important; border-radius: 20px !important;
        backdrop-filter: blur(26px) saturate(170%); -webkit-backdrop-filter: blur(26px) saturate(170%);
        box-shadow: inset 0 1.5px 1px rgba(190, 220, 255, 0.30), 0 12px 32px rgba(0, 10, 50, 0.40) !important;
        margin-bottom: 14px; overflow: hidden;
        }
        [data-testid="stExpander"] details { background: transparent !important; border: none !important; }
        [data-testid="stExpander"] summary { background: transparent !important; }
        [data-testid="stExpander"] summary:hover { background: rgba(59, 130, 246, 0.12) !important; }
        [data-testid="stExpander"] summary p { color: #FFFFFF !important; font-weight: 600 !important; }

        [data-testid="stCode"], [data-testid="stCode"] pre { background: rgba(5, 14, 40, 0.70) !important; border-radius: 14px !important; border: 1px solid rgba(120, 170, 255, 0.18); }
        [data-testid="stCode"] code { color: #DCE9FF !important; }
        [data-testid="stCheckbox"] label span { color: #DCE9FF !important; }

        /* Plotly on dark glass */
        .js-plotly-plot .xtick text, .js-plotly-plot .ytick text, .js-plotly-plot .legendtext,
        .js-plotly-plot .annotation-text, .js-plotly-plot .gtitle, .js-plotly-plot .g-gtitle text,
        .js-plotly-plot .g-xtitle text, .js-plotly-plot .g-ytitle text, .js-plotly-plot .textpoint text { fill: rgba(220, 233, 255, 0.90) !important; }
        .js-plotly-plot .gridlayer path, .js-plotly-plot .zerolinelayer path { stroke: rgba(150, 190, 255, 0.10) !important; }

        /* Glass HTML table */
        .ios-table-wrap {
        overflow: auto; border-radius: 20px;
        background: linear-gradient(135deg, rgba(70, 120, 230, 0.18), rgba(20, 45, 110, 0.20)) !important;
        border: 1px solid rgba(120, 170, 255, 0.28);
        backdrop-filter: blur(26px) saturate(170%); -webkit-backdrop-filter: blur(26px) saturate(170%);
        box-shadow: inset 0 1.5px 1px rgba(190, 220, 255, 0.28), 0 12px 32px rgba(0, 10, 50, 0.40);
        }
        .ios-table { width: 100%; border-collapse: collapse; font-size: 13px; }
        .ios-table th {
        position: sticky; top: 0; background: rgba(8, 22, 60, 0.95); color: rgba(170, 200, 240, 0.85);
        text-transform: uppercase; font-size: 11px; letter-spacing: 0.05em; padding: 12px 14px; text-align: left; white-space: nowrap;
        }
        .ios-table td { padding: 10px 14px; border-top: 1px solid rgba(120, 170, 255, 0.14); color: #E6F0FF; white-space: nowrap; }
        .ios-table th.num, .ios-table td.num { text-align: right; font-variant-numeric: tabular-nums; }
        .ios-table tbody tr:hover td { background: rgba(59, 130, 246, 0.14); }

        /* KPI tiles */
        .ios-kpi-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 20px; align-items: stretch; }
        .ios-kpi-tile {
        background: linear-gradient(135deg, rgba(70, 120, 230, 0.22), rgba(20, 45, 110, 0.22));
        backdrop-filter: blur(26px) saturate(170%); -webkit-backdrop-filter: blur(26px) saturate(170%);
        border: 1px solid rgba(120, 170, 255, 0.32); border-radius: 24px;
        box-shadow: inset 0 1.5px 1px rgba(190, 220, 255, 0.38), inset 0 0 24px rgba(60, 120, 255, 0.10), 0 16px 40px rgba(0, 10, 50, 0.45);
        padding: 20px; min-height: 132px; display: flex; flex-direction: column; justify-content: space-between;
        animation: iosFadeUp 400ms ease both; transition: transform 180ms ease;
        }
        .ios-kpi-tile:hover { transform: translateY(-2px); }
        .ios-kpi-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
        .ios-kpi-label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: rgba(170, 200, 240, 0.80); }
        .ios-kpi-badge { width: 36px; height: 36px; border-radius: 10px; display: inline-flex; align-items: center; justify-content: center; box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.55), 0 6px 14px rgba(0, 10, 60, 0.45); }
        .ios-kpi-value { font-size: clamp(22px, 2.1vw, 30px); font-weight: 700; line-height: 1.15; letter-spacing: -0.02em; color: #FFFFFF; margin-bottom: 6px; white-space: nowrap; }
        .ios-kpi-caption { font-size: 12px; color: #6EE7B7; }

        /* Badges */
        .ios-badge { display: inline-block; padding: 4px 11px; border-radius: 999px; font-size: 12px; font-weight: 600; letter-spacing: 0.02em; }
        .ios-badge-critical { background: rgba(244, 63, 94, 0.22); color: #FECDD3; border: 1px solid rgba(244, 63, 94, 0.55); }
        .ios-badge-high { background: rgba(245, 158, 11, 0.22); color: #FDE68A; border: 1px solid rgba(245, 158, 11, 0.55); }
        .ios-badge-watch { background: rgba(234, 179, 8, 0.22); color: #FEF08A; border: 1px solid rgba(234, 179, 8, 0.55); }
        .ios-badge-ok { background: rgba(34, 197, 94, 0.22); color: #BBF7D0; border: 1px solid rgba(34, 197, 94, 0.55); }
        .ios-badge-nosales { background: rgba(148, 163, 184, 0.22); color: #E2E8F0; border: 1px solid rgba(148, 163, 184, 0.50); }
        .ios-badge-error { background: rgba(167, 139, 250, 0.24); color: #DDD6FE; border: 1px solid rgba(167, 139, 250, 0.55); }
        .ios-badge-blue { background: rgba(59, 130, 246, 0.24); color: #BFDBFE; border: 1px solid rgba(96, 165, 250, 0.55); }

        .ios-empty-card {
        background: linear-gradient(135deg, rgba(70, 120, 230, 0.22), rgba(20, 45, 110, 0.22));
        backdrop-filter: blur(26px) saturate(170%); -webkit-backdrop-filter: blur(26px) saturate(170%);
        border: 1px solid rgba(120, 170, 255, 0.30); border-radius: 24px;
        box-shadow: inset 0 1.5px 1px rgba(190, 220, 255, 0.35), 0 16px 40px rgba(0, 10, 50, 0.45);
        padding: 36px 24px; text-align: center; animation: iosFadeUp 400ms ease both;
        }
        .ios-slim-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
        .ios-slim-row > span:first-child { color: #EAF2FF !important; }

        @media (max-width: 900px) { .ios-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; } }
        @media (max-width: 768px) {
        .block-container { padding: 60px 16px 24px 16px !important; }
        [data-testid="stHorizontalBlock"] { flex-direction: column !important; gap: 16px !important; }
        [data-testid="stHorizontalBlock"] > div { width: 100% !important; flex: 1 1 100% !important; }
        .ios-hero-title { font-size: 26px; }
        }
        @media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }
        </style>
        """
    )


def inject_css() -> None:
    """Inject the deep blue glass stylesheet."""
    st.markdown(get_css_markup(), unsafe_allow_html=True)


inject_glassmorphism_css = inject_css


def spacer(px: int = 24) -> None:
    """Render a clean vertical spacer between sections."""
    st.markdown(
        html(f'<div style="height:{int(px)}px;width:100%;"></div>'),
        unsafe_allow_html=True,
    )


def get_hero_markup(title: str, subtitle: str, chips: list[tuple[str, str]]) -> str:
    """Build normalized single-line hero banner HTML with status chips."""
    chip_spans = "".join(
        f'<span class="ios-chip"><span class="ios-chip-dot" style="background:{color};box-shadow:0 0 8px {color};"></span>{html_lib.escape(label)}</span>'
        for label, color in chips
    )
    return html(
        f'<div class="ios-hero"><div class="ios-hero-title">{html_lib.escape(title)}</div><div class="ios-hero-subtitle">{html_lib.escape(subtitle)}</div><div class="ios-chip-row">{chip_spans}</div></div>'
    )


def render_hero_header(title: str, subtitle: str, chips: list[tuple[str, str]]) -> None:
    """Render the hero banner."""
    st.markdown(get_hero_markup(title, subtitle, chips), unsafe_allow_html=True)


def get_kpi_tile_markup(
    label: str,
    value: str,
    caption: str,
    icon_svg: str,
    gradient: str,
    delay_ms: int = 0,
    tint: str = "",
) -> str:
    """Build a single-line dark glass KPI tile with inline SVG icon badge."""
    bg = f"background:{tint};" if tint else ""
    return html(
        f'<div class="ios-kpi-tile" style="{bg}animation-delay:{delay_ms}ms;"><div class="ios-kpi-head"><span class="ios-kpi-label">{html_lib.escape(label)}</span><span class="ios-kpi-badge" style="background:{gradient};">{icon_svg}</span></div><div class="ios-kpi-value">{html_lib.escape(value)}</div><div class="ios-kpi-caption">{html_lib.escape(caption)}</div></div>'
    )


def render_kpi_tiles(kpis: InventoryKPIs) -> None:
    """Render the 5 Overview KPI tiles with blue glass tints and staggered animations."""
    tiles = [
        (
            "Total SKUs",
            f"{kpis.total_skus}",
            f"{kpis.valid_skus} valid · {kpis.manual_review_count} no sales",
            SVG_ICONS["box"],
            "linear-gradient(135deg, #3B82F6, #1D4ED8)",
            "linear-gradient(145deg, rgba(59,130,246,0.34), rgba(20,45,110,0.18))",
        ),
        (
            "Flagged Items",
            f"{kpis.products_requiring_reorder}",
            f"{kpis.critical_count} critical · {kpis.high_count} high",
            SVG_ICONS["alert"],
            "linear-gradient(135deg, #F43F5E, #BE123C)",
            "linear-gradient(145deg, rgba(244,63,94,0.26), rgba(20,45,110,0.18))",
        ),
        (
            "Suppliers Affected",
            f"{kpis.suppliers_requiring_requests}",
            f"of {kpis.total_suppliers} active suppliers",
            SVG_ICONS["truck"],
            "linear-gradient(135deg, #F59E0B, #D97706)",
            "linear-gradient(145deg, rgba(245,158,11,0.24), rgba(20,45,110,0.18))",
        ),
        (
            "Total Reorder Cost",
            format_inr(kpis.total_estimated_reorder_cost).split(".")[0],
            f"{kpis.total_reorder_units:,} units · {kpis.safety_stock_days}d buffer",
            SVG_ICONS["rupee"],
            "linear-gradient(135deg, #22C55E, #15803D)",
            "linear-gradient(145deg, rgba(34,197,94,0.26), rgba(20,45,110,0.18))",
        ),
        (
            "Data Errors",
            f"{kpis.data_error_count}",
            "Excluded from auto-reorder" if kpis.data_error_count > 0 else "All rows valid",
            SVG_ICONS["shield"],
            "linear-gradient(135deg, #8B5CF6, #6D28D9)"
            if kpis.data_error_count > 0
            else "linear-gradient(135deg, #64748B, #475569)",
            "linear-gradient(145deg, rgba(139,92,246,0.24), rgba(20,45,110,0.18))",
        ),
    ]
    tile_markup = "".join(
        get_kpi_tile_markup(label, value, caption, svg, grad, delay_ms=idx * 60, tint=tint)
        for idx, (label, value, caption, svg, grad, tint) in enumerate(tiles)
    )
    st.markdown(
        html(f'<div class="ios-kpi-grid">{tile_markup}</div>'),
        unsafe_allow_html=True,
    )


def get_badge_markup(text: str, variant: str = "blue") -> str:
    """Return single-line pill badge HTML."""
    return html(f'<span class="ios-badge ios-badge-{variant}">{html_lib.escape(text)}</span>')


def get_empty_state_markup(icon_svg: str, heading: str, body: str) -> str:
    """Return single-line empty-state glass card HTML."""
    return html(
        f'<div class="ios-empty-card"><div style="margin-bottom:10px;display:inline-flex;padding:12px;border-radius:16px;background:linear-gradient(135deg,#3B82F6,#1D4ED8);">{icon_svg}</div><h3 style="margin:6px 0;">{html_lib.escape(heading)}</h3><p style="color:rgba(200,220,250,0.75);margin:6px 0 0 0;">{html_lib.escape(body)}</p></div>'
    )


def render_glass_table(df: pd.DataFrame, max_height: int = 520) -> None:
    """Render a real glass HTML table with urgency pills."""
    cols = [
        ("sku", "SKU", False),
        ("product_name", "Product Name", False),
        ("supplier", "Supplier", False),
        ("stock_on_hand", "Stock", True),
        ("avg_daily_sales", "Daily Sales", True),
        ("days_remaining_display", "Days Left", True),
        ("lead_time_days", "Lead Time (d)", True),
        ("reorder_quantity", "Reorder Qty", True),
        ("unit_cost", "Unit Cost", True),
        ("estimated_reorder_cost", "Reorder Cost", True),
        ("urgency", "Urgency", False),
    ]
    cols = [c for c in cols if c[0] in df.columns]
    if df.empty or not cols:
        st.info("No rows match the current filters.")
        return

    fmts = {
        "stock_on_hand": "{:,.1f}",
        "avg_daily_sales": "{:,.2f}",
        "lead_time_days": "{:,.0f}",
        "reorder_quantity": "{:,.0f}",
        "unit_cost": "₹{:,.2f}",
        "estimated_reorder_cost": "₹{:,.2f}",
    }
    pills = {
        "CRITICAL": "critical",
        "HIGH": "high",
        "WATCH": "watch",
        "NORMAL": "ok",
        "MANUAL REVIEW": "nosales",
        "DATA ERROR": "error",
    }

    def cell(col: str, val: object) -> str:
        if col == "urgency":
            s = str(val)
            return f'<span class="ios-badge ios-badge-{pills.get(s, "blue")}">{html_lib.escape(s.title())}</span>'
        if pd.isna(val):
            return "—"
        f = fmts.get(col)
        if f:
            try:
                return html_lib.escape(f.format(float(val)))
            except (TypeError, ValueError):
                pass
        return html_lib.escape(str(val))

    head = "".join(
        f'<th class="{"num" if n else ""}">{html_lib.escape(lbl)}</th>' for _, lbl, n in cols
    )
    body = "".join(
        "<tr>"
        + "".join(f'<td class="{"num" if n else ""}">{cell(c, row[c])}</td>' for c, _, n in cols)
        + "</tr>"
        for _, row in df.iterrows()
    )
    st.markdown(
        html(
            f'<div class="ios-table-wrap" style="max-height:{int(max_height)}px;"><table class="ios-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
        ),
        unsafe_allow_html=True,
    )


def style_inventory_table(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    """Style inventory/reorder table with semantic urgency tints (kept for compatibility)."""
    display_cols = [
        "sku",
        "product_name",
        "supplier",
        "stock_on_hand",
        "avg_daily_sales",
        "days_remaining_display",
        "lead_time_days",
        "reorder_quantity",
        "unit_cost",
        "estimated_reorder_cost",
        "urgency",
    ]
    available = [c for c in display_cols if c in df.columns]
    view_df = df[available].rename(
        columns={
            "sku": "SKU",
            "product_name": "Product Name",
            "supplier": "Supplier",
            "stock_on_hand": "Stock",
            "avg_daily_sales": "Daily Sales",
            "days_remaining_display": "Days Left",
            "lead_time_days": "Lead Time (d)",
            "reorder_quantity": "Reorder Qty",
            "unit_cost": "Unit Cost",
            "estimated_reorder_cost": "Reorder Cost",
            "urgency": "Urgency",
        }
    )

    def _urgency_tint(val: object) -> str:
        tints = {
            "CRITICAL": "background-color: rgba(244, 63, 94, 0.30); color: #FECDD3; font-weight: 700;",
            "HIGH": "background-color: rgba(245, 158, 11, 0.30); color: #FDE68A; font-weight: 700;",
            "WATCH": "background-color: rgba(234, 179, 8, 0.28); color: #FEF08A; font-weight: 700;",
            "NORMAL": "background-color: rgba(34, 197, 94, 0.26); color: #BBF7D0; font-weight: 600;",
            "MANUAL REVIEW": "background-color: rgba(148, 163, 184, 0.26); color: #E2E8F0; font-weight: 600;",
            "DATA ERROR": "background-color: rgba(167, 139, 250, 0.28); color: #DDD6FE; font-weight: 700;",
        }
        return tints.get(str(val), "")

    styler = view_df.style
    if "Urgency" in view_df.columns:
        styler = styler.map(_urgency_tint, subset=["Urgency"])

    fmt_map: dict[str, str] = {}
    if "Stock" in view_df.columns:
        fmt_map["Stock"] = "{:,.1f}"
    if "Daily Sales" in view_df.columns:
        fmt_map["Daily Sales"] = "{:,.2f}"
    if "Lead Time (d)" in view_df.columns:
        fmt_map["Lead Time (d)"] = "{:,.0f}"
    if "Reorder Qty" in view_df.columns:
        fmt_map["Reorder Qty"] = "{:,d}"
    if "Unit Cost" in view_df.columns:
        fmt_map["Unit Cost"] = "₹{:,.2f}"
    if "Reorder Cost" in view_df.columns:
        fmt_map["Reorder Cost"] = "₹{:,.2f}"

    if fmt_map:
        styler = styler.format(fmt_map, na_rep="—")
    return styler