"""MandiMitra (मंडी मित्र) — AI-Powered Agricultural Market Price Intelligence System."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from src.analytics import compare_markets, get_forecast, get_prices
from src.data_loader import load_mandi_data
from src.hindi_summary import CROP_HI, STATE_HI, generate_hindi_summary

# ---------------------------------------------------------------------------
# Page Config & Constants
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MandiMitra | मंडी मित्र",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DATE_RANGE_MAP = {
    "Last 30 days / 30 दिन": 30,
    "Last 3 months / 3 महीने": 90,
    "Last 6 months / 6 महीने": 180,
    "All available (1 year) / 1 वर्ष": 365,
}

PLOTLY_CONFIG = {
    "displayModeBar": False,
    "responsive": True,
}

# ---------------------------------------------------------------------------
# Soothing Whole-Website Color Palettes (Low-Glare Contrast for All Devices)
# ---------------------------------------------------------------------------
THEMES = {
    "Obsidian Emerald (Dark)": {
        "canvas": "#0B0F14",
        "surface": "#111720",
        "surface_elevated": "#161E29",
        "surface_input": "#131A24",
        "surface_input_hover": "#182230",
        "surface_subtle": "#0E131B",
        "border": "rgba(226, 236, 248, 0.08)",
        "border_strong": "rgba(226, 236, 248, 0.14)",
        "text_primary": "#E9EFF6",
        "text_secondary": "#9AA8BA",
        "text_muted": "#6D7C8F",
        "accent": "#22B583",
        "accent_grad": "linear-gradient(120deg, #34D399 0%, #10B981 100%)",
        "accent_soft": "rgba(34, 181, 131, 0.11)",
        "accent_border": "rgba(34, 181, 131, 0.28)",
        "accent_text": "#4AD8A8",
        "secondary": "#E5A538",
        "secondary_soft": "rgba(229, 165, 56, 0.10)",
        "secondary_border": "rgba(229, 165, 56, 0.26)",
        "hindi_bg": "linear-gradient(150deg, #121B1D 0%, #10161F 100%)",
        "hindi_border": "rgba(34, 181, 131, 0.24)",
        "chart_grid": "rgba(226, 236, 248, 0.055)",
        "hist_fill": "rgba(34, 181, 131, 0.12)",
        "bar_other": "#273342",
        "fc_band": "rgba(229, 165, 56, 0.16)",
        "today_line": "#64748B",
        "shadow": "0 8px 24px rgba(0, 0, 0, 0.28)",
        "shadow_hover": "0 12px 28px rgba(0, 0, 0, 0.38)",
    },
    "Midnight Slate (Fintech Dark)": {
        "canvas": "#0B111E",
        "surface": "#121A2B",
        "surface_elevated": "#182338",
        "surface_input": "#141E30",
        "surface_input_hover": "#1A263C",
        "surface_subtle": "#0E1524",
        "border": "rgba(186, 206, 235, 0.10)",
        "border_strong": "rgba(186, 206, 235, 0.18)",
        "text_primary": "#EAF0F8",
        "text_secondary": "#95A5BE",
        "text_muted": "#677995",
        "accent": "#2EC4B6",
        "accent_grad": "linear-gradient(120deg, #5EEAD4 0%, #2DD4BF 100%)",
        "accent_soft": "rgba(46, 196, 182, 0.11)",
        "accent_border": "rgba(46, 196, 182, 0.28)",
        "accent_text": "#5EEAD4",
        "secondary": "#56B4E9",
        "secondary_soft": "rgba(86, 180, 233, 0.11)",
        "secondary_border": "rgba(86, 180, 233, 0.26)",
        "hindi_bg": "linear-gradient(150deg, #132136 0%, #101829 100%)",
        "hindi_border": "rgba(86, 180, 233, 0.24)",
        "chart_grid": "rgba(186, 206, 235, 0.07)",
        "hist_fill": "rgba(46, 196, 182, 0.12)",
        "bar_other": "#293852",
        "fc_band": "rgba(86, 180, 233, 0.16)",
        "today_line": "#64748B",
        "shadow": "0 8px 24px rgba(0, 0, 0, 0.34)",
        "shadow_hover": "0 12px 28px rgba(0, 0, 0, 0.44)",
    },
    "Charcoal & Gold (Warm Dark)": {
        "canvas": "#100F0D",
        "surface": "#181614",
        "surface_elevated": "#211E1B",
        "surface_input": "#1B1916",
        "surface_input_hover": "#24201C",
        "surface_subtle": "#141210",
        "border": "rgba(248, 238, 222, 0.085)",
        "border_strong": "rgba(248, 238, 222, 0.15)",
        "text_primary": "#F2EDE4",
        "text_secondary": "#AFA699",
        "text_muted": "#7D756A",
        "accent": "#DDA83B",
        "accent_grad": "linear-gradient(120deg, #F3C969 0%, #D99B26 100%)",
        "accent_soft": "rgba(221, 168, 59, 0.11)",
        "accent_border": "rgba(221, 168, 59, 0.28)",
        "accent_text": "#ECC162",
        "secondary": "#66C78A",
        "secondary_soft": "rgba(102, 199, 138, 0.10)",
        "secondary_border": "rgba(102, 199, 138, 0.25)",
        "hindi_bg": "linear-gradient(150deg, #1E1B16 0%, #161412 100%)",
        "hindi_border": "rgba(221, 168, 59, 0.24)",
        "chart_grid": "rgba(248, 238, 222, 0.055)",
        "hist_fill": "rgba(221, 168, 59, 0.12)",
        "bar_other": "#332E28",
        "fc_band": "rgba(102, 199, 138, 0.15)",
        "today_line": "#78716C",
        "shadow": "0 8px 24px rgba(0, 0, 0, 0.36)",
        "shadow_hover": "0 12px 28px rgba(0, 0, 0, 0.46)",
    },
    "Harvest Clean (Light)": {
        "canvas": "#F6F7F5",
        "surface": "#FFFFFF",
        "surface_elevated": "#FFFFFF",
        "surface_input": "#F1F3EF",
        "surface_input_hover": "#EAECE7",
        "surface_subtle": "#F4F6F3",
        "border": "#E4E7E2",
        "border_strong": "#D3D8D0",
        "text_primary": "#16201A",
        "text_secondary": "#526058",
        "text_muted": "#748279",
        "accent": "#1B7A47",
        "accent_grad": "linear-gradient(120deg, #1E874E 0%, #145C35 100%)",
        "accent_soft": "rgba(27, 122, 71, 0.085)",
        "accent_border": "rgba(27, 122, 71, 0.24)",
        "accent_text": "#186E40",
        "secondary": "#C98216",
        "secondary_soft": "rgba(201, 130, 22, 0.09)",
        "secondary_border": "rgba(201, 130, 22, 0.24)",
        "hindi_bg": "linear-gradient(150deg, #FAFDFB 0%, #F2F7F4 100%)",
        "hindi_border": "#D1E4D8",
        "chart_grid": "#ECEFE9",
        "hist_fill": "rgba(27, 122, 71, 0.09)",
        "bar_other": "#CFD7D2",
        "fc_band": "rgba(201, 130, 22, 0.14)",
        "today_line": "#9CA3AF",
        "shadow": "0 2px 10px rgba(22, 32, 26, 0.045)",
        "shadow_hover": "0 8px 20px rgba(22, 32, 26, 0.075)",
    },
}

if "selected_theme" not in st.session_state or st.session_state["selected_theme"] not in THEMES:
    st.session_state["selected_theme"] = "Obsidian Emerald (Dark)"

t = THEMES[st.session_state["selected_theme"]]


# ---------------------------------------------------------------------------
# Cached Data & Summary Helpers
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def get_default_data() -> tuple[pd.DataFrame, str]:
    return load_mandi_data()


@st.cache_data(show_spinner=False, ttl=900)
def get_cached_hindi_summary(
    crop: str,
    state: str,
    market: str,
    days: int,
    source_label: str,
    _price_stats: dict,
    _comparison_df: pd.DataFrame,
    _forecast_result: dict,
) -> tuple[str, str]:
    return generate_hindi_summary(
        crop=crop,
        state=state,
        market=market,
        price_stats=_price_stats,
        comparison_df=_comparison_df,
        forecast_result=_forecast_result,
        use_llm_if_available=True,
    )


def format_crop_label(crop: str) -> str:
    hi = CROP_HI.get(crop)
    return f"{crop} ({hi})" if hi else crop


def format_state_label(state: str) -> str:
    hi = STATE_HI.get(state)
    return f"{state} ({hi})" if hi else state


# ---------------------------------------------------------------------------
# Whole-Website CSS (Frameless Brand Header, Soothing Controls, Clean Footer)
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', 'Noto Sans Devanagari', -apple-system, BlinkMacSystemFont, sans-serif;
        -webkit-tap-highlight-color: transparent;
    }}

    html, body, .stApp {{
        background-color: {t['canvas']} !important;
        color: {t['text_primary']};
        overflow-x: hidden !important;
        -webkit-overflow-scrolling: touch;
    }}

    /* Hide default Streamlit chrome (Deploy button, top header, sidebar, footer) */
    header[data-testid="stHeader"],
    header.stAppHeader,
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stAppDeployButton"],
    [data-testid="stSidebarCollapsedControl"],
    section[data-testid="stSidebar"],
    #MainMenu,
    footer {{
        display: none !important;
        visibility: hidden !important;
    }}

    /* Centered website container */
    .stMainBlockContainer,
    section.stMain .block-container,
    .block-container {{
        max-width: 1280px !important;
        padding-top: 1.4rem !important;
        padding-left: 1.75rem !important;
        padding-right: 1.75rem !important;
        padding-bottom: calc(2.5rem + env(safe-area-inset-bottom)) !important;
    }}

    div[data-testid="stElementContainer"]:has(style) {{
        display: none;
    }}

    /* ------------------------------------------------------------------- */
    /* Frameless Top Brand Header (No Box — Open Website Wordmark)         */
    /* ------------------------------------------------------------------- */
    .st-key-brand_header {{
        background: transparent !important;
        border: none !important;
        border-bottom: 1px solid {t['border']} !important;
        border-radius: 0 !important;
        padding: 0 0 1.25rem 0 !important;
        margin-bottom: 1.25rem !important;
        box-shadow: none !important;
    }}
    .st-key-brand_header div[data-testid="stHorizontalBlock"] {{
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        align-items: flex-start !important;
        justify-content: space-between !important;
        gap: 1rem !important;
    }}
    .st-key-brand_header div[data-testid="stColumn"]:first-child {{
        flex: 1 1 auto !important;
        min-width: 0 !important;
    }}
    .st-key-brand_header div[data-testid="stColumn"]:last-child {{
        width: auto !important;
        flex: 0 0 auto !important;
        min-width: fit-content !important;
        display: flex;
        justify-content: flex-end;
        padding-top: 0.25rem;
    }}

    .brand-lockup {{
        display: flex;
        align-items: center;
        gap: 0.95rem;
        margin-bottom: 0.55rem;
    }}
    .brand-mark {{
        width: 52px;
        height: 52px;
        border-radius: 14px;
        background: {t['accent_soft']};
        border: 1px solid {t['accent_border']};
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .brand-wordmark-wrap {{
        display: flex;
        flex-direction: column;
        line-height: 1.05;
    }}
    .brand-wordmark-row {{
        display: flex;
        align-items: baseline;
        flex-wrap: wrap;
        gap: 0.6rem;
    }}
    .brand-wordmark {{
        font-size: 2.55rem;
        font-weight: 800;
        letter-spacing: -0.045em;
        color: {t['text_primary']};
        margin: 0;
    }}
    .brand-wordmark-accent {{
        background: {t['accent_grad']};
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}
    .brand-hindi-script {{
        font-size: 1.25rem;
        font-weight: 700;
        color: {t['text_muted']};
        letter-spacing: 0.01em;
    }}
    .brand-mission {{
        font-size: 0.98rem;
        color: {t['text_secondary']};
        line-height: 1.55;
        max-width: 760px;
        margin: 0.15rem 0 0 0;
    }}
    .brand-mission-hi {{
        font-size: 0.86rem;
        color: {t['text_muted']};
        margin-top: 0.25rem;
        line-height: 1.48;
    }}

    /* Sleek Ghost Three-Dots Button & Soothing Popover Menu */
    div[data-testid="stPopover"] > div > button {{
        background-color: transparent !important;
        border: 1px solid {t['border']} !important;
        color: {t['text_secondary']} !important;
        border-radius: 10px !important;
        min-height: 40px !important;
        min-width: 42px !important;
        padding: 0 0.7rem !important;
        font-size: 1.25rem !important;
        font-weight: 700 !important;
        line-height: 1 !important;
        transition: all 0.2s ease;
    }}
    div[data-testid="stPopover"] > div > button:hover {{
        background-color: {t['surface_input']} !important;
        border-color: {t['border_strong']} !important;
        color: {t['text_primary']} !important;
    }}
    div[data-testid="stPopover"] > div > button svg {{
        display: none !important;
    }}

    /* Harmonized Popover & Theme Radio Controls */
    div[data-testid="stPopoverBody"],
    div[data-baseweb="popover"] > div {{
        background-color: {t['surface_elevated']} !important;
        border: 1px solid {t['border_strong']} !important;
        border-radius: 14px !important;
        color: {t['text_primary']} !important;
        box-shadow: 0 16px 40px rgba(0, 0, 0, 0.38) !important;
    }}
    div[data-testid="stPopoverBody"] h5,
    div[data-testid="stPopoverBody"] p,
    div[data-testid="stPopoverBody"] label,
    div[data-testid="stPopoverBody"] span,
    div[data-testid="stPopoverBody"] small {{
        color: {t['text_secondary']} !important;
    }}
    div[data-testid="stPopoverBody"] [data-testid="stWidgetLabel"] p {{
        color: {t['text_muted']} !important;
        font-size: 0.74rem !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.45px;
    }}
    div[data-testid="stPopoverBody"] div[role="radiogroup"] {{
        gap: 0.35rem !important;
    }}
    div[data-testid="stPopoverBody"] div[role="radiogroup"] label {{
        background-color: {t['surface_input']} !important;
        border: 1px solid {t['border']} !important;
        border-radius: 10px !important;
        padding: 0.5rem 0.75rem !important;
        margin: 0 !important;
        transition: all 0.18s ease;
    }}
    div[data-testid="stPopoverBody"] div[role="radiogroup"] label:hover {{
        background-color: {t['surface_input_hover']} !important;
        border-color: {t['border_strong']} !important;
    }}
    div[data-testid="stPopoverBody"] div[role="radiogroup"] label:has(input:checked) {{
        background-color: {t['accent_soft']} !important;
        border-color: {t['accent_border']} !important;
    }}
    div[data-testid="stPopoverBody"] div[role="radiogroup"] label:has(input:checked) p {{
        color: {t['text_primary']} !important;
        font-weight: 600 !important;
    }}
    /* Override Streamlit's harsh default red radio dot with soothing theme accent */
    div[role="radiogroup"] label > div:first-child {{
        background-color: transparent !important;
        border-color: {t['border_strong']} !important;
    }}
    div[role="radiogroup"] label:has(input:checked) > div:first-child {{
        border-color: {t['accent']} !important;
        background-color: {t['accent']} !important;
    }}

    /* File uploader inside ⋯ popover */
    [data-testid="stFileUploaderDropzone"] {{
        background-color: {t['surface_input']} !important;
        border: 1px dashed {t['border_strong']} !important;
        border-radius: 10px !important;
        color: {t['text_secondary']} !important;
    }}
    [data-testid="stFileUploaderDropzone"] span,
    [data-testid="stFileUploaderDropzone"] small,
    [data-testid="stFileUploaderDropzone"] button {{
        color: {t['text_secondary']} !important;
        background-color: transparent !important;
        border-color: {t['border_strong']} !important;
    }}

    /* ------------------------------------------------------------------- */
    /* Soothing, Unboxed Market Selector Strip                             */
    /* ------------------------------------------------------------------- */
    .st-key-filter_strip {{
        background: transparent !important;
        border: none !important;
        padding: 0 0 0.45rem 0 !important;
        margin-bottom: 0.75rem !important;
    }}
    .st-key-filter_strip [data-testid="stWidgetLabel"] p {{
        color: {t['text_muted']} !important;
        font-size: 0.72rem !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.45px;
        margin-bottom: 0.25rem;
    }}
    div[data-baseweb="select"] > div {{
        background-color: {t['surface_input']} !important;
        border: 1px solid {t['border']} !important;
        border-radius: 11px !important;
        min-height: 44px;
        color: {t['text_primary']} !important;
        box-shadow: none !important;
        transition: background-color 0.18s ease, border-color 0.18s ease;
    }}
    div[data-baseweb="select"] > div:hover {{
        background-color: {t['surface_input_hover']} !important;
        border-color: {t['border_strong']} !important;
    }}
    div[data-baseweb="select"] > div:focus-within {{
        border-color: {t['accent_border']} !important;
        box-shadow: 0 0 0 2px {t['accent_soft']} !important;
    }}
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input,
    div[data-baseweb="select"] svg {{
        color: {t['text_primary']} !important;
        fill: {t['text_muted']} !important;
    }}
    ul[data-baseweb="menu"] {{
        background-color: {t['surface_elevated']} !important;
        border: 1px solid {t['border_strong']} !important;
        border-radius: 12px !important;
        padding: 0.3rem !important;
    }}
    ul[data-baseweb="menu"] li[role="option"] {{
        color: {t['text_secondary']} !important;
        background-color: transparent !important;
        border-radius: 8px !important;
        margin: 0.1rem 0 !important;
    }}
    ul[data-baseweb="menu"] li[role="option"]:hover {{
        background-color: {t['surface_input_hover']} !important;
        color: {t['text_primary']} !important;
    }}
    ul[data-baseweb="menu"] li[aria-selected="true"] {{
        background-color: {t['accent_soft']} !important;
        color: {t['accent_text']} !important;
        font-weight: 600 !important;
    }}

    /* Subtle Active Market Metadata Line */
    .context-meta-bar {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem 1rem;
        margin-bottom: 1rem;
        font-size: 0.82rem;
        color: {t['text_muted']};
    }}
    .context-meta-left {{
        display: inline-flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.55rem;
    }}
    .context-live-dot {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: {t['accent']};
        display: inline-block;
    }}
    .context-highlight {{
        color: {t['text_primary']};
        font-weight: 600;
    }}

    /* ------------------------------------------------------------------- */
    /* Executive 4-KPI Strip                                               */
    /* ------------------------------------------------------------------- */
    .exec-kpi-strip {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.9rem;
        margin-bottom: 1.05rem;
    }}
    .exec-kpi-card {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 15px;
        padding: 1rem 1.15rem;
        box-shadow: {t['shadow']};
        transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
    }}
    .exec-kpi-card:hover {{
        transform: translateY(-2px);
        border-color: {t['border_strong']};
        box-shadow: {t['shadow_hover']};
    }}
    .exec-kpi-label {{
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.45px;
        color: {t['text_muted']};
    }}
    .exec-kpi-value {{
        font-size: 1.48rem;
        font-weight: 800;
        color: {t['text_primary']};
        font-variant-numeric: tabular-nums;
        margin-top: 0.3rem;
        line-height: 1.15;
    }}
    .exec-kpi-value.accent {{ color: {t['accent_text']}; }}
    .exec-kpi-value.secondary {{ color: {t['secondary']}; }}
    .exec-kpi-sub {{
        font-size: 0.78rem;
        font-weight: 500;
        color: {t['text_secondary']};
        margin-top: 0.3rem;
    }}

    /* ------------------------------------------------------------------- */
    /* Bento Analytics Cards                                               */
    /* ------------------------------------------------------------------- */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {t['surface']};
        border: 1px solid {t['border']} !important;
        border-radius: 16px !important;
        padding: 0.75rem 0.95rem 0.95rem 0.95rem;
        box-shadow: {t['shadow']};
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
        border-color: {t['border_strong']} !important;
        box-shadow: {t['shadow_hover']};
    }}

    .card-header {{
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        flex-wrap: wrap;
        gap: 0.25rem 0.65rem;
        border-bottom: 1px solid {t['border']};
        padding-bottom: 0.55rem;
        margin-bottom: 0.8rem;
    }}
    .card-title-en {{
        font-size: 1.03rem;
        font-weight: 700;
        color: {t['text_primary']};
    }}
    .card-title-hi {{
        font-size: 0.86rem;
        font-weight: 600;
        color: {t['accent_text']};
    }}

    /* Compact KPI Row inside Card 1 */
    .kpi-grid {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.5rem;
        margin-bottom: 0.65rem;
    }}
    .kpi-box {{
        background-color: {t['surface_subtle']};
        border-radius: 10px;
        padding: 0.5rem 0.65rem;
        border: 1px solid {t['border']};
    }}
    .kpi-label {{
        font-size: 0.69rem;
        color: {t['text_muted']};
        font-weight: 600;
    }}
    .kpi-value {{
        font-size: 0.96rem;
        font-weight: 700;
        color: {t['text_primary']};
        font-variant-numeric: tabular-nums;
        margin-top: 0.14rem;
    }}

    /* Highest Paying Highlight inside Card 2 */
    .highest-badge {{
        background-color: {t['secondary_soft']};
        border: 1px solid {t['secondary_border']};
        border-left: 4px solid {t['secondary']};
        border-radius: 10px;
        padding: 0.62rem 0.85rem;
        margin-bottom: 0.6rem;
        font-size: 0.86rem;
        color: {t['text_primary']};
        line-height: 1.45;
    }}
    .highest-tag {{
        display: inline-block;
        background-color: {t['secondary']};
        color: #0B0F14;
        font-size: 0.7rem;
        font-weight: 800;
        padding: 0.14rem 0.52rem;
        border-radius: 999px;
        margin-right: 0.45rem;
        margin-bottom: 0.15rem;
    }}

    /* Editorial Hindi Summary Card (Card 4) */
    .hindi-card-body {{
        background: {t['hindi_bg']};
        border: 1px solid {t['hindi_border']};
        border-left: 4px solid {t['accent']};
        border-radius: 12px;
        padding: 1.25rem 1.3rem;
        font-size: 1.02rem;
        line-height: 1.82;
        color: {t['text_primary']};
        margin-top: 0.15rem;
        min-height: 265px;
    }}
    .disclaimer-pill {{
        display: inline-block;
        background-color: {t['secondary_soft']};
        border: 1px solid {t['secondary_border']};
        color: {t['secondary']};
        font-size: 0.79rem;
        font-weight: 700;
        padding: 0.35rem 0.82rem;
        border-radius: 999px;
        margin-top: 1.05rem;
    }}
    .disclaimer-sub {{
        font-size: 0.74rem;
        color: {t['text_muted']};
        margin-top: 0.4rem;
    }}

    /* Model Transparency Expander inside Card 3 */
    div[data-testid="stExpander"] {{
        background-color: {t['surface_subtle']};
        border: 1px solid {t['border']};
        border-radius: 11px;
        margin-top: 0.45rem;
    }}
    div[data-testid="stExpander"] details summary {{
        background-color: transparent;
        color: {t['text_secondary']} !important;
        min-height: 42px;
    }}
    div[data-testid="stExpander"] details summary p,
    div[data-testid="stExpander"] details summary svg {{
        color: {t['text_secondary']} !important;
        fill: {t['text_secondary']} !important;
        font-weight: 600;
    }}
    div[data-testid="stExpanderDetails"] {{
        background-color: transparent;
        color: {t['text_secondary']} !important;
    }}
    div[data-testid="stExpanderDetails"] p,
    div[data-testid="stExpanderDetails"] li,
    div[data-testid="stExpanderDetails"] strong {{
        color: {t['text_secondary']} !important;
    }}
    div[data-testid="stExpanderDetails"] code {{
        background-color: {t['accent_soft']} !important;
        color: {t['accent_text']} !important;
        font-weight: 600;
        padding: 0.1rem 0.36rem;
        border-radius: 5px;
    }}

    /* ------------------------------------------------------------------- */
    /* Frameless Big-Company Footer & Terms Section (No Box)               */
    /* ------------------------------------------------------------------- */
    .legal-footer {{
        margin-top: 3rem;
        padding-top: 2rem;
        border-top: 1px solid {t['border']};
        background: transparent;
        color: {t['text_muted']};
        font-size: 0.8rem;
        line-height: 1.65;
    }}
    .legal-footer-header {{
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        flex-wrap: wrap;
        gap: 1rem;
        margin-bottom: 1.6rem;
    }}
    .legal-brand {{
        font-size: 1.15rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: {t['text_primary']};
    }}
    .legal-brand span {{
        color: {t['accent_text']};
        font-weight: 600;
        font-size: 0.92rem;
        margin-left: 0.35rem;
    }}
    .legal-tagline {{
        font-size: 0.8rem;
        color: {t['text_muted']};
        margin-top: 0.2rem;
    }}
    .legal-team {{
        text-align: right;
        font-size: 0.8rem;
        color: {t['text_secondary']};
    }}
    .legal-section-title {{
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: {t['text_secondary']};
        margin-bottom: 0.85rem;
    }}
    .legal-grid {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1.25rem;
        margin-bottom: 1.75rem;
    }}
    .legal-col-title {{
        font-size: 0.8rem;
        font-weight: 700;
        color: {t['text_primary']};
        margin-bottom: 0.3rem;
    }}
    .legal-col-body {{
        font-size: 0.77rem;
        color: {t['text_muted']};
        line-height: 1.6;
        margin: 0;
    }}
    .legal-bottom-bar {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.75rem;
        padding-top: 1.15rem;
        border-top: 1px solid {t['border']};
        font-size: 0.76rem;
        color: {t['text_muted']};
    }}
    .legal-copyright {{
        color: {t['text_secondary']};
        font-weight: 600;
    }}

    /* ------------------------------------------------------------------- */
    /* Responsive Breakpoints (Tablet & iPhone / Android)                  */
    /* ------------------------------------------------------------------- */
    @media (max-width: 960px) {{
        .exec-kpi-strip {{
            grid-template-columns: repeat(2, 1fr);
            gap: 0.7rem;
        }}
        .legal-grid {{
            grid-template-columns: repeat(2, 1fr);
            gap: 1rem;
        }}
        .legal-team {{
            text-align: left;
        }}
    }}

    @media (max-width: 768px) {{
        .stMainBlockContainer,
        section.stMain .block-container,
        .block-container {{
            padding-top: 0.9rem !important;
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
        }}

        .brand-mark {{
            width: 42px;
            height: 42px;
            border-radius: 11px;
        }}
        .brand-wordmark {{
            font-size: 1.85rem;
        }}
        .brand-hindi-script {{
            font-size: 1.02rem;
        }}
        .brand-mission {{
            font-size: 0.87rem;
        }}
        .brand-mission-hi {{
            font-size: 0.79rem;
        }}

        /* Prevent iPhone Safari auto-zoom on tap */
        div[data-baseweb="select"] input {{
            font-size: 16px !important;
        }}

        .exec-kpi-card {{
            padding: 0.8rem 0.9rem;
            border-radius: 13px;
        }}
        .exec-kpi-value {{
            font-size: 1.18rem;
        }}
        .exec-kpi-label {{
            font-size: 0.65rem;
        }}
        .exec-kpi-sub {{
            font-size: 0.72rem;
        }}

        .kpi-grid {{
            grid-template-columns: repeat(2, 1fr);
        }}

        .hindi-card-body {{
            padding: 1.05rem 1.1rem;
            font-size: 0.95rem;
            min-height: auto;
        }}

        .legal-grid {{
            grid-template-columns: 1fr;
            gap: 0.9rem;
        }}
    }}
    /* Match the ⋯ Theme Button to Every Active Theme */
    div[data-testid="stPopover"] button,
    button[data-testid="stPopoverButton"],
    .stPopover button,
    .st-key-brand_header button {{
        background: {t['surface_input']} !important;
        background-color: {t['surface_input']} !important;
        border: 1px solid {t['border_strong']} !important;
        color: {t['text_primary']} !important;
        border-radius: 10px !important;
        min-height: 40px !important;
        min-width: 44px !important;
        padding: 0 0.7rem !important;
        box-shadow: none !important;
    }}
    div[data-testid="stPopover"] button:hover,
    button[data-testid="stPopoverButton"]:hover,
    .st-key-brand_header button:hover {{
        background: {t['surface_input_hover']} !important;
        background-color: {t['surface_input_hover']} !important;
        border-color: {t['accent_border']} !important;
    }}
    div[data-testid="stPopover"] button p,
    div[data-testid="stPopover"] button span,
    button[data-testid="stPopoverButton"] p,
    button[data-testid="stPopoverButton"] span {{
        color: {t['text_primary']} !important;
        font-size: 1.25rem !important;
        font-weight: 700 !important;
        line-height: 1 !important;
    }}
    div[data-testid="stPopover"] button svg,
    button[data-testid="stPopoverButton"] svg {{
        display: none !important;
    }}

    /* Match Crop / State / Mandi / Timeframe Selectboxes to Every Active Theme */
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    .stSelectbox div[data-baseweb="select"] > div {{
        background: {t['surface_input']} !important;
        background-color: {t['surface_input']} !important;
        border: 1px solid {t['border_strong']} !important;
        color: {t['text_primary']} !important;
        border-radius: 11px !important;
    }}
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div > div,
    .stSelectbox div[data-baseweb="select"] > div > div {{
        background: transparent !important;
        background-color: transparent !important;
        color: {t['text_primary']} !important;
    }}
    [data-testid="stSelectbox"] div[data-baseweb="select"] *,
    .stSelectbox div[data-baseweb="select"] * {{
        color: {t['text_primary']} !important;
    }}
    [data-testid="stSelectbox"] div[data-baseweb="select"] svg,
    .stSelectbox div[data-baseweb="select"] svg {{
        fill: {t['text_secondary']} !important;
        color: {t['text_secondary']} !important;
    }}
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    div[role="listbox"],
    ul[data-baseweb="menu"] {{
        background-color: {t['surface_elevated']} !important;
        color: {t['text_primary']} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Load Default Data (overridden if user uploads custom CSV in ⋯ menu)
# ---------------------------------------------------------------------------
df_default, default_source_label = get_default_data()

# ---------------------------------------------------------------------------
# Frameless Logo Header + Top-Right ⋯ Settings Menu
# ---------------------------------------------------------------------------
try:
    header_container = st.container(key="brand_header")
except TypeError:
    header_container = st.container()

with header_container:
    hdr_left, hdr_right = st.columns([11, 1], vertical_alignment="top")
    with hdr_left:
        st.markdown(
            f"""
            <div class="brand-lockup">
                <div class="brand-mark">
                    <svg width="28" height="28" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M5 23.5L12 16.5L17 20.5L26.5 9.5" stroke="{t['accent']}" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M21 9.5H26.5V15" stroke="{t['accent']}" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M7.5 14C7.5 9.5 11.2 6.5 15.8 6.8C15.5 11.2 12.2 14.3 7.5 14Z" fill="{t['secondary']}" fill-opacity="0.88"/>
                    </svg>
                </div>
                <div class="brand-wordmark-wrap">
                    <div class="brand-wordmark-row">
                        <h1 class="brand-wordmark">Mandi<span class="brand-wordmark-accent">Mitra</span></h1>
                        <span class="brand-hindi-script">मंडी मित्र</span>
                    </div>
                </div>
            </div>
            <p class="brand-mission">
                Fair wholesale mandi price intelligence for Indian farmers — track historical trends, compare nearby markets instantly, and plan smarter sales with transparent 7-day AI forecasts.
            </p>
            <div class="brand-mission-hi">
                भारतीय किसानों के लिए सही मंडी भाव, आस-पास के बाजारों की तुलना और 7 दिनों के भाव का पारदर्शी अनुमान सरल हिंदी में।
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hdr_right:
        with st.popover("⋯", help="Theme & Data Settings"):
            st.radio(
                "Appearance / थीम चुनें",
                options=list(THEMES.keys()),
                key="selected_theme",
            )
            st.markdown("<div style='height:0.4rem;'></div>", unsafe_allow_html=True)
            uploaded_csv = st.file_uploader(
                "Upload AGMARKNET CSV (Optional)",
                type=["csv"],
                help="Drop a real AGMARKNET or data.gov.in CSV to analyze live.",
            )

