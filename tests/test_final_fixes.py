"""Tests for bugs fixed after the MVP feedback (R2, R10, O2) on the real prepared data."""
from datetime import date
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.data import load_prepared
from src.filter import filter_offenses
from src.rank import rank_districts
from src.view import read_store_mapping, store_status, tie_at_cutoff

APP = str(Path(__file__).resolve().parents[1] / 'app.py')
TWELVE = (date(2025, 8, 1), date(2026, 7, 31))


class Upload:
    def __init__(self, text):
        self.text = text

    def getvalue(self):
        return self.text.encode('utf-8')


def offenses():
    return load_prepared('data/processed/offenses.parquet', 'data/processed/metadata.json')[0]


def statuses(rows, areas):
    data = offenses()
    mapping = read_store_mapping(Upload('store_id,store_name,address,area_name,rpt_dist_no\n' + rows))
    filtered = filter_offenses(data, areas, *TWELVE)
    everyone = rank_districts(filtered, k=len(filtered), include_area=True)
    return store_status(mapping, everyone, areas, set(zip(data['AREA NAME'], data['RPT Dist No'])))


def test_every_store_row_gets_a_status_also_outside_the_top_10():
    # R2.1 / R2.2: a district saved as 161.0, a spelled-out Area, a lower-case Area,
    # an unknown Area, a district not in the Area, and one far down the ranking.
    result = statuses('S1,A,x,Central,161.0\nS2,B,x,North Hollywood,1585\nS3,C,x,central,161\n'
                      'S4,D,x,Hollyweird,161\nS5,E,x,Central,9999\nS6,F,x,Central,0195\nS7,G,x,,\n',
                      ['Central'])
    status = result['Status'].tolist()
    assert result['rpt_dist_no'].tolist()[0] == '0161'
    assert status[0] == 'In the top 10 shown (rank 1)' and status[2] == status[0]
    assert status[1] == 'N Hollywood is not selected'      # matched to the app's Area name
    assert status[3].startswith('Not matched') and 'Hollyweird' in status[3]
    assert status[4].startswith('Not matched') and '9999' in status[4]
    assert status[6] == 'Not matched: Area or district is blank'    # kept, not silently dropped
    assert len(result) == 7 and result['Status'].notna().all()


def test_store_in_a_district_outside_the_top_10_shows_its_rank():
    result = statuses('S1,A,x,Central,0195\n', ['Central'])
    ranked = rank_districts(filter_offenses(offenses(), ['Central'], *TWELVE), k=1000, include_area=True)
    rank = int(ranked.loc[ranked['RPT Dist No'] == '0195', 'rank'].iloc[0])
    assert rank > 10
    assert result['Status'].iloc[0] == f'Rank {rank} of {len(ranked)}: outside the top 10 shown'


def test_tie_across_the_red_line_is_reported():
    # O2: 77th Street, previous 12 months - ranks 5 to 8 all have 9 offenses.
    ranked = rank_districts(filter_offenses(offenses(), ['77th Street'], *TWELVE), k=10)
    assert ranked.iloc[4]['RPT Dist No'] == '1215'
    assert tie_at_cutoff(ranked, 'Combined offenses') == ['1245', '1259', '1268']


def test_app_does_not_present_itself_as_a_cvs_product():
    # R10: neither the browser tab nor the sidebar header uses CVS's name as the app's name.
    with patch('src.view.st.set_page_config') as page:
        app = AppTest.from_file(APP).run(timeout=30)
    assert not app.exception
    assert 'CVS' not in page.call_args.kwargs['page_title']
    sidebar_text = ' '.join(m.value for m in app.sidebar.markdown)
    assert 'CVS HEALTH' not in sidebar_text
    assert any('not a CVS Health product' in c.value for c in app.sidebar.caption)
