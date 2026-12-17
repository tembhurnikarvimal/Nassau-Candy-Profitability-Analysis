from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "Nassau Candy Distributor.csv"

st.set_page_config(page_title="Nassau Candy | Profitability", page_icon="🍬", layout="wide")
st.title("🍬 Nassau Candy Distributor")
st.subheader("Product Line Profitability & Margin Performance Analysis")
st.caption("Interactive sales, gross profit, margin and product portfolio analysis")

@st.cache_data
def load_data():
    d = pd.read_csv(DATA)
    for c in ["Order Date", "Ship Date"]:
        d[c] = pd.to_datetime(d[c], dayfirst=True, errors="coerce")
    for c in ["Sales", "Units", "Gross Profit", "Cost"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.drop_duplicates().dropna(subset=["Order Date","Division","Product Name","Sales","Units","Gross Profit","Cost"])
    d = d[(d["Sales"] > 0) & (d["Units"] > 0)].copy()
    d["Gross Margin (%)"] = d["Gross Profit"] / d["Sales"] * 100
    d["Profit per Unit"] = d["Gross Profit"] / d["Units"]
    d["Order Month"] = d["Order Date"].dt.to_period("M").astype(str)
    return d

df = load_data()
with st.sidebar:
    st.header("Filters")
    min_date, max_date = df["Order Date"].min().date(), df["Order Date"].max().date()
    date_range = st.date_input("Order date range", value=(min_date,max_date), min_value=min_date, max_value=max_date)
    divisions = st.multiselect("Division", sorted(df["Division"].dropna().unique()), default=sorted(df["Division"].dropna().unique()))
    products = st.multiselect("Product", sorted(df["Product Name"].dropna().unique()))
    margin_threshold = st.slider("Minimum gross margin (%)", 0, 100, 0)

filtered = df.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    filtered = filtered[(filtered["Order Date"].dt.date >= date_range[0]) & (filtered["Order Date"].dt.date <= date_range[1])]
if divisions:
    filtered = filtered[filtered["Division"].isin(divisions)]
if products:
    filtered = filtered[filtered["Product Name"].isin(products)]
filtered = filtered[filtered["Gross Margin (%)"] >= margin_threshold]

if filtered.empty:
    st.warning("No rows match the selected filters. Change the filters.")
    st.stop()

sales = filtered["Sales"].sum()
profit = filtered["Gross Profit"].sum()
cost = filtered["Cost"].sum()
margin = profit / sales * 100 if sales else 0
units = filtered["Units"].sum()
orders = filtered["Order ID"].nunique() if "Order ID" in filtered else len(filtered)

c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Total Sales", f"${sales:,.2f}")
c2.metric("Gross Profit", f"${profit:,.2f}")
c3.metric("Gross Margin", f"{margin:.2f}%")
c4.metric("Units Sold", f"{units:,.0f}")
c5.metric("Orders", f"{orders:,}")

st.divider()
left,right = st.columns(2)
prod = filtered.groupby("Product Name", as_index=False).agg(Sales=("Sales","sum"), Gross_Profit=("Gross Profit","sum"), Units=("Units","sum"), Cost=("Cost","sum"))
prod["Gross_Margin_Pct"] = prod["Gross_Profit"] / prod["Sales"] * 100
with left:
    st.subheader("Top 10 Products by Gross Profit")
    top = prod.nlargest(10,"Gross_Profit").sort_values("Gross_Profit")
    fig = px.bar(top, x="Gross_Profit", y="Product Name", orientation="h", labels={"Gross_Profit":"Gross Profit","Product Name":"Product"})
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Division Performance")
    div = filtered.groupby("Division", as_index=False).agg(Sales=("Sales","sum"), Gross_Profit=("Gross Profit","sum"), Cost=("Cost","sum"))
    div["Gross_Margin_Pct"] = div["Gross_Profit"] / div["Sales"] * 100
    fig = px.bar(div, x="Division", y="Gross_Margin_Pct", color="Division", labels={"Gross_Margin_Pct":"Gross Margin (%)"})
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Monthly Sales and Gross Profit")
monthly = filtered.set_index("Order Date").resample("MS").agg(Sales=("Sales","sum"), Gross_Profit=("Gross Profit","sum")).reset_index()
monthly = monthly.melt(id_vars="Order Date", var_name="Metric", value_name="Amount")
st.plotly_chart(px.line(monthly, x="Order Date", y="Amount", color="Metric", markers=True), use_container_width=True)

st.subheader("Cost vs Sales and Margin")
scatter = px.scatter(filtered, x="Sales", y="Gross Margin (%)", color="Division", hover_name="Product Name", size="Units", opacity=0.55)
st.plotly_chart(scatter, use_container_width=True)

st.subheader("Product Profitability Table")
table = prod.copy()
table["Profit Contribution (%)"] = table["Gross_Profit"] / table["Gross_Profit"].sum() * 100
table = table.sort_values("Gross_Profit", ascending=False)
st.dataframe(table, use_container_width=True, hide_index=True)

st.subheader("Pareto: Cumulative Profit Contribution")
pareto = table.sort_values("Gross_Profit", ascending=False).copy()
pareto["Profit Contribution (%)"] = pareto["Gross_Profit"] / pareto["Gross_Profit"].sum() * 100
pareto["Cumulative Profit (%)"] = pareto["Profit Contribution (%)"].cumsum()
fig = px.bar(pareto, x="Product Name", y="Profit Contribution (%)", title="Profit contribution by product")
fig.add_scatter(x=pareto["Product Name"], y=pareto["Cumulative Profit (%)"], mode="lines+markers", name="Cumulative %", yaxis="y2")
fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0,105], title="Cumulative Profit (%)"))
st.plotly_chart(fig, use_container_width=True)

st.download_button("Download filtered data (CSV)", filtered.to_csv(index=False).encode("utf-8"), "filtered_nassau_data.csv", "text/csv")
st.caption("Note: dashboard uses the supplied CSV and recalculates metrics from filtered records. Check source date quality before using shipping-time conclusions.")
