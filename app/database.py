import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Iterable

from app.config import DATABASE_PATH, DATA_DIR, LOG_DIR, REPORT_DIR


SCHEMA = """
CREATE TABLE IF NOT EXISTS fuel_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    region TEXT,
    state TEXT NOT NULL,
    city TEXT NOT NULL,
    station_name TEXT,
    product TEXT NOT NULL,
    collected_at TEXT NOT NULL,
    sale_price REAL NOT NULL,
    purchase_price REAL,
    source_url TEXT NOT NULL,
    imported_at TEXT NOT NULL,
    UNIQUE(state, city, station_name, product, collected_at, sale_price)
);

CREATE TABLE IF NOT EXISTS import_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    source_url TEXT NOT NULL,
    status TEXT NOT NULL,
    rows_imported INTEGER DEFAULT 0,
    message TEXT
);

CREATE TABLE IF NOT EXISTS economic_indicators (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    collected_at TEXT NOT NULL,
    usd_brl REAL,
    brent_usd REAL,
    wti_usd REAL,
    gasoline_avg_brl REAL,
    gasoline_samples INTEGER DEFAULT 0,
    source_summary TEXT,
    UNIQUE(collected_at)
);

CREATE TABLE IF NOT EXISTS news_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    collected_at TEXT NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    source TEXT,
    published_at TEXT,
    query TEXT,
    risk_score REAL DEFAULT 0,
    sentiment_score REAL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    tendency TEXT NOT NULL,
    confidence REAL NOT NULL,
    prob_up REAL NOT NULL,
    prob_down REAL NOT NULL,
    prob_stable REAL NOT NULL,
    explanation TEXT,
    features_json TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fuel_prices_product_date
ON fuel_prices(product, collected_at);

CREATE INDEX IF NOT EXISTS idx_fuel_prices_state_city
ON fuel_prices(state, city);

CREATE INDEX IF NOT EXISTS idx_indicators_collected
ON economic_indicators(collected_at);

CREATE INDEX IF NOT EXISTS idx_news_collected
ON news_items(collected_at);

CREATE INDEX IF NOT EXISTS idx_predictions_created
ON predictions(created_at);
"""


@contextmanager
def connect():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    LOG_DIR.mkdir(exist_ok=True)
    REPORT_DIR.mkdir(exist_ok=True)
    with connect() as conn:
        conn.executescript(SCHEMA)


def start_import(source_url: str) -> int:
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO import_runs (started_at, source_url, status) VALUES (?, ?, ?)",
            (now_iso(), source_url, "running"),
        )
        return int(cursor.lastrowid)


def finish_import(run_id: int, status: str, rows_imported: int, message: str = "") -> None:
    with connect() as conn:
        conn.execute(
            """
            UPDATE import_runs
            SET finished_at = ?, status = ?, rows_imported = ?, message = ?
            WHERE id = ?
            """,
            (now_iso(), status, rows_imported, message[:900], run_id),
        )


def insert_prices(rows: Iterable[dict]) -> int:
    inserted = 0
    with connect() as conn:
        for row in rows:
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO fuel_prices (
                    region, state, city, station_name, product, collected_at,
                    sale_price, purchase_price, source_url, imported_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row.get("region"),
                    row["state"],
                    row["city"],
                    row.get("station_name"),
                    row["product"],
                    row["collected_at"],
                    row["sale_price"],
                    row.get("purchase_price"),
                    row["source_url"],
                    now_iso(),
                ),
            )
            inserted += cursor.rowcount
    return inserted


def insert_indicator(row: dict) -> int:
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT OR REPLACE INTO economic_indicators (
                collected_at, usd_brl, brent_usd, wti_usd, gasoline_avg_brl,
                gasoline_samples, source_summary
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["collected_at"],
                row.get("usd_brl"),
                row.get("brent_usd"),
                row.get("wti_usd"),
                row.get("gasoline_avg_brl"),
                row.get("gasoline_samples", 0),
                row.get("source_summary", ""),
            ),
        )
        return cursor.rowcount


