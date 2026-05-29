import json
from datetime import datetime

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.database import insert_prediction
from app.processing import FEATURE_COLUMNS, build_feature_frame, features_to_json


LABELS = ["alta", "queda", "estabilidade"]


def predict_and_store() -> dict:
    features = build_feature_frame()
    model = train_bootstrap_model()
    probabilities = model.predict_proba(features)[0]
    classes = list(model.classes_)
    probability_map = {label: float(probabilities[classes.index(label)]) for label in classes}
    tendency = max(probability_map, key=probability_map.get)
    confidence = probability_map[tendency]

    row = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "tendency": tendency,
        "confidence": round(confidence, 4),
        "prob_up": round(probability_map.get("alta", 0.0), 4),
        "prob_down": round(probability_map.get("queda", 0.0), 4),
        "prob_stable": round(probability_map.get("estabilidade", 0.0), 4),
        "explanation": explain_prediction(tendency, features),
        "features_json": features_to_json(features),
    }
    row["id"] = insert_prediction(row)
    return row


def train_bootstrap_model() -> Pipeline:
    # Base sintetica inicial para MVP academico: codifica regras economicas simples.
    rng = np.random.default_rng(42)
    records = []
    labels = []
    for _ in range(900):
        usd = rng.normal(5.2, 0.45)
        brent = rng.normal(82, 12)
        wti = brent - rng.normal(4, 3)
        gasoline = rng.normal(6.0, 0.55)
        risk = rng.normal(1.0, 1.8)
        sentiment = rng.normal(0.2, 1.2)
        news_count = rng.integers(4, 60)
        change = rng.normal(0, 2.0)
        oil_avg = (brent + wti) / 2

        pressure = (
            0.55 * (usd - 5.2)
            + 0.035 * (oil_avg - 80)
            + 0.28 * risk
            + 0.22 * change
            + 0.10 * sentiment
        )
        if pressure > 1.0:
            label = "alta"
        elif pressure < -0.8:
            label = "queda"
        else:
            label = "estabilidade"

        records.append([usd, brent, wti, gasoline, risk, sentiment, news_count, change, oil_avg])
        labels.append(label)

    frame = pd.DataFrame(records, columns=FEATURE_COLUMNS)
    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )
    model.fit(frame, labels)
    return model


def explain_prediction(tendency: str, features: pd.DataFrame) -> str:
    row = features.iloc[0].to_dict()
    parts = [
        f"dolar={row['usd_brl']:.2f}",
        f"brent={row['brent_usd']:.2f}",
        f"wti={row['wti_usd']:.2f}",
        f"risco_noticias={row['news_risk_avg']:.2f}",
        f"variacao_gasolina={row['gasoline_change_pct']:.2f}%",
    ]
    return f"Tendencia {tendency} calculada com " + ", ".join(parts)


def decode_features(prediction: dict | None) -> dict:
    if not prediction:
        return {}
    try:
        return json.loads(prediction.get("features_json") or "{}")
    except json.JSONDecodeError:
        return {}
