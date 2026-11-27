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
# Page Config & Theme Constants
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MandiMitra | मंडी मित्र",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

FOREST_GREEN = "#1E4D2B"
HARVEST_GOLD = "#C68B17"
SOFT_BEIGE = "#F7F3E8"
MUTED_SAGE = "#7E9C86"
PAGE_BG = "#F4F1EA"
DARK_TEXT = "#1D2B20"

DATE_RANGE_MAP = {
    "Last 30 days / पिछले 30 दिन": 30,
    "Last 3 months / पिछले 3 महीने": 90,
    "Last 6 months / पिछले 6 महीने": 180,
    "All available (1 year) / पूरा उपलब्ध (1 वर्ष)": 365,
}

# ---------------------------------------------------------------------------
# Custom CSS Styling
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', 'Noto Sans Devanagari', sans-serif;
        color: {DARK_TEXT};
    }}

    .stApp {{
        background-color: {PAGE_BG};
    }}

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {{
        background-color: #FFFFFF;
        border-right: 1px solid #E2DCCB;
    }}

    .sidebar-brand {{
        background: linear-gradient(135deg, {FOREST_GREEN} 0%, #2B673C 100%);
        padding: 1.15rem 1.1rem;
        border-radius: 12px;
        color: #FFFFFF;
        margin-bottom: 1rem;
        box-shadow: 0 3px 10px rgba(30, 77, 43, 0.18);
    }}
    .sidebar-brand h1 {{
        margin: 0;
        font-size: 1.55rem;
        font-weight: 700;
        color: #FFFFFF;
        line-height: 1.2;
    }}
    .sidebar-brand .hindi-sub {{
        color: #F4D58D;
        font-size: 1.05rem;
        font-weight: 600;
        margin-top: 0.15rem;
    }}
    .sidebar-brand .tagline {{
        color: #DCECE0;
        font-size: 0.78rem;
        margin-top: 0.35rem;
    }}

    /* Primary Green Action Button */
    div.stButton > button[kind="primary"] {{
        background-color: {FOREST_GREEN};
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.6rem 1rem;
        width: 100%;
        transition: background-color 0.2s ease;
    }}
    div.stButton > button[kind="primary"]:hover {{
        background-color: #163A20;
        color: #FFFFFF;
    }}

    /* Top Header Banner */
    .top-banner {{
        background-color: #FFFFFF;
        border-left: 6px solid {FOREST_GREEN};
        border-radius: 12px;
        padding: 0.95rem 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.6rem;
    }}
    .top-banner-title {{
        font-size: 1.35rem;
        font-weight: 700;
        color: {FOREST_GREEN};
        margin: 0;
    }}
    .top-banner-sub {{
        font-size: 0.88rem;
        color: #4D5E51;
        margin-top: 0.15rem;
    }}
    .active-pill {{
        background-color: {SOFT_BEIGE};
        border: 1px solid #DFD3B4;
        color: {FOREST_GREEN};
        padding: 0.35rem 0.8rem;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 600;
    }}

    /* Dashboard Cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: #FFFFFF;
        border: 1px solid #E5DFCF !important;
        border-radius: 14px !important;
        padding: 0.55rem 0.75rem 0.75rem 0.75rem;
        box-shadow: 0 2px 10px rgba(30, 77, 43, 0.05);
    }}

    .card-header {{
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        border-bottom: 1px solid #EFEAE0;
        padding-bottom: 0.45rem;
        margin-bottom: 0.65rem;
    }}
    .card-title-en {{
        font-size: 1.05rem;
        font-weight: 700;
        color: {FOREST_GREEN};
    }}
    .card-title-hi {{
        font-size: 0.92rem;
        font-weight: 600;
        color: {HARVEST_GOLD};
    }}

    /* Compact KPI Strip inside Card 1 */
    .kpi-grid {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.5rem;
        margin-bottom: 0.5rem;
    }}
    .kpi-box {{
        background-color: {SOFT_BEIGE};
        border-radius: 9px;
        padding: 0.5rem 0.6rem;
        border: 1px solid #E8DFCA;
    }}
    .kpi-label {{
        font-size: 0.72rem;
        color: #556358;
        font-weight: 600;
    }}
    .kpi-value {{
        font-size: 1.02rem;
        font-weight: 700;
        color: {FOREST_GREEN};
        margin-top: 0.1rem;
    }}

    /* Highest Paying Badge inside Card 2 */
    .highest-badge {{
        background-color: #FDF6E3;
        border: 1px solid #E8C77B;
        border-left: 5px solid {HARVEST_GOLD};
        border-radius: 9px;
        padding: 0.55rem 0.8rem;
        margin-bottom: 0.5rem;
        font-size: 0.87rem;
        color: #4A3506;
    }}
    .highest-tag {{
        display: inline-block;
        background-color: {HARVEST_GOLD};
        color: #FFFFFF;
        font-size: 0.74rem;
        font-weight: 700;
        padding: 0.15rem 0.55rem;
        border-radius: 999px;
        margin-right: 0.45rem;
    }}

    /* Warm Beige Hindi Summary Card (Card 4) */
    .hindi-card-body {{
        background-color: {SOFT_BEIGE};
        border: 1px solid #E2D5B5;
        border-left: 6px solid {HARVEST_GOLD};
        border-radius: 12px;
        padding: 1.15rem 1.2rem;
        font-size: 1.03rem;
        line-height: 1.75;
        color: #1F2A21;
        margin-top: 0.2rem;
        min-height: 235px;
    }}
    .disclaimer-pill {{
        display: inline-block;
        background-color: #FFF6DF;
        border: 1px solid {HARVEST_GOLD};
        color: #7A5207;
        font-size: 0.82rem;
        font-weight: 600;
        padding: 0.4rem 0.9rem;
        border-radius: 999px;
        margin-top: 0.9rem;
    }}
    .disclaimer-sub {{
        font-size: 0.75rem;
        color: #6B7069;
        margin-top: 0.3rem;
    }}

    /* Footer */
    .footer-box {{
        background-color: #FFFFFF;
        border-top: 3px solid {FOREST_GREEN};
        border-radius: 10px;
        padding: 0.95rem 1.2rem;
        margin-top: 1.2rem;
        font-size: 0.82rem;
        color: #4A564D;
        line-height: 1.55;
    }}
    .footer-credits {{
        color: {FOREST_GREEN};
        font-weight: 700;
        margin-bottom: 0.35rem;
    }}
    /* Force high-contrast dark text inside the Technical Validation expander */
    div[data-testid="stExpander"] {{
        background-color: #FFFFFF;
        border: 1px solid #DFD3B4;
        border-radius: 10px;
    }}
    div[data-testid="stExpander"] details summary {{
        background-color: {SOFT_BEIGE};
        color: {FOREST_GREEN} !important;
        border-radius: 9px;
    }}
    div[data-testid="stExpander"] details summary p,
    div[data-testid="stExpander"] details summary svg {{
        color: {FOREST_GREEN} !important;
        fill: {FOREST_GREEN} !important;
        font-weight: 600;
    }}
    div[data-testid="stExpanderDetails"] {{
        background-color: #FFFFFF;
        color: {DARK_TEXT} !important;
    }}
    div[data-testid="stExpanderDetails"] p,
    div[data-testid="stExpanderDetails"] li,
    div[data-testid="stExpanderDetails"] strong {{
        color: {DARK_TEXT} !important;
    }}
    div[data-testid="stExpanderDetails"] code {{
        background-color: #EFE8D8 !important;
        color: {FOREST_GREEN} !important;
        font-weight: 600;
        padding: 0.1rem 0.35rem;
        border-radius: 5px;
    }}

    /* Fix invisible white sidebar labels on white background */
    section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
        color: {DARK_TEXT} !important;
        font-weight: 600;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Data Loading (Cached for default CSV, live reload on upload)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def get_default_data() -> tuple[pd.DataFrame, str]:
    return load_mandi_data()


