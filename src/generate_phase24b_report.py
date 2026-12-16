from pathlib import Path
import pandas as pd
import json
import csv

BASE = Path(".")
SRC = BASE / "data/analytics/phase23a_sql_results"
CHARTS = BASE / "reports/phase24a_eda/charts"
OUT = BASE / "reports/phase24b_eda"
OUT.mkdir(parents=True, exist_ok=True)

required = [
    "01_order_status_distribution.csv",
    "02_overall_order_amount_summary.csv",
    "03_recorded_amount_by_status.csv",
    "04_delivery_time_by_status.csv",
    "05_hourly_order_volume.csv",
    "06_city_order_volume.csv",
    "07_city_delivery_performance.csv",
    "08_restaurant_order_ranking.csv",
    "09_cuisine_order_volume.csv",
    "10_restaurant_cancellation_analysis.csv",
    "11_customer_order_frequency.csv",
    "12_customer_membership_order_volume.csv",
    "13_customer_preferred_cuisine.csv",
    "14_payment_status_distribution.csv",
    "15_payment_method_distribution.csv",
    "16_coupon_usage.csv",
    "17_feedback_rating_summary.csv",
    "18_feedback_sentiment_distribution.csv",
    "19_menu_category_distribution.csv",
    "20_delivery_partner_workload.csv",
    "21_traffic_level_distribution.csv",
    "22_weather_condition_distribution.csv",
    "23_order_item_category_mix.csv",
    "24_order_amount_distribution.csv",
]

missing = [f for f in required if not (SRC / f).exists()]
if missing:
    raise FileNotFoundError("Missing SQL result files: " + ", ".join(missing))

def load(name):
    return pd.read_csv(SRC / name)

def first(name):
    df = load(name)
    if df.empty:
        raise ValueError(f"Empty result: {name}")
    return df.iloc[0]

def num(value):
    return float(value) if pd.notna(value) else 0.0

def fmt(value, digits=2):
    return f"{num(value):,.{digits}f}"

def pct(value, digits=2):
    return f"{num(value):.{digits}f}%"

def top_rows(df, column, n=5):
    return df.nlargest(n, column)

findings = []

def add(section, metric, value, interpretation, source):
    findings.append({
        "section": section,
        "metric": metric,
        "value": value,
        "interpretation": interpretation,
        "source_file": source
    })

# Load source results
status = load("01_order_status_distribution.csv")
amount = first("02_overall_order_amount_summary.csv")
amount_status = load("03_recorded_amount_by_status.csv")
delivery = load("04_delivery_time_by_status.csv")
hourly = load("05_hourly_order_volume.csv")
cities = load("06_city_order_volume.csv")
city_delivery = load("07_city_delivery_performance.csv")
restaurants = load("08_restaurant_order_ranking.csv")
cuisines = load("09_cuisine_order_volume.csv")
restaurant_cancel = load("10_restaurant_cancellation_analysis.csv")
frequency = load("11_customer_order_frequency.csv")
membership = load("12_customer_membership_order_volume.csv")
preferred = load("13_customer_preferred_cuisine.csv")
payment_status = load("14_payment_status_distribution.csv")
payment_method = load("15_payment_method_distribution.csv")
coupons = load("16_coupon_usage.csv")
ratings = first("17_feedback_rating_summary.csv")
sentiment = load("18_feedback_sentiment_distribution.csv")
menu = load("19_menu_category_distribution.csv")
partners = load("20_delivery_partner_workload.csv")
traffic = load("21_traffic_level_distribution.csv")
weather = load("22_weather_condition_distribution.csv")
items = load("23_order_item_category_mix.csv")
amount_dist = first("24_order_amount_distribution.csv")

# Main metrics
total_orders = int(amount["total_orders"])
valid_amount_orders = int(amount["valid_amount_orders"])
total_recorded_amount = num(amount["total_recorded_amount"])
avg_amount = num(amount["average_recorded_amount"])

status_map = status.set_index("OrderStatus")["order_count"].to_dict()
status_pct = status.set_index("OrderStatus")["percentage"].to_dict()

delivered = int(status_map.get("Delivered", 0))
cancelled = int(status_map.get("Cancelled", 0))
not_delivered = int(status_map.get("Food Not Delivered", 0))
late = int(status_map.get("Delivered Late", 0))

