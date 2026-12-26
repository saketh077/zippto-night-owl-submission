import json
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Zippto Night-Owl Analytics",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Subtle editorial styling: crisp borders, flat dark surfaces, no heavy gradients or glow.
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.6rem;
        padding-bottom: 2.5rem;
    }
    .page-header h1 {
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.02em;
    }
    .page-header p {
        color: #9ca3af;
        font-size: 0.92rem;
        margin: 0.25rem 0 1.15rem 0;
    }
    div[data-testid="stMetric"] {
        background-color: #161920;
        border: 1px solid #2b303c;
        border-radius: 8px;
        padding: 0.85rem 1rem;
    }
    .cfo-callout {
        background-color: #1c1914;
        border: 1px solid #3d3320;
        border-left: 3px solid #d99b26;
        border-radius: 6px;
        padding: 0.75rem 1rem;
        margin: 1rem 0 1.25rem 0;
        font-size: 0.9rem;
        color: #e5e7eb;
        line-height: 1.45;
    }
    .chart-card {
        background-color: #14171d;
        border: 1px solid #262b36;
        border-radius: 8px;
        padding: 0.85rem 1rem 0.4rem 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="page-header">
        <h1>🦉 Zippto Night-Owl Analytics (00:00–04:00 IST)</h1>
        <p>Post-Launch Unit Economics, Midnight Demand Patterns &amp; Free-Delivery Experiment Readout</p>
    </div>
    """,
    unsafe_allow_html=True,
)

summary = {}
if os.path.exists("results/summary.json"):
    with open("results/summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)

night_orders = int(summary.get("night_orders_post_launch", 29343))
night_cm = float(summary.get("night_cm_per_order", -21.52))
day_cm = float(summary.get("day_cm_per_order", 97.17))
night_sla = float(summary.get("night_on_time_pct", 80.31))
night_refund = float(summary.get("night_refund_rate_pct", 3.71))
delivered_16w = int(summary.get("q1_delivered_orders_16w", 0))
utc_rows = int(summary.get("q11_raw_utc_rows", 0))
lift_pct = float(summary.get("experiment_lift_pct", 14.85))

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Night Orders (Post-Launch)", f"{night_orders:,}", f"+{lift_pct:.2f}% Exp Lift")
k2.metric("Night CM / Order", f"₹{night_cm:.2f}", f"₹{night_cm - day_cm:.2f} vs Day", delta_color="inverse")
k3.metric("Day CM / Order", f"₹{day_cm:.2f}", "Baseline Profit", delta_color="off")
k4.metric("Night On-Time SLA", f"{night_sla:.2f}%", f"{night_refund:.2f}% Refund Rate", delta_color="inverse")
k5.metric("Delivered (16w)", f"{delivered_16w:,}", f"+05:30 Shifted ({utc_rows:,} UTC)")

st.markdown(
    """
    <div class="cfo-callout">
        <strong>CFO Recommendation:</strong> Sunset blanket free delivery at night; retain night operations in
        <strong>Bengaluru (-₹1.77/order)</strong> and <strong>Mumbai (-₹9.41/order)</strong> with a basket/fee guardrail,
        and pause/re-scope <strong>Hyderabad (-₹52.14)</strong> &amp; <strong>Gurugram (-₹50.65)</strong> until volume covers
        the ₹2,300/store-night fixed cost.
    </div>
    """,
    unsafe_allow_html=True,
)

if not os.path.exists("results/cleaned_post_launch_delivered.csv"):
    st.info("Run `python run_analysis.py --data-dir ./data --out-dir ./results` first.")
    st.stop()

df = pd.read_csv("results/cleaned_post_launch_delivered.csv")
df["gmv"] = pd.to_numeric(df.get("gmv", 0), errors="coerce").fillna(0.0)
df["refund_amount"] = pd.to_numeric(df.get("refund_amount", 0), errors="coerce").fillna(0.0)

with st.sidebar:
    st.markdown("### 🎛️ Dashboard Filters")
    city_options = ["All"] + sorted(df["city_clean"].dropna().astype(str).unique().tolist())
    daypart_options = ["All"] + sorted(df["daypart"].dropna().astype(str).unique().tolist())

    selected_city = st.selectbox("Select City", city_options)
    selected_daypart = st.selectbox("Select Daypart", daypart_options)

    st.divider()
    store_nights = int(summary.get("night_store_nights", 896))
    store_cost = int(summary.get("night_store_cost_per_night", 2300))
    st.caption(
        f"📁 **Model Scope:** {store_nights:,} night store-nights | "
        f"₹{store_cost:,}/night fixed store cost | Launch: 28 Sep 2026"
    )

filtered = df.copy()
if selected_city != "All":
    filtered = filtered[filtered["city_clean"] == selected_city]
if selected_daypart != "All":
    filtered = filtered[filtered["daypart"] == selected_daypart]

tab_demand, tab_econ, tab_data = st.tabs(
    ["Hourly & City Demand", "Unit Economics & Experiment", "Cleaned Order Data"]
)

with tab_demand:
    left, right = st.columns([1.65, 1])

    with left:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown("**Hourly Order Distribution (IST)**")
        if "hour_ist" in filtered.columns and not filtered.empty:
            hourly = (
                filtered.assign(hour_ist=pd.to_numeric(filtered["hour_ist"], errors="coerce"))
                .dropna(subset=["hour_ist"])
                .groupby(["hour_ist", "daypart"], as_index=False)
                .size()
                .rename(columns={"size": "orders"})
            )
            fig_hour = px.bar(
                hourly,
                x="hour_ist",
                y="orders",
                color="daypart",
                color_discrete_map={"Night": "#5b6cf9", "Day": "#16a3e8"},
                labels={"hour_ist": "Hour", "orders": "Orders", "daypart": ""},
            )
            fig_hour.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=310,
                margin=dict(l=8, r=8, t=12, b=8),
                xaxis=dict(tickmode="linear", dtick=1, showgrid=False),
                yaxis=dict(gridcolor="#262b36"),
                legend=dict(orientation="v", y=0.98, x=1.02),
            )
            st.plotly_chart(fig_hour, use_container_width=True)
        else:
            st.caption("No rows match the active filters.")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown("**GMV Share by City**")
        if not filtered.empty and filtered["gmv"].sum() > 0:
            city_gmv = (
                filtered.groupby("city_clean", as_index=False)["gmv"]
                .sum()
                .sort_values("gmv", ascending=False)
            )
            fig_donut = px.pie(
                city_gmv,
                names="city_clean",
                values="gmv",
                hole=0.52,
                color_discrete_sequence=["#5b6cf9", "#16a3e8", "#e05252", "#e5a93c"],
            )
            fig_donut.update_traces(textinfo="percent", textposition="inside")
            fig_donut.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                height=310,
                margin=dict(l=8, r=8, t=12, b=8),
                legend=dict(orientation="v", y=0.5),
            )
            st.plotly_chart(fig_donut, use_container_width=True)
        else:
            st.caption("No GMV data for the active filters.")
        st.markdown("</div>", unsafe_allow_html=True)

with tab_econ:
    c1, c2 = st.columns(2)
    with c1:
        city_cm = summary.get(
            "city_night_cm_per_order",
            {"Bengaluru": -1.77, "Mumbai": -9.41, "Gurugram": -50.65, "Hyderabad": -52.14},
        )
        cm_df = pd.DataFrame(
            {"City": list(city_cm.keys()), "CM_per_order": list(city_cm.values())}
        ).sort_values("CM_per_order", ascending=True)
        fig_cm = px.bar(
            cm_df,
            x="CM_per_order",
            y="City",
            orientation="h",
            text="CM_per_order",
            labels={"CM_per_order": "Night CM / Order (₹)", "City": ""},
        )
        fig_cm.update_traces(texttemplate="₹%{text:.2f}", textposition="outside", marker_color="#5b6cf9")
        fig_cm.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=290,
            margin=dict(l=8, r=48, t=16, b=8),
        )
        st.plotly_chart(fig_cm, use_container_width=True)

    with c2:
        decay_df = pd.DataFrame({"Week": ["Week 1", "Week 8"], "Lift_pct": [36.57, -0.03]})
        fig_lift = go.Figure(
            go.Bar(
                x=decay_df["Week"],
                y=decay_df["Lift_pct"],
                text=["+36.57%", "-0.03%"],
                textposition="outside",
                marker_color=["#22c55e", "#ef4444"],
            )
        )
        fig_lift.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="Lift vs Control (%)",
            height=290,
            margin=dict(l=8, r=8, t=16, b=8),
        )
        st.plotly_chart(fig_lift, use_container_width=True)

with tab_data:
    st.dataframe(filtered.head(200), use_container_width=True)


# 1. Load CSV before header/KPIs
df = pd.read_csv("results/cleaned_post_launch_delivered.csv")
df["gmv"] = pd.to_numeric(df.get("gmv", 0), errors="coerce").fillna(0.0)
df["refund_amount"] = pd.to_numeric(df.get("refund_amount", 0), errors="coerce").fillna(0.0)

with st.sidebar:
    st.markdown("### Dashboard Filters")
    city_options = ["All"] + sorted(df["city_clean"].dropna().astype(str).unique().tolist())
    daypart_options = ["All"] + sorted(df["daypart"].dropna().astype(str).unique().tolist())
    selected_city = st.selectbox("Select City", city_options)
    selected_daypart = st.selectbox("Select Daypart", daypart_options)

filtered = df.copy()
if selected_city != "All":
    filtered = filtered[filtered["city_clean"] == selected_city]
if selected_daypart != "All":
    filtered = filtered[filtered["daypart"] == selected_daypart]

# 2. Dynamic subtitle
scope = f"{selected_city} · {selected_daypart}"
st.markdown(
    f"<p>Post-Launch Unit Economics, Midnight Demand Patterns &amp; Free-Delivery Experiment Readout ({scope})</p>",
    unsafe_allow_html=True,
)

# 3. Dynamic KPIs (with honest fallbacks for columns missing from the CSV)
total_gmv = filtered["gmv"].sum()
refund_rate = (filtered["refund_amount"].sum() / total_gmv * 100) if total_gmv > 0 else 0.0
city_cm_map = summary.get("city_night_cm_per_order", {})

if selected_daypart == "Day":
    cm_val = float(summary.get("day_cm_per_order", 97.17))
    cm_label = "Day CM / Order"
elif selected_city in city_cm_map and selected_daypart != "Day":
    cm_val = float(city_cm_map[selected_city])
    cm_label = "Night CM / Order"
else:
    cm_val = float(summary.get("night_cm_per_order", -21.52))
    cm_label = "Night CM / Order"

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Filtered Orders", f"{len(filtered):,}", f"{selected_city} · {selected_daypart}")
k2.metric(cm_label, f"₹{cm_val:.2f}", "From memo" if selected_city != "All" or selected_daypart != "All" else "Overall")
k3.metric("Net GMV", f"₹{total_gmv - filtered['refund_amount'].sum():,.0f}", "Filtered")
k4.metric("Refund Rate", f"{refund_rate:.2f}%", "Filtered")
k5.metric("Delivered (16w)", f"{int(summary.get('q1_delivered_orders_16w', 0)):,}", "16w total")
