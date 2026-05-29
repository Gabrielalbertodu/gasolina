from datetime import datetime

import pandas as pd

from app.config import REPORT_DIR
from app.database import indicator_history, prediction_history, recent_news


def export_report() -> str:
    REPORT_DIR.mkdir(exist_ok=True)
    path = REPORT_DIR / f"relatorio_gasolina_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    with pd.ExcelWriter(path) as writer:
        pd.DataFrame(prediction_history(200)).to_excel(writer, sheet_name="previsoes", index=False)
        pd.DataFrame(indicator_history(200)).to_excel(writer, sheet_name="indicadores", index=False)
        pd.DataFrame(recent_news(200)).to_excel(writer, sheet_name="noticias", index=False)
    return str(path)
