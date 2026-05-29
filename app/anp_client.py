import csv
import io
from datetime import datetime
from urllib.request import Request, urlopen


def download_csv(url: str, timeout: int = 45) -> str:
    request = Request(url, headers={"User-Agent": "gasolina-trabalho/2.0"})
    with urlopen(request, timeout=timeout) as response:
        content = response.read()

    for encoding in ("utf-8-sig", "latin-1"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    return content.decode("latin-1", errors="replace")


def parse_anp_rows(csv_text: str, source_url: str) -> list[dict]:
    sample = csv_text[:4096]
    delimiter = ";" if sample.count(";") >= sample.count(",") else ","
    reader = csv.DictReader(io.StringIO(csv_text), delimiter=delimiter)
    rows = []

    for raw in reader:
        product = _pick(raw, "Produto").upper()
        if "GASOLINA" not in product:
            continue

        sale_price = _parse_decimal(_pick(raw, "Valor de Venda"))
        if sale_price is None:
            continue

        rows.append(
            {
                "region": _pick(raw, "Regiao - Sigla", "Região - Sigla"),
                "state": _pick(raw, "Estado - Sigla", "Estado").upper(),
                "city": _pick(raw, "Municipio", "Município").upper(),
                "station_name": _pick(raw, "Revenda", "Nome da Revenda"),
                "product": product,
                "collected_at": _parse_date(_pick(raw, "Data da Coleta")),
                "sale_price": sale_price,
                "purchase_price": _parse_decimal(_pick(raw, "Valor de Compra")),
                "source_url": source_url,
            }
        )

    return [row for row in rows if row["state"] and row["city"] and row["collected_at"]]


def _pick(row: dict, *names: str) -> str:
    normalized = {_normalize(key): value for key, value in row.items()}
    for name in names:
        value = normalized.get(_normalize(name), "")
        if value is not None:
            return str(value).strip()
    return ""


def _normalize(value: str) -> str:
    return value.strip().lower().replace("\ufeff", "")


def _parse_decimal(value: str) -> float | None:
    if not value:
        return None
    cleaned = value.replace(".", "").replace(",", ".").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def _parse_date(value: str) -> str:
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    return value.strip()
