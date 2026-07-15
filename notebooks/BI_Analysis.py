"""
Business Intelligence Platform – Full Analysis Script
======================================================
Reads cleaned CSV data and produces:
  - Revenue & Sales KPIs
  - Monthly/Yearly trends
  - Customer segmentation
  - Product performance
  - Shipping & Returns analysis
  - Payment method breakdown
  - Top 10 leaderboards

Run:  python notebooks/BI_Analysis.py
Charts saved to:  reports/charts/
"""

from __future__ import annotations

import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEANED_DIR  = PROJECT_ROOT / "data" / "cleaned"
CHARTS_DIR   = PROJECT_ROOT / "reports" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# ── Style ──────────────────────────────────────────────────────────────────────
sns.set_theme(style="darkgrid", palette="muted")
plt.rcParams.update({
    "figure.dpi": 130,
    "figure.facecolor": "#0f1117",
    "axes.facecolor":   "#1a1d27",
    "axes.edgecolor":   "#2e3250",
    "axes.labelcolor":  "#c9d1d9",
    "axes.titlecolor":  "#ffffff",
    "xtick.color":      "#8b949e",
    "ytick.color":      "#8b949e",
    "text.color":       "#c9d1d9",
    "grid.color":       "#21262d",
    "legend.facecolor": "#161b22",
    "legend.edgecolor": "#30363d",
    "font.family":      "DejaVu Sans",
})
PALETTE  = ["#58a6ff", "#3fb950", "#f78166", "#d2a8ff", "#ffa657",
            "#79c0ff", "#56d364", "#ff7b72", "#bc8cff", "#e3b341"]
BLUE     = "#58a6ff"
GREEN    = "#3fb950"
RED      = "#f78166"
PURPLE   = "#d2a8ff"
ORANGE   = "#ffa657"


