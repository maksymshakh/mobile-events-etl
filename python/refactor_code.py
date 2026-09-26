import pandas as pd

def rev_daily(path: str, day: str) -> pd.DataFrame:

    # reading only the necessary columns instead of the whole file
    use_cols = ["app_id", "media_source", "event_time", "revenue_usd"]
    df = pd.read_csv(path, usecols=use_cols, dtype=str)

    event_datetime = pd.to_datetime(df['event_time'], utc=True, errors="coerce")
    traget_date = pd.to_datetime(day, utc=True).date()

    df = df[event_datetime.dt.date == event_datetime].copy()

    if df.empty:
        return pd.DataFrame(columns=["app_id", "media_source", "revenue_usd"])
    
    revenue_cleaning = (
        df['revenue_usd'].astype(str).str.replace(',', '.')
    )
    df['revenue_usd'] = pd.to_numeric(revenue_cleaning, errors='coerce').fillna(0.0)

    result = df.groupby(['app_id', 'media_source'] ,as_index=False)['revenue_usd'].sum().sort_values(by='revenue_usd', ascending=False)
    return result


