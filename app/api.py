from fastapi import FastAPI

from app.database import (
    indicator_history,
    init_db,
    latest_import,
    latest_indicator,
    latest_prediction,
    national_summary,
    prediction_history,
    prices_by_state,
    recent_news,
    recent_prices,
)
from app.logging_config import configure_logging
from app.ml_model import decode_features
from app.pipeline import run_pipeline
from app.reports import export_report
from app.scheduler import start_scheduler


configure_logging()
init_db()

app = FastAPI(
    title="Gasolina IA API",
    description="API para coleta, analise e previsao de tendencia do preco da gasolina.",
    version="2.0.0",
)


@app.on_event("startup")
def startup() -> None:
    start_scheduler()


@app.get("/health", tags=["sistema"])
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/dashboard", tags=["dashboard"])
def dashboard() -> dict:
    prediction = latest_prediction()
    return {
        "resumo_gasolina": national_summary(),
        "indicador_atual": latest_indicator(),
        "previsao_atual": prediction,
        "features": decode_features(prediction),
        "ultima_importacao": latest_import(),
        "noticias": recent_news(12),
        "historico_previsoes": prediction_history(20),
        "historico_indicadores": indicator_history(40),
        "precos_por_estado": prices_by_state(),
        "coletas_recentes": recent_prices(20),
    }


@app.post("/api/coletar", tags=["coleta"])
def collect_and_predict() -> dict:
    return run_pipeline()


@app.get("/api/previsao", tags=["ia"])
def current_prediction() -> dict:
    prediction = latest_prediction()
    return {"previsao": prediction, "features": decode_features(prediction)}


@app.get("/api/historico", tags=["historico"])
def history(limit: int = 50) -> dict:
    return {
        "previsoes": prediction_history(limit),
        "indicadores": indicator_history(limit),
        "noticias": recent_news(limit),
    }


@app.get("/api/fontes", tags=["fontes"])
def sources() -> dict:
    indicator = latest_indicator() or {}
    return {
        "fontes_consultadas": indicator.get("source_summary"),
        "ultima_importacao": latest_import(),
    }


@app.post("/api/relatorio", tags=["relatorios"])
def report() -> dict:
    return {"arquivo": export_report()}
