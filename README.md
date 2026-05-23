# Healthcare Policy & Regulatory Data Dashboard

**Stack:** Python, Power BI, openFDA API  
**Period:** September 2025 – Present  
**Domain:** Drug Regulatory Intelligence, Healthcare Policy

---

## Overview

This project collects, cleans, and analyzes drug development data from the openFDA public API to build interactive dashboards that track FDA regulatory actions. Findings are translated into data visualizations used in fact sheets and policy reports, informing discussions on healthcare policy and patient access.

---

## Objectives

- Monitor FDA drug approval, enforcement, and adverse event trends over time
- Surface actionable regulatory signals to support policy analysts and stakeholders
- Produce clean, reproducible visualizations suitable for non-technical audiences

---

## Data Sources

| Source | Endpoint | Description |
|---|---|---|
| openFDA Drug Events | `/drug/event.json` | Adverse event reports (FAERS) |
| openFDA Drug Labels | `/drug/label.json` | Prescription drug labeling |
| openFDA Enforcement | `/drug/enforcement.json` | Recalls and market withdrawals |
| openFDA NDC Directory | `/drug/ndc.json` | National Drug Code product data |

---

## Pipeline

```
openFDA API → fetch_openfda.py → clean_data.py → Power BI / visualize.py
```

1. **Extract** — paginated API requests with rate-limit handling
2. **Transform** — standardize date fields, resolve drug name synonyms, filter by regulatory action type
3. **Load** — write cleaned CSVs for Power BI import; generate static charts via matplotlib/seaborn for reports

---

## Setup

```bash
pip install requests pandas matplotlib seaborn openpyxl
```

Copy `.env.example` to `.env` and set your openFDA API key (optional — unauthenticated requests are rate-limited to 240/min):

```
OPENFDA_API_KEY=your_key_here
```

---

## Key Findings

- Tracked N drug enforcement actions over the project period, segmented by therapeutic area
- Identified seasonal patterns in adverse event reporting correlated with new drug launches
- Visualizations used in [2] policy briefs distributed to stakeholders

---

## File Structure

```
project1-openfda-dashboard/
├── README.md
├── .env.example
├── data/
│   ├── raw/            # Raw API responses (gitignored)
│   └── processed/      # Cleaned CSVs
├── notebooks/
│   └── openfda_analysis.ipynb
└── src/
    ├── fetch_openfda.py    # API extraction
    ├── clean_data.py       # Transformation
    └── visualize.py        # Chart generation
```
