import json

import numpy as np
import pandas as pd

from app.database import indicator_history, latest_indicator, recent_news


FEATURE_COLUMNS = [
    "usd_brl",
    "brent_usd",
    "wti_usd",
    "gasoline_avg_brl",
    "news_risk_avg",
    "news_sentiment_avg",
    "news_count",
    "gasoline_change_pct",
    "oil_avg_usd",
]


def build_feature_frame() -> pd.DataFrame:
    indicator = latest_indicator() or {}
    indicators = indicator_history(limit=8)
    news = recent_news(limit=50)

    df_indicators = pd.DataFrame(indicators)
    df_news = pd.DataFrame(news)

    current = {
        "usd_brl": indicator.get("usd_brl"),
        "brent_usd": indicator.get("brent_usd"),
        "wti_usd": indicator.get("wti_usd"),
        "gasoline_avg_brl": indicator.get("gasoline_avg_brl"),
        "news_risk_avg": 0.0,
        "news_sentiment_avg": 0.0,
        "news_count": 0,
        "gasoline_change_pct": 0.0,
        "oil_avg_usd": 0.0,
    }

    if not df_news.empty:
        current["news_risk_avg"] = pd.to_numeric(df_news["risk_score"], errors="coerce").fillna(0).mean()
        current["news_sentiment_avg"] = pd.to_numeric(df_news["sentiment_score"], errors="coerce").fillna(0).mean()
        current["news_count"] = len(df_news)

    if not df_indicators.empty:
        for column in ["gasoline_avg_brl", "brent_usd", "wti_usd", "usd_brl"]:
            df_indicators[column] = pd.to_numeric(df_indicators[column], errors="coerce")

        gasoline_series = df_indicators["gasoline_avg_brl"].dropna().sort_index()
        if len(gasoline_series) >= 2:
            previous = gasoline_series.iloc[-2]
            current_value = gasoline_series.iloc[-1]
            if previous:
                current["gasoline_change_pct"] = ((current_value - previous) / previous) * 100

    oil_values = pd.to_numeric(
        pd.Series([current.get("brent_usd"), current.get("wti_usd")]),
        errors="coerce",
    ).dropna()
    current["oil_avg_usd"] = float(oil_values.mean()) if not oil_values.empty else np.nan

    frame = pd.DataFrame([current], columns=FEATURE_COLUMNS)
    frame = clean_feature_frame(frame)
    return frame


def clean_feature_frame(frame: pd.DataFrame) -> pd.DataFrame:
    cleaned = frame.copy()
    for column in FEATURE_COLUMNS:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    defaults = {
        "usd_brl": 5.20,
        "brent_usd": 82.0,
        "wti_usd": 78.0,
        "gasoline_avg_brl": 6.00,
        "news_risk_avg": 0.0,
        "news_sentiment_avg": 0.0,
        "news_count": 0.0,
        "gasoline_change_pct": 0.0,
        "oil_avg_usd": 80.0,
    }
    cleaned = cleaned.fillna(defaults)
    cleaned["news_count"] = np.clip(cleaned["news_count"], 0, 100)
    cleaned["news_risk_avg"] = np.clip(cleaned["news_risk_avg"], -5, 10)
    cleaned["news_sentiment_avg"] = np.clip(cleaned["news_sentiment_avg"], -5, 5)
    return cleaned[FEATURE_COLUMNS]


def features_to_json(frame: pd.DataFrame) -> str:
    record = frame.iloc[0].to_dict()
    return json.dumps(record, ensure_ascii=False)
