import argparse
import os
import pandas as pd
from .cleaning import clean_events

def run_pipeline(input_path: str, output_dir: str, since_date: str = None):
    df_clean, df_quarantine, metrics = clean_events(input_path)

    if since_date and not df_clean.empty:
        since_dt = pd.to_datetime(since_date, utc=True)
        new_rows = df_clean['ingested_at'] >= since_dt
        affected_days = df_clean.loc[new_rows, 'event_time'].dt.date.unique()
        df_clean = df_clean[df_clean['event_time'].dt.date.isin(affected_days)].copy()
        
    metrics['rows_out'] = len(df_clean)
        
    if not df_clean.empty:
        df_clean['event_date'] = df_clean['event_time'].dt.strftime('%Y-%m-%d')
        
        df_clean.to_parquet(
            os.path.join(output_dir, "events"),
            partition_cols=['event_date'],
            index=False,
            engine='pyarrow',
            existing_data_behavior='delete_matching'
        )

    if not df_quarantine.empty:
        quarantine_path = os.path.join(output_dir, "quarantine", "quarantined_events.csv")
        os.makedirs(os.path.dirname(quarantine_path), exist_ok=True)
        df_quarantine.to_csv(quarantine_path, index=False)

    print(
        f"rows_in: {metrics['rows_in']}, "
        f"rows_out: {metrics['rows_out']}, "
        f"duplicates_removed: {metrics['duplicates_removed']}, "
        f"rows_in_quarantine: {metrics['rows_in_quarantine']}"
    )

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run daily ETL clean events pipeline.")
    parser.add_argument("--input", required=True, help="Path to a raw CSV file or a folder with CSV files (e.g. data/)")
    parser.add_argument("--input", required=True, help="Path to input raw CSV file")
    parser.add_argument("--output", required=True, help="Path to the folder where the results should be saved")
    parser.add_argument("--since", required=False, help="Filter ingested_at since date (YYYY-MM-DD)")

    args = parser.parse_args()
    run_pipeline(args.input, args.output, args.since)