combined_failure = (
    status_pct.get("Cancelled", 0)
    + status_pct.get("Food Not Delivered", 0)
)

add("Operations", "Total orders", total_orders,
    "Total orders represented in the SQL order-status analysis.",
    "01_order_status_distribution.csv")
add("Operations", "Delivered share (%)", status_pct.get("Delivered", 0),
    "Share of orders labelled Delivered.",
    "01_order_status_distribution.csv")
add("Operations", "Cancelled share (%)", status_pct.get("Cancelled", 0),
    "Share of orders labelled Cancelled.",
    "01_order_status_distribution.csv")
add("Operations", "Cancelled plus food-not-delivered share (%)",
    round(combined_failure, 2),
    "Combined descriptive share of these two order statuses.",
    "01_order_status_distribution.csv")
add("Amounts", "Total recorded order amount", total_recorded_amount,
    "Recorded amount total; not independently verified revenue.",
    "02_overall_order_amount_summary.csv")
add("Amounts", "Average recorded order amount", avg_amount,
    "Average among orders with valid recorded amounts.",
    "02_overall_order_amount_summary.csv")

# Delivery
delivered_row = delivery[delivery["OrderStatus"] == "Delivered"]
late_row = delivery[delivery["OrderStatus"] == "Delivered Late"]

if not delivered_row.empty:
    r = delivered_row.iloc[0]
    add("Delivery", "Delivered average minutes", num(r["average_minutes"]),
        "Average positive recorded delivery time for Delivered orders.",
        "04_delivery_time_by_status.csv")
    add("Delivery", "Delivered median minutes", num(r["median_minutes"]),
        "Median positive recorded delivery time for Delivered orders.",
        "04_delivery_time_by_status.csv")
    add("Delivery", "Delivered P95 minutes", num(r["p95_minutes"]),
        "95th percentile of positive recorded delivery times.",
        "04_delivery_time_by_status.csv")

if not late_row.empty:
    r = late_row.iloc[0]
    add("Delivery", "Delivered Late average minutes", num(r["average_minutes"]),
        "Average positive recorded delivery time for Delivered Late orders.",
        "04_delivery_time_by_status.csv")

# City analysis
top_city = cities.nlargest(1, "order_count").iloc[0]
slow_city = city_delivery.nlargest(1, "average_minutes").iloc[0]
add("Geography", "Highest order-volume city",
    f'{top_city["City"]}: {int(top_city["order_count"])} orders',
    "Highest order count among the 25 cities in the query output.",
    "06_city_order_volume.csv")
add("Geography", "Highest average delivery-time city",
    f'{slow_city["City"]}: {fmt(slow_city["average_minutes"])} minutes',
    "Highest city-level average in the query output.",
    "07_city_delivery_performance.csv")

# Cuisine
top_cuisine = cuisines.dropna(subset=["Cuisine"]).nlargest(1, "order_count")
high_cancel_cuisine = cuisines.dropna(subset=["Cuisine"]).nlargest(
    1, "cancellation_percentage"
)
if not top_cuisine.empty:
    r = top_cuisine.iloc[0]
    add("Cuisine", "Highest cuisine order volume",
        f'{r["Cuisine"]}: {int(r["order_count"])} orders',
        "Highest order volume among returned cuisine categories.",
        "09_cuisine_order_volume.csv")
if not high_cancel_cuisine.empty:
    r = high_cancel_cuisine.iloc[0]
    add("Cuisine", "Highest cuisine cancellation percentage",
        f'{r["Cuisine"]}: {fmt(r["cancellation_percentage"])}%',
        "Highest category percentage in the returned cuisine results.",
        "09_cuisine_order_volume.csv")

# Restaurant cancellation with minimum volume threshold
eligible_restaurants = restaurant_cancel[
    restaurant_cancel["total_orders"] >= 30
]
if not eligible_restaurants.empty:
    r = eligible_restaurants.nlargest(1, "cancellation_percentage").iloc[0]
    add("Restaurants", "Highest cancellation percentage among restaurants with at least 30 orders",
        f'{r["RestaurantName"]} ({r["City"]}): {fmt(r["cancellation_percentage"])}%, {int(r["total_orders"])} orders',
        "A minimum-volume filter reduces instability from very small samples; this is still descriptive.",
        "10_restaurant_cancellation_analysis.csv")