def format_crop_label(crop: str) -> str:
    hi = CROP_HI.get(crop)
    return f"{crop} ({hi})" if hi else crop


def format_state_label(state: str) -> str:
    hi = STATE_HI.get(state)
    return f"{state} ({hi})" if hi else state


# ---------------------------------------------------------------------------
# Sidebar Controls
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <h1>🌾 MandiMitra</h1>
            <div class="hindi-sub">मंडी मित्र</div>
            <div class="tagline">AI-Powered Agricultural Market Price Intelligence</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_csv = st.file_uploader(
        "Upload AGMARKNET CSV (Optional / वैकल्पिक)",
        type=["csv"],
        help="Drop a real AGMARKNET or data.gov.in CSV live during the demo.",
    )

    try:
        if uploaded_csv is not None:
            df, data_source_label = load_mandi_data(csv_source=uploaded_csv)
            st.success("Loaded uploaded CSV successfully.")
        else:
            df, data_source_label = get_default_data()
    except Exception as exc:
        st.error(f"Could not parse uploaded CSV: {exc}")
        df, data_source_label = get_default_data()

    # Available crops — prioritize Potato, Onion, Maize at the top
    preferred_crops = ["Potato", "Onion", "Maize"]
    all_crops = sorted(df["commodity"].unique().tolist())
    ordered_crops = [c for c in preferred_crops if c in all_crops] + [
        c for c in all_crops if c not in preferred_crops
    ]

    selected_crop = st.selectbox(
        "Select Crop / फसल चुनें",
        options=ordered_crops,
        format_func=format_crop_label,
    )

    # Available states for selected crop — prioritize Bihar first
    available_states = sorted(df[df["commodity"] == selected_crop]["state"].unique().tolist())
    if "Bihar" in available_states:
        available_states.remove("Bihar")
        available_states.insert(0, "Bihar")

    selected_state = st.selectbox(
        "Select State / राज्य चुनें",
        options=available_states,
        format_func=format_state_label,
    )

    # Dynamically filter mandis by State & Crop
    available_markets = sorted(
        df[(df["commodity"] == selected_crop) & (df["state"] == selected_state)]["market"]
        .unique()
        .tolist()
    )
    if "Patna" in available_markets:
        available_markets.remove("Patna")
        available_markets.insert(0, "Patna")

    selected_market = st.selectbox(
        "Select Mandi / मंडी चुनें",
        options=available_markets,
    )

    selected_range_label = st.selectbox(
        "Date Range / समय अवधि",
        options=list(DATE_RANGE_MAP.keys()),
        index=1,  # Default: Last 3 months
    )
    selected_days = DATE_RANGE_MAP[selected_range_label]

    st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)
    show_clicked = st.button("Show insights / जानकारी देखें", type="primary")

    st.markdown("---")
    st.caption(f"**Data Source:** {data_source_label}")
    st.caption(f"**Total Records:** {len(df):,} rows")

