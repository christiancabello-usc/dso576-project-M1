"""All screen rendering and exports, without recomputing offense counts."""
from datetime import date, datetime
from io import BytesIO
from zoneinfo import ZoneInfo

import altair as alt
import pandas as pd
import streamlit as st

from src.rank import RANKING_MEASURES, normalize_area_name
from src.setup import AREAS, Defaults

CAPTION = 'Reported offenses, not actual crime. Evening = 18:00–24:00. January 2025 occurrence period excluded.'
RED = '#b5122b'
GRAY = '#a6adb7'
MAPPING_COLUMNS = ['store_id', 'store_name', 'address', 'area_name', 'rpt_dist_no']


def period_options(defaults: Defaults) -> dict[str, tuple[date, date]]:
    """Offer fixed, reproducible periods bounded by the snapshot's complete end month.

    The first option always covers the last three complete calendar months."""
    end = defaults.end
    months_back = end.year * 12 + end.month - 1 - 2
    three_month_start = date(months_back // 12, months_back % 12 + 1, 1)
    three_month_label = (f'{three_month_start:%b}–{end:%b %Y}' if three_month_start.year == end.year
                         else f'{three_month_start:%b %Y}–{end:%b %Y}')
    twelve_month_start = date(end.year - 1, end.month % 12 + 1, 1)
    return {
        f'Most recent 3 months ({three_month_label})': (three_month_start, end),
        f'Previous 12 months ({twelve_month_start:%b %Y}–{end:%b %Y})': (twelve_month_start, end),
        f'Full available period ({defaults.start:%b %Y}–{end:%b %Y})': (defaults.start, end),
    }


def read_store_mapping(uploaded) -> pd.DataFrame | None:
    if uploaded is None:
        return None
    mapping = pd.read_csv(BytesIO(uploaded.getvalue()), dtype='string')
    missing = set(MAPPING_COLUMNS).difference(mapping.columns)
    if missing:
        raise ValueError(f'Store mapping is missing columns: {", ".join(sorted(missing))}')
    mapping = mapping[MAPPING_COLUMNS].copy()
    mapping['area_name'] = mapping['area_name'].map(normalize_area_name).astype('string')
    # Spreadsheets often save 161 as 161.0; keep the digits only, then pad to LAPD's four digits.
    mapping['rpt_dist_no'] = (mapping['rpt_dist_no'].str.strip()
                              .str.replace(r'\.0+$', '', regex=True).str.zfill(4))
    # Rows with a blank Area or district are kept, so the status table can report them.
    return mapping


def select_controls(defaults: Defaults, area_summary: pd.DataFrame) -> tuple[list[str], str, date, date, pd.DataFrame | None]:
    st.set_page_config(page_title='Evening Loss Prevention', page_icon='🔴', layout='wide')
    st.markdown('''<style>
    .stApp {background-color:#fafafa;} h1 {letter-spacing:-.035em;}
    [data-testid="stSidebar"] {background-color:#f1f2f4;}
    [data-testid="stSidebar"] h2 {font-size:1.2rem;}
    .block-container {padding-top:3.5rem;padding-bottom:1rem;}
    </style>''', unsafe_allow_html=True)
    with st.sidebar:
        st.markdown('**For CVS loss-prevention staff** · Los Angeles')
        st.caption('Independent USC student project using public LAPD data; not a CVS Health product.')
        st.header('Evening allocation')
        options = sorted(area_summary['AREA NAME'].tolist())
        selected = st.multiselect('LAPD Areas', options, default=[defaults.default_area],
                                  help='Choose one Area or several Areas for one combined top-10 ranking.')
        if not selected:
            st.warning('Select at least one LAPD Area.')
        periods = period_options(defaults)
        period_label = st.selectbox('Reporting period', list(periods))
        start, end = periods[period_label]
        measure = st.selectbox('Ranking measure', list(RANKING_MEASURES),
                               help='Weighted ranking counts each robbery as three offense points.')
        st.caption(f'Occurrence dates: {start:%b %d, %Y} – {end:%b %d, %Y}')
        st.caption(f'{defaults.end:%B %Y} may be about 2–3% low: by the data download, earlier months had '
                   f'97–98% of their evening offenses reported within the same time.')
        st.subheader('CVS store mapping')
        uploaded = st.file_uploader('Optional verified store mapping (CSV)', type='csv',
                                    help='Columns: store_id, store_name, address, area_name, rpt_dist_no.')
        mapping = None
        if uploaded is None:
            st.caption('Without a verified mapping, the app cannot recommend individual CVS stores or calculate offenses per CVS store.')
        else:
            try:
                mapping = read_store_mapping(uploaded)
                st.success(f'{len(mapping):,} store rows read. The table "Mapped store status" '
                           'shows which of them match an LAPD Area and district.')
            except (UnicodeDecodeError, pd.errors.ParserError, ValueError) as error:
                mapping = None
                st.error(f'Mapping not used: {error}. Upload a UTF-8 CSV with the columns '
                         f'{", ".join(MAPPING_COLUMNS)} (see templates/cvs_store_mapping_template.csv).')
            if mapping is not None and mapping.empty:
                st.error('Mapping not used: the file has column names but no store rows.')
                mapping = None
        st.subheader('Area comparison')
        st.caption(f"⚠️ This chart covers the full period {defaults.start:%b %Y}–{defaults.end:%b %Y}, not the selected period. All 21 Areas · raw combined offenses.")
        
        # Fixed R3.2: Changed 'AREA Name' to 'AREA NAME' and title=None to 'LAPD Area'
        chart = alt.Chart(area_summary).mark_bar(color=GRAY, cornerRadiusEnd=2).encode(
            x=alt.X('combined_incidents:Q', title='Combined offenses', axis=alt.Axis(tickCount=3)),
            y=alt.Y('AREA NAME:N', sort=area_summary['AREA NAME'].tolist(), title='LAPD Area',
                    axis=alt.Axis(labelOverlap=False, labelFontSize=10)),
            color=alt.condition(alt.FieldOneOfPredicate(field='AREA NAME', oneOf=selected), alt.value(RED), alt.value(GRAY)),
            tooltip=[alt.Tooltip('AREA NAME:N', title='LAPD Area'),
                     alt.Tooltip('shoplifting_incidents:Q', title='Shoplifting offenses'),
                     alt.Tooltip('robbery_incidents:Q', title='Robbery offenses'),
                     alt.Tooltip('combined_incidents:Q', title='Combined offenses')]
        ).properties(height=430).configure_view(strokeWidth=0)
        st.altair_chart(chart, width='stretch')
        st.caption(CAPTION)
    return selected, measure, start, end, mapping


def attach_candidate_stores(ranked: pd.DataFrame, mapping: pd.DataFrame | None) -> pd.DataFrame:
    if mapping is None or ranked.empty:
        return ranked
        
    candidates = mapping.groupby(['area_name', 'rpt_dist_no'], dropna=False).agg(
        candidate_store_count=('store_id', 'nunique'),
        candidate_stores=('store_name', lambda names: '; '.join(names.dropna().astype(str).unique()))
    ).reset_index().rename(columns={'area_name': 'AREA NAME', 'rpt_dist_no': 'RPT Dist No'})
    
    return ranked.merge(candidates, on=['AREA NAME', 'RPT Dist No'], how='left').assign(
        candidate_store_count=lambda rows: rows['candidate_store_count'].fillna(0).astype(int),
        candidate_stores=lambda rows: rows['candidate_stores'].fillna('No verified CVS store mapped')
    )


def store_status(mapping: pd.DataFrame, full_ranking: pd.DataFrame, selected_areas: list[str],
                 known_districts: set[tuple[str, str]]) -> pd.DataFrame:
    """Say, for every uploaded store row, whether and where its district appears in the ranking."""
    ranks = {(row['AREA NAME'], row['RPT Dist No']): (int(row['rank']), int(row['combined_incidents']))
             for _, row in full_ranking.iterrows()}
    total = len(full_ranking)

    def status(row) -> tuple[str, object]:
        area, district = row['area_name'], row['rpt_dist_no']
        if pd.isna(area) or pd.isna(district):
            return 'Not matched: Area or district is blank', pd.NA
        if area not in AREAS:
            return f'Not matched: "{area}" is not an LAPD Area name', pd.NA
        if (area, district) not in known_districts:
            return f'Not matched: no district {district} in {area} in the LAPD data', pd.NA
        if area not in selected_areas:
            return f'{area} is not selected', pd.NA
        if (area, district) not in ranks:
            return 'No evening shoplifting or robbery in this period', pd.NA
        rank, _ = ranks[(area, district)]
        if rank <= 10:
            return f'In the top 10 shown (rank {rank})', rank
        return f'Rank {rank} of {total}: outside the top 10 shown', rank

    result = mapping[['store_id', 'store_name', 'area_name', 'rpt_dist_no']].copy()
    pairs = result.apply(status, axis=1, result_type='expand')
    result['Status'], result['rank'] = pairs[0], pairs[1]
    result['combined_incidents'] = [ranks.get((a, d), (None, pd.NA))[1] if str(s).startswith(('In the', 'Rank')) else pd.NA
                                    for a, d, s in zip(result['area_name'], result['rpt_dist_no'], result['Status'])]
    return result


def tie_at_cutoff(ranked: pd.DataFrame, measure: str) -> list[str]:
    """Districts ranked below 5 whose counts equal rank 5's under the chosen measure."""
    if len(ranked) < 6:
        return []
    keys = RANKING_MEASURES[measure]
    fifth = ranked.iloc[4][keys]
    tied = ranked.iloc[5:]
    tied = tied[(tied[keys] == fifth.values).all(axis=1)]
    return tied['RPT Dist No'].tolist()


def export_ranked_table(ranked: pd.DataFrame, selected_areas: list[str], start: date, end: date, measure: str) -> bytes:
    exported = ranked.copy()
    for key, value in {
        'applied_areas': '; '.join(selected_areas), 'occurrence_start': start.isoformat(),
        'occurrence_end': end.isoformat(), 'evening_window': '18:00–24:00 (Time OCC)',
        'offense_codes': '23C; 120', 'ranking_measure': measure,
        'exclusion_note': 'January 2025 occurrence reporting break excluded',
        'export_date': datetime.now(ZoneInfo('America/Los_Angeles')).date().isoformat(),
    }.items():
        exported[key] = value
    return exported.to_csv(index=False).encode('utf-8-sig')


def render_results(ranked: pd.DataFrame, area_summary: pd.DataFrame, selected_areas: list[str],
                   start: date, end: date, measure: str, metadata: dict,
                   mapping: pd.DataFrame | None, stores: pd.DataFrame | None = None) -> None:
    st.title('Evening Loss-Prevention Navigator')
    selected_summary = area_summary.loc[area_summary['AREA NAME'].isin(selected_areas)]
    if len(selected_areas) == 1:
        scope = selected_areas[0]
    elif len(selected_areas) == len(area_summary):
        scope = 'Combined ranking · all districts'
    else:
        scope = f'Combined ranking · {", ".join(selected_areas)}'
    st.subheader(f'{scope} · district priorities')
    st.caption(f'{start:%b %d, %Y} – {end:%b %d, %Y} · Occurrence date · Shoplifting 23C + robbery 120')
    
    metric_columns = st.columns(3)
    metric_columns[0].metric('Shoplifting offenses', int(selected_summary['shoplifting_incidents'].sum()))
    metric_columns[1].metric('Robbery offenses', int(selected_summary['robbery_incidents'].sum()))
    metric_columns[2].metric('Combined offenses', int(selected_summary['combined_incidents'].sum()))

    # R2: every uploaded store row gets a status, also when its district is outside the top 10
    if stores is not None:
        not_matched = int(stores['Status'].str.startswith('Not matched').sum())
        outside = int(stores['Status'].str.startswith('Rank').sum())
        if not_matched:
            st.warning(f'{not_matched} of {len(stores)} store rows could not be matched to an LAPD Area and district. '
                       'Check the Area name and district number in "Mapped store status" below.')
        if outside:
            st.info(f'{outside} of {len(stores)} mapped stores are in districts outside the top 10 shown; '
                    'their ranks are in "Mapped store status" below.')

    if mapping is None:
        st.warning('No verified CVS store mapping is loaded. Raw Area totals are not store-level risk or offenses per CVS store, and no individual store recommendation can be made.')
    else:
        matched = mapping if stores is None else mapping[~stores['Status'].str.startswith('Not matched').to_numpy()]
        store_counts = matched.groupby('area_name')['store_id'].nunique().rename('mapped_CVS_stores')
        exposure = selected_summary.join(store_counts, on='AREA NAME').fillna({'mapped_CVS_stores': 0})
        exposure['offenses_per_mapped_CVS_store'] = exposure['combined_incidents'].div(exposure['mapped_CVS_stores'].replace(0, pd.NA))
        st.dataframe(exposure[['AREA NAME', 'combined_incidents', 'mapped_CVS_stores', 'offenses_per_mapped_CVS_store']],
                     hide_index=True, width='stretch',
                     column_config={'AREA NAME': 'LAPD Area', 'combined_incidents': 'Raw combined offenses', 'mapped_CVS_stores': 'Mapped CVS stores',
                                    'offenses_per_mapped_CVS_store': st.column_config.NumberColumn('Offenses per mapped CVS store', format='%.2f')})
    top_count = 10
    st.markdown(f'**Red marks districts ranked in the top five with at least five combined offenses** · ordered by **{measure.lower()}**. Counts are charged offense rows, not distinct reports. '
                'Districts with fewer than five combined offenses are labeled "Limited evidence". '
                'The five-offense threshold is a practical display rule, not a statistically validated risk threshold.')
    tied = tie_at_cutoff(ranked, measure)
    if tied:
        fifth = ranked.iloc[4]['RPT Dist No']
        st.info(f'Tie at rank 5: district{"s" if len(tied) > 1 else ""} {", ".join(tied)} '
                f'{"have" if len(tied) > 1 else "has"} the same counts as district {fifth} under {measure.lower()}. '
                f'{fifth} is listed fifth only because equal counts are ordered by district number; treat them as tied.')
    displayed = ranked.assign(Evidence=ranked['combined_incidents'].map(lambda count: 'Limited evidence' if count < 5 else ''))
    left, right = st.columns([1.15, 1], gap='large')
    with left:
        st.markdown(f'**Top {top_count} reporting districts**')
        styled = displayed.style.apply(lambda row: ['background-color:#fce7eb;color:#85152a;font-weight:600' if row['rank'] <= 5 and row['combined_incidents'] >= 5 else '' for _ in row], axis=1)
        config = {'rank': st.column_config.NumberColumn('Rank', format='%d'),
                  'AREA NAME': st.column_config.TextColumn('LAPD Area'),
                  'RPT Dist No': st.column_config.TextColumn('LAPD reporting district'),
                  'shoplifting_incidents': st.column_config.NumberColumn('Shoplifting offenses', format='%d'),
                  'robbery_incidents': st.column_config.NumberColumn('Robbery offenses', format='%d'),
                  'combined_incidents': st.column_config.NumberColumn('Combined offenses', format='%d'),
                  'priority_score': st.column_config.NumberColumn('Weighted priority score', format='%d'),
                  'candidate_store_count': st.column_config.NumberColumn('Mapped CVS stores', format='%d'),
                  'candidate_stores': st.column_config.TextColumn('Verified CVS stores'),
                  'Evidence': st.column_config.TextColumn('Evidence note')}
        st.dataframe(styled, hide_index=True, width='stretch', height=390, column_config=config)
        st.caption(CAPTION)
        st.download_button('Download ranked CSV', export_ranked_table(ranked, selected_areas, start, end, measure),
                           file_name=f'evening_priorities_{"_".join(area.lower().replace(" ", "_") for area in selected_areas)}_{end}.csv',
                           mime='text/csv', disabled=ranked.empty, type='primary')
    with right:
        st.markdown('**Evening reported offenses**')
        if ranked.empty:
            st.info('No qualifying offenses for the selected Areas and occurrence-date window.')
        else:
            chart_rows = displayed.assign(district_label=displayed['RPT Dist No'] + displayed['Evidence'].map(lambda label: f' · {label}' if label else ''))
            chart_rows['LAPD Area'] = chart_rows['AREA NAME'] if 'AREA NAME' in chart_rows else selected_areas[0]
            y = alt.Y('district_label:N', sort=chart_rows['district_label'].tolist(), title='LAPD reporting district',
                      axis=alt.Axis(labelLimit=250))
            chart = alt.Chart(chart_rows).mark_bar(cornerRadiusEnd=3).encode(
                y=y, x=alt.X('combined_incidents:Q', title='Combined reported offenses'),
                color=alt.condition((alt.datum.rank <= 5) & (alt.datum.combined_incidents >= 5), alt.value(RED), alt.value(GRAY)),
                tooltip=[alt.Tooltip('rank:Q', title='Rank'),
                         alt.Tooltip('LAPD Area:N', title='LAPD Area'),
                         alt.Tooltip('RPT Dist No:N', title='LAPD reporting district'),
                         alt.Tooltip('shoplifting_incidents:Q', title='Shoplifting offenses'),
                         alt.Tooltip('robbery_incidents:Q', title='Robbery offenses'),
                         alt.Tooltip('combined_incidents:Q', title='Combined offenses'),
                         alt.Tooltip('Evidence:N', title='Evidence note')]
            ).properties(height=350).configure_view(strokeWidth=0)
            st.altair_chart(chart, width='stretch')
        st.caption(CAPTION)
    if stores is not None:
        st.markdown('**Mapped store status**')
        st.dataframe(stores, hide_index=True, width='stretch',
                     column_config={'store_id': 'Store ID', 'store_name': 'Store', 'area_name': 'LAPD Area (as uploaded)',
                                    'rpt_dist_no': 'LAPD reporting district',
                                    'rank': st.column_config.NumberColumn('Rank', format='%d'),
                                    'combined_incidents': st.column_config.NumberColumn('Combined offenses', format='%d')})
    quality = metadata['quality']
    st.caption(f"Source: LAPD NIBRS · downloaded {metadata['download_date']} · {quality['input_rows']:,} unique charged-offense rows · {quality['distinct_AREA']} Areas")
    with st.expander('Methodology & data quality'):
        st.markdown(f"""[City of Los Angeles · LAPD NIBRS offenses]({metadata['source_url']}). Counts represent **charged offense rows**, not distinct reports, actual crime, CVS incidents, or store-level risk. Occurrence date and time determine inclusion. Local Los Angeles clock time is assumed.

Districts sort by the selected measure, then use documented offense-count tie breakers. With several Areas selected, the five rows are one combined cross-Area shortlist. Missing districts cannot be ranked.

Full-source quality: **{quality['missing_Date_Rptd']:,}** missing/invalid report dates; **{quality['missing_Date_OCC']:,}** missing/invalid occurrence dates; **{quality['missing_or_invalid_Time_OCC']:,}** missing/invalid times. Missing occurrence dates and times are excluded. No missing values are imputed.

January 2025 is excluded by the configured full-period start. Recent months may be incomplete. There is no store count, foot traffic, loss amount, or causal evidence of a guard's impact. Use verified store data and local knowledge before assignments.""")