# Customer frequency
single_order_customers = int(
    frequency.loc[frequency["order_count"] == 1, "customer_count"].sum()
)
add("Customers", "Customers with one order", single_order_customers,
    "Customer count in the one-order frequency group.",
    "11_customer_order_frequency.csv")

# Payments
payment_total = int(payment_status["payment_records"].sum())
for _, r in payment_status.iterrows():
    share = (num(r["payment_records"]) / payment_total * 100) if payment_total else 0
    add("Payments", f'{r["PaymentStatus"]} payment records',
        f'{int(r["payment_records"])} ({share:.2f}%)',
        "Share calculated over returned payment records.",
        "14_payment_status_distribution.csv")

# Feedback
add("Feedback", "Average customer rating",
    fmt(ratings["average_customer_rating"]),
    "Mean customer rating in the feedback result.",
    "17_feedback_rating_summary.csv")
add("Feedback", "Average delivery rating",
    fmt(ratings["average_delivery_rating"]),
    "Mean delivery rating in the feedback result.",
    "17_feedback_rating_summary.csv")
add("Feedback", "Average food rating",
    fmt(ratings["average_food_rating"]),
    "Mean food rating in the feedback result.",
    "17_feedback_rating_summary.csv")

# Menu and partners
top_menu = menu.nlargest(1, "menu_items").iloc[0]
add("Menu", "Largest menu category",
    f'{top_menu["Category"]}: {int(top_menu["menu_items"])} items',
    "Largest category by listed menu-item count.",
    "19_menu_category_distribution.csv")

largest_vehicle = partners.nlargest(1, "partner_count").iloc[0]
add("Delivery partners", "Most common vehicle type",
    f'{largest_vehicle["VehicleType"]}: {int(largest_vehicle["partner_count"])} partners',
    "Largest partner group by vehicle type.",
    "20_delivery_partner_workload.csv")

# Weather and traffic
slow_traffic = traffic.dropna(subset=["TrafficLevel"]).nlargest(1, "observations")
if not slow_traffic.empty:
    r = slow_traffic.iloc[0]
    add("Traffic", "Most frequent traffic category",
        f'{r["TrafficLevel"]}: {int(r["observations"])} observations',
        "Most frequent traffic category in the returned observations.",
        "21_traffic_level_distribution.csv")

rainy = weather[weather["WeatherCondition"].astype(str).str.lower() == "rainy"]
if not rainy.empty:
    r = rainy.iloc[0]
    add("Weather", "Rainy-condition average rainfall",
        fmt(r["average_rainfall"]),
        "Descriptive average in rainy-condition observations; units follow source data.",
        "22_weather_condition_distribution.csv")

# Save findings CSV
findings_path = OUT / "phase24b_business_findings.csv"
pd.DataFrame(findings).to_csv(findings_path, index=False, encoding="utf-8-sig")

# Build report
lines = [
    "# Zomato Business Intelligence & Delivery Time Prediction Platform",
    "",
    "## Phase 24B — Exploratory Data Analysis and Business Findings",
    "",
    "**Classification:** Internal Training Use",
    "**Analysis basis:** Supplied capstone dataset and 24 SQL analytical result files.",
    "",
    "## 1. Executive summary",
    "",
    f"- Total orders analysed: **{total_orders:,}**.",
    f"- Delivered: **{delivered:,} ({status_pct.get('Delivered', 0):.2f}%)**.",
    f"- Cancelled: **{cancelled:,} ({status_pct.get('Cancelled', 0):.2f}%)**.",
    f"- Food Not Delivered: **{not_delivered:,} ({status_pct.get('Food Not Delivered', 0):.2f}%)**.",
    f"- Delivered Late: **{late:,} ({status_pct.get('Delivered Late', 0):.2f}%)**.",
    f"- Cancelled plus Food Not Delivered: **{combined_failure:.2f}%**.",
    f"- Valid recorded order amounts: **{valid_amount_orders:,}**.",
    f"- Total recorded order amount: **{total_recorded_amount:,.2f}**.",
    f"- Average recorded order amount: **{avg_amount:,.2f}**.",
    "",
    "These are descriptive results from the supplied dataset. Recorded amounts are not independently verified revenue.",
    "",
    "## 2. Order-status analysis",
    "",
    "| Order status | Orders | Share |",
    "|---|---:|---:|",
]
for _, r in status.iterrows():
    lines.append(
        f'| {r["OrderStatus"]} | {int(r["order_count"]):,} | {num(r["percentage"]):.2f}% |'
    )

