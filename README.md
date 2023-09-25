README: Data Engineering Assessment

#### Assumptions Made
- **Missing Metrics**: Missing values for performance metrics (clicks, impressions, conversions, spend) were assumed to be `0`. This is a conservative approach that prevents these rows from being excluded from aggregations and assumes no activity was recorded.
- **Spend/Revenue Columns**: All spend and revenue columns were assumed to be in USD, as suggested by the `_usd` suffix in the final schema.
- **Identifier Uniqueness**: It was assumed that `ad_id` is the unique identifier for an ad and is consistent for the same ad across different days.
- **Platform Normalization**: It was assumed that `META` and `Meta` refer to the same platform, and `TIKTOK`/`TikTok` also refer to one platform. They were normalized to `meta_ads` and `tiktok_ads` respectively for clarity and consistency.

#### Data Quality Checks (for Production)
In a production environment using dbt, I would implement the following tests:
1.  **Source Data Tests**:
    - `not_null` and `unique` tests on primary keys like `ad_id` within each source.
    - `accepted_values` test on the `platform` column after normalization to ensure only `meta_ads` and `tiktok_ads` are present.
2.  **Unified Table Tests**:
    - `not_null` tests on key columns like `date`, `platform`, and `ad_id`.
    - Relationship tests to ensure that all `ad_id`s in the final table exist in one of the source tables.
    - Custom tests to check for logical inconsistencies, e.g., `spend_usd < 0` or `clicks > impressions`.
3.  **Aggregate Table Tests**:
    - Check that `total_spend_usd` is never negative.
    - Check that `ctr` is always between 0 and 1 (or 100 if expressed as a percentage).

#### Additional Analysis
- In addition to the two core deliverables, an **extended daily aggregate table** was produced (Section 6).
- This table includes other crucial marketing KPIs such as **Cost Per Click (CPC)** and **Cost Per Acquisition (CPA)** at the daily platform level.
- This demonstrates how the unified ad-level table can serve as a foundational source of truth for a wide range of business intelligence and performance analysis tasks beyond the initial requirements.# Matter-Txechnical
