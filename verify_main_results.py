import pandas as pd
from pathlib import Path

RAW_DATA_PATH = Path("lapd_nibrs_offenses_k7nn-b2ep.csv")

def verify():
    print(f"Loading raw data from: {RAW_DATA_PATH}")
    
    df = pd.read_csv(RAW_DATA_PATH, low_memory=False)
    print(f"Total rows in raw file: {len(df)}") 
    
    df['Date OCC'] = pd.to_datetime(df['Date OCC'], errors='coerce')
    
    july_df = df[(df['Date OCC'].dt.year == 2026) & (df['Date OCC'].dt.month == 7)]
    
    dist_2156 = july_df[july_df['RPT Dist No'].astype(str) == '2156']
    print(f"\n--- R4.1 Results ---")
    print(f"Total rows for District 2156 in July 2026: {len(dist_2156)}")
    
    print(f"\n--- R4.2 Inspecting Records (Topanga July 2026) ---")
    topanga_df = july_df[july_df['AREA NAME'].str.strip() == 'Topanga']
    if not topanga_df.empty:
        print(topanga_df[['Date OCC', 'AREA NAME', 'RPT Dist No', 'Crm Cd Desc']].head(3).to_string())

if __name__ == "__main__":
    verify()