lines += [
    "",
    "The combined Cancelled and Food Not Delivered share is a useful operational investigation signal. These statuses should be investigated separately because they may represent different failure processes.",
    "",
    "## 3. Recorded order amount analysis",
    "",
    f"- Valid amount records: {valid_amount_orders:,}.",
    f"- Total recorded amount: {total_recorded_amount:,.2f}.",
    f"- Average recorded amount: {avg_amount:,.2f}.",
    f"- Minimum recorded amount: {num(amount['minimum_recorded_amount']):,.2f}.",
    f"- Maximum recorded amount: {num(amount['maximum_recorded_amount']):,.2f}.",
    f"- Median recorded amount: {num(amount_dist['median_amount']):,.2f}.",
    f"- 25th percentile: {num(amount_dist['p25']):,.2f}.",
    f"- 75th percentile: {num(amount_dist['p75']):,.2f}.",
    f"- 95th percentile: {num(amount_dist['p95']):,.2f}.",
    "",
    "Terminology: use recorded order amount, not revenue, because financial semantics have not been independently approved.",
    "",
    "## 4. Delivery-time analysis",
    "",
    "| Order status | Positive delivery records | Average min | Median min | P95 min |",
    "|---|---:|---:|---:|---:|",
]
for _, r in delivery.iterrows():
    lines.append(
        f'| {r["OrderStatus"]} | {int(r["orders_with_positive_delivery_time"]):,} | '
        f'{num(r["average_minutes"]):.2f} | {num(r["median_minutes"]):.2f} | '
        f'{num(r["p95_minutes"]):.2f} |'
    )

lines += [
    "",
    "Delivered Late orders have a higher recorded average delivery time than Delivered orders. This is descriptive and does not identify the cause of delay.",
    "",
    "## 5. City-level analysis",
    "",
    "### Highest order-volume cities",
    "",
    "| City | Orders | Distinct customers |",
    "|---|---:|---:|",
]
for _, r in top_rows(cities, "order_count", 10).iterrows():
    lines.append(
        f'| {r["City"]} | {int(r["order_count"]):,} | {int(r["distinct_customers"]):,} |'
    )

lines += [
    "",
    "### Highest average delivery-time cities",
    "",
    "| City | Delivered orders | Average minutes | Median minutes |",
    "|---|---:|---:|---:|",
]
for _, r in top_rows(city_delivery, "average_minutes", 10).iterrows():
    lines.append(
        f'| {r["City"]} | {int(r["delivered_orders"]):,} | '
        f'{num(r["average_minutes"]):.2f} | {num(r["median_minutes"]):.2f} |'
    )

lines += [
    "",
    "City comparisons are descriptive. Differences may reflect order mix, operating conditions, or data coverage.",
    "",
    "## 6. Restaurant and cuisine analysis",
    "",
    "### Cuisine order volume",
    "",
    "| Cuisine | Orders | Cancelled | Cancellation % |",
    "|---|---:|---:|---:|",
]
for _, r in top_rows(cuisines.dropna(subset=["Cuisine"]), "order_count", 10).iterrows():
    lines.append(
        f'| {r["Cuisine"]} | {int(r["order_count"]):,} | '
        f'{int(r["cancelled_orders"]):,} | {num(r["cancellation_percentage"]):.2f}% |'
    )

lines += [
    "",
    "### Restaurant order ranking",
    "",
    "| Restaurant | City | Orders | Average delivery min |",
    "|---|---|---:|---:|",
]
for _, r in restaurants.head(10).iterrows():
    lines.append(
        f'| {r["RestaurantName"]} | {r["City"]} | {int(r["order_count"]):,} | '
        f'{num(r["average_delivery_minutes"]):.2f} |'
    )