# ---------------------------------------------------------------------------
# Sync Active Filter State (auto-populate on first load, update on button click)
# ---------------------------------------------------------------------------
current_selection = {
    "crop": selected_crop,
    "state": selected_state,
    "market": selected_market,
    "days": selected_days,
    "range_label": selected_range_label,
    "source": data_source_label,
}

if "active_filters" not in st.session_state or show_clicked:
    st.session_state["active_filters"] = current_selection
else:
    # If dataset changed (e.g., new CSV uploaded) and stored market no longer exists, refresh safely
    af = st.session_state["active_filters"]
    valid_existing = not df[
        (df["commodity"] == af["crop"])
        & (df["state"] == af["state"])
        & (df["market"] == af["market"])
    ].empty
    if not valid_existing or af.get("source") != data_source_label:
        st.session_state["active_filters"] = current_selection

active = st.session_state["active_filters"]
crop = active["crop"]
state = active["state"]
market = active["market"]
days = active["days"]
range_label = active["range_label"]

# Gentle reminder if sidebar inputs were modified without clicking Show insights yet
if (
    active["crop"] != selected_crop
    or active["state"] != selected_state
    or active["market"] != selected_market
    or active["days"] != selected_days
):
    st.info(
        "Sidebar filters updated — click **Show insights / जानकारी देखें** in the sidebar to refresh the dashboard."
    )

# ---------------------------------------------------------------------------
# Run Decoupled Backend Analytics
# ---------------------------------------------------------------------------
price_df, price_stats = get_prices(df, crop=crop, state=state, market=market, days=days)
comparison_df = compare_markets(df, crop=crop, state=state)
forecast_result = get_forecast(df, crop=crop, state=state, market=market, horizon=7)
hindi_text, summary_engine = generate_hindi_summary(
    crop=crop,
    state=state,
    market=market,
    price_stats=price_stats,
    comparison_df=comparison_df,
    forecast_result=forecast_result,
    use_llm_if_available=True,
)

