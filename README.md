<div align="center">

# 🌾 MandiMitra (मंडी मित्र)
### AI-Powered Agricultural Market Price Intelligence System for Indian Farmers

*Empowering farmers with transparent mandi pricing, regional market comparisons, honest ML forecasting, and plain Hindi market guidance.*

<br/>

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive_Charts-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data_Pipeline-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Analytics-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Copyright](https://img.shields.io/badge/Copyright-%C2%A9_2026_Tanmay_Agarwal-1E4D2B?style=for-the-badge)

</div>

---

## 📌 Overview

**MandiMitra (मंडी मित्र)** is a bilingual (**English + Hindi**) agricultural market intelligence web application built for **AI Expo 2026 at Galgotias University**. Designed primarily for farmers across **Bihar and Uttar Pradesh**, the platform bridges the information gap between smallholder farmers and local wholesale traders by transforming raw mandi price data into clear, visual, and actionable insights before harvest sale.

---

## 📸 Application Screenshots

### Dashboard Overview — Historical Price Trend & Nearby Mandi Comparison
![MandiMitra Dashboard Overview](assets/dashboard_overview.png)

### 7-Day ML Forecast (with MAE Transparency) & Offline Hindi Summary
![MandiMitra Forecast and Hindi Summary](assets/forecast_and_hindi.png)

---

## 🚜 Why MandiMitra Is Better Suited for Local Farmers

Traditional agricultural portals (such as raw government spreadsheets and multi-level data tables) are built for analysts, not farmers standing at a mandi gate. MandiMitra bridges that last-mile usability gap:

| Challenge on Traditional Portals | How MandiMitra Solves It |
| :--- | :--- |
| English-only tables packed with raw numbers | **Bilingual (English + Hindi) interface** with a 4-line plain Hindi summary card |
| Hard to compare prices across nearby districts | **One-glance Mandi Comparison chart** highlighting the highest-paying market and exact `₹/quintal` gain |
| Only shows past records with no forward signal | **7-day ML price outlook** with an honest shaded error range (`± MAE`) |
| Overconfident "black-box" AI predictions | **Transparent MAE benchmarking** against a Naive Baseline + explicit non-guarantee disclaimer |
| Fails completely when rural internet drops | **100% offline-capable architecture** (local CSV support + offline Hindi NLG engine) |

### Major Advantages
- **Zero-Jargon Decision Support:** Farmers do not need to interpret statistics—Card 4 translates every graph into four simple Hindi sentences covering today's rate, the best nearby mandi, and the 7-day trend.
- **Stronger Bargaining Power:** Knowing the latest wholesale modal price and nearby mandi spread prevents distress selling below fair market value.
- **Radical Forecasting Honesty:** Uses strict chronological validation (zero data leakage) and openly tells the user whether the ML model actually outperformed a simple naive forecast.
- **Plug-and-Play Government Data:** Supports direct live uploads of official **AGMARKNET / data.gov.in** CSV exports with automatic column and Indian date (`DD/MM/YYYY`) normalization.

---

## 🏗️ System Architecture

MandiMitra follows a **modular, decoupled architecture** separating data ingestion, ML analytics, natural language generation, and the presentation layer:

```mermaid
flowchart LR
    subgraph Input["1. Data Layer"]
        A["AGMARKNET / data.gov.in CSV<br/>(Live Upload or Local File)"]
        B["400-Day Realistic Seed Generator<br/>(Offline Zero-Failure Fallback)"]
    end

    subgraph Loader["2. Ingestion & Cleaning (src/data_loader.py)"]
        C["Schema Normalization<br/>ISO & DD/MM/YYYY Date Parsing<br/>Deduplication & Validation"]
    end

    subgraph Backend["3. Decoupled Analytics Engine (src/analytics.py)"]
        D["get_prices()<br/>Time-Series & KPIs"]
        E["compare_markets()<br/>State-Wide Mandi Ranking"]
        F["get_forecast()<br/>Lag Features + 80/20 Split<br/>Linear Regression vs Naive MAE"]
    end

    subgraph NLG["4. Language Layer (src/hindi_summary.py)"]
        G["Offline Hindi NLG Engine<br/>+ Optional Gemini/OpenAI Hook"]
    end

    subgraph UI["5. Presentation Layer (app.py)"]
        H["Streamlit 2x2 Bilingual Dashboard<br/>Interactive Plotly Charts & Farmer Cards"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> G
    F --> G
    D --> H
    E --> H
    F --> H
    G --> H