def insert_news(rows: Iterable[dict]) -> int:
    inserted = 0
    with connect() as conn:
        for row in rows:
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO news_items (
                    collected_at, title, url, source, published_at, query,
                    risk_score, sentiment_score
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row["collected_at"],
                    row["title"],
                    row["url"],
                    row.get("source"),
                    row.get("published_at"),
                    row.get("query"),
                    row.get("risk_score", 0),
                    row.get("sentiment_score", 0),
                ),
            )
            inserted += cursor.rowcount
    return inserted


def insert_prediction(row: dict) -> int:
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO predictions (
                created_at, tendency, confidence, prob_up, prob_down,
                prob_stable, explanation, features_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["created_at"],
                row["tendency"],
                row["confidence"],
                row["prob_up"],
                row["prob_down"],
                row["prob_stable"],
                row.get("explanation", ""),
                row["features_json"],
            ),
        )
        return int(cursor.lastrowid)


def delete_source(source_url: str) -> int:
    with connect() as conn:
        cursor = conn.execute("DELETE FROM fuel_prices WHERE source_url = ?", (source_url,))
        return cursor.rowcount


def count_prices() -> int:
    with connect() as conn:
        row = conn.execute("SELECT COUNT(*) AS total FROM fuel_prices").fetchone()
        return int(row["total"])


def latest_import() -> dict | None:
    return fetch_one("SELECT * FROM import_runs ORDER BY id DESC LIMIT 1")


def latest_indicator() -> dict | None:
    return fetch_one("SELECT * FROM economic_indicators ORDER BY collected_at DESC LIMIT 1")


def latest_prediction() -> dict | None:
    return fetch_one("SELECT * FROM predictions ORDER BY id DESC LIMIT 1")


def prediction_history(limit: int = 50) -> list[dict]:
    return fetch_all("SELECT * FROM predictions ORDER BY id DESC LIMIT ?", (limit,))


def indicator_history(limit: int = 60) -> list[dict]:
    return fetch_all(
        "SELECT * FROM economic_indicators ORDER BY collected_at DESC LIMIT ?",
        (limit,),
    )


def recent_news(limit: int = 30) -> list[dict]:
    return fetch_all("SELECT * FROM news_items ORDER BY id DESC LIMIT ?", (limit,))


def national_summary() -> dict:
    row = fetch_one(
        """
        SELECT
            COUNT(*) AS total_rows,
            ROUND(AVG(sale_price), 3) AS avg_price,
            ROUND(MIN(sale_price), 3) AS min_price,
            ROUND(MAX(sale_price), 3) AS max_price,
            MAX(collected_at) AS latest_collection
        FROM fuel_prices
        WHERE product LIKE '%GASOLINA%'
        """
    )
    return row or {}


def prices_by_state(limit: int = 27) -> list[dict]:
    return fetch_all(
        """
        SELECT
            state,
            COUNT(*) AS samples,
            ROUND(AVG(sale_price), 3) AS avg_price,
            ROUND(MIN(sale_price), 3) AS min_price,
            ROUND(MAX(sale_price), 3) AS max_price
        FROM fuel_prices
        WHERE product LIKE '%GASOLINA%'
        GROUP BY state
        ORDER BY avg_price DESC
        LIMIT ?
        """,
        (limit,),
    )


def recent_prices(limit: int = 20) -> list[dict]:
    return fetch_all(
        """
        SELECT state, city, station_name, product, collected_at, sale_price
        FROM fuel_prices
        WHERE product LIKE '%GASOLINA%'
        ORDER BY collected_at DESC, state, city
        LIMIT ?
        """,
        (limit,),
    )


def fetch_all(query: str, params: tuple = ()) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def fetch_one(query: str, params: tuple = ()) -> dict | None:
    with connect() as conn:
        row = conn.execute(query, params).fetchone()
        return dict(row) if row else None


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")
