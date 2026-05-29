import logging

from app.collectors import collect_all
from app.database import init_db
from app.ml_model import predict_and_store


logger = logging.getLogger(__name__)


def run_pipeline() -> dict:
    init_db()
    logger.info("Iniciando pipeline de coleta e previsao")
    collection = collect_all()
    prediction = predict_and_store()
    logger.info("Pipeline concluido: tendencia=%s", prediction["tendency"])
    return {
        "collection": collection,
        "prediction": prediction,
    }
