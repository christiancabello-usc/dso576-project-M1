"""R3.1: the opening screen states its periods truthfully."""
from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.setup import Defaults
from src.view import period_options

APP = str(Path(__file__).resolve().parents[1] / 'app.py')


def test_r3_1a_opening_period_is_the_last_three_complete_months():
    periods = period_options(Defaults('Topanga', date(2025, 2, 1), date(2026, 7, 31)))
    label, (start, end) = next(iter(periods.items()))
    assert (start, end) == (date(2026, 5, 1), date(2026, 7, 31))
    assert label == 'Most recent 3 months (May–Jul 2026)'
    assert 'quarter' not in label.lower()


def test_r3_1a_three_months_across_a_year_boundary():
    periods = period_options(Defaults('Topanga', date(2025, 2, 1), date(2026, 1, 31)))
    label, (start, end) = next(iter(periods.items()))
    assert (start, end) == (date(2025, 11, 1), date(2026, 1, 31))
    assert label == 'Most recent 3 months (Nov 2025–Jan 2026)'


def test_r3_1b_side_chart_states_the_period_it_covers():
    app = AppTest.from_file(APP).run(timeout=30)
    assert not app.exception
    captions = [caption.value for caption in app.sidebar.caption]
    assert any('Feb 2025–Jul 2026' in text and 'not the selected period' in text for text in captions), captions
