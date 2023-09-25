import pandas as pd
import numpy as np

# Data Loading

try:
    df_meta = pd.read_csv('sample_data/meta_ads_adlevel.csv')
    df_tiktok = pd.read_csv('sample_data/tiktok_ads_adlevel.csv')
except FileNotFoundError as e:
    print(f"Error: {e}. Please ensure the CSV files are in the correct directory.")
    df_meta, df_tiktok = pd.DataFrame(), pd.DataFrame()


print("Raw Meta Data")
display(df_meta.head())

print("\nRaw TikTok Data")
display(df_tiktok.head())

# Data Cleaning and Normalization

meta_clean = df_meta.copy()
tiktok_clean = df_tiktok.copy()

meta_clean['platform'] = 'meta_ads'
tiktok_clean['platform'] = 'tiktok_ads'

meta_clean = meta_clean.rename(columns={
    'day': 'date',
    'adset_name': 'adset_or_adgroup',
    'spend': 'spend_usd',
    'link_clicks': 'clicks',
    'revenue': 'revenue_usd',
    'video_starts': 'video_starts_or_played',
    'video_3s_views': 'video_2s_or_3s_views',
    'video_p25': 'video_25_pct',
    'video_p50': 'video_50_pct',
    'video_p75': 'video_75_pct',
    'video_p95': 'video_95_pct',
    'video_p100': 'video_100_pct',
    'video_avg_watch_time': 'avg_watch_time_sec'
})

tiktok_clean = tiktok_clean.rename(columns={
    'adgroup_name': 'adset_or_adgroup',
    'spend': 'spend_usd',
    'impressions': 'impr',
    'revenue': 'revenue_usd',
    'video_played': 'video_starts_or_played',
    'video_2s_views': 'video_2s_or_3s_views',
    'play_25': 'video_25_pct',
    'play_50': 'video_50_pct',
    'play_75': 'video_75_pct',
    'play_95': 'video_95_pct',
    'play_100': 'video_100_pct',
    'avg_watch_time_ms': 'avg_watch_time_sec'
})

meta_clean['date'] = pd.to_datetime(meta_clean['date'], format='%m/%d/%Y').dt.strftime('%Y-%m-%d')
tiktok_clean['date'] = pd.to_datetime(tiktok_clean['date']).dt.strftime('%Y-%m-%d')

meta_clean['spend_usd'] = meta_clean['spend_usd'].astype(str).str.replace('$', '', regex=False)
tiktok_clean['spend_usd'] = tiktok_clean['spend_usd'].astype(str).str.replace('USD ', '', regex=False)
meta_clean['spend_usd'] = pd.to_numeric(meta_clean['spend_usd'], errors='coerce')
tiktok_clean['spend_usd'] = pd.to_numeric(tiktok_clean['spend_usd'], errors='coerce')

tiktok_clean['avg_watch_time_sec'] = tiktok_clean['avg_watch_time_sec'] / 1000.0

for col in ['campaign_name', 'adset_or_adgroup', 'ad_name']:
    meta_clean[col] = meta_clean[col].str.lower().str.strip()
    tiktok_clean[col] = tiktok_clean[col].str.lower().str.strip()

numeric_cols = [
    'spend_usd', 'clicks', 'impr', 'conversions', 'revenue_usd',
    'video_starts_or_played', 'video_2s_or_3s_views', 'video_25_pct',
    'video_50_pct', 'video_75_pct', 'video_95_pct', 'video_100_pct',
    'avg_watch_time_sec', 'cpa_usd', 'roas'
]
for col in numeric_cols:
    if col in meta_clean.columns:
        meta_clean[col] = meta_clean[col].fillna(0)
    if col in tiktok_clean.columns:
        tiktok_clean[col] = tiktok_clean[col].fillna(0)

# Unified Ad-Level Table

df_unified = pd.concat([meta_clean, tiktok_clean], ignore_index=True)

df_unified['roas'] = df_unified['revenue_usd'] / df_unified['spend_usd']

df_unified['cpa_usd'] = df_unified['spend_usd'] / df_unified['conversions']

df_unified[['roas', 'cpa_usd']] = df_unified[['roas', 'cpa_usd']].replace([np.inf, -np.inf], 0).fillna(0)

df_unified = df_unified.rename(columns={'impr': 'impressions'})

final_ad_level_schema = [
    'date', 'platform', 'campaign_name', 'adset_or_adgroup', 'ad_id', 'ad_name',
    'spend_usd', 'clicks', 'impressions', 'conversions', 'revenue_usd', 'cpa_usd', 'roas',
    'video_starts_or_played', 'video_2s_or_3s_views', 'video_25_pct', 'video_50_pct',
    'video_75_pct', 'video_95_pct', 'video_100_pct', 'avg_watch_time_sec'
]

df_unified_final = df_unified.reindex(columns=final_ad_level_schema).fillna(0)

display(df_unified_final.head())

# Daily Platform Aggregate Table

daily_agg_base = df_unified_final.groupby(['date', 'platform']).agg(
    total_spend_usd=('spend_usd', 'sum'),
    total_impressions=('impressions', 'sum'),
    total_clicks=('clicks', 'sum'),
    total_conversions=('conversions', 'sum'),
    total_video_starts=('video_starts_or_played', 'sum'),
    total_video_3s_views=('video_2s_or_3s_views', 'sum')
).reset_index()


daily_agg_base['ctr'] = daily_agg_base['total_clicks'] / daily_agg_base['total_impressions']
daily_agg_base['cpm'] = daily_agg_base['total_spend_usd'] / daily_agg_base['total_impressions'] * 1000
daily_agg_base['cpc'] = daily_agg_base['total_spend_usd'] / daily_agg_base['total_clicks']
daily_agg_base['cpa'] = daily_agg_base['total_spend_usd'] / daily_agg_base['total_conversions']
daily_agg_base['avg_hold_rate_3s'] = daily_agg_base['total_video_3s_views'] / daily_agg_base['total_video_starts'] * 100

daily_agg_base = daily_agg_base.fillna(0).replace([np.inf, -np.inf], 0)

print("\n--- Deliverable 2: Daily Platform Aggregate Table")
daily_agg_final = daily_agg_base[[
    'date', 'platform', 'total_spend_usd', 'ctr'
]]
display(daily_agg_final.head())

print("\n--- Extended Analysis: Daily Aggregate with Additional KPIs")
extended_agg_final = daily_agg_base[[
    'date', 'platform', 'total_spend_usd', 'total_impressions', 'total_clicks', 'total_conversions',
    'ctr', 'cpc', 'cpa', 'cpm', 'avg_hold_rate_3s'
]]
display(extended_agg_final.head())