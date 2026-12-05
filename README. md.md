# Evening Loss-Prevention Navigator

A Streamlit decision-support app for prioritizing Los Angeles LAPD reporting districts for additional evening loss-prevention attention. It ranks reported **shoplifting** and **robbery** offense rows from public LAPD NIBRS data for the 18:00–23:59 window.

This is an independent USC student project. It is not a CVS Health product, and its rankings are not store-level risk scores or recommendations to deploy security at a particular store.

## Live app

<https://dso576-project-m1.streamlit.app/>

The deployed app uses the code and processed data snapshot committed to this repository.

## Demo video

<https://youtu.be/kWBuGgE7SDQ>

## What the app does

- Lets a user select one or more LAPD Areas and one of three reproducible occurrence-date periods.
- Ranks the top 10 reporting districts by one of three measures: combined offenses, robbery first, or weighted priority (one robbery = three points).
- Shows full-period area totals, a ranked table, a chart, and a CSV download of the displayed shortlist.
- Optionally accepts a verified CVS store-to-district mapping. With a mapping, it shows matched-store counts, offenses per mapped store, and the status/rank of every uploaded store row.

The available periods are bounded by the configured complete end month (currently July 2026): May–July 2026, August 2025–July 2026, and the full available period of February 2025–July 2026.

## Data and methodology

| Item | Current value |
| --- | --- |
| Source | [LAPD NIBRS Offenses, City of Los Angeles](https://data.lacity.org/d/k7nn-b2ep) |
| Source snapshot downloaded | 2026-09-08 |
| Committed app snapshot | `data/processed/offenses.parquet` (35,798 rows) |
| Full source size | 471,285 unique charged-offense rows; 143,447,698 bytes |
| Included offense codes | Shoplifting `23C`; robbery `120` |
| Time window | Occurrence time from 18:00 through 23:59, local Los Angeles time |
| Full-period occurrence dates | 2025-02-01 through 2026-07-31 |

Important interpretation notes:

- Counts are charged offense rows. They are not unique police reports, actual crime, CVS incidents, loss amounts, or a causal estimate of security effectiveness.
- January 2025 is excluded because of a LAPD reporting break.
- The configured end month is checked against prior monthly reporting volume. July 2026 passed that check, but results may still change as LAPD data are revised or late reports arrive.
- The app excludes records with missing or invalid occurrence dates or times. It does not impute missing values.
- When more than one Area is selected, the ranking is one combined cross-Area shortlist. Ties use documented offense-count tie breakers, then area/district identifiers.

## Run locally

### With uv (recommended)

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then from a terminal:

```bash
git clone https://github.com/christiancabello-usc/dso576-project-M1.git
cd dso576-project-M1
uv sync
uv run streamlit run app.py
```

Open <http://localhost:8501>. Stop the server with `Ctrl+C`.

### With Python and pip

Python 3.11 or newer is required.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
streamlit run app.py
```

The processed snapshot is committed, so starting the app and running the tests do not require a data download.

## Use a store mapping

Store-level features are disabled until a verified UTF-8 CSV is uploaded in the sidebar. Start with [`templates/cvs_store_mapping_template.csv`](templates/cvs_store_mapping_template.csv). The CSV must have these exact headers:

```csv
store_id,store_name,address,area_name,rpt_dist_no
```

`area_name` must be an LAPD Area name (the app accepts normal spacing/capitalization and `North Hollywood`), and `rpt_dist_no` is normalized to four digits. Blank, invalid, unmatched, unselected, zero-offense, and outside-top-10 rows remain visible in **Mapped store status** so mapping issues are not silently hidden. The included [`templates/rita_store_example.csv`](templates/rita_store_example.csv) is a fictional example, not a real store list.

Without a mapping, the app deliberately does not recommend individual stores or calculate offenses per CVS store.

## Tests

Run the complete test suite from the repository root:

```bash
uv run pytest
```

Or, with the virtual environment above active:

```bash
python -m pytest
```

Tests use the committed processed snapshot and need no network connection.

## Refresh the public-data snapshot

Refreshing is optional. It downloads the current public source (roughly 143 MB), validates it, creates the compact Parquet snapshot and metadata, and prints a configuration check:

```bash
uv run python scripts/prepare_data.py --refresh
```

To prepare from a CSV already on disk instead of downloading:

```bash
uv run python scripts/prepare_data.py --source /path/to/lapd_nibrs_offenses.csv
```

After a refresh, review the printed end-month completeness check. If needed, update `configs/default.toml` so `start`, `end`, and `default_area` reflect the reviewed snapshot; then run the tests. Raw downloads are intentionally ignored by Git, while `data/processed/offenses.parquet` and `data/processed/metadata.json` are the versioned app inputs.

## Independently verify the main results

`verify_main_results.py` recomputes the principal checks directly from the original LAPD CSV and does not import the application modules. Pass the path to that original CSV:

```bash
uv run python verify_main_results.py /path/to/lapd_nibrs_offenses.csv
```

It prints the source hash, row counts, and check results for the opening view and the named validation cases. See [`validation.pdf`](validation.pdf) for the full validation record.

## Repository guide

- `app.py` — Streamlit entry point.
- `src/` — loading, filtering, ranking, defaults, and UI code.
- `configs/default.toml` — current default Area and full-period dates.
- `data/processed/` — committed compact snapshot and source/quality metadata.
- `scripts/prepare_data.py` — source download, validation, and snapshot builder.
- `templates/` — store-mapping template and fictional example.
- `tests/` — automated tests.
- `screenshots/final/` — captured validation examples.
- `validation.pdf` — design, case evidence, test results, and hardening record.
- `response-letter.pdf` — numbered responses to MVP feedback.
- `demo.mp4` — final app demonstration video.
- `docs/` — supporting design, data, case, development, and archived-validation material.
- `submission/` — the prepared Brightspace submission ZIP.

## Additional project material

The files in `docs/` document the project’s development and review history. They are supporting course materials rather than required runtime inputs.
