import streamlit as st
import plotly.express as px

from streamlit_app.utils.database import run_query
from streamlit_app.utils.theme import apply_theme
from streamlit_app.utils.theme import show_plotly

st.set_page_config(page_title="Delivery Analytics | Zomato BI", page_icon="🛵", layout="wide")

apply_theme()
st.title("🛵 Delivery Analytics")
st.caption("Delivery operations, partner performance and city conditions")

try:
    kpis = run_query("""
        SELECT
            COUNT(*) FILTER (
                WHERE "OrderStatus" = 'Delivered'
                  AND "DeliveryTimeMinutes" > 0
            ) AS completed_deliveries,
            ROUND(AVG("DeliveryTimeMinutes") FILTER (
                WHERE "OrderStatus" = 'Delivered'
                  AND "DeliveryTimeMinutes" > 0
            )::numeric, 2) AS avg_delivery_minutes,
            COUNT(*) FILTER (WHERE "OrderStatus" = 'Delivered Late') AS late_orders
        FROM analytics.orders
    """)
    partners = run_query("""
        SELECT
            d."DeliveryPartnerID" AS partner_id,
            d."Name" AS partner_name,
            d."City" AS city,
            d."VehicleType" AS vehicle_type,
            d."Rating" AS partner_rating,
            d."CompletedDeliveries" AS reported_completed_deliveries,
            COUNT(o."OrderID") FILTER (
                WHERE o."OrderStatus" = 'Delivered'
                  AND o."DeliveryTimeMinutes" > 0
            ) AS matched_delivered_orders,
            ROUND(AVG(o."DeliveryTimeMinutes") FILTER (
                WHERE o."OrderStatus" = 'Delivered'
                  AND o."DeliveryTimeMinutes" > 0
            )::numeric, 1) AS avg_order_delivery_minutes
        FROM analytics.delivery_partners d
        LEFT JOIN analytics.orders o
            ON d."DeliveryPartnerID" = o."DeliveryPartnerID"
        GROUP BY d."DeliveryPartnerID", d."Name", d."City",
                 d."VehicleType", d."Rating", d."CompletedDeliveries"
    """)

    row = kpis.iloc[0]
    a, b, c = st.columns(3)
    a.metric("Delivered Orders with Valid Time", f"{int(row['completed_deliveries']):,}")
    b.metric("Average Delivery Time", f"{row['avg_delivery_minutes']:.1f} min")
    c.metric("Delivered Late Orders", f"{int(row['late_orders']):,}")

    cities = ["All Cities"] + sorted(partners["city"].dropna().unique().tolist())
    selected_city = st.sidebar.selectbox("Partner City", cities)
    if selected_city != "All Cities":
        partners = partners[partners["city"] == selected_city]

    left, right = st.columns(2)
    with left:
        st.subheader("Delivery Partner Vehicle Types")
        vehicle = partners.groupby("vehicle_type", dropna=False).size().reset_index(name="partners")
        fig = px.pie(vehicle, names="vehicle_type", values="partners", hole=0.4)
        show_plotly(fig, use_container_width=True)

    with right:
        st.subheader("Partner Rating Distribution")
        fig = px.histogram(partners.dropna(subset=["partner_rating"]), x="partner_rating", nbins=10)
        show_plotly(fig, use_container_width=True)

    st.subheader("Average Delivery Time by Partner")
    partner_times = partners.dropna(subset=["avg_order_delivery_minutes"]).nlargest(15, "matched_delivered_orders")
    fig = px.bar(partner_times, x="avg_order_delivery_minutes", y="partner_name",
                 orientation="h", labels={"avg_order_delivery_minutes": "Minutes",
                                          "partner_name": "Partner"})
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    show_plotly(fig, use_container_width=True)

    st.subheader("Order Delivery Status")
    status = run_query("""
        SELECT "OrderStatus" AS order_status, COUNT(*) AS orders
        FROM analytics.orders
        GROUP BY "OrderStatus"
        ORDER BY orders DESC
    """)
    show_plotly(px.bar(status, x="order_status", y="orders"), use_container_width=True)

    st.subheader("Traffic Conditions (Descriptive)")
    traffic = run_query("""
        SELECT
            "TrafficLevel" AS traffic_level,
            COUNT(*) AS observations,
            ROUND(AVG("AverageSpeed")::numeric, 2) AS avg_speed
        FROM analytics.traffic
        GROUP BY "TrafficLevel"
        ORDER BY observations DESC
    """)
    show_plotly(px.bar(traffic, x="traffic_level", y="avg_speed",
                           title="Average Recorded Speed by Traffic Level"),
                    use_container_width=True)

    st.subheader("Weather Conditions (Descriptive)")
    weather = run_query("""
        SELECT
            "WeatherCondition" AS weather_condition,
            COUNT(*) AS observations,
            ROUND(AVG("Temperature")::numeric, 1) AS avg_temperature,
            ROUND(AVG("Rainfall")::numeric, 2) AS avg_rainfall
        FROM analytics.weather
        GROUP BY "WeatherCondition"
        ORDER BY observations DESC
    """)
    st.dataframe(weather, use_container_width=True, hide_index=True)

    st.caption(
        "Partner-level order metrics use matched order records. Partner reported "
        "completed-delivery totals are shown separately. Traffic and weather are "
        "descriptive datasets; this dashboard does not infer causal effects on delivery."
    )

except Exception as error:
    st.error("Unable to load Delivery Analytics.")
    st.error(str(error))