lines += [
    "",
    "Restaurant cancellation percentages should always be read alongside order counts. Small samples can produce unstable percentages.",
    "",
    "## 7. Customer behaviour",
    "",
    "| Orders per customer | Customer count |",
    "|---:|---:|",
]
for _, r in frequency.iterrows():
    lines.append(f'| {int(r["order_count"])} | {int(r["customer_count"]):,} |')

lines += [
    "",
    "### Membership order volume",
    "",
    "| Membership | Orders | Matched customers |",
    "|---|---:|---:|",
]
for _, r in membership.iterrows():
    label = "Missing" if pd.isna(r["Membership"]) else str(r["Membership"])
    lines.append(
        f'| {label} | {int(r["order_count"]):,} | {int(r["matched_customers"]):,} |'
    )

lines += [
    "",
    "Customer order frequency and membership results describe the supplied records. They do not establish customer lifetime value or membership causality.",
    "",
    "## 8. Payment analysis",
    "",
    "| Payment status | Records |",
    "|---|---:|",
]
for _, r in payment_status.iterrows():
    lines.append(f'| {r["PaymentStatus"]} | {int(r["payment_records"]):,} |')

lines += [
    "",
    "### Payment methods",
    "",
    "| Payment method | Records |",
    "|---|---:|",
]
for _, r in payment_method.iterrows():
    lines.append(f'| {r["PaymentMethod"]} | {int(r["payment_records"]):,} |')

lines += [
    "",
    "Failed, refunded and pending records are useful for payment-process review. They should not automatically be treated as lost orders.",
    "",
    "## 9. Customer feedback",
    "",
    f'- Feedback records: **{int(ratings["feedback_records"]):,}**.',
    f'- Average customer rating: **{num(ratings["average_customer_rating"]):.2f}**.',
    f'- Average delivery rating: **{num(ratings["average_delivery_rating"]):.2f}**.',
    f'- Average food rating: **{num(ratings["average_food_rating"]):.2f}**.',
    "",
    "| Sentiment | Feedback records |",
    "|---|---:|",
]
for _, r in sentiment.iterrows():
    lines.append(f'| {r["Sentiment"]} | {int(r["feedback_count"]):,} |')

lines += [
    "",
    "Ratings and sentiment are separate descriptive measures. Sentiment labels should not be interpreted as independently validated customer satisfaction scores.",
    "",
    "## 10. Menu and order-item analysis",
    "",
    "| Menu category | Listed items | Avg listed price | Avg prep minutes |",
    "|---|---:|---:|---:|",
]
for _, r in menu.iterrows():
    lines.append(
        f'| {r["Category"]} | {int(r["menu_items"]):,} | '
        f'{num(r["average_listed_price"]):.2f} | '
        f'{num(r["average_listed_preparation_minutes"]):.2f} |'
    )

lines += [
    "",
    "### Order-item category mix",
    "",
    "| Category | Item rows | Recorded quantity | Recorded line amount |",
    "|---|---:|---:|---:|",
]
for _, r in items.iterrows():
    lines.append(
        f'| {r["Category"]} | {int(r["order_item_rows"]):,} | '
        f'{num(r["recorded_quantity_sum"]):,.0f} | '
        f'{num(r["recorded_line_amount"]):,.2f} |'
    )

lines += [
    "",
    "Menu prices and item-level recorded amounts are not necessarily equivalent to recognized sales or revenue.",
    "",
    "## 11. Delivery-partner workload",
    "",
    "| Vehicle type | Partners | Reported completed deliveries | Avg rating | Reported avg delivery time |",
    "|---|---:|---:|---:|---:|",
]
for _, r in partners.iterrows():
    lines.append(
        f'| {r["VehicleType"]} | {int(r["partner_count"]):,} | '
        f'{num(r["reported_completed_deliveries"]):,.0f} | '
        f'{num(r["average_partner_rating"]):.2f} | '
        f'{num(r["reported_average_delivery_time"]):.2f} |'
    )

lines += [
    "",
    "Partner-level fields are reported aggregates. They should not be interpreted as order-level causal effects of vehicle type.",
    "",
    "## 12. Traffic and weather observations",
    "",
    "### Traffic",
    "",
    "| Traffic level | Observations | Average speed |",
    "|---|---:|---:|",
]
for _, r in traffic.iterrows():
    label = "Missing" if pd.isna(r["TrafficLevel"]) else str(r["TrafficLevel"])
    lines.append(
        f'| {label} | {int(r["observations"]):,} | {num(r["average_speed"]):.2f} |'
    )

