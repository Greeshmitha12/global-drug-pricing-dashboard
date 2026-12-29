import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Page config
st.set_page_config(
    page_title="Global Drug Pricing & Reimbursement Dashboard",
    page_icon="🌍",
    layout="wide",
)


# Load data
@st.cache_data
def load_data():
  df = pd.read_csv("data.csv")
  df["estimated_net_price_usd"] = df["list_price_annual_usd"] * (
      1 - df["estimated_discount_pct"] / 100
  )
  return df


df = load_data()

# Header
st.title("🌍 Global Drug Pricing & Reimbursement Dashboard")
st.caption(
    "Interactive Market Access analytics comparing international list/net"
    " prices, time-to-reimbursement, and HTA decision outcomes across 6 major"
    " markets. *(Note: Dataset uses illustrative benchmark figures modeled on"
    " real-world HTA patterns.)*"
)

# Sidebar Filters
st.sidebar.header("🔎 Filters")

therapeutic_areas = st.sidebar.multiselect(
    "Therapeutic Area",
    options=sorted(df["therapeutic_area"].unique()),
    default=sorted(df["therapeutic_area"].unique()),
)

drugs = st.sidebar.multiselect(
    "Drug Name",
    options=sorted(
        df[df["therapeutic_area"].isin(therapeutic_areas)]["drug_name"].unique()
    ),
    default=sorted(
        df[df["therapeutic_area"].isin(therapeutic_areas)]["drug_name"].unique()
    ),
)

countries = st.sidebar.multiselect(
    "Country / Market",
    options=sorted(df["country"].unique()),
    default=sorted(df["country"].unique()),
)

statuses = st.sidebar.multiselect(
    "Reimbursement Status",
    options=sorted(df["reimbursement_status"].unique()),
    default=sorted(df["reimbursement_status"].unique()),
)

# Apply filters
filtered_df = df[
    (df["therapeutic_area"].isin(therapeutic_areas))
    & (df["drug_name"].isin(drugs))
    & (df["country"].isin(countries))
    & (df["reimbursement_status"].isin(statuses))
].copy()

if filtered_df.empty:
  st.warning(
      "No records match your selected filters. Please adjust the sidebar"
      " filters."
  )
  st.stop()

# KPI Cards Row
col1, col2, col3, col4 = st.columns(4)
avg_list_price = filtered_df["list_price_annual_usd"].mean()
avg_net_price = filtered_df["estimated_net_price_usd"].mean()
avg_time_to_reimb = filtered_df["time_to_reimbursement_days"].mean()
rec_rate = (filtered_df["reimbursement_status"] == "Recommended").mean() * 100

col1.metric("Avg. Annual List Price", f"${avg_list_price:,.0f}")
col2.metric("Avg. Est. Net Price", f"${avg_net_price:,.0f}")
col3.metric("Avg. Time to Reimbursement", f"{avg_time_to_reimb:.0f} days")
col4.metric("Full Recommendation Rate", f"{rec_rate:.1f}%")

st.divider()

# Multi-Tab Layout
tab1, tab2, tab3, tab4 = st.tabs([
    "💰 Price Benchmarking",
    "⏱️ Access & Reimbursement",
    "🎛️ Discount Scenario Simulator",
    "📋 Comparison Matrix & Export",
])

# --- TAB 1: Price Benchmarking ---
with tab1:
  st.subheader("Annual List Price vs. Estimated Net Price by Country (USD)")
  price_mode = st.radio(
      "Select Price Metric",
      ["List Price (USD)", "Estimated Net Price (USD)"],
      horizontal=True,
  )
  y_col = (
      "list_price_annual_usd"
      if price_mode == "List Price (USD)"
      else "estimated_net_price_usd"
  )

  fig_price = px.bar(
      filtered_df,
      x="country",
      y=y_col,
      color="drug_name",
      barmode="group",
      text_auto=".2s",
      labels={
          "country": "Country",
          y_col: f"Annual {price_mode}",
          "drug_name": "Drug",
      },
      title=f"Global {price_mode} Comparison",
      height=450,
  )
  fig_price.update_layout(
      legend_title_text="Drug", yaxis_tickprefix="$", yaxis_tickformat=",.0f"
  )
  st.plotly_chart(fig_price, width="stretch")

  st.subheader("Price Index vs. US List Price (US = 1.00)")
  pivot_idx = filtered_df.pivot(
      index="drug_name", columns="country", values="price_index_vs_us"
  )
  fig_heat = px.imshow(
      pivot_idx,
      text_auto=".2f",
      color_continuous_scale="Blues",
      aspect="auto",
      labels=dict(
          x="Country", y="Drug", color="Price Index (vs. US)"
      ),
      title="Relative Price Index Heatmap (Lower = Bigger Discount vs. US)",
      height=360,
  )
  st.plotly_chart(fig_heat, width="stretch")

