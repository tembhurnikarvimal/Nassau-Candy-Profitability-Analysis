from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "Nassau Candy Distributor.csv"
OUT = ROOT / "outputs"
CHARTS = OUT / "charts"
OUT.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

def load_data():
    df = pd.read_csv(DATA)
    required = ["Order Date", "Ship Date", "Division", "Product Name", "Sales", "Units", "Gross Profit", "Cost"]
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    for c in ["Order Date", "Ship Date"]:
        # Source dates are in day-month-year format in the supplied file.
        df[c] = pd.to_datetime(df[c], dayfirst=True, errors="coerce")
    for c in ["Sales", "Units", "Gross Profit", "Cost"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df

def main():
    df = load_data()
    initial_rows = len(df)
    duplicate_rows = int(df.duplicated().sum())
    missing_before = df.isna().sum().to_dict()

    # Remove exact duplicates, then rows without core measures or labels.
    df = df.drop_duplicates().copy()
    core = ["Order Date", "Ship Date", "Division", "Product Name", "Sales", "Units", "Gross Profit", "Cost"]
    df = df.dropna(subset=core).copy()
    # Exclude impossible denominator values from per-unit / margin metrics.
    df = df[(df["Sales"] > 0) & (df["Units"] > 0)].copy()

    df["Gross Margin (%)"] = np.where(df["Sales"] != 0, df["Gross Profit"] / df["Sales"] * 100, np.nan)
    df["Profit per Unit"] = np.where(df["Units"] != 0, df["Gross Profit"] / df["Units"], np.nan)
    df["Revenue Contribution (%)"] = df["Sales"] / df["Sales"].sum() * 100
    total_profit = df["Gross Profit"].sum()
    df["Profit Contribution (%)"] = np.where(total_profit != 0, df["Gross Profit"] / total_profit * 100, np.nan)
    df["Shipping Days"] = (df["Ship Date"] - df["Order Date"]).dt.days

    # Export cleaned data
    df.to_csv(OUT / "cleaned_nassau_data.csv", index=False)

    # Product-level and division-level aggregations
    product = df.groupby(["Product ID", "Product Name"], dropna=False).agg(
        Orders=("Order ID", "nunique") if "Order ID" in df.columns else ("Row ID", "count"),
        Sales=("Sales", "sum"), Units=("Units", "sum"),
        Gross_Profit=("Gross Profit", "sum"), Cost=("Cost", "sum")
    ).reset_index()
    product["Gross_Margin_Pct"] = product["Gross_Profit"] / product["Sales"] * 100
    product["Profit_Per_Unit"] = product["Gross_Profit"] / product["Units"]
    product["Revenue_Contribution_Pct"] = product["Sales"] / product["Sales"].sum() * 100
    product["Profit_Contribution_Pct"] = product["Gross_Profit"] / product["Gross_Profit"].sum() * 100
    product = product.sort_values("Gross_Profit", ascending=False)
    product.to_csv(OUT / "product_profitability.csv", index=False)

    division = df.groupby("Division").agg(
        Sales=("Sales", "sum"), Units=("Units", "sum"),
        Gross_Profit=("Gross Profit", "sum"), Cost=("Cost", "sum"),
        Rows=("Division", "size")
    ).reset_index()
    division["Gross_Margin_Pct"] = division["Gross_Profit"] / division["Sales"] * 100
    division["Profit_Contribution_Pct"] = division["Gross_Profit"] / division["Gross_Profit"].sum() * 100
    division = division.sort_values("Gross_Profit", ascending=False)
    division.to_csv(OUT / "division_performance.csv", index=False)

    # Pareto table by product
    pareto = product.copy()
    pareto["Cumulative_Profit_Pct"] = pareto["Profit_Contribution_Pct"].cumsum()
    pareto["Pareto_Group"] = np.where(pareto["Cumulative_Profit_Pct"] <= 80, "Top 80% profit group", "Remaining products")
    pareto.to_csv(OUT / "pareto_analysis.csv", index=False)

    # Monthly trend based on Order Date
    monthly = df.set_index("Order Date").resample("MS").agg(
        Sales=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum"), Units=("Units", "sum")
    ).reset_index()
    monthly.to_csv(OUT / "monthly_trends.csv", index=False)

    # Data quality checks
    margin_diff = (df["Sales"] - df["Cost"] - df["Gross Profit"]).abs()
    date_inversions = int((df["Ship Date"] < df["Order Date"]).sum())
    shipping = df["Shipping Days"].dropna()
    quality = {
        "input_rows": initial_rows,
        "exact_duplicate_rows_removed": duplicate_rows,
        "rows_after_cleaning": len(df),
        "missing_values_before_cleaning": {k:int(v) for k,v in missing_before.items()},
        "gross_profit_reconciliation_max_abs_difference": float(margin_diff.max()) if len(margin_diff) else None,
        "rows_where_ship_date_precedes_order_date": date_inversions,
        "shipping_days_min": int(shipping.min()) if len(shipping) else None,
        "shipping_days_median": float(shipping.median()) if len(shipping) else None,
        "shipping_days_max": int(shipping.max()) if len(shipping) else None,
        "note": "The supplied file has unusually long order-to-ship intervals; verify source date fields before making logistics claims."
    }
    (OUT / "data_quality.json").write_text(json.dumps(quality, indent=2))

    # KPIs
    total_sales = float(df["Sales"].sum())
    total_gp = float(df["Gross Profit"].sum())
    total_cost = float(df["Cost"].sum())
    kpis = {
        "rows": int(len(df)), "products": int(df["Product Name"].nunique()),
        "divisions": int(df["Division"].nunique()), "orders": int(df["Order ID"].nunique()) if "Order ID" in df.columns else None,
        "sales": total_sales, "gross_profit": total_gp, "cost": total_cost,
        "units": int(df["Units"].sum()), "gross_margin_pct": total_gp/total_sales*100 if total_sales else None,
        "top_profit_product": str(product.iloc[0]["Product Name"]) if len(product) else None,
        "top_profit_division": str(division.iloc[0]["Division"]) if len(division) else None
    }
    (OUT / "kpis.json").write_text(json.dumps(kpis, indent=2))

    # Charts
    plt.figure(figsize=(10,6))
    product.head(10).sort_values("Gross_Profit").plot(kind="barh", x="Product Name", y="Gross_Profit", legend=False)
    plt.title("Top Products by Gross Profit"); plt.xlabel("Gross Profit"); plt.ylabel("Product")
    plt.tight_layout(); plt.savefig(CHARTS / "top_products_profit.png", dpi=160); plt.close()

    plt.figure(figsize=(8,5))
    division.plot(kind="bar", x="Division", y="Gross_Margin_Pct", legend=False)
    plt.title("Gross Margin by Division"); plt.ylabel("Gross Margin (%)"); plt.xlabel("Division")
    plt.tight_layout(); plt.savefig(CHARTS / "division_margin.png", dpi=160); plt.close()

    plt.figure(figsize=(10,5))
    plt.plot(monthly["Order Date"], monthly["Sales"], marker="o", label="Sales")
    plt.plot(monthly["Order Date"], monthly["Gross_Profit"], marker="o", label="Gross Profit")
    plt.title("Monthly Sales and Gross Profit"); plt.xlabel("Order Month"); plt.ylabel("Amount")
    plt.legend(); plt.tight_layout(); plt.savefig(CHARTS / "monthly_trend.png", dpi=160); plt.close()

    plt.figure(figsize=(8,5))
    plt.scatter(df["Sales"], df["Gross Margin (%)"], alpha=0.35)
    plt.title("Sales vs Gross Margin"); plt.xlabel("Sales"); plt.ylabel("Gross Margin (%)")
    plt.tight_layout(); plt.savefig(CHARTS / "sales_vs_margin.png", dpi=160); plt.close()

    print("Analysis completed. Files saved in:", OUT)
    print(json.dumps(kpis, indent=2))
    print("Data quality:", json.dumps(quality, indent=2))

if __name__ == "__main__":
    main()
