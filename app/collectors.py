import json
import logging
import xml.etree.ElementTree as ET
from urllib.parse import quote_plus

import requests

from app.anp_client import download_csv, parse_anp_rows
from app.cache import ttl_cache
from app.config import (
    ANP_DATA_URL,
    CACHE_TTL_SECONDS,
    DEFAULT_BRENT_USD,
    DEFAULT_USD_BRL,
    DEFAULT_WTI_USD,
    HTTP_TIMEOUT_SECONDS,
    NEWS_QUERIES,
    NEWS_RSS_URL,
    USD_BRL_URL,
    YAHOO_CHART_URL,
)
from app.database import (
    count_prices,
    delete_source,
    finish_import,
    insert_indicator,
    insert_news,
    insert_prices,
    latest_indicator,
    national_summary,
    now_iso,
    start_import,
)
from app.nlp import score_news_text


logger = logging.getLogger(__name__)


def collect_all() -> dict:
    result = {
        "fuel_rows": collect_fuel_prices(),
        "indicator_rows": 0,
        "news_rows": 0,
    }
    result["indicator_rows"] = collect_economic_indicators()
    result["news_rows"] = collect_news()
    return result


def collect_fuel_prices() -> int:
    run_id = start_import(ANP_DATA_URL)
    try:
        csv_text = download_csv(ANP_DATA_URL, timeout=HTTP_TIMEOUT_SECONDS)
        rows = parse_anp_rows(csv_text, ANP_DATA_URL)
        delete_source("amostra_local")
        inserted = insert_prices(rows)
        finish_import(run_id, "success", inserted, f"{len(rows)} linhas lidas da ANP")
        return inserted
    except Exception as exc:  # noqa: BLE001
        logger.warning("Falha ao coletar precos ANP: %s", exc)
        sample_rows = _sample_rows() if count_prices() == 0 else []
        inserted = insert_prices(sample_rows) if sample_rows else 0
        suffix = " Base local de exemplo aplicada." if sample_rows else " Dados existentes preservados."
        finish_import(run_id, "fallback", inserted, f"Falha ao consultar ANP: {exc}.{suffix}")
        return inserted


def collect_economic_indicators() -> int:
    summary = national_summary()
    previous = latest_indicator() or {}
    usd_brl = _safe_fetch("dolar", fetch_usd_brl, previous.get("usd_brl") or DEFAULT_USD_BRL)
    brent_usd = _safe_fetch(
        "brent",
        lambda: fetch_oil_price("BZ=F"),
        previous.get("brent_usd") or DEFAULT_BRENT_USD,
    )
    wti_usd = _safe_fetch(
        "wti",
        lambda: fetch_oil_price("CL=F"),
        previous.get("wti_usd") or DEFAULT_WTI_USD,
    )
    indicator = {
        "collected_at": now_iso(),
        "usd_brl": usd_brl,
        "brent_usd": brent_usd,
        "wti_usd": wti_usd,
        "gasoline_avg_brl": summary.get("avg_price"),
        "gasoline_samples": summary.get("total_rows") or 0,
        "source_summary": json.dumps(
            {
                "dolar": USD_BRL_URL,
                "petroleo": "Yahoo Finance chart API: BZ=F e CL=F",
                "fallback_petroleo": "DEFAULT_BRENT_USD e DEFAULT_WTI_USD quando API limitar consulta",
                "gasolina": ANP_DATA_URL,
            },
            ensure_ascii=False,
        ),
    }
    return insert_indicator(indicator)


def collect_news() -> int:
    rows = []
    for query in NEWS_QUERIES:
        try:
            rows.extend(fetch_news(query))
        except Exception as exc:  # noqa: BLE001
            logger.warning("Falha ao coletar noticias para query=%s: %s", query, exc)
    return insert_news(rows)


@ttl_cache(CACHE_TTL_SECONDS)
def fetch_usd_brl() -> float | None:
    response = requests.get(USD_BRL_URL, timeout=HTTP_TIMEOUT_SECONDS)
    response.raise_for_status()
    data = response.json()
    value = data.get("USDBRL", {}).get("bid")
    return float(value) if value else None


@ttl_cache(CACHE_TTL_SECONDS)
def fetch_oil_price(symbol: str) -> float | None:
    url = YAHOO_CHART_URL.format(symbol=quote_plus(symbol))
    response = requests.get(url, timeout=HTTP_TIMEOUT_SECONDS)
    response.raise_for_status()
    data = response.json()
    result = data["chart"]["result"][0]
    closes = result["indicators"]["quote"][0]["close"]
    valid = [close for close in closes if close is not None]
    return float(valid[-1]) if valid else None


@ttl_cache(CACHE_TTL_SECONDS)
def fetch_news(query: str) -> list[dict]:
    url = NEWS_RSS_URL.format(query=quote_plus(query))
    response = requests.get(url, timeout=HTTP_TIMEOUT_SECONDS)
    response.raise_for_status()
    root = ET.fromstring(response.content)
    rows = []
    for item in root.findall(".//item")[:15]:
        title = _xml_text(item, "title")
        link = _xml_text(item, "link")
        source = _xml_text(item, "source")
        published = _xml_text(item, "pubDate")
        scores = score_news_text(title)
        rows.append(
            {
                "collected_at": now_iso(),
                "title": title,
                "url": link,
                "source": source or "Google News RSS",
                "published_at": published,
                "query": query,
                **scores,
            }
        )
    return rows


def _xml_text(item: ET.Element, tag: str) -> str:
    found = item.find(tag)
    return (found.text or "").strip() if found is not None else ""


def _safe_fetch(name: str, func, fallback):
    try:
        return func()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Falha ao consultar indicador %s: %s", name, exc)
        return fallback


def _sample_rows() -> list[dict]:
    source = "amostra_local"
    return [
        {
            "region": "SE",
            "state": "SP",
            "city": "SAO PAULO",
            "station_name": "POSTO EXEMPLO CENTRO",
            "product": "GASOLINA C",
            "collected_at": "2026-05-22",
            "sale_price": 5.89,
            "purchase_price": None,
            "source_url": source,
        },
        {
            "region": "SE",
            "state": "RJ",
            "city": "RIO DE JANEIRO",
            "station_name": "POSTO EXEMPLO PRAIA",
            "product": "GASOLINA C",
            "collected_at": "2026-05-22",
            "sale_price": 6.14,
            "purchase_price": None,
            "source_url": source,
        },
        {
            "region": "NE",
            "state": "BA",
            "city": "SALVADOR",
            "station_name": "POSTO EXEMPLO AVENIDA",
            "product": "GASOLINA C",
            "collected_at": "2026-05-22",
            "sale_price": 6.02,
            "purchase_price": None,
            "source_url": source,
        },
    ]
