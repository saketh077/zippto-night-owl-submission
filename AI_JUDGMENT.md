# AI Judgment (M7)

## 1. Where AI Helped
- **Pipeline & SQL scaffolding:** Used AI to structure the cleaning order of operations (`test orders -> duplicates -> UTC-to-IST shift -> city standardization`) and draft DuckDB/PostgreSQL queries for the 12 business questions.
- **Dashboard & repo setup:** Accelerated building the multi-filter Streamlit dashboard (`app.py`) and organizing the repository layout.

## 2. How I Verified AI Outputs
- **Row-count reconciliation:** Checked exact row counts before and after every cleaning step (`raw -> non-test -> deduplicated -> delivered -> post-launch`) to ensure zero silent row drops.
- **Midnight boundary audit:** Manually inspected orders timestamped between `18:30` and `22:30 UTC` to verify that adding `+05:30` shifted them accurately into the `00:00–04:00 IST` night window.
- **Formula cross-check:** Recomputed contribution margin independently in Python and SQL to confirm both matched to the decimal.

## 3. Where AI Was Wrong (Concrete Catch)
- **Zero-order store-nights & schema assumptions:** In the initial SQL/Python drafts, AI assumed generic column names (`tz_flag`, `delivery_mins`) that did not match the raw CSV headers, and an early margin draft averaged night store costs only across nights with orders rather than dividing across *all* open store-nights (which would have understated night losses). I fixed this by inspecting the actual CSV schemas and cost sheet first and enforcing an outer/calendar join on all store-nights.