# Resolve active dataset
if uploaded_csv is not None:
    try:
        df, data_source_label = load_mandi_data(csv_source=uploaded_csv)
    except Exception as exc:
        st.error(f"Could not parse uploaded CSV: {exc}")
        df, data_source_label = df_default, default_source_label
else:
    df, data_source_label = df_default, default_source_label

# ---------------------------------------------------------------------------
# Soothing Unboxed Market Selector Strip
# ---------------------------------------------------------------------------
try:
    filter_container = st.container(key="filter_strip")
except TypeError:
    filter_container = st.container()

with filter_container:
    f1, f2, f3, f4 = st.columns(4, gap="small")

    preferred_crops = ["Potato", "Onion", "Maize"]
    all_crops = sorted(df["commodity"].unique().tolist())
    ordered_crops = [c for c in preferred_crops if c in all_crops] + [
        c for c in all_crops if c not in preferred_crops
    ]

    with f1:
        crop = st.selectbox(
            "Crop / फसल",
            options=ordered_crops,
            format_func=format_crop_label,
        )

    available_states = sorted(df[df["commodity"] == crop]["state"].unique().tolist())
    if "Bihar" in available_states:
        available_states.remove("Bihar")
        available_states.insert(0, "Bihar")

    with f2:
        state = st.selectbox(
            "State / राज्य",
            options=available_states,
            format_func=format_state_label,
        )

    available_markets = sorted(
        df[(df["commodity"] == crop) & (df["state"] == state)]["market"].unique().tolist()
    )
    if "Patna" in available_markets:
        available_markets.remove("Patna")
        available_markets.insert(0, "Patna")

    with f3:
        market = st.selectbox(
            "Mandi / मंडी",
            options=available_markets,
        )

    with f4:
        selected_range_label = st.selectbox(
            "Timeframe / समय अवधि",
            options=list(DATE_RANGE_MAP.keys()),
            index=1,
        )
        days = DATE_RANGE_MAP[selected_range_label]