def save(fig: plt.Figure, name: str) -> None:
    path = CHARTS_DIR / f"{name}.png"
    fig.savefig(path, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✔  Saved → {path.name}")


def currency(val: float) -> str:
    if val >= 1_000_000:
        return f"${val/1_000_000:.2f}M"
    if val >= 1_000:
        return f"${val/1_000:.1f}K"
    return f"${val:.2f}"


# ── Load Data ──────────────────────────────────────────────────────────────────
print("\n📂  Loading cleaned datasets …")
customers   = pd.read_csv(CLEANED_DIR / "customers.csv",   parse_dates=["registration_date"])
products    = pd.read_csv(CLEANED_DIR / "products.csv")
orders      = pd.read_csv(CLEANED_DIR / "orders.csv",      parse_dates=["order_date"])
order_items = pd.read_csv(CLEANED_DIR / "order_items.csv")
payments    = pd.read_csv(CLEANED_DIR / "payments.csv",    parse_dates=["payment_date"])
shipping    = pd.read_csv(CLEANED_DIR / "shipping.csv",    parse_dates=["ship_date", "delivery_date"])
returns     = pd.read_csv(CLEANED_DIR / "returns.csv",     parse_dates=["return_date"])
print(f"  customers={len(customers):,}  products={len(products):,}  orders={len(orders):,}")
print(f"  order_items={len(order_items):,}  payments={len(payments):,}  shipping={len(shipping):,}  returns={len(returns):,}")

# ── Merged base tables ──────────────────────────────────────────────────────────
completed  = orders[orders["order_status"] == "Completed"]
oi_orders  = order_items.merge(orders, on="order_id")
oi_comp    = order_items.merge(completed, on="order_id")
oi_prod    = oi_comp.merge(products, on="product_id")


# ════════════════════════════════════════════════════════════════════════════════
# KPI SUMMARY
# ════════════════════════════════════════════════════════════════════════════════
print("\n📊  KPI Summary")
total_revenue  = oi_comp["total_amount"].sum()
total_orders   = completed["order_id"].nunique()
avg_order_val  = oi_comp.groupby("order_id")["total_amount"].sum().mean()
total_cust     = customers["customer_id"].nunique()
return_rate    = len(returns) / len(orders) * 100
total_products = products["product_id"].nunique()

print(f"  Total Revenue : {currency(total_revenue)}")
print(f"  Total Orders  : {total_orders:,}")
print(f"  Avg Order Val : {currency(avg_order_val)}")
print(f"  Customers     : {total_cust:,}")
print(f"  Return Rate   : {return_rate:.1f}%")
print(f"  Products      : {total_products:,}")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 1 – Monthly Revenue Trend
# ════════════════════════════════════════════════════════════════════════════════
print("\n📈  Generating charts …")
monthly = (
    oi_comp.assign(month=oi_comp["order_date"].dt.to_period("M"))
    .groupby("month")["total_amount"].sum()
    .reset_index()
)
monthly["month_dt"] = monthly["month"].dt.to_timestamp()
monthly = monthly.sort_values("month_dt")

fig, ax = plt.subplots(figsize=(14, 5))
ax.plot(monthly["month_dt"], monthly["total_amount"], color=BLUE, linewidth=2.2, marker="o", markersize=3.5)
ax.fill_between(monthly["month_dt"], monthly["total_amount"], alpha=0.15, color=BLUE)
ax.set_title("Monthly Revenue Trend", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Month")
ax.set_ylabel("Revenue (USD)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: currency(x)))
ax.tick_params(axis="x", rotation=45)
save(fig, "01_monthly_revenue_trend")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 2 – Yearly Revenue Bar
# ════════════════════════════════════════════════════════════════════════════════
yearly = (
    oi_comp.assign(year=oi_comp["order_date"].dt.year)
    .groupby("year")["total_amount"].sum()
    .reset_index()
)
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(yearly["year"].astype(str), yearly["total_amount"], color=PALETTE[:len(yearly)], edgecolor="#0f1117", width=0.55)
for bar in bars:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + yearly["total_amount"].max() * 0.01,
            currency(bar.get_height()), ha="center", va="bottom", fontsize=10, color="#c9d1d9")
ax.set_title("Yearly Revenue Summary", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Year")
ax.set_ylabel("Revenue (USD)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: currency(x)))
save(fig, "02_yearly_revenue")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 3 – Revenue by Category
# ════════════════════════════════════════════════════════════════════════════════
cat_rev = (
    oi_prod.groupby("category")["total_amount"].sum()
    .sort_values(ascending=True)
    .reset_index()
)
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(cat_rev["category"], cat_rev["total_amount"],
               color=PALETTE[:len(cat_rev)], edgecolor="#0f1117", height=0.6)
for bar in bars:
    ax.text(bar.get_width() + cat_rev["total_amount"].max() * 0.005,
            bar.get_y() + bar.get_height() / 2,
            currency(bar.get_width()), va="center", fontsize=9, color="#c9d1d9")
ax.set_title("Revenue by Product Category", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Revenue (USD)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: currency(x)))
save(fig, "03_revenue_by_category")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 4 – Top 10 Products by Revenue
# ════════════════════════════════════════════════════════════════════════════════
top_products = (
    oi_prod.groupby("product_name")["total_amount"].sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
    .iloc[::-1]
)
fig, ax = plt.subplots(figsize=(11, 6))
ax.barh(top_products["product_name"], top_products["total_amount"],
        color=BLUE, edgecolor="#0f1117", height=0.65)
ax.set_title("Top 10 Products by Revenue", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Revenue (USD)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: currency(x)))
save(fig, "04_top10_products")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 5 – Order Status Distribution (Donut)
# ════════════════════════════════════════════════════════════════════════════════
status_counts = orders["order_status"].value_counts()
fig, ax = plt.subplots(figsize=(7, 7))
wedges, texts, autotexts = ax.pie(
    status_counts.values, labels=status_counts.index,
    autopct="%1.1f%%", startangle=140,
    colors=PALETTE[:len(status_counts)],
    pctdistance=0.75, wedgeprops={"linewidth": 2, "edgecolor": "#0f1117"}
)
for at in autotexts:
    at.set_color("white"); at.set_fontsize(11)
centre = plt.Circle((0, 0), 0.52, fc="#0f1117")
ax.add_patch(centre)
ax.set_title("Order Status Distribution", fontsize=16, fontweight="bold", pad=14)
save(fig, "05_order_status_donut")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 6 – Payment Method Breakdown (Donut)
# ════════════════════════════════════════════════════════════════════════════════
pay_counts = payments["payment_method"].value_counts()
fig, ax = plt.subplots(figsize=(7, 7))
wedges, texts, autotexts = ax.pie(
    pay_counts.values, labels=pay_counts.index,
    autopct="%1.1f%%", startangle=90,
    colors=PALETTE[:len(pay_counts)],
    pctdistance=0.75, wedgeprops={"linewidth": 2, "edgecolor": "#0f1117"}
)
for at in autotexts:
    at.set_color("white"); at.set_fontsize(11)
centre = plt.Circle((0, 0), 0.52, fc="#0f1117")
ax.add_patch(centre)
ax.set_title("Payment Method Breakdown", fontsize=16, fontweight="bold", pad=14)
save(fig, "06_payment_methods_donut")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 7 – Revenue by City (Top 10)
# ════════════════════════════════════════════════════════════════════════════════
city_rev = (
    oi_comp.merge(customers, on="customer_id")
    .groupby("city")["total_amount"].sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
    .iloc[::-1]
)
fig, ax = plt.subplots(figsize=(11, 6))
ax.barh(city_rev["city"], city_rev["total_amount"],
        color=GREEN, edgecolor="#0f1117", height=0.65)
ax.set_title("Top 10 Cities by Revenue", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Revenue (USD)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: currency(x)))
save(fig, "07_top10_cities_revenue")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 8 – Customer Age Distribution
# ════════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(customers["age"], bins=30, color=PURPLE, edgecolor="#0f1117", alpha=0.85)
ax.set_title("Customer Age Distribution", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Age")
ax.set_ylabel("Number of Customers")
ax.axvline(customers["age"].mean(), color=ORANGE, linewidth=2, linestyle="--",
           label=f"Mean Age: {customers['age'].mean():.1f}")
ax.legend()
save(fig, "08_customer_age_distribution")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 9 – Shipping Mode Revenue Share (Bar)
# ════════════════════════════════════════════════════════════════════════════════
ship_mode = shipping["shipping_mode"].value_counts().reset_index()
ship_mode.columns = ["mode", "count"]
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(ship_mode["mode"], ship_mode["count"],
              color=PALETTE[:len(ship_mode)], edgecolor="#0f1117", width=0.55)
for bar in bars:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + ship_mode["count"].max() * 0.01,
            f"{bar.get_height():,}", ha="center", va="bottom", fontsize=10, color="#c9d1d9")
ax.set_title("Shipping Mode Distribution", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Shipping Mode")
ax.set_ylabel("Number of Orders")
save(fig, "09_shipping_mode_distribution")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 10 – Return Reasons
# ════════════════════════════════════════════════════════════════════════════════
ret_reasons = returns["return_reason"].value_counts().reset_index()
ret_reasons.columns = ["reason", "count"]
ret_reasons = ret_reasons.sort_values("count", ascending=True)
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(ret_reasons["reason"], ret_reasons["count"],
        color=RED, edgecolor="#0f1117", height=0.6)
ax.set_title("Return Reasons Breakdown", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Number of Returns")
save(fig, "10_return_reasons")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 11 – Revenue by Gender
# ════════════════════════════════════════════════════════════════════════════════
gender_rev = (
    oi_comp.merge(customers, on="customer_id")
    .groupby("gender")["total_amount"].sum()
    .reset_index()
)
fig, ax = plt.subplots(figsize=(7, 5))
bars = ax.bar(gender_rev["gender"], gender_rev["total_amount"],
              color=[BLUE, PURPLE], edgecolor="#0f1117", width=0.45)
for bar in bars:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + gender_rev["total_amount"].max() * 0.01,
            currency(bar.get_height()), ha="center", va="bottom", fontsize=11, color="#c9d1d9")
ax.set_title("Revenue by Customer Gender", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Gender")
ax.set_ylabel("Revenue (USD)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: currency(x)))
save(fig, "11_revenue_by_gender")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 12 – Brand Performance (Top 10 by Revenue)
# ════════════════════════════════════════════════════════════════════════════════
brand_rev = (
    oi_prod.groupby("brand")["total_amount"].sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
    .iloc[::-1]
)
fig, ax = plt.subplots(figsize=(11, 6))
ax.barh(brand_rev["brand"], brand_rev["total_amount"],
        color=ORANGE, edgecolor="#0f1117", height=0.65)
ax.set_title("Top 10 Brands by Revenue", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Revenue (USD)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: currency(x)))
save(fig, "12_top10_brands_revenue")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 13 – Daily Orders Heatmap (Day of Week × Hour placeholder as Month)
# ════════════════════════════════════════════════════════════════════════════════
orders_heat = orders.copy()
orders_heat["day_of_week"] = orders_heat["order_date"].dt.day_name()
orders_heat["month"] = orders_heat["order_date"].dt.month
pivot = (
    orders_heat.groupby(["day_of_week", "month"])
    .size().unstack(fill_value=0)
)
day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
pivot = pivot.reindex([d for d in day_order if d in pivot.index])
fig, ax = plt.subplots(figsize=(14, 5))
sns.heatmap(pivot, ax=ax, cmap="Blues", linewidths=0.4, linecolor="#0f1117",
            cbar_kws={"label": "Order Count"}, annot=False)
ax.set_title("Order Volume Heatmap (Day of Week × Month)", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Month")
ax.set_ylabel("Day of Week")
save(fig, "13_orders_heatmap")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 14 – Discount vs Total Amount Scatter
# ════════════════════════════════════════════════════════════════════════════════
sample = order_items.sample(min(5000, len(order_items)), random_state=42)
fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(sample["discount"] * 100, sample["total_amount"],
           color=BLUE, alpha=0.35, s=12, edgecolors="none")
ax.set_title("Discount % vs Order Item Total", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Discount (%)")
ax.set_ylabel("Total Amount (USD)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
save(fig, "14_discount_vs_total")


# ════════════════════════════════════════════════════════════════════════════════
# CHART 15 – Customer Registration Growth
# ════════════════════════════════════════════════════════════════════════════════
reg_monthly = (
    customers.assign(month=customers["registration_date"].dt.to_period("M"))
    .groupby("month").size().cumsum().reset_index(name="cumulative_customers")
)
reg_monthly["month_dt"] = reg_monthly["month"].dt.to_timestamp()
fig, ax = plt.subplots(figsize=(13, 5))
ax.plot(reg_monthly["month_dt"], reg_monthly["cumulative_customers"],
        color=GREEN, linewidth=2.5)
ax.fill_between(reg_monthly["month_dt"], reg_monthly["cumulative_customers"],
                alpha=0.15, color=GREEN)
ax.set_title("Cumulative Customer Growth", fontsize=16, fontweight="bold", pad=14)
ax.set_xlabel("Date")
ax.set_ylabel("Total Customers")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
ax.tick_params(axis="x", rotation=45)
save(fig, "15_customer_growth")


# ════════════════════════════════════════════════════════════════════════════════
# FINAL SUMMARY
# ════════════════════════════════════════════════════════════════════════════════
charts = list(CHARTS_DIR.glob("*.png"))
print(f"\n✅  Analysis complete — {len(charts)} charts saved to:")
print(f"    {CHARTS_DIR}\n")
print("  KPI Summary:")
print(f"    💰 Total Revenue    : {currency(total_revenue)}")
print(f"    📦 Total Orders     : {total_orders:,}")
print(f"    🛒 Avg Order Value  : {currency(avg_order_val)}")
print(f"    👤 Total Customers  : {total_cust:,}")
print(f"    🔁 Return Rate      : {return_rate:.1f}%")
print(f"    🏷️  Total Products   : {total_products:,}")
