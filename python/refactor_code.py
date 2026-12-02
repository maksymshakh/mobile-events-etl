import pandas as pd

def load_daily(path: str, day: str) -> pd.DataFrame:

    # reading only the necessary columns instead of the whole file
    use_cols = ["event_id", "app_id", "media_source", "event_time", "ingested_at", "revenue_usd", "is_test"]
    df = pd.read_csv(path, usecols=use_cols, dtype=str)

    # drop test events
    is_test = df["is_test"].astype(str).str.lower().isin(["true", "1"])
    df = df[~is_test].copy()

    # keep only the latest copy of each event
    df["ingested_at"] = pd.to_datetime(df["ingested_at"], utc=True, errors="coerce")
    df = (
        df.sort_values(["event_id", "ingested_at"], ascending=[True, False])
          .drop_duplicates(subset="event_id", keep="first")
    )

    event_datetime = pd.to_datetime(df['event_time'], utc=True, errors="coerce")
    target_date = pd.to_datetime(day, utc=True).date()

    df = df[event_datetime.dt.date == target_date].copy()

    if df.empty:
        return pd.DataFrame(columns=["app_id", "media_source", "revenue_usd"])
    
    revenue_cleaning = (
        df['revenue_usd'].astype(str).str.replace(',', '.')
    )
    df['revenue_usd'] = pd.to_numeric(revenue_cleaning, errors='coerce').fillna(0.0)

    result = df.groupby(['app_id', 'media_source'] ,as_index=False, dropna=False)['revenue_usd'].sum().sort_values(by='revenue_usd', ascending=False)
    return result