lines += [
    "",
    "### Weather",
    "",
    "| Condition | Observations | Avg temperature | Avg rainfall |",
    "|---|---:|---:|---:|",
]
for _, r in weather.iterrows():
    lines.append(
        f'| {r["WeatherCondition"]} | {int(r["observations"]):,} | '
        f'{num(r["average_temperature"]):.2f} | {num(r["average_rainfall"]):.2f} |'
    )

lines += [
    "",
    "Traffic and weather observations are not proven to be available at order-placement time. Matching limitations and observation age prevent causal claims about their effect on delivery time.",
    "",
    "## 13. Business recommendations",
    "",
    "1. Investigate cancellation and food-not-delivered orders as separate operational categories.",
    "2. Review late-delivery cases and compare their operational characteristics with on-time delivered orders.",
    "3. Prioritize operational review in cities with higher average delivery times, while considering order volumes.",
    "4. Examine cuisine-level cancellation differences and validate them with adequate sample sizes.",
    "5. Monitor repeat-order patterns and membership engagement without assuming membership causes higher ordering.",
    "6. Review failed, refunded and pending payment records to identify process bottlenecks.",
    "7. Examine negative feedback text and rating dimensions to identify recurring service issues.",
    "8. Use minimum order-volume thresholds before taking action on restaurant cancellation rankings.",
    "9. Improve timestamp quality and point-in-time traffic/weather matching before using these fields in predictive models.",
    "",
    "## 14. Data quality and interpretation limitations",
    "",
    "- The original dataset publisher and generation methodology have not been independently verified.",
    "- The accompanying project documentation describes a multi-city operational snapshot over a 24-month window; this has not been independently verified.",
    "- Treat the dataset as an internally supplied Zomato-themed analytics capstone dataset.",
    "- Recorded order amounts are not independently verified revenue.",
    "- Ambiguous date formats must not be guessed or used for unsupported time trends.",
    "- Traffic and weather timestamps are not established as available at order placement.",
    "- Missing cuisine, membership, preferred-cuisine and traffic categories are retained as data-quality gaps.",
    "- Restaurant cancellation rates can be unstable when order counts are low.",
    "- Descriptive associations do not establish causality.",
    "",
    "## 15. Chart inventory",
    "",
    f"- Chart files found: **{len(list(CHARTS.glob('*.png')))}**.",
    "- Chart directory: `reports/phase24a_eda/charts/`.",
    "- Inventory: `reports/phase24a_eda/chart_inventory.csv`.",
    "",
    "## 16. Reproducibility",
    "",
    "This report is generated from the 24 CSV outputs in `data/analytics/phase23a_sql_results/`.",
    "The report-generation script is `src/generate_phase24b_report.py`.",
    "The findings table is `reports/phase24b_eda/phase24b_business_findings.csv`.",
    "",
    "---",
    "",
    "**End of Phase 24B EDA Report**",
]

report_path = OUT / "phase24b_eda_business_findings.md"
report_path.write_text("\n".join(lines), encoding="utf-8")

# Save an execution summary
summary = {
    "phase": "24B",
    "status": "completed",
    "sql_source_files_required": len(required),
    "sql_source_files_found": len(required) - len(missing),
    "findings_rows": len(findings),
    "chart_png_files": len(list(CHARTS.glob("*.png"))),
    "report": str(report_path),
    "findings_csv": str(findings_path),
}
(OUT / "phase24b_execution_summary.json").write_text(
    json.dumps(summary, indent=4), encoding="utf-8"
)

# Validate outputs
assert report_path.exists() and report_path.stat().st_size > 1000
assert findings_path.exists() and len(pd.read_csv(findings_path)) > 0

print("\nPHASE 24B GENERATION SUMMARY")
print("=" * 55)
print("SQL source files:", len(required))
print("Business findings:", len(findings))
print("Chart PNG files:", len(list(CHARTS.glob("*.png"))))
print("\nCREATED:")
print(report_path)
print(findings_path)
print(OUT / "phase24b_execution_summary.json")
print("\nVALIDATION: PASS")
