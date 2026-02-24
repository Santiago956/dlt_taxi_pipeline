# NYC Taxi dlt Pipeline

This project ingests NYC taxi trip data from a REST API into DuckDB using `dlt`, and provides a marimo notebook for quick analysis with Ibis.

## Project files

- `taxi_pipeline.py` — dlt REST API pipeline
- `taxi_insights_notebook.py` — marimo notebook (Ibis + Plotly)
- `requirements.txt` — Python dependencies

## Data source

- Base URL: `https://us-central1-dlthub-analytics.cloudfunctions.net/data_engineering_zoomcamp_api`
- Pagination: page-based JSON, `limit=1000`, stops on empty page

## Setup

```bash
python -m pip install -r requirements.txt
```

## Run the pipeline

```bash
python taxi_pipeline.py
```

This creates/updates:

- Local database: `taxi_pipeline.duckdb` (ignored by git)
- Pipeline dataset/table managed by `dlt`

## Open the notebook

Edit mode:

```bash
marimo edit taxi_insights_notebook.py
```

App mode:

```bash
marimo run taxi_insights_notebook.py
```

## Example questions answered

- Total tips generated
- Proportion of credit-card trips
- Daily trip volume trends
- Fare distribution and payment mix

## Notes

- Secrets should go in `.dlt/secrets.toml` (gitignored)
- DuckDB files (`*.duckdb`) are gitignored
