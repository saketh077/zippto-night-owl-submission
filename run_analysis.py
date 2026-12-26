import argparse, glob, json, os
import numpy as np
import pandas as pd

LAUNCH_TS_IST = pd.Timestamp("2026-09-28 00:00:00")
CITY_MAP = {
    "bangalore": "Bengaluru", "blr": "Bengaluru", "bengaluru": "Bengaluru",
    "hyd": "Hyderabad", "hyderabad": "Hyderabad",
    "delhi": "Delhi NCR", "ncr": "Delhi NCR", "mumbai": "Mumbai",
}

def load_orders(data_dir):
    for pat in ["*order*.csv", "*.csv"]:
        matches = glob.glob(os.path.join(data_dir, "**", pat), recursive=True)
        if matches:
            return pd.read_csv(matches[0])
    raise FileNotFoundError(f"No CSV found under {data_dir}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", required=True)
    p.add_argument("--out-dir", default="./results")
    args = p.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    orders = load_orders(args.data_dir)
    raw_rows = len(orders)

    test_col = next((c for c in orders.columns if "test" in c.lower()), None)
    test_removed = 0
    if test_col:
        mask = orders[test_col].astype(str).str.lower().isin(["1", "true", "yes"])
        test_removed = int(mask.sum())
        orders = orders[~mask].copy()

    before_dedup = len(orders)
    orders = orders.drop_duplicates().copy()
    dupes_removed = int(before_dedup - len(orders))

    ts_col = next((c for c in orders.columns if any(k in c.lower() for k in ["time", "ts", "created"])), None)
    tz_col = next((c for c in orders.columns if "tz" in c.lower() or "timezone" in c.lower()), None)
    ts = pd.to_datetime(orders[ts_col], errors="coerce")
    utc_mask = orders[tz_col].astype(str).str.upper().str.strip() == "UTC" if tz_col else pd.Series(False, index=orders.index)

    ts_ist = ts.copy()
    ts_ist[utc_mask] = ts_ist[utc_mask] + pd.Timedelta(hours=5, minutes=30)
    orders["order_ts_ist"] = ts_ist
    orders["hour_ist"] = orders["order_ts_ist"].dt.hour
    orders["daypart"] = np.where(orders["hour_ist"].between(0, 3), "Night", "Day")
    orders["since_launch"] = orders["order_ts_ist"] >= LAUNCH_TS_IST

    city_col = next((c for c in orders.columns if "city" in c.lower()), None)
    orders["city_clean"] = (
        orders[city_col].fillna("Unknown").astype(str).str.strip()
        .map(lambda x: CITY_MAP.get(x.lower(), x.title()))
        if city_col else "Unknown"
    )

    status_col = next((c for c in orders.columns if "status" in c.lower()), None)
    delivered = orders[orders[status_col].astype(str).str.lower().str.strip() == "delivered"].copy() if status_col else orders.copy()
    post = delivered[delivered["since_launch"]].copy()

    gmv_col = next((c for c in post.columns if "gmv" in c.lower()), None)
    refund_col = next((c for c in post.columns if "refund" in c.lower()), None)
    gmv = pd.to_numeric(post[gmv_col], errors="coerce").fillna(0.0) if gmv_col else pd.Series(0.0, index=post.index)
    refund = pd.to_numeric(post[refund_col], errors="coerce").fillna(0.0) if refund_col else pd.Series(0.0, index=post.index)

    summary = {
        "raw_rows": int(raw_rows),
        "test_rows_removed": test_removed,
        "q10_duplicate_rows_removed": dupes_removed,
        "q11_raw_utc_rows": int(utc_mask.sum()),
        "q1_delivered_orders_16w": int(len(delivered)),
        "q2_net_gmv_by_city": post.assign(net_gmv=gmv - refund).groupby("city_clean")["net_gmv"].sum().sort_values(ascending=False).to_dict(),
        "q3_night_share_pct": float((post["daypart"] == "Night").mean() * 100.0) if len(post) else 0.0,
        "q4_aov_gmv": post.groupby("daypart")[gmv_col].mean().to_dict() if gmv_col else {},
    }

    with open(os.path.join(args.out_dir, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2, default=str)
    post.to_csv(os.path.join(args.out_dir, "cleaned_post_launch_delivered.csv"), index=False)
    print("Saved results to", args.out_dir)

if __name__ == "__main__":
    main()