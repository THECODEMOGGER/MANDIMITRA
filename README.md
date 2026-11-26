# 🌾 MandiMitra (मंडी मित्र)
**An AI-Powered Agricultural Market Price Intelligence System for Indian Farmers**

Built for **AI Expo 2026, Galgotias University**, **MandiMitra** helps farmers—starting with Bihar and neighbouring states—check fair wholesale crop prices before selling to local traders. It combines historical price tracking, nearby mandi comparisons, honest short-term ML forecasting, and plain Hindi market summaries in a clean bilingual dashboard.

---

## ✨ Key Features

- **📈 Historical Price Trend (`ऐतिहासिक भाव रुझान`):** Interactive Plotly area chart showing daily wholesale modal prices (`₹/quintal`) over 30 days, 3 months, 6 months, or 1 year, alongside latest, average, min/max, and observation count (`N`) metrics.
- **🏪 Nearby Mandi Comparison (`आस-पास की मंडियों की तुलना`):** Ranks mandis across the selected state by their latest modal price, highlighting the highest-paying mandi and the exact `₹/quintal` gain over the user's chosen mandi.
- **🔮 7-Day Price Forecast (`आगामी 7 दिनों का अनुमानित भाव`):** Combines 30 days of actual prices with an indicative 7-day forecast and a shaded `± MAE` uncertainty band. Includes an expandable transparency panel comparing the ML model's chronological test MAE against a 7-day Naive Baseline.
- **🗣️ Simple Hindi Summary (`आसान हिंदी में सारांश`):** Converts all charts into a concise 3–4 line Hindi takeaway covering today's rate, the highest-paying nearby mandi, and the 7-day price outlook. Runs 100% offline via a dynamic template engine with optional Gemini/OpenAI API support.
- **📂 Live AGMARKNET CSV Support & Offline Guarantee:** Works out-of-the-box with an auto-generated 400-day realistic seed dataset (Bihar & Uttar Pradesh across Potato, Onion, and Maize) and includes a live sidebar uploader for real **AGMARKNET / data.gov.in** CSV files.

---

## 🧠 Machine Learning & Architecture

The analytics backend (`src/analytics.py`) is fully decoupled from the Streamlit UI (`app.py`) through three core functions: `get_prices()`, `compare_markets()`, and `get_forecast()`.

- **Features:** `lag_1` (previous day price), `lag_7` (previous week price), `rolling_mean_7` (7-day moving average), and `month` (seasonality).
- **Validation:** Strict chronological 80/20 train-test split (no random shuffling to prevent data leakage).
- **Benchmarking:** Evaluates a `scikit-learn` Linear Regression model against a Naive Baseline (`next week price = today's price`) using Mean Absolute Error (**MAE**) and transparently reports whether the ML model outperformed the baseline.

---

## 🛠️ Tech Stack

- **Frontend / Web App:** Streamlit, Custom Bilingual CSS (English + Devanagari)
- **Visualizations:** Plotly
- **Data Processing & ML:** Pandas, NumPy, scikit-learn
- **Hindi NLG:** Offline deterministic template engine + optional Google Gemini / OpenAI API integration

---

## 📁 Project Structure

```text
mandimitra/
├── app.py                          # Streamlit two-zone bilingual dashboard
├── requirements.txt                # Python dependencies
├── data/
│   └── processed/
│       └── mandi_prices.csv        # Auto-generated on first run or real AGMARKNET CSV
└── src/
    ├── __init__.py
    ├── data_loader.py              # AGMARKNET CSV ingestion, cleaning & seed generator
    ├── analytics.py                # get_prices, compare_markets, get_forecast
    └── hindi_summary.py            # Offline Hindi summary engine + optional LLM hook