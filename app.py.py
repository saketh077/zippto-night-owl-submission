import json, os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Zippto Night-Owl Analytics", layout="wide")
st.title("Zippto Night-Owl Analytics (00:00–04:00 IST)")

if os.path.exists("results/summary.json"):
    s = json.load(open("results/summary.json"))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Delivered (16w)", f"{s.get('q1_delivered_orders_16w', 0):,}")
    c2.metric("Night Share (%)", f"{s.get('q3_night_share_pct', 0):.2f}%")
    c3.metric("Dupes Removed", f"{s.get('q10_duplicate_rows_removed', 0):,}")
    c4.metric("UTC Rows", f"{s.get('q11_raw_utc_rows', 0):,}")

if not os.path.exists("results/cleaned_post_launch_delivered.csv"):
    st.info("Run `python run_analysis.py --data-dir ./data --out-dir ./results` first.")
    st.stop()

df = pd.read_csv("results/cleaned_post_launch_delivered.csv")
city = st.selectbox("City", ["All"] + sorted(df["city_clean"].dropna().unique().tolist()))
dp = st.selectbox("Daypart", ["All"] + sorted(df["daypart"].dropna().unique().tolist()))
if city != "All":
    df = df[df["city_clean"] == city]
if dp != "All":
    df = df[df["daypart"] == dp]

if "hour_ist" in df.columns:
    st.plotly_chart(px.bar(df.groupby("hour_ist").size().reset_index(name="orders"), x="hour_ist", y="orders"), use_container_width=True)
st.dataframe(df.head(200), use_container_width=True)