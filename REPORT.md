# Zippto Night-Owl Analytics — Technical Report

- **Live Dashboard:** [Paste your Streamlit Cloud URL here]
- **CFO Memo PDF:** `./CFO_MEMO.pdf`
- **SQL & Analysis Code:** `./sql/` and `./run_analysis.py`

## M1. Data Quality & Cleaning Audit
| Step | Issue Found | Rows Affected | Fix Applied | Rows Remaining |
| :--- | :--- | :---: | :--- | :---: |
| 0 | Raw `orders` extract | — | Loaded raw dataset | `[raw_rows]` |
| 1 | Internal / test orders | `[test_removed]` | Filtered out test flag rows | `[after_test]` |
| 2 | Exact duplicate rows (Q10) | `[dupes_removed]` | Dropped exact duplicate rows | `[after_dedup]` |
| 3 | Mixed UTC & IST timestamps (Q11) | `[utc_rows]` | Converted UTC (`+05:30`) to IST before windowing | `[after_tz]` |
| 4 | City spelling variants | `[city_fixed]` | Standardized casing/aliases (`BLR -> Bengaluru`, etc.) | `[after_city]` |
| 5 | Non-delivered / cancelled orders | `[non_deliv]` | Filtered to `status == 'delivered'` (Q1) | `[q1_delivered]` |

## M2. Unit Economics Build-Up (Post-Launch)
- **Formula:** `Contribution Margin = (GMV - Refunds - Discounts) - (Rider Cost + Packaging Cost + Allocated Night Store Cost)`
- **Store-Night Allocation:** Total night store operating cost is allocated across **all** open store-nights in the 8-week post-launch period, including store-nights with zero orders.
- *(Paste your city × daypart unit economics summary table from `results/` here.)*

## M3. The 12 Business Questions
| # | Question | Answer | Query / Reference |
| :- | :--- | :--- | :--- |
| 1 | Delivered orders after cleaning (all 16 weeks) | `[Q1]` | `sql/03_12_questions.sql` |
| 2 | Net GMV by city since launch, ranked | `[Q2]` | `sql/03_12_questions.sql` |
| 3 | Share of orders since launch that are night orders (%) | `[Q3%]` | `sql/03_12_questions.sql` |
| 4 | AOV (GMV) of night and day orders since launch | `[Night / Day]` | `sql/03_12_questions.sql` |
| 5 | On-time % for night and day orders since launch | `[Night% / Day%]` | `sql/03_12_questions.sql` |
| 6 | Contribution margin/order (night vs. day, incl. 0-order store-nights) | `[Night / Day]` | `sql/02_unit_econ.sql` |
| 7 | City with most negative contribution margin per night order | `[City]` | `sql/02_unit_econ.sql` |
| 8 | Night repeat rate (% of night customers with 2+ night orders) | `[Q8%]` | `run_analysis.py` |
| 9 | Refund rate (refunded GMV as % of GMV) night vs. day | `[Night% / Day%]` | `run_analysis.py` |
| 10 | Duplicate order rows removed | `[Q10]` | `sql/01_cleaning.sql` |
| 11 | Raw rows with timestamps in UTC | `[Q11]` | `sql/01_cleaning.sql` |
| 12 | Night orders/user (Free Delivery vs. Control) & % lift | `[T vs C, +Lift%]` | `run_analysis.py` |

## M4. Experiment Readout (Free Delivery vs. Control)
- **Randomization / SRM Check:** Chi-square p-value = `[p_srm]` across assigned users.
- **Primary & Secondary Metrics:** *(Fill conversion, frequency, AOV, margin per user, 95% CI, and p-values).*
- **Novelty Effect (Weeks 1–8):** *(Fill weekly lift trend from Week 1 to Week 8).*

## M5–M7 & Bonus Summary
- **M5 Dashboard:** Deployed on Streamlit with City, Hour Band, Week, and Experiment Group filters + drill-down.
- **M6 CFO Memo:** See `CFO_MEMO.md` / `CFO_MEMO.pdf`.
- **M7 AI Judgment:** See `AI_JUDGMENT.md`.
- **Bonus:** Daytime halo effect check + 4-week night demand forecast + "Ask the Data" tab in `app.py`.