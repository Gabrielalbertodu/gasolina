from app.database import init_db
from app.logging_config import configure_logging
from app.pipeline import run_pipeline


def main() -> None:
    configure_logging()
    init_db()
    result = run_pipeline()
    prediction = result["prediction"]
    print(
        "Pipeline concluido: "
        f"tendencia={prediction['tendency']} "
        f"confianca={prediction['confidence']:.2%}"
    )


if __name__ == "__main__":
    main()
