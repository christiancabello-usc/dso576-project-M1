import pandas as pd
from pathlib import Path

RAW_DATA_PATH = Path("lapd_nibrs_offenses_k7nn-b2ep.csv")
if not RAW_DATA_PATH.exists():
    RAW_DATA_PATH = Path("/Users/youth/Desktop/DSO 576 python/dso576-project-M1/lapd_nibrs_offenses_k7nn-b2ep.csv")

def verify():
    print(f"Loading raw data from: {RAW_DATA_PATH}")
    df = pd.read_csv(RAW_DATA_PATH, low_memory=False)
    
    print(f"Total raw-data rows: {len(df)}")
    
    df['Date OCC'] = pd.to_datetime(df['Date OCC'], errors='coerce')
    
    july_df = df[(df['Date OCC'].dt.year == 2026) & (df['Date OCC'].dt.month == 7)].copy()
    
    july_df['Time OCC'] = july_df['Time OCC'].astype(str).str.zfill(4)
    evening_df = july_df[(july_df['Time OCC'] >= '1800') & (july_df['Time OCC'] <= '2359')]
    
    offense_mask = evening_df['NIBR Description'].str.contains('SHOPLIFTING|ROBBERY', case=False, na=False)
    filtered_df = evening_df[offense_mask]
    
    dist_2156 = filtered_df[filtered_df['RPT Dist No'].astype(str) == '2156']
    print(f"\nTotal rows for District 2156 in July 2026 (Evening): {len(dist_2156)}")
    
    print("\n--- R4.2 Inspecting Records (Topanga July 2026) ---")
    topanga_df = filtered_df[filtered_df['AREA NAME'].str.strip() == 'Topanga']
    if not topanga_df.empty:
        print(topanga_df[['Date OCC', 'AREA NAME', 'RPT Dist No', 'NIBR Description']].head(3).to_string())

if __name__ == "__main__":
    verify()