# ---------------------------------------------------------------------------
# Run Backend Analytics
# ---------------------------------------------------------------------------
price_df, price_stats = get_prices(df, crop=crop, state=state, market=market, days=days)
comparison_df = compare_markets(df, crop=crop, state=state)
forecast_result = get_forecast(df, crop=crop, state=state, market=market, horizon=7)
hindi_text, summary_engine = get_cached_hindi_summary(
    crop=crop,
    state=state,
    market=market,
    days=days,
    source_label=data_source_label,
    _price_stats=price_stats,
    _comparison_df=comparison_df,
    _forecast_result=forecast_result,
)

latest_date_str = (
    price_stats["latest_date"].strftime("%d %b %Y")
    if price_stats["latest_date"] is not None
    else "N/A"
)

# Subtle Active Context Line
st.markdown(
    f"""
    <div class="context-meta-bar">
        <div class="context-meta-left">
            <span class="context-live-dot"></span>
            <span>Showing <span class="context-highlight">{format_crop_label(crop)}</span> in <span class="context-highlight">{market}, {state}</span></span>
            <span>•</span>
            <span>Updated {latest_date_str}</span>
        </div>
        <div>AGMARKNET Ready &nbsp;•&nbsp; {len(df):,} Records</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Top 4-Tile Executive KPI Strip
# ---------------------------------------------------------------------------
latest_price_val = price_stats["latest_price"]
latest_rate_display = f"₹{latest_price_val:,.0f}" if latest_price_val is not None else "N/A"

if not comparison_df.empty and latest_price_val is not None:
    top_row_kpi = comparison_df.iloc[0]
    top_mkt_kpi = str(top_row_kpi["market"])
    top_prc_kpi = float(top_row_kpi["modal_price"])
    spread_val = top_prc_kpi - float(latest_price_val)
    if top_mkt_kpi == market or spread_val <= 0:
        best_mkt_display = top_mkt_kpi
        best_mkt_sub = f"Top paying in {state} (₹{top_prc_kpi:,.0f}/qtl)"
    else:
        best_mkt_display = f"+₹{spread_val:,.0f} / qtl"
        best_mkt_sub = f"Higher at {top_mkt_kpi} (₹{top_prc_kpi:,.0f})"
else:
    best_mkt_display = "N/A"
    best_mkt_sub = "No regional comparison"

if forecast_result["success"] and latest_price_val is not None:
    day7_price = float(forecast_result["forecast_df"]["predicted_price"].iloc[-1])
    delta_fc = day7_price - float(latest_price_val)
    pct_fc = (delta_fc / float(latest_price_val) * 100.0) if latest_price_val else 0.0
    arrow = "▲" if delta_fc > 5 else ("▼" if delta_fc < -5 else "◆")
    fc_headline = f"{arrow} ₹{day7_price:,.0f}"
    fc_sub = f"{delta_fc:+,.0f} ({pct_fc:+.1f}%) over 7 days"
    mae_val = float(forecast_result["metrics"]["model_mae"])
    mae_headline = f"±₹{mae_val:,.0f} / qtl"
    mae_sub = (
        "Beats Naive Baseline"
        if forecast_result["metrics"]["outperformed_baseline"]
        else "Cautious Trend Signal"
    )
else:
    fc_headline = "N/A"
    fc_sub = "Need more history"
    mae_headline = "N/A"
    mae_sub = "Validation unavailable"

st.markdown(
    f"""
    <div class="exec-kpi-strip">
        <div class="exec-kpi-card">
            <div class="exec-kpi-label">Latest Modal Price / ताज़ा भाव</div>
            <div class="exec-kpi-value accent">{latest_rate_display} <span style="font-size:0.78rem;font-weight:600;opacity:0.8;">/ qtl</span></div>
            <div class="exec-kpi-sub">{market}, {state}</div>
        </div>
        <div class="exec-kpi-card">
            <div class="exec-kpi-label">Best Nearby Opportunity</div>
            <div class="exec-kpi-value secondary">{best_mkt_display}</div>
            <div class="exec-kpi-sub">{best_mkt_sub}</div>
        </div>
        <div class="exec-kpi-card">
            <div class="exec-kpi-label">7-Day AI Outlook</div>
            <div class="exec-kpi-value">{fc_headline}</div>
            <div class="exec-kpi-sub">{fc_sub}</div>
        </div>
        <div class="exec-kpi-card">
            <div class="exec-kpi-label">Model Error Band (MAE)</div>
            <div class="exec-kpi-value">{mae_headline}</div>
            <div class="exec-kpi-sub">{mae_sub}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 2x2 Bento Analytics Grid
# ---------------------------------------------------------------------------
row1_col1, row1_col2 = st.columns(2, gap="medium")
row2_col1, row2_col2 = st.columns(2, gap="medium")

# ===========================================================================
# CARD 1: Historical Price Trend
# ===========================================================================
with row1_col1:
    with st.container(border=True):
        st.markdown(
            """
            <div class="card-header">
                <span class="card-title-en">📈 Historical Price Trend</span>
                <span class="card-title-hi">ऐतिहासिक भाव रुझान</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not price_df.empty:
            st.markdown(
                f"""
                <div class="kpi-grid">
                    <div class="kpi-box">
                        <div class="kpi-label">Latest / ताज़ा</div>
                        <div class="kpi-value">₹{price_stats['latest_price']:,.0f}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-label">Average / औसत</div>
                        <div class="kpi-value">₹{price_stats['avg_price']:,.0f}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-label">Min – Max</div>
                        <div class="kpi-value">₹{price_stats['min_price']:,.0f}–₹{price_stats['max_price']:,.0f}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-label">Records</div>
                        <div class="kpi-value">N = {price_stats['record_count']}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            fig_hist = go.Figure()
            fig_hist.add_trace(
                go.Scatter(
                    x=price_df["date"],
                    y=price_df["modal_price"],
                    mode="lines",
                    name="Modal Price",
                    line=dict(color=t["accent"], width=2.6),
                    fill="tozeroy",
                    fillcolor=t["hist_fill"],
                    hovertemplate="<b>%{x|%d %b %Y}</b><br>Modal Price: ₹%{y:,.0f}/quintal<extra></extra>",
                )
            )
            fig_hist.update_layout(
                height=290,
                font=dict(color=t["text_secondary"], size=11),
                margin=dict(l=8, r=8, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis_title="₹ / Quintal",
                xaxis_title=None,
                yaxis=dict(
                    gridcolor=t["chart_grid"],
                    tickprefix="₹",
                    fixedrange=True,
                    automargin=True,
                ),
                xaxis=dict(showgrid=False, fixedrange=True, automargin=True),
                dragmode=False,
                showlegend=False,
            )
            st.plotly_chart(fig_hist, use_container_width=True, config=PLOTLY_CONFIG)
        else:
            st.warning("No historical records found for this selection.")

# ===========================================================================
# CARD 2: Nearby Mandi Comparison
# ===========================================================================
with row1_col2:
    with st.container(border=True):
        st.markdown(
            """
            <div class="card-header">
                <span class="card-title-en">🏪 Nearby Mandi Comparison</span>
                <span class="card-title-hi">आस-पास की मंडियों की तुलना</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not comparison_df.empty:
            top_row = comparison_df.iloc[0]
            top_market = str(top_row["market"])
            top_price = float(top_row["modal_price"])
            selected_price = price_stats["latest_price"] or top_price
            diff = top_price - selected_price

            if top_market == market or diff <= 0:
                delta_msg = f"<b>{market}</b> is currently offering the highest price in {state}."
            else:
                delta_msg = (
                    f"<b>{top_market}</b> (₹{top_price:,.0f}/qtl) is "
                    f"<b>+₹{diff:,.0f}/quintal higher</b> than {market} (₹{selected_price:,.0f}/qtl)."
                )

            st.markdown(
                f"""
                <div class="highest-badge">
                    <span class="highest-tag">Highest / सबसे अधिक</span>
                    {delta_msg}
                </div>
                """,
                unsafe_allow_html=True,
            )

            plot_comp = comparison_df.sort_values("modal_price", ascending=True).copy()
            bar_colors = []
            text_labels = []
            for _, row in plot_comp.iterrows():
                if row["is_highest"]:
                    bar_colors.append(t["secondary"])
                    text_labels.append(f"₹{row['modal_price']:,.0f} ★")
                elif row["market"] == market:
                    bar_colors.append(t["accent"])
                    text_labels.append(f"₹{row['modal_price']:,.0f} (Selected)")
                else:
                    bar_colors.append(t["bar_other"])
                    text_labels.append(f"₹{row['modal_price']:,.0f}")

            fig_comp = go.Figure(
                go.Bar(
                    x=plot_comp["modal_price"],
                    y=plot_comp["market"],
                    orientation="h",
                    marker=dict(color=bar_colors, line=dict(width=0)),
                    text=text_labels,
                    textposition="outside",
                    textfont=dict(color=t["text_primary"], size=11),
                    cliponaxis=False,
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Latest Modal Price: ₹%{x:,.0f}/quintal<extra></extra>"
                    ),
                )
            )
            max_x = float(plot_comp["modal_price"].max()) * 1.38
            fig_comp.update_layout(
                height=295,
                font=dict(color=t["text_secondary"], size=11),
                margin=dict(l=6, r=12, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(
                    title="Latest Modal Price (₹ / Quintal)",
                    range=[0, max_x],
                    gridcolor=t["chart_grid"],
                    tickprefix="₹",
                    fixedrange=True,
                    automargin=True,
                ),
                yaxis=dict(title=None, fixedrange=True, automargin=True),
                dragmode=False,
                showlegend=False,
            )
            st.plotly_chart(fig_comp, use_container_width=True, config=PLOTLY_CONFIG)
        else:
            st.warning("No nearby mandis available for comparison in this state.")

# ===========================================================================
# CARD 3: 7-Day Price Forecast
# ===========================================================================
with row2_col1:
    with st.container(border=True):
        st.markdown(
            """
            <div class="card-header">
                <span class="card-title-en">🔮 7-Day Price Forecast</span>
                <span class="card-title-hi">आगामी 7 दिनों का अनुमानित भाव</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if forecast_result["success"]:
            hist_30 = forecast_result["history_df"]
            fc_df = forecast_result["forecast_df"]
            m = forecast_result["metrics"]

            last_hist_date = hist_30["date"].iloc[-1]
            last_hist_price = hist_30["modal_price"].iloc[-1]
            today_iso = pd.Timestamp(last_hist_date).strftime("%Y-%m-%d")

            fc_dates = [last_hist_date] + fc_df["date"].tolist()
            fc_prices = [last_hist_price] + fc_df["predicted_price"].tolist()
            fc_upper = [last_hist_price] + fc_df["upper_bound"].tolist()
            fc_lower = [last_hist_price] + fc_df["lower_bound"].tolist()

            fig_fc = go.Figure()

            fig_fc.add_trace(
                go.Scatter(
                    x=fc_dates + fc_dates[::-1],
                    y=fc_upper + fc_lower[::-1],
                    fill="toself",
                    fillcolor=t["fc_band"],
                    line=dict(color="rgba(255,255,255,0)"),
                    hoverinfo="skip",
                    name="± MAE Range",
                )
            )

            fig_fc.add_trace(
                go.Scatter(
                    x=hist_30["date"],
                    y=hist_30["modal_price"],
                    mode="lines",
                    name="Actual (30d)",
                    line=dict(color=t["accent"], width=2.6),
                    hovertemplate="<b>%{x|%d %b}</b><br>Actual: ₹%{y:,.0f}/qtl<extra></extra>",
                )
            )

            fig_fc.add_trace(
                go.Scatter(
                    x=fc_dates,
                    y=fc_prices,
                    mode="lines+markers",
                    name="7-Day Forecast",
                    line=dict(color=t["secondary"], width=2.6, dash="dash"),
                    marker=dict(size=6, color=t["secondary"]),
                    hovertemplate="<b>%{x|%d %b}</b><br>Forecast: ₹%{y:,.0f}/qtl<extra></extra>",
                )
            )

            fig_fc.add_shape(
                type="line",
                x0=today_iso,
                x1=today_iso,
                y0=0,
                y1=1,
                yref="paper",
                line=dict(color=t["today_line"], width=1.5, dash="dot"),
            )
            fig_fc.add_annotation(
                x=today_iso,
                y=1.03,
                yref="paper",
                text="Today / आज",
                showarrow=False,
                font=dict(size=11, color=t["text_secondary"]),
            )

            fig_fc.update_layout(
                height=280,
                font=dict(color=t["text_secondary"], size=11),
                margin=dict(l=8, r=8, t=24, b=8),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(
                    title="₹ / Quintal",
                    gridcolor=t["chart_grid"],
                    tickprefix="₹",
                    fixedrange=True,
                    automargin=True,
                ),
                xaxis=dict(showgrid=False, fixedrange=True, automargin=True),
                dragmode=False,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.30,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=10, color=t["text_secondary"]),
                ),
            )
            st.plotly_chart(fig_fc, use_container_width=True, config=PLOTLY_CONFIG)

            verdict_text = (
                "✅ Linear Regression **outperformed** the 7-day Naive Baseline on chronological test data."
                if m["outperformed_baseline"]
                else "⚠️ Linear Regression **did not beat** the 7-day Naive Baseline on this series — treat the trend cautiously."
            )
            with st.expander("🔍 Technical Validation & Model Transparency (MAE)", expanded=False):
                st.markdown(
                    f"""
- **Validation Strategy:** Strict chronological 80/20 split (no random shuffling; test period starts `{m['split_date']}`, Train = `{m['train_samples']}` days, Test = `{m['test_samples']}` days).
- **ML Model (Linear Regression) Test MAE:** `₹{m['model_mae']:,.2f} / quintal`
- **Naive Baseline (`lag_7`: next week = today's price) Test MAE:** `₹{m['baseline_mae']:,.2f} / quintal`
- **Result:** {verdict_text}
                    """
                )
        else:
            st.warning(forecast_result["error"])

# ===========================================================================
# CARD 4: Simple Hindi Summary
# ===========================================================================
with row2_col2:
    with st.container(border=True):
        st.markdown(
            """
            <div class="card-header">
                <span class="card-title-en">🗣️ Simple Hindi Summary</span>
                <span class="card-title-hi">आसान हिंदी में सारांश</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        formatted_hindi_html = hindi_text.replace("\n\n", "<br><br>").replace("\n", "<br>")
        st.markdown(
            f"""
            <div class="hindi-card-body">
                {formatted_hindi_html}
                <div>
                    <span class="disclaimer-pill">
                        यह केवल अनुमान है — निर्णय सहायता के लिए (गैर-गारंटी)
                    </span>
                    <div class="disclaimer-sub">
                        Indicative estimate only — for decision support, not a price guarantee • Engine: {summary_engine}
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# Frameless Big-Company Legal Footer & Terms & Conditions (No Box)
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="legal-footer">
        <div class="legal-footer-header">
            <div>
                <div class="legal-brand">MandiMitra <span>मंडी मित्र</span></div>
                <div class="legal-tagline">AI-Powered Agricultural Market Price Intelligence • Active Source: {data_source_label}</div>
            </div>
            <div class="legal-team">
                <div><b>Built by</b> Tanmay Agarwal, Nancy Kushwaha, Khushi Garg &amp; Pushkar Kumar Gupta</div>
                <div style="color:{t['text_muted']}; margin-top:0.15rem;">Galgotias University • Greater Noida, India</div>
            </div>
        </div>
        <div class="legal-section-title">Terms &amp; Conditions • Important Disclaimers (नियम, शर्तें और अस्वीकरण)</div>
        <div class="legal-grid">
            <div>
                <div class="legal-col-title">1. Ownership &amp; Copyright</div>
                <p class="legal-col-body">
                    The MandiMitra (मंडी मित्र) platform, interface, analytics pipeline, and original content are owned by Tanmay Agarwal. Unauthorized commercial use, reproduction, or redistribution without prior written permission is prohibited.
                </p>
            </div>
            <div>
                <div class="legal-col-title">2. Decision Support Only</div>
                <p class="legal-col-body">
                    All historical trends, nearby mandi comparisons, and 7-day machine learning projections are statistical estimates intended strictly for informational and decision-support use (यह केवल अनुमान है — गैर-गारंटी), not guaranteed market prices.
                </p>
            </div>
            <div>
                <div class="legal-col-title">3. Data &amp; Excluded Costs</div>
                <p class="legal-col-body">
                    Wholesale modal prices (₹/quintal) follow AGMARKNET / data.gov.in formats (with offline synthetic fallback when no CSV is uploaded) and exclude transport costs, mandi commissions, weighing fees, and crop quality or grade differences.
                </p>
            </div>
            <div>
                <div class="legal-col-title">4. Limitation of Liability</div>
                <p class="legal-col-body">
                    Farmers and traders should independently verify live auction prices at their local mandi before selling. Tanmay Agarwal and the project team are not liable for any financial loss or market fluctuation arising from use of this site.
                </p>
            </div>
        </div>
        <div class="legal-bottom-bar">
            <div class="legal-copyright">© 2026 Tanmay Agarwal. All Rights Reserved.</div>
            <div>By using MandiMitra, you agree to the Terms &amp; Conditions and disclaimers stated above.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)