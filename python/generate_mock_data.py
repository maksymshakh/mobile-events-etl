import os
import pandas as pd

os.makedirs("data", exist_ok= True)

#apps.csv
apps_df = pd.DataFrame(
    [
        {
            "app_id": "app_1",
            "app_name": "Game Aa",
            "platform": "ios",
            "store_id": "com.aa",
            "launched_on": "2026-01-01"
        },
        {
            "app_id": "app_2",
            "app_name": "Game Bb",
            "platform": "android",
            "store_id": "com.bb",
            "launched_on": "2026-01-05"
        }
    ]
)
apps_df.to_csv("data/apps.csv", index= False)

#campaign_costs.csv
campaign_costs_df = pd.DataFrame(
    [
        {
            "date": "2026-01-10",
            "app_id": "app_1",
            "media_source": "facebook",
            "campaign": "camp_a",
            "cost_usd": 100.0,
            "impressions": 1000,
            "clicks": 50
        },
         {
            "date": "2026-01-10",
            "app_id": "app_2",
            "media_source": "tiktok",
            "campaign": "camp_b",
            "cost_usd": 50.0,
            "impressions": 500,
            "clicks": 20
        },
         {
            "date": "2026-01-11",
            "app_id": "app_1",
            "media_source": "facebook",
            "campaign": "camp_a",
            "cost_usd": 120.0,
            "impressions": 1200,
            "clicks": 60
        }
    ]
)
campaign_costs_df.to_csv("data/campaign_costs.csv", index= False)

#events_raw.csv
events_raw_df = pd.DataFrame(
    [
        #normal event
        {
            "event_id": "e1",
            "user_id": "u1",
            "app_id": "app_1",
            "event_name": "purchase",
            "event_time": "2026-01-10 10:00:00",
            "ingested_at": "2026-01-10 10:05:00",
            "country": "CA",
            "media_source": "facebook",
            "campaign": "camp_a",
            "revenue_usd": "10.50",
            "is_test": False
        },
        #duplicate e1, later ingested_at
        {
            "event_id": "e1",
            "user_id": "u1",
            "app_id": "app_1",
            "event_name": "purchase",
            "event_time": "2026-01-10 10:00:00",
            "ingested_at": "2026-01-10 12:00:00",
            "country": "ca",
            "media_source": "facebook",
            "campaign": "camp_a",
            "revenue_usd": "13.50",
            "is_test": False
        },
        #revenue is NULL and incorect country
        {
            "event_id": "e2",
            "user_id": "u2",
            "app_id": "app_1",
            "event_name": "purchase",
            "event_time": "2026-01-10 11:00:00",
            "ingested_at": "2026-01-10 11:05:00",
            "country": "",
            "media_source": "facebook",
            "campaign": "camp_a",
            "revenue_usd":  "NULL",
            "is_test": False
        },
        #is_test = True
        {
            "event_id": "e3",
            "user_id": "u3",
            "app_id": "app_2",
            "event_name": "purchase",
            "event_time": "2026-01-10 11:30:00",
            "ingested_at": "2026-01-10 11:35:00",
            "country": "US",
            "media_source": "tiktok",
            "campaign": "camp_b",
            "revenue_usd": "5.0",
            "is_test": True
        },
        #event for app_2
        {
            "event_id": "e4",
            "user_id": "u4",
            "app_id": "app_2",
            "event_name": "purchase",
            "event_time": "2026-01-11 09:00:00",
            "ingested_at": "2026-01-11 09:10:00",
            "country": "GB",
            "media_source": "tiktok",
            "campaign": "camp_b",
            "revenue_usd": "15,00",
            "is_test": False
        },
        {
            "event_id": "e_d5",
            "user_id": "u1",
            "app_id": "app_1",
            "event_name": "purchase",
            "event_time": "2026-01-05 10:00:00",
            "ingested_at": "2026-01-05 10:05:00",
            "country": "UA",
            "media_source": "facebook",
            "campaign": "camp_a",
            "revenue_usd": "10.00",
            "is_test": False,
        },
        {
            "event_id": "e_d6",
            "user_id": "u1",
            "app_id": "app_1",
            "event_name": "purchase",
            "event_time": "2026-01-06 10:00:00",
            "ingested_at": "2026-01-06 10:05:00",
            "country": "UA",
            "media_source": "facebook",
            "campaign": "camp_a",
            "revenue_usd": "20.00",
            "is_test": False,
        },
        {
            "event_id": "e_d7",
            "user_id": "u1",
            "app_id": "app_1",
            "event_name": "purchase",
            "event_time": "2026-01-07 10:00:00",
            "ingested_at": "2026-01-07 10:05:00",
            "country": "UA",
            "media_source": "facebook",
            "campaign": "camp_a",
            "revenue_usd": "15.00",
            "is_test": False,
        },
        {
            "event_id": "e_d8",
            "user_id": "u1",
            "app_id": "app_1",
            "event_name": "purchase",
            "event_time": "2026-01-08 10:00:00",
            "ingested_at": "2026-01-08 10:05:00",
            "country": "UA",
            "media_source": "facebook",
            "campaign": "camp_a",
            "revenue_usd": "30.00",
            "is_test": False,
        },
        {
            "event_id": "e_d9",
            "user_id": "u1",
            "app_id": "app_1",
            "event_name": "purchase",
            "event_time": "2026-01-09 10:00:00",
            "ingested_at": "2026-01-09 10:05:00",
            "country": "UA",
            "media_source": "facebook",
            "campaign": "camp_a",
            "revenue_usd": "25.00",
            "is_test": False,
        }
    ]
)
events_raw_df.to_csv("data/events_raw.csv", index= False)