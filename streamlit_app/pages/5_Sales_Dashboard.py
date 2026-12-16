import streamlit as st
import plotly.express as px

from streamlit_app.utils.database import run_query
from streamlit_app.utils.theme import apply_theme
from streamlit_app.utils.theme import show_plotly

st.set_page_config(page_title="Sales Dashboard | Zomato BI", page_icon="💳", layout="wide")

apply_theme()
st.title("💳 Sales & Payments Dashboard")
st.caption("Recorded order amounts, payment outcomes and promotion usage")

try:
    kpis = run_query("""
        SELECT
            COUNT(*) AS total_orders,
            COUNT("FinalAmount") AS orders_with_recorded_amount,
            ROUND(SUM("FinalAmount")::numeric, 2) AS total_recorded_amount,
            ROUND(AVG("FinalAmount")::numeric, 2) AS average_recorded_amount,
            ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (
                ORDER BY "FinalAmount"
            )::numeric, 2) AS median_recorded_amount
        FROM analytics.orders
    """)
    row = kpis.iloc[0]

    a, b, c, d = st.columns(4)
    a.metric("Total Orders", f"{int(row['total_orders']):,}")
    b.metric("Orders with Amount", f"{int(row['orders_with_recorded_amount']):,}")
    c.metric("Total Recorded Amount", f"₹{row['total_recorded_amount']:,.2f}")
    d.metric("Average Recorded Amount", f"₹{row['average_recorded_amount']:,.2f}")

    left, right = st.columns(2)
    with left:
        st.subheader("Payment Status")
        payment_status = run_query("""
            SELECT "PaymentStatus" AS payment_status, COUNT(*) AS transactions
            FROM analytics.payments
            GROUP BY "PaymentStatus"
            ORDER BY transactions DESC
        """)
        fig = px.pie(payment_status, names="payment_status", values="transactions", hole=0.4)
        show_plotly(fig, use_container_width=True)

    with right:
        st.subheader("Payment Methods")
        methods = run_query("""
            SELECT "PaymentMethod" AS payment_method, COUNT(*) AS transactions
            FROM analytics.payments
            GROUP BY "PaymentMethod"
            ORDER BY transactions DESC
        """)
        show_plotly(px.bar(methods, x="payment_method", y="transactions"),
                        use_container_width=True)

    st.subheader("Recorded Order Amount by Order Status")
    amount_status = run_query("""
        SELECT
            "OrderStatus" AS order_status,
            COUNT("FinalAmount") AS orders_with_amount,
            ROUND(SUM("FinalAmount")::numeric, 2) AS recorded_amount
        FROM analytics.orders
        GROUP BY "OrderStatus"
        ORDER BY recorded_amount DESC NULLS LAST
    """)
    show_plotly(px.bar(amount_status, x="order_status", y="recorded_amount"),
                    use_container_width=True)

    st.subheader("Coupon Usage")
    coupons = run_query("""
        SELECT
            COALESCE(NULLIF("CouponCode", ''), 'No Coupon') AS coupon_code,
            COUNT(*) AS orders,
            ROUND(AVG("Discount")::numeric, 2) AS avg_recorded_discount
        FROM analytics.orders
        GROUP BY COALESCE(NULLIF("CouponCode", ''), 'No Coupon')
        ORDER BY orders DESC
        LIMIT 12
    """)
    show_plotly(px.bar(coupons, x="coupon_code", y="orders"),
                    use_container_width=True)

    st.subheader("Promotion Campaigns")
    promotions = run_query("""
        SELECT
            "CampaignName" AS campaign_name,
            "CouponCode" AS coupon_code,
            "DiscountPercentage" AS discount_percentage,
            "StartDate" AS start_date,
            "EndDate" AS end_date
        FROM analytics.promotions
        ORDER BY "CampaignName"
    """)
    st.dataframe(promotions, use_container_width=True, hide_index=True)

    st.caption(
        "Amounts are recorded order amounts, not independently verified revenue. "
        "Payment transaction counts and order counts have different table grains."
    )

except Exception as error:
    st.error("Unable to load Sales Dashboard.")
    st.error(str(error))


