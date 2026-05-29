import re
import unicodedata


RISK_WORDS = {
    "guerra": 2.0,
    "war": 2.0,
    "sancao": 1.7,
    "sanction": 1.7,
    "opep": 1.5,
    "opec": 1.5,
    "corte": 1.2,
    "cut": 1.2,
    "ataque": 1.5,
    "attack": 1.5,
    "crise": 1.2,
    "embargo": 1.6,
    "conflito": 1.3,
    "tensao": 1.0,
    "alta": 0.8,
    "surge": 0.9,
}

RELIEF_WORDS = {
    "queda": -1.0,
    "recuo": -0.9,
    "acordo": -1.2,
    "peace": -1.4,
    "paz": -1.4,
    "demanda menor": -1.0,
    "recession": -0.7,
    "recessao": -0.7,
    "aumento de oferta": -1.1,
}


def score_news_text(text: str) -> dict:
    normalized = _normalize(text)
    tokens = re.findall(r"[a-z0-9]+", normalized)
    token_text = " ".join(tokens)

    risk = 0.0
    sentiment = 0.0
    for word, weight in RISK_WORDS.items():
        if _normalize(word) in token_text:
            risk += weight
            sentiment += weight / 2
    for word, weight in RELIEF_WORDS.items():
        if _normalize(word) in token_text:
            risk += weight
            sentiment += weight

    return {
        "risk_score": round(max(risk, -5.0), 3),
        "sentiment_score": round(max(min(sentiment, 5.0), -5.0), 3),
    }


def _normalize(text: str) -> str:
    value = unicodedata.normalize("NFKD", text or "")
    value = "".join(char for char in value if not unicodedata.combining(char))
    return value.lower()
