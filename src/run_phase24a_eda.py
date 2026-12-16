from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import json

SOURCE = Path("data/analytics/phase23a_sql_results")
OUTPUT = Path("reports/phase24a_eda")
IMAGE_DIR = OUTPUT / "charts"

IMAGE_DIR.mkdir(parents=True, exist_ok=True)

def load(name):
    path = SOURCE / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(path)
    return pd.read_csv(path)

def save_chart(df, x, y, title, filename, kind="bar",
               xlabel=None, ylabel=None, top=None):
    if x not in df.columns or y not in df.columns:
        return False

    data = df[[x, y]].copy()
    data[y] = pd.to_numeric(data[y], errors="coerce")
    data = data.dropna(subset=[y])

    if data.empty:
        return False

    if top:
        data = data.nlargest(top, y)

    # Normalize category labels before plotting.
    # This safely handles missing and numeric category values.
    data[x] = data[x].where(data[x].notna(), "Missing").astype(str)

    if kind == "bar":
        data = data.sort_values(y, ascending=False)

    fig, ax = plt.subplots(figsize=(11, 6))

    if kind == "line":
        data = data.sort_values(x)
        ax.plot(data[x].astype(str), data[y], marker="o")
    elif kind == "horizontal":
        data = data.sort_values(y, ascending=True)
        ax.barh(data[x].astype(str), data[y])
    else:
        ax.bar(data[x].astype(str), data[y])

    ax.set_title(title)
    ax.set_xlabel(xlabel or x)
    ax.set_ylabel(ylabel or y)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / filename, dpi=150)
    plt.close(fig)
    return True

