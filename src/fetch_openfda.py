"""
fetch_openfda.py
Paginated extraction from the openFDA REST API.
Endpoints: drug/event, drug/enforcement, drug/label, drug/ndc
"""

import os
import time
import json
import logging
from pathlib import Path
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

BASE_URL = "https://api.fda.gov"
API_KEY = os.getenv("OPENFDA_API_KEY", "")
RAW_DIR = Path(__file__).parents[1] / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

ENDPOINTS = {
    "drug_events": "/drug/event.json",
    "drug_enforcement": "/drug/enforcement.json",
    "drug_labels": "/drug/label.json",
}


def build_params(search: str, limit: int = 100, skip: int = 0) -> dict:
    params = {"search": search, "limit": limit, "skip": skip}
    if API_KEY:
        params["api_key"] = API_KEY
    return params


def fetch_endpoint(name: str, endpoint: str, search: str, max_records: int = 1000) -> list[dict]:
    """
    Fetch up to max_records results from a given openFDA endpoint.
    Handles pagination and rate limiting automatically.
    """
    records = []
    skip = 0
    limit = 100

    while skip < max_records:
        params = build_params(search, limit=min(limit, max_records - skip), skip=skip)
        url = BASE_URL + endpoint
        try:
            resp = requests.get(url, params=params, timeout=30)
            resp.raise_for_status()
        except requests.HTTPError as exc:
            if resp.status_code == 404:
                log.warning("No results for search '%s' on %s", search, name)
                break
            raise exc

        data = resp.json()
        results = data.get("results", [])
        if not results:
            break

        records.extend(results)
        log.info("[%s] fetched %d records (total: %d)", name, len(results), len(records))
        skip += len(results)

        # Respect rate limits: 240 req/min unauthenticated
        time.sleep(0.25 if API_KEY else 0.5)

    return records


def save_raw(name: str, records: list[dict]) -> Path:
    out_path = RAW_DIR / f"{name}.json"
    with open(out_path, "w") as f:
        json.dump(records, f, indent=2)
    log.info("Saved %d records to %s", len(records), out_path)
    return out_path


def run(search: str = "receivedate:[20230101+TO+20251231]", max_records: int = 500):
    for name, endpoint in ENDPOINTS.items():
        records = fetch_endpoint(name, endpoint, search=search, max_records=max_records)
        save_raw(name, records)


if __name__ == "__main__":
    run()
