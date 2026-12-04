# Evening Loss-Prevention Navigator

## What the app is for
A loss-prevention manager responsible for CVS stores in Los Angeles must decide where extra evening security attention (18:00–24:00) is most needed. This app ranks LAPD reporting districts by the evening shoplifting and robbery offenses reported in them, so the manager can shortlist the districts to investigate first. It is an independent USC student project built on public LAPD data; it is not a CVS Health product, and a district rank is not a store-level risk score.

## Live app
**https://dso576-project-m1.streamlit.app/**

The live app opens without signing in and runs the code and data in this repository.

## Demo video
`demo.mp4`, in the root folder of this repository (about 5 minutes, recorded on the live app above).

## Data the app uses
- **Source:** LAPD NIBRS Offenses, City of Los Angeles open data portal: https://data.lacity.org/d/k7nn-b2ep (downloaded 2026-09-08; 471,285 offense rows; 143,447,698 bytes).
- **What the app reads:** `data/processed/offenses.parquet` (35,798 rows) and `data/processed/metadata.json`, both committed to this repository. They keep only shoplifting (NIBRS code 23C) and robbery (code 120) rows and the columns the app needs. No download is needed to run the app or the tests.
- **Period shown:** offenses that occurred from 1 Feb 2025 to 31 Jul 2026, between 18:00 and 23:59. January 2025 is left out because of LAPD's reporting break that month.
- **Counts are charged offense rows** (one police report can hold more than one offense), not distinct reports, CVS incidents or actual crime.
- To rebuild the processed file from the publisher's file (optional, about 143 MB download): `uv run python scripts/prepare_data.py --refresh`.

## How to run the app (from a fresh clone)
You need Git and [uv](https://docs.astral.sh/uv/getting-started/installation/) (macOS: `curl -LsSf https://astral.sh/uv/install.sh | sh`; Windows PowerShell: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`). uv installs the right Python version and every package for you.

```bash
git clone https://github.com/christiancabello-usc/dso576-project-M1.git
cd dso576-project-M1
uv sync
uv run streamlit run app.py
```

The app opens at http://localhost:8501 (Topanga, most recent 3 months, combined offenses). Stop it with Ctrl+C.

Without uv (Python 3.11 or later):

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
streamlit run app.py
```

## How to run the tests
From the repository folder:

```bash
uv run pytest
```

(Without uv, with the virtual environment above active: `python -m pytest`.) All tests should pass; they read the committed data file and need no download.

## Independent check of the main results
`verify_main_results.py` recomputes the main results from the publisher's original file without using the app's code. Part 3 of `validation.pdf` says where to get that file, gives the command and shows the output.

## Files handed in
- `README.md` (this file)
- `validation.pdf`: design, cases, results, and tests and hardening
- `response-letter.pdf`: our answer to each item of the MVP feedback
- `demo.mp4`: the demo video
