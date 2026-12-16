import streamlit as st
import plotly.express as px

from streamlit_app.utils.database import run_query

st.set_page_config(
    page_title="Executive Dashboard | Zomato BI",
    page_icon="📊",
    layout="wide",
)

from streamlit_app.utils.theme import apply_theme
from streamlit_app.utils.theme import show_plotly
apply_theme()

st.title("📊 Executive Dashboard")
st.caption("Overall business performance and operational overview")

try:
    kpis = run_query("""
        SELECT
            COUNT(*) AS total_orders,
            COUNT(DISTINCT "CustomerID") AS unique_customers,
            ROUND(AVG("FinalAmount")::numeric, 2) AS avg_recorded_amount,
            COUNT(*) FILTER (
                WHERE "OrderStatus" = 'Delivered'
            ) AS delivered_orders
        FROM analytics.orders
    """)

    delivery = run_query("""
        SELECT
            ROUND(AVG("DeliveryTimeMinutes")::numeric, 2)
                AS avg_delivery_time
        FROM analytics.orders
        WHERE "OrderStatus" = 'Delivered'
          AND "DeliveryTimeMinutes" > 0
    """)

    row = kpis.iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Orders", f"{int(row['total_orders']):,}")
    c2.metric("Unique Customers", f"{int(row['unique_customers']):,}")
    c3.metric("Delivered Orders", f"{int(row['delivered_orders']):,}")
    c4.metric(
        "Avg Recorded Order Amount",
        f"₹{row['avg_recorded_amount']:,.2f}"
    )
    c5.metric(
        "Avg Delivery Time",
        f"{delivery.iloc[0]['avg_delivery_time']:.1f} min"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Order Status Distribution")

        status_data = run_query("""
            SELECT
                "OrderStatus" AS order_status,
                COUNT(*) AS total_orders
            FROM analytics.orders
            GROUP BY "OrderStatus"
            ORDER BY total_orders DESC
        """)

        fig_status = px.pie(
            status_data,
            names="order_status",
            values="total_orders",
            hole=0.45,
            title="Orders by Status",
        )

        show_plotly(fig_status, use_container_width=True)

    with right:
        st.subheader("City-wise Order Volume")

        city_data = run_query("""
            SELECT
                r."City" AS city,
                COUNT(*) AS total_orders
            FROM analytics.orders o
            JOIN analytics.restaurants r
                ON o."RestaurantID" = r."RestaurantID"
            GROUP BY r."City"
            ORDER BY total_orders DESC
            LIMIT 10
        """)

        fig_city = px.bar(
            city_data,
            x="city",
            y="total_orders",
            title="Top 10 Cities by Order Volume",
            labels={
                "city": "City",
                "total_orders": "Total Orders",
            },
        )

        show_plotly(fig_city, use_container_width=True)

    st.subheader("Order Status Summary")
    st.dataframe(status_data, use_container_width=True, hide_index=True)

    st.caption(
        "Note: Recorded order amount is not independently verified revenue. "
        "Delivery time is calculated only for delivered orders with positive "
        "delivery time."
    )

except Exception as error:
    st.error("Unable to load dashboard data.")
    st.error(str(error))