# --- TAB 2: Access & Reimbursement ---
with tab2:
  c1, c2 = st.columns(2)
  with c1:
    st.subheader("Time to Reimbursement by Country")
    fig_time = px.bar(
        filtered_df.groupby("country", as_index=False)[
            "time_to_reimbursement_days"
        ].mean(),
        x="time_to_reimbursement_days",
        y="country",
        orientation="h",
        color="time_to_reimbursement_days",
        color_continuous_scale="Tealgrn",
        labels={
            "time_to_reimbursement_days": "Avg. Days (Approval → HTA Decision)",
            "country": "Country",
        },
        title="Average Delay from Regulatory Approval to Reimbursement",
        height=400,
    )
    fig_time.update_layout(
        yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False
    )
    st.plotly_chart(fig_time, width="stretch")

  with c2:
    st.subheader("HTA Reimbursement Outcomes")
    status_counts = (
        filtered_df.groupby(["country", "reimbursement_status"])
        .size()
        .reset_index(name="count")
    )
    fig_status = px.bar(
        status_counts,
        x="country",
        y="count",
        color="reimbursement_status",
        color_discrete_map={
            "Recommended": "#2ecc71",
            "Restricted": "#f39c12",
            "Not Recommended": "#e74c3c",
        },
        labels={
            "country": "Country",
            "count": "Number of Drugs",
            "reimbursement_status": "Status",
        },
        title="Reimbursement Decision Breakdown by Market",
        height=400,
    )
    st.plotly_chart(fig_status, width="stretch")

# --- TAB 3: Discount Scenario Simulator ---
with tab3:
  st.subheader("Interactive Payer Discount / Net-Price Simulator")
  st.write(
      "Model how an additional confidential rebate or Managed Entry Agreement"
      " (MEA) discount impacts the effective annual net price and price parity"
      " versus the US market."
  )

  sim_drug = st.selectbox("Select Drug to Model", sorted(df["drug_name"].unique()))
  sim_df = df[df["drug_name"] == sim_drug].copy()

  extra_discount = st.slider(
      "Apply Additional Negotiated Discount (%)",
      min_value=0,
      max_value=50,
      value=10,
      step=1,
  )

  sim_df["simulated_total_discount_pct"] = (
      sim_df["estimated_discount_pct"] + extra_discount
  ).clip(upper=85)
  sim_df["simulated_net_price_usd"] = sim_df["list_price_annual_usd"] * (
      1 - sim_df["simulated_total_discount_pct"] / 100
  )

  us_base = sim_df[sim_df["country"] == "United States"]["list_price_annual_usd"].values
  if len(us_base) > 0:
    sim_df["savings_vs_us_list_pct"] = (
        1 - sim_df["simulated_net_price_usd"] / us_base[0]
    ) * 100

  fig_sim = go.Figure()
  fig_sim.add_trace(
      go.Bar(
          name="Current Est. Net Price",
          x=sim_df["country"],
          y=sim_df["estimated_net_price_usd"],
          marker_color="#95a5a6",
      )
  )
  fig_sim.add_trace(
      go.Bar(
          name=f"Simulated Net Price (+{extra_discount}% rebate)",
          x=sim_df["country"],
          y=sim_df["simulated_net_price_usd"],
          marker_color="#2980b9",
      )
  )
  fig_sim.update_layout(
      barmode="group",
      title=f"{sim_drug}: Current vs. Simulated Net Price by Country",
      yaxis_title="Annual Price (USD)",
      yaxis_tickprefix="$",
      yaxis_tickformat=",.0f",
      height=420,
  )
  st.plotly_chart(fig_sim, width="stretch")

  display_cols = [
      "country",
      "hta_agency",
      "list_price_annual_usd",
      "estimated_discount_pct",
      "simulated_total_discount_pct",
      "simulated_net_price_usd",
  ]
  if "savings_vs_us_list_pct" in sim_df.columns:
    display_cols.append("savings_vs_us_list_pct")
  st.dataframe(sim_df[display_cols].reset_index(drop=True), width="stretch")

# --- TAB 4: Comparison Matrix & Export ---
with tab4:
  st.subheader("Filtered Dataset & Export")
  st.dataframe(filtered_df.reset_index(drop=True), width="stretch")

  csv_data = filtered_df.to_csv(index=False).encode("utf-8")
  st.download_button(
      label="📥 Download Filtered Data (CSV)",
      data=csv_data,
      file_name="global_drug_pricing_filtered.csv",
      mime="text/csv",
  )