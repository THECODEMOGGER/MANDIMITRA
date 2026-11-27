"""Offline-safe Hindi market summary generator with optional Gemini/OpenAI support."""

from __future__ import annotations

import os
from typing import Any

import pandas as pd

CROP_HI = {
    "Potato": "आलू",
    "Onion": "प्याज़",
    "Maize": "मक्का",
}

STATE_HI = {
    "Bihar": "बिहार",
    "Uttar Pradesh": "उत्तर प्रदेश",
}

MARKET_HI = {
    "Patna": "पटना",
    "Muzaffarpur": "मुज़फ़्फ़रपुर",
    "Gaya": "गया",
    "Bhagalpur": "भागलपुर",
    "Purnia": "पूर्णिया",
    "Lucknow": "लखनऊ",
    "Varanasi": "वाराणसी",
    "Agra": "आगरा",
    "Kanpur": "कानपुर",
    "Gorakhpur": "गोरखपुर",
}


def _hi_crop(crop: str) -> str:
    return CROP_HI.get(crop, crop)


def _hi_market(market: str) -> str:
    return MARKET_HI.get(market, market)


def _hi_state(state: str) -> str:
    return STATE_HI.get(state, state)


def _format_inr(value: float) -> str:
    return f"₹{int(round(value)):,}"


def _build_template_summary(
    crop: str,
    state: str,
    market: str,
    price_stats: dict[str, Any],
    comparison_df: pd.DataFrame,
    forecast_result: dict[str, Any],
) -> str:
    """Deterministic, grammatically natural 3–4 line Hindi farmer summary."""
    crop_hi = _hi_crop(crop)
    market_hi = _hi_market(market)
    state_hi = _hi_state(state)

    latest_price = price_stats.get("latest_price")
    if latest_price is None:
        return (
            f"{market_hi} मंडी में {crop_hi} के पर्याप्त आंकड़े उपलब्ध नहीं हैं। "
            "कृपया दूसरी मंडी या समय अवधि चुनें।"
        )

    # Line 1: Today's price in the chosen mandi
    line_1 = (
        f"आज {market_hi} मंडी में {crop_hi} का मॉडल भाव लगभग "
        f"{_format_inr(latest_price)} प्रति क्विंटल है।"
    )

    # Line 2: Highest-paying nearby mandi comparison
    if not comparison_df.empty:
        top_row = comparison_df.iloc[0]
        top_market = str(top_row["market"])
        top_price = float(top_row["modal_price"])
        top_market_hi = _hi_market(top_market)
        diff = top_price - latest_price

        if top_market == market or diff <= 0:
            line_2 = (
                f"फिलहाल {state_hi} की तुलना की गई मंडियों में {market_hi} मंडी ही "
                f"सबसे अधिक भाव ({_format_inr(top_price)}/क्विंटल) दे रही है।"
            )
        else:
            line_2 = (
                f"आस-पास की मंडियों में {top_market_hi} मंडी अभी सबसे ऊँचा भाव "
                f"{_format_inr(top_price)} प्रति क्विंटल दे रही है, जो {market_hi} से "
                f"{_format_inr(diff)} प्रति क्विंटल अधिक है।"
            )
    else:
        line_2 = f"अन्य नज़दीकी मंडियों के तुलनात्मक भाव अभी उपलब्ध नहीं हैं।"

    # Line 3: 7-day indicative price direction and range
    if forecast_result.get("success"):
        m = forecast_result["metrics"]
        direction = m.get("direction", "stable")
        f_min = _format_inr(m["forecast_min"])
        f_max = _format_inr(m["forecast_max"])

        if direction == "up":
            trend_text = "हल्की तेज़ी (बढ़ने)"
        elif direction == "down":
            trend_text = "हल्की गिरावट (कम होने)"
        else:
            trend_text = "स्थिर रहने"

        line_3 = (
            f"आगामी 7 दिनों में {crop_hi} के भाव में {trend_text} का संकेत है "
            f"और अनुमानित दायरा {f_min} से {f_max} प्रति क्विंटल के बीच रह सकता है।"
        )
    else:
        line_3 = "आगामी 7 दिनों का अनुमान निकालने के लिए और अधिक ऐतिहासिक डेटा आवश्यक है।"

    # Line 4: Practical decision-support reminder
    line_4 = (
        "बिक्री से पहले मंडी खर्च, किराया और फसल की गुणवत्ता को ध्यान में रखकर स्थानीय मंडी से ताज़ा भाव की पुष्टि अवश्य करें।"
    )

    return f"{line_1}\n\n{line_2}\n\n{line_3}\n\n{line_4}"


def _try_llm_summary(prompt_text: str) -> str | None:
    """Optional LLM refinement if GEMINI_API_KEY or OPENAI_API_KEY is configured."""
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if gemini_key:
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=gemini_key)
            resp = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt_text,
            )
            if resp and resp.text:
                return resp.text.strip()
        except Exception:
            pass

    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        try:
            from openai import OpenAI  # type: ignore

            client = OpenAI(api_key=openai_key)
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt_text}],
                temperature=0.3,
                max_tokens=220,
            )
            text = resp.choices[0].message.content
            if text:
                return text.strip()
        except Exception:
            pass

    return None


def generate_hindi_summary(
    crop: str,
    state: str,
    market: str,
    price_stats: dict[str, Any],
    comparison_df: pd.DataFrame,
    forecast_result: dict[str, Any],
    use_llm_if_available: bool = False,
) -> tuple[str, str]:
    """
    Generate a simple 3–4 line Hindi summary for farmers.
    Defaults to 100% offline template generation for zero-failure demo reliability.

    Returns:
        (summary_text, engine_label)
    """
    template_text = _build_template_summary(
        crop=crop,
        state=state,
        market=market,
        price_stats=price_stats,
        comparison_df=comparison_df,
        forecast_result=forecast_result,
    )

    if use_llm_if_available and (
        os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or os.getenv("OPENAI_API_KEY")
    ):
        prompt = (
            "Rewrite the following agricultural market update into 3 to 4 very simple, "
            "respectful Hindi sentences for an Indian farmer. Preserve all numbers exactly, "
            "do not guarantee prices, and return only the Hindi text:\n\n"
            f"{template_text}"
        )
        llm_text = _try_llm_summary(prompt)
        if llm_text:
            return llm_text, "AI-Assisted Hindi Engine"

    return template_text, "Offline Hindi Template Engine"