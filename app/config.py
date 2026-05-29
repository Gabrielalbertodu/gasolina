from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
REPORT_DIR = BASE_DIR / "reports"
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", DATA_DIR / "gasolina.sqlite3"))

ANP_DATA_URL = os.getenv(
    "ANP_DATA_URL",
    "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/"
    "arquivos/shpc/qus/ultimas-4-semanas-gasolina-etanol.csv",
)

USD_BRL_URL = os.getenv(
    "USD_BRL_URL",
    "https://economia.awesomeapi.com.br/json/last/USD-BRL",
)
YAHOO_CHART_URL = os.getenv(
    "YAHOO_CHART_URL",
    "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=5d&interval=1d",
)
NEWS_RSS_URL = os.getenv(
    "NEWS_RSS_URL",
    "https://news.google.com/rss/search?q={query}&hl=pt-BR&gl=BR&ceid=BR:pt-419",
)

NEWS_QUERIES = [
    query.strip()
    for query in os.getenv(
        "NEWS_QUERIES",
        "petroleo guerra sancoes OPEP,oil war sanctions OPEC,crise diplomatica petroleo,economia global petroleo",
    ).split(",")
    if query.strip()
]

API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_BASE_URL = os.getenv("API_BASE_URL", f"http://{API_HOST}:{API_PORT}")

SCHEDULE_MORNING = os.getenv("SCHEDULE_MORNING", "08:00")
SCHEDULE_NIGHT = os.getenv("SCHEDULE_NIGHT", "20:00")
TIMEZONE = os.getenv("TIMEZONE", "America/Sao_Paulo")

CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "900"))
HTTP_TIMEOUT_SECONDS = int(os.getenv("HTTP_TIMEOUT_SECONDS", "30"))

DEFAULT_USD_BRL = float(os.getenv("DEFAULT_USD_BRL", "5.20"))
DEFAULT_BRENT_USD = float(os.getenv("DEFAULT_BRENT_USD", "82.00"))
DEFAULT_WTI_USD = float(os.getenv("DEFAULT_WTI_USD", "78.00"))
