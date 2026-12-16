import streamlit as st
import plotly.express as px

from streamlit_app.utils.database import run_query

st.set_page_config(
    page_title="Customer Analytics | Zomato BI",
    page_icon="👥",
    layout="wide",
)

from streamlit_app.utils.theme import apply_theme
from streamlit_app.utils.theme import show_plotly
apply_theme()

st.title("👥 Customer Analytics")
st.caption("Customer demographics, preferences and feedback insights")

try:
    # Sidebar filters
    cities = run_query("""
        SELECT DISTINCT "City" AS city
        FROM analytics.customers
        WHERE "City" IS NOT NULL
        ORDER BY city
    """)

    memberships = run_query("""
        SELECT DISTINCT "Membership" AS membership
        FROM analytics.customers
        WHERE "Membership" IS NOT NULL
        ORDER BY membership
    """)

    city_options = ["All Cities"] + cities["city"].tolist()
    membership_options = ["All Memberships"] + memberships["membership"].tolist()

    st.sidebar.subheader("Customer Filters")

    selected_city = st.sidebar.selectbox("City", city_options)
    selected_membership = st.sidebar.selectbox(
        "Membership", membership_options
    )

    conditions = []
    params = {}

    if selected_city != "All Cities":
        conditions.append('"City" = :city')
        params["city"] = selected_city

    if selected_membership != "All Memberships":
        conditions.append('"Membership" = :membership')
        params["membership"] = selected_membership

    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    customer_data = run_query(f"""
        SELECT
            COUNT(DISTINCT "CustomerID") AS total_customers,
            ROUND(AVG("Age")::numeric, 1) AS average_age,
            ROUND(AVG("TotalOrders")::numeric, 1) AS avg_orders_per_customer
        FROM analytics.customers
        {where_clause}
    """, params)

    gender_data = run_query(f"""
        SELECT
            COALESCE("Gender", 'Unknown') AS gender,
            COUNT(DISTINCT "CustomerID") AS customers
        FROM analytics.customers
        {where_clause}
        GROUP BY "Gender"
        ORDER BY customers DESC
    """, params)

    membership_data = run_query(f"""
        SELECT
            COALESCE("Membership", 'Unknown') AS membership,
            COUNT(DISTINCT "CustomerID") AS customers
        FROM analytics.customers
        {where_clause}
        GROUP BY "Membership"
        ORDER BY customers DESC
    """, params)

    cuisine_data = run_query(f"""
        SELECT
            COALESCE("PreferredCuisine", 'Unknown') AS cuisine,
            COUNT(DISTINCT "CustomerID") AS customers
        FROM analytics.customers
        {where_clause}
        GROUP BY "PreferredCuisine"
        ORDER BY customers DESC
        LIMIT 10
    """, params)

    age_data = run_query(f"""
        SELECT
            CASE
                WHEN "Age" < 20 THEN 'Under 20'
                WHEN "Age" < 30 THEN '20-29'
                WHEN "Age" < 40 THEN '30-39'
                WHEN "Age" < 50 THEN '40-49'
                WHEN "Age" >= 50 THEN '50+'
                ELSE 'Unknown'
            END AS age_group,
            COUNT(DISTINCT "CustomerID") AS customers
        FROM analytics.customers
        {where_clause}
        GROUP BY age_group
        ORDER BY MIN("Age") NULLS LAST
    """, params)

    row = customer_data.iloc[0]

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Customers", f"{int(row['total_customers']):,}")
    c2.metric("Average Customer Age", f"{row['average_age']:.1f}")
    c3.metric("Avg Orders per Customer", f"{row['avg_orders_per_customer']:.1f}")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Customer Gender Distribution")
        fig_gender = px.pie(
            gender_data,
            names="gender",
            values="customers",
            hole=0.45,
        )
        show_plotly(fig_gender, use_container_width=True)

    with right:
        st.subheader("Membership Distribution")
        fig_membership = px.bar(
            membership_data,
            x="membership",
            y="customers",
            labels={"membership": "Membership", "customers": "Customers"},
        )
        show_plotly(fig_membership, use_container_width=True)

    left, right = st.columns(2)

    with left:
        st.subheader("Preferred Cuisine")
        fig_cuisine = px.bar(
            cuisine_data,
            x="customers",
            y="cuisine",
            orientation="h",
            labels={"cuisine": "Cuisine", "customers": "Customers"},
        )
        fig_cuisine.update_layout(yaxis={"categoryorder": "total ascending"})
        show_plotly(fig_cuisine, use_container_width=True)

    with right:
        st.subheader("Customer Age Groups")
        fig_age = px.bar(
            age_data,
            x="age_group",
            y="customers",
            labels={"age_group": "Age Group", "customers": "Customers"},
        )
        show_plotly(fig_age, use_container_width=True)

    st.divider()
    st.subheader("Customer Feedback Overview")

    feedback = run_query("""
        SELECT
            COUNT(*) AS total_feedback,
            ROUND(AVG("CustomerRating")::numeric, 2) AS avg_customer_rating,
            ROUND(AVG("DeliveryRating")::numeric, 2) AS avg_delivery_rating,
            ROUND(AVG("FoodRating")::numeric, 2) AS avg_food_rating
        FROM analytics.customer_feedback
    """)

    feedback_row = feedback.iloc[0]

    f1, f2, f3, f4 = st.columns(4)
    f1.metric("Total Feedback", f"{int(feedback_row['total_feedback']):,}")
    f2.metric("Customer Rating", f"{feedback_row['avg_customer_rating']:.2f}/5")
    f3.metric("Delivery Rating", f"{feedback_row['avg_delivery_rating']:.2f}/5")
    f4.metric("Food Rating", f"{feedback_row['avg_food_rating']:.2f}/5")

    sentiment = run_query("""
        SELECT
            COALESCE("Sentiment", 'Unknown') AS sentiment,
            COUNT(*) AS feedback_count
        FROM analytics.customer_feedback
        GROUP BY "Sentiment"
        ORDER BY feedback_count DESC
    """)

    fig_sentiment = px.bar(
        sentiment,
        x="sentiment",
        y="feedback_count",
        title="Customer Feedback Sentiment",
        labels={
            "sentiment": "Sentiment",
            "feedback_count": "Feedback Count",
        },
    )
    show_plotly(fig_sentiment, use_container_width=True)

    st.caption(
        "Customer counts use distinct CustomerID values. "
        "Feedback metrics are overall dataset metrics and are not affected "
        "by the customer filters."
    )

except Exception as error:
    st.error("Unable to load Customer Analytics.")
    st.error(str(error))