specs = [
    ("01_order_status_distribution",
     "OrderStatus", "order_count", "Orders by status", "01_status_count.png", "bar", None),
    ("01_order_status_distribution",
     "OrderStatus", "percentage", "Order status share (%)", "02_status_share.png", "bar", None),

    ("03_recorded_amount_by_status",
     "OrderStatus", "recorded_amount", "Recorded order amount by status", "03_amount_status.png", "bar", None),
    ("03_recorded_amount_by_status",
     "OrderStatus", "average_recorded_amount", "Average recorded amount by status", "04_avg_amount_status.png", "bar", None),

    ("04_delivery_time_by_status",
     "OrderStatus", "average_minutes", "Average delivery time by status", "05_avg_delivery_status.png", "bar", None),
    ("04_delivery_time_by_status",
     "OrderStatus", "median_minutes", "Median delivery time by status", "06_median_delivery_status.png", "bar", None),
    ("04_delivery_time_by_status",
     "OrderStatus", "p95_minutes", "95th percentile delivery time by status", "07_p95_delivery_status.png", "bar", None),

    ("05_hourly_order_volume",
     "order_hour", "order_count", "Order volume by hour", "08_hourly_orders.png", "line", None),

    ("06_city_order_volume",
     "City", "order_count", "Order volume by city – top 15", "09_city_orders.png", "horizontal", 15),
    ("06_city_order_volume",
     "City", "distinct_customers", "Distinct customers by city – top 15", "10_city_customers.png", "horizontal", 15),

    ("07_city_delivery_performance",
     "City", "average_minutes", "Average delivery time by city", "11_city_avg_delivery.png", "horizontal", 25),
    ("07_city_delivery_performance",
     "City", "median_minutes", "Median delivery time by city", "12_city_median_delivery.png", "horizontal", 25),

    ("08_restaurant_order_ranking",
     "RestaurantName", "order_count", "Top 20 restaurants by order volume", "13_restaurant_orders.png", "horizontal", 20),
    ("08_restaurant_order_ranking",
     "RestaurantName", "average_delivery_minutes", "Restaurant average delivery time", "14_restaurant_delivery.png", "horizontal", 20),

    ("09_cuisine_order_volume",
     "Cuisine", "order_count", "Order volume by cuisine", "15_cuisine_orders.png", "horizontal", 20),
    ("09_cuisine_order_volume",
     "Cuisine", "cancellation_percentage", "Cancellation percentage by cuisine", "16_cuisine_cancellation.png", "horizontal", 20),

    ("10_restaurant_cancellation_analysis",
     "RestaurantName", "cancellation_percentage", "Restaurant cancellation rate – highest 20", "17_restaurant_cancellation.png", "horizontal", 20),
    ("10_restaurant_cancellation_analysis",
     "RestaurantName", "total_orders", "Restaurant order volume – highest 20", "18_restaurant_volume.png", "horizontal", 20),

    ("11_customer_order_frequency",
     "order_count", "customer_count", "Customer distribution by order frequency", "19_customer_frequency.png", "bar", None),

    ("12_customer_membership_order_volume",
     "Membership", "order_count", "Orders by membership", "20_membership_orders.png", "bar", None),

    ("13_customer_preferred_cuisine",
     "PreferredCuisine", "order_count", "Orders by preferred cuisine", "21_preferred_cuisine.png", "horizontal", 15),

    ("14_payment_status_distribution",
     "PaymentStatus", "payment_records", "Payment records by status", "22_payment_status.png", "bar", None),

    ("15_payment_method_distribution",
     "PaymentMethod", "payment_records", "Payment records by method", "23_payment_method.png", "bar", None),

    ("16_coupon_usage",
     "coupon_group", "order_count", "Coupon usage – top 20 groups", "24_coupon_orders.png", "horizontal", 20),
    ("16_coupon_usage",
     "coupon_group", "average_recorded_discount", "Average recorded discount by coupon – top 20", "25_coupon_discount.png", "horizontal", 20),

    ("18_feedback_sentiment_distribution",
     "Sentiment", "feedback_count", "Feedback sentiment distribution", "26_feedback_sentiment.png", "bar", None),

    ("19_menu_category_distribution",
     "Category", "menu_items", "Menu items by category", "27_menu_category.png", "bar", None),
    ("19_menu_category_distribution",
     "Category", "average_listed_price", "Average listed menu price by category", "28_menu_price.png", "bar", None),
    ("19_menu_category_distribution",
     "Category", "average_listed_preparation_minutes", "Average listed preparation time by category", "29_menu_prep_time.png", "bar", None),

    ("20_delivery_partner_workload",
     "VehicleType", "partner_count", "Delivery partners by vehicle type", "30_vehicle_partner_count.png", "bar", None),
    ("20_delivery_partner_workload",
     "VehicleType", "reported_completed_deliveries", "Reported completed deliveries by vehicle type", "31_vehicle_deliveries.png", "bar", None),
    ("20_delivery_partner_workload",
     "VehicleType", "average_partner_rating", "Average partner rating by vehicle type", "32_vehicle_rating.png", "bar", None),

    ("21_traffic_level_distribution",
     "TrafficLevel", "observations", "Traffic observations by traffic level", "33_traffic_distribution.png", "bar", None),
    ("21_traffic_level_distribution",
     "TrafficLevel", "average_speed", "Average recorded speed by traffic level", "34_traffic_speed.png", "bar", None),

    ("22_weather_condition_distribution",
     "WeatherCondition", "observations", "Weather observations by condition", "35_weather_distribution.png", "bar", None),
    ("22_weather_condition_distribution",
     "WeatherCondition", "average_temperature", "Average temperature by weather condition", "36_weather_temperature.png", "bar", None),
    ("22_weather_condition_distribution",
     "WeatherCondition", "average_rainfall", "Average rainfall by weather condition", "37_weather_rainfall.png", "bar", None),

    ("23_order_item_category_mix",
     "Category", "order_item_rows", "Order item rows by category", "38_item_category_rows.png", "bar", None),
    ("23_order_item_category_mix",
     "Category", "recorded_quantity_sum", "Recorded quantity sum by category", "39_item_category_quantity.png", "bar", None),
    ("23_order_item_category_mix",
     "Category", "recorded_line_amount", "Recorded line amount by category", "40_item_category_amount.png", "bar", None)
]

inventory = []
failures = []

for query, x, y, title, filename, kind, top in specs:
    try:
        df = load(query)
        success = save_chart(
            df, x, y, title, filename, kind=kind, top=top
        )
        status = "CREATED" if success else "SKIPPED_MISSING_OR_EMPTY_COLUMN"
        inventory.append({
            "chart": filename,
            "source_query": query,
            "title": title,
            "status": status
        })
        print(status, "|", filename)
    except Exception as exc:
        failures.append({"chart": filename, "error": str(exc)})
        print("FAILED |", filename, "|", exc)

inventory_path = OUTPUT / "chart_inventory.csv"
pd.DataFrame(inventory).to_csv(inventory_path, index=False)

summary = {
    "phase": "24A",
    "charts_requested": len(specs),
    "charts_created": sum(x["status"] == "CREATED" for x in inventory),
    "charts_skipped": sum(x["status"] != "CREATED" for x in inventory),
    "failures": failures,
    "source": str(SOURCE),
    "chart_directory": str(IMAGE_DIR)
}

(OUTPUT / "eda_summary.json").write_text(
    json.dumps(summary, indent=4),
    encoding="utf-8"
)

print("\nPHASE 24A SUMMARY")
print("=" * 55)
print("Charts requested:", summary["charts_requested"])
print("Charts created:", summary["charts_created"])
print("Charts skipped:", summary["charts_skipped"])
print("Errors:", len(failures))
print("Chart folder:", IMAGE_DIR)
print("Inventory:", inventory_path)
print("Summary:", OUTPUT / "eda_summary.json")
