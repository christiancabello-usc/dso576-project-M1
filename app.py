"""Run with: streamlit run app.py"""
from pathlib import Path
import streamlit as st
from src.data import load_prepared
from src.setup import load_defaults
from src.filter import filter_offenses
from src.rank import summarize_areas, rank_districts
from src.view import attach_candidate_stores, select_controls, render_results, store_status

ROOT = Path(__file__).resolve().parent

@st.cache_data(show_spinner=False)
def area_summary(offenses, start, end):
    return summarize_areas(offenses, start, end)

def main():
    defaults = load_defaults(ROOT / 'configs/default.toml')
    prepared = ROOT / 'data/processed/offenses.parquet'
    metadata_path = ROOT / 'data/processed/metadata.json'
    snapshot_version = (prepared.stat().st_mtime_ns, metadata_path.stat().st_mtime_ns)
    offenses, metadata = load_prepared(prepared, metadata_path, snapshot_version)
    initial_areas = area_summary(offenses, defaults.start, defaults.end)
    selected, measure, start, end, mapping = select_controls(defaults, initial_areas)
    if not selected:
        st.stop()
    areas = area_summary(offenses, start, end)
    combined = len(selected) > 1
    filtered = filter_offenses(offenses, selected, start, end)
    districts = rank_districts(filtered, k=10, measure=measure,
                               include_area=combined or mapping is not None)
    stores = None
    if mapping is not None:
        everyone = rank_districts(filtered, k=max(len(filtered), 1), measure=measure, include_area=True)
        known = set(zip(offenses['AREA NAME'], offenses['RPT Dist No']))
        stores = store_status(mapping, everyone, selected, known)
    render_results(attach_candidate_stores(districts, mapping), areas, selected, start, end,
                   measure, metadata, mapping, stores)

if __name__ == '__main__':
    main()