# ---------------------------------------------------------------------------
# Top Dashboard Header Banner
# ---------------------------------------------------------------------------
latest_date_str = (
    price_stats["latest_date"].strftime("%d %b %Y")
    if price_stats["latest_date"] is not None
    else "N/A"
)
st.markdown(
    f"""
    <div class="top-banner">
        <div>
            <div class="top-banner-title">MandiMitra (मंडी मित्र) — Agricultural Market Price Intelligence</div>
            <div class="top-banner-sub">Fair wholesale mandi price tracking, nearby market comparison & 7-day indicative outlook (₹/Quintal)</div>
        </div>
        <div class="active-pill">
            🌱 {format_crop_label(crop)} &nbsp;|&nbsp; 📍 {market}, {state} &nbsp;|&nbsp; 📅 As of {latest_date_str}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 2x2 Main Dashboard Grid
# ---------------------------------------------------------------------------
row1_col1, row1_col2 = st.columns(2, gap="medium")
row2_col1, row2_col2 = st.columns(2, gap="medium")

# ===========================================================================
# CARD 1 (Top-Left): Historical Price Trend (ऐतिहासिक भाव रुझान)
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
                        <div class="kpi-label">Latest Modal / ताज़ा भाव</div>
                        <div class="kpi-value">₹{price_stats['latest_price']:,.0f}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-label">Period Avg / औसत</div>
                        <div class="kpi-value">₹{price_stats['avg_price']:,.0f}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-label">Min – Max / न्यूनतम–अधिकतम</div>
                        <div class="kpi-value">₹{price_stats['min_price']:,.0f}–₹{price_stats['max_price']:,.0f}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-label">Records / कुल प्रविष्टियाँ</div>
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
                    line=dict(color=FOREST_GREEN, width=2.6),
                    fill="tozeroy",
                    fillcolor="rgba(30, 77, 43, 0.12)",
                    hovertemplate="<b>%{x|%d %b %Y}</b><br>Modal Price: ₹%{y:,.0f}/quintal<extra></extra>",
                )
            )
            fig_hist.update_layout(
                height=295,
                font=dict(color=DARK_TEXT),
                margin=dict(l=12, r=12, t=12, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis_title="₹ / Quintal",
                xaxis_title=None,
                yaxis=dict(gridcolor="#EFEAE0", tickprefix="₹"),
                xaxis=dict(showgrid=False),
                showlegend=False,
            )
            st.plotly_chart(fig_hist, use_container_width=True)
        else:
            st.warning("No historical records found for the selected filter combination.")

# ===========================================================================
# CARD 2 (Top-Right): Nearby Mandi Comparison (आस-पास की मंडियों की तुलना)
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
                delta_msg = f"<b>{market}</b> is currently offering the highest price in {state}!"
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

            # Plot sorted ascending so highest bar sits cleanly at the top
            plot_comp = comparison_df.sort_values("modal_price", ascending=True).copy()
            bar_colors = []
            text_labels = []
            for _, row in plot_comp.iterrows():
                if row["is_highest"]:
                    bar_colors.append(HARVEST_GOLD)
                    text_labels.append(f"₹{row['modal_price']:,.0f} ★")
                elif row["market"] == market:
                    bar_colors.append(FOREST_GREEN)
                    text_labels.append(f"₹{row['modal_price']:,.0f} (Selected)")
                else:
                    bar_colors.append(MUTED_SAGE)
                    text_labels.append(f"₹{row['modal_price']:,.0f}")

            fig_comp = go.Figure(
                go.Bar(
                    x=plot_comp["modal_price"],
                    y=plot_comp["market"],
                    orientation="h",
                    marker=dict(color=bar_colors, line=dict(width=0)),
                    text=text_labels,
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Latest Modal Price: ₹%{x:,.0f}/quintal<extra></extra>"
                    ),
                )
            )
            max_x = float(plot_comp["modal_price"].max()) * 1.24
            fig_comp.update_layout(
                height=300,
                font=dict(color=DARK_TEXT),
                margin=dict(l=10, r=20, t=12, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(
                    title="Latest Modal Price (₹ / Quintal)",
                    range=[0, max_x],
                    gridcolor="#EFEAE0",
                    tickprefix="₹",
                ),
                yaxis=dict(title=None),
                showlegend=False,
            )
            st.plotly_chart(fig_comp, use_container_width=True)
        else:
            st.warning("No nearby mandis available for comparison in this state.")

# ===========================================================================
# CARD 3 (Bottom-Left): 7-Day Price Forecast (आगामी 7 दिनों का अनुमानित भाव)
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

            # Connect forecast line seamlessly from Today's actual price
            fc_dates = [last_hist_date] + fc_df["date"].tolist()
            fc_prices = [last_hist_price] + fc_df["predicted_price"].tolist()
            fc_upper = [last_hist_price] + fc_df["upper_bound"].tolist()
            fc_lower = [last_hist_price] + fc_df["lower_bound"].tolist()

            fig_fc = go.Figure()

            # Uncertainty Band (± MAE)
            fig_fc.add_trace(
                go.Scatter(
                    x=fc_dates + fc_dates[::-1],
                    y=fc_upper + fc_lower[::-1],
                    fill="toself",
                    fillcolor="rgba(198, 139, 23, 0.20)",
                    line=dict(color="rgba(255,255,255,0)"),
                    hoverinfo="skip",
                    name="± MAE Range",
                )
            )

            # Last 30 days actual (solid forest green)
            fig_fc.add_trace(
                go.Scatter(
                    x=hist_30["date"],
                    y=hist_30["modal_price"],
                    mode="lines",
                    name="Actual (30d)",
                    line=dict(color=FOREST_GREEN, width=2.6),
                    hovertemplate="<b>%{x|%d %b}</b><br>Actual: ₹%{y:,.0f}/qtl<extra></extra>",
                )
            )

            # 7-day forecast (dashed harvest gold)
            fig_fc.add_trace(
                go.Scatter(
                    x=fc_dates,
                    y=fc_prices,
                    mode="lines+markers",
                    name="7-Day Forecast",
                    line=dict(color=HARVEST_GOLD, width=2.6, dash="dash"),
                    marker=dict(size=5, color=HARVEST_GOLD),
                    hovertemplate="<b>%{x|%d %b}</b><br>Forecast: ₹%{y:,.0f}/qtl<extra></extra>",
                )
            )

            # Vertical "Today" dashed line (using add_shape + add_annotation for full Plotly/Pandas compatibility)
            fig_fc.add_shape(
                type="line",
                x0=today_iso,
                x1=today_iso,
                y0=0,
                y1=1,
                yref="paper",
                line=dict(color="#6C757D", width=1.6, dash="dot"),
            )
            fig_fc.add_annotation(
                x=today_iso,
                y=1.03,
                yref="paper",
                text="Today / आज",
                showarrow=False,
                font=dict(size=11, color="#495057"),
            )

            fig_fc.update_layout(
                height=275,
                font=dict(color=DARK_TEXT),
                margin=dict(l=12, r=12, t=24, b=8),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(title="₹ / Quintal", gridcolor="#EFEAE0", tickprefix="₹"),
                xaxis=dict(showgrid=False),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.28,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=11),
                ),
            )
            st.plotly_chart(fig_fc, use_container_width=True)

            # Honest Technical Validation Note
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
# CARD 4 (Bottom-Right): Simple Hindi Summary (आसान हिंदी में सारांश)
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
# Footer, Terms & Conditions, and Copyright Notice
# ---------------------------------------------------------------------------
with st.expander("📜 Terms & Conditions & Copyright Notice / नियम, शर्तें और कॉपीराइट", expanded=False):
    st.markdown(
        """
        **Copyright © 2026 Tanmay Agarwal. All Rights Reserved.**

        1. **Ownership:** The MandiMitra (मंडी मित्र) software, user interface, analytics code, and original content are owned by **Tanmay Agarwal**. Unauthorized commercial use, reproduction, or redistribution without prior written permission is prohibited.
        2. **Decision Support Only (No Price Guarantee):** All historical trends, mandi comparisons, and 7-day ML forecasts are statistical estimates intended solely for informational and decision-support purposes (`यह केवल अनुमान है — निर्णय सहायता के लिए`). They are **not** guaranteed market prices.
        3. **Excluded Costs & Quality Variations:** Displayed wholesale modal prices (`₹/quintal`) are based on AGMARKNET / `data.gov.in` formats (or offline demonstration seed data) and exclude transport charges, mandi fees/commissions, weighing charges, and crop quality/grade differences.
        4. **Limitation of Liability:** Farmers and users should independently confirm live auction prices at their local mandi prior to selling. Tanmay Agarwal and the project team are not responsible for any financial loss or market variation resulting from the use of this platform.
        """
    )

st.markdown(
    """
    <div class="footer-box">
        <div class="footer-credits">
            🌾 MandiMitra (मंडी मित्र) • Built for AI Expo 2026, Galgotias University • Team: Tanmay Agarwal, Nancy Kushwaha, Khushi Garg &amp; Pushkar Kumar Gupta
        </div>
        <div style="margin-bottom: 0.35rem; font-weight: 600; color: #1E4D2B;">
            © 2026 Tanmay Agarwal. All Rights Reserved. | By using this site, you agree to the Terms &amp; Conditions above.
        </div>
        <b>Limitations &amp; Important Disclaimers:</b>
        <ul style="margin: 0.3rem 0 0 1.1rem; padding: 0;">
            <li><b>Data Source:</b> Based on AGMARKNET / data.gov.in wholesale modal prices (₹/quintal). When no local CSV is present, a realistic synthetic seed dataset is automatically generated for offline demonstration.</li>
            <li><b>Real-World Costs Excluded:</b> Wholesale modal prices do not reflect transportation costs, mandi commissions/fees, weighing charges, or crop quality/grade differences.</li>
            <li><b>Non-Guaranteed Forecasts:</b> All 7-day price projections are statistical estimates for decision support only and must not be treated as a price guarantee.</li>
        </ul>
    </div>
    """,
    unsafe_allow_html=True,
)