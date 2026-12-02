import glob
import os
import pandas as pd
from typing import Tuple, Dict, Any

def read_events_csv(path, bad_rows: list) -> pd.DataFrame:
    def on_bad_line(fields):
        bad_rows.append({"source_file": str(path), "raw_line": ",".join(fields)})
        return None

    return pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_values=[""],
        on_bad_lines=on_bad_line,
        engine="python",
    )


def load_raw(input_path) -> Tuple[pd.DataFrame, pd.DataFrame]:
    bad_rows = []
    if isinstance(input_path, (str, os.PathLike)) and os.path.isdir(input_path):
        files = sorted(glob.glob(os.path.join(input_path, "events*.csv")))
        if not files:
            raise FileNotFoundError(f"No CSV files found in {input_path}")
        df = pd.concat(
            (read_events_csv(f, bad_rows) for f in files),
            ignore_index=True,
        )
    else:
        df = read_events_csv(input_path, bad_rows)
    return df, pd.DataFrame(bad_rows, columns=["source_file", "raw_line"])
    
def clean_events(filepath_or_buffer) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:

    df, df_bad_lines = load_raw(filepath_or_buffer)
    rows_in = len(df) + len(df_bad_lines)

    if 'is_test' in df.columns:
        test_mask = df['is_test'].astype(str).str.lower().isin(['true', '1'])
        test_dropped = int(test_mask.sum())
        df = df[~test_mask]
    else: 
        test_dropped = 0

    rev_rows = df['revenue_usd'].astype(str).str.replace(',', '.')
    rew_to_num = pd.to_numeric(rev_rows, errors='coerce')

    incorrect_rev_num = int(rew_to_num.isna().sum())
    df['revenue_usd'] =rew_to_num.fillna(0.0)

    country_rows = df['country'].astype(str).str.strip().str.upper()
    is_valid_country = country_rows.str.fullmatch(r"[A-Z]{2}")
    df['country'] = country_rows.where(is_valid_country, 'XX')

    df['event_time'] = pd.to_datetime(df['event_time'], utc=True, errors='coerce')
    df['ingested_at'] = pd.to_datetime(df['ingested_at'], utc=True, errors='coerce')
    bad_time_mask = df['event_time'].isna() | df['ingested_at'].isna()

    df_quarantine = df[bad_time_mask].copy()
    if not df_quarantine.empty:
        df_quarantine['reason'] = 'Invalid format'
    if not df_bad_lines.empty:
        df_bad_lines['reason'] = 'Malformed row'
        df_quarantine = pd.concat([df_quarantine, df_bad_lines], ignore_index=True)

    df_clean = df[~bad_time_mask].copy()

    df_sort = df_clean.sort_values(by=['event_id','ingested_at', 'event_time'], ascending=[True, False, False])

    df_dedup = df_sort.drop_duplicates(subset=['event_id'], keep='first').copy()
    duplicates_removed = len(df_clean) - len(df_dedup)

    metrix = {
        'rows_in': rows_in,
        'test_rows_dropped': test_dropped,
        'incorrect_revenue_count': incorrect_rev_num,
        'rows_in_quarantine': len(df_quarantine),
        'duplicates_removed': duplicates_removed,
        'rows_left': len(df_dedup)
    }
    return df_dedup, df_quarantine, metrix 


