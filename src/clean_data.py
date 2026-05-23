"""
clean_data.py
Transforms raw openFDA JSON into analysis-ready CSVs.
"""

import json
import logging
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

RAW_DIR = Path(__file__).parents[1] / "data" / "raw"
PROCESSED_DIR = Path(__file__).parents[1] / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def load_raw(name: str) -> list[dict]:
    path = RAW_DIR / f"{name}.json"
    with open(path) as f:
        return json.load(f)


# --- Drug Events (FAERS adverse event reports) ---

def clean_drug_events(records: list[dict]) -> pd.DataFrame:
    rows = []
    for r in records:
        patient = r.get("patient", {})
        drugs = patient.get("drug", [])
        reactions = [rx.get("reactionmeddrapt", "") for rx in patient.get("reaction", [])]
        for drug in drugs:
            rows.append({
                "report_id": r.get("safetyreportid"),
                "receive_date": r.get("receivedate"),
                "serious": r.get("serious"),
                "drug_name": drug.get("medicinalproduct", "").upper(),
                "drug_role": drug.get("drugindication", ""),
                "reactions": "; ".join(reactions),
                "country": r.get("occurcountry"),
            })
    df = pd.DataFrame(rows)
    df["receive_date"] = pd.to_datetime(df["receive_date"], format="%Y%m%d", errors="coerce")
    df["serious"] = df["serious"].map({"1": True, "2": False})
    return df


# --- Enforcement (recalls) ---

def clean_enforcement(records: list[dict]) -> pd.DataFrame:
    keep = [
        "recall_number", "status", "recall_initiation_date",
        "recalling_firm", "product_description", "reason_for_recall",
        "classification", "voluntary_mandated", "distribution_pattern",
        "product_quantity", "city", "state",
    ]
    df = pd.DataFrame(records)[keep] if records else pd.DataFrame(columns=keep)
    df["recall_initiation_date"] = pd.to_datetime(
        df["recall_initiation_date"], format="%Y%m%d", errors="coerce"
    )
    return df


def run():
    for name, cleaner in [
        ("drug_events", clean_drug_events),
        ("drug_enforcement", clean_enforcement),
    ]:
        try:
            records = load_raw(name)
            df = cleaner(records)
            out = PROCESSED_DIR / f"{name}.csv"
            df.to_csv(out, index=False)
            log.info("Wrote %d rows to %s", len(df), out)
        except FileNotFoundError:
            log.warning("Raw file for '%s' not found — run fetch_openfda.py first", name)


if __name__ == "__main__":
    run()
