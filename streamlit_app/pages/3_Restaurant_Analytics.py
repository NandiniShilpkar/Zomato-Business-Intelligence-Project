import streamlit as st
import plotly.express as px

from streamlit_app.utils.database import run_query

from streamlit_app.utils.theme import apply_theme
from streamlit_app.utils.theme import show_plotly

st.set_page_config(page_title="Restaurant Analytics | Zomato BI", page_icon="🍴", layout="wide")

apply_theme()
st.title("🍴 Restaurant Analytics")
st.caption("Restaurant performance, cuisine mix and menu insights")

try:
    restaurants = run_query("""
        SELECT
            r."RestaurantID" AS restaurant_id,
            r."RestaurantName" AS restaurant_name,
            r."City" AS city,
            r."Cuisine" AS cuisine,
            r."Rating" AS rating,
            r."AverageCost" AS average_cost,
            COALESCE(o.total_orders, 0) AS total_orders
        FROM analytics.restaurants r
        LEFT JOIN (
            SELECT "RestaurantID", COUNT(*) AS total_orders
            FROM analytics.orders
            GROUP BY "RestaurantID"
        ) o ON r."RestaurantID" = o."RestaurantID"
    """)

    cities = ["All Cities"] + sorted(restaurants["city"].dropna().unique().tolist())
    selected_city = st.sidebar.selectbox("Restaurant City", cities)
    if selected_city != "All Cities":
        restaurants = restaurants[restaurants["city"] == selected_city]

    c1, c2, c3 = st.columns(3)
    c1.metric("Restaurants", f"{restaurants['restaurant_id'].nunique():,}")
    c2.metric("Average Restaurant Rating", f"{restaurants['rating'].mean():.2f}/5")
    c3.metric("Recorded Orders", f"{int(restaurants['total_orders'].sum()):,}")

    left, right = st.columns(2)
    with left:
        st.subheader("Top Restaurants by Order Volume")
        top = restaurants.nlargest(10, "total_orders")
        fig = px.bar(top, x="total_orders", y="restaurant_name", orientation="h",
                     labels={"total_orders": "Orders", "restaurant_name": "Restaurant"})
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        show_plotly(fig, use_container_width=True)

    with right:
        st.subheader("Restaurant Rating Distribution")
        fig = px.histogram(restaurants.dropna(subset=["rating"]), x="rating", nbins=10)
        show_plotly(fig, use_container_width=True)

    st.subheader("Cuisine Distribution")
    cuisine = restaurants.groupby("cuisine", dropna=False).size().reset_index(name="restaurants")
    cuisine["cuisine"] = cuisine["cuisine"].fillna("Unknown")
    fig = px.bar(cuisine.nlargest(10, "restaurants"), x="cuisine", y="restaurants")
    show_plotly(fig, use_container_width=True)

    st.subheader("Menu Insights")
    menu = run_query("""
        SELECT
            "Category" AS category,
            COUNT(*) AS menu_items,
            ROUND(AVG("Price")::numeric, 2) AS average_price,
            ROUND(AVG("PreparationTime")::numeric, 1) AS avg_preparation_minutes
        FROM analytics.menu
        GROUP BY "Category"
        ORDER BY menu_items DESC
    """)
    left, right = st.columns(2)
    with left:
        show_plotly(px.bar(menu, x="category", y="menu_items", title="Menu Items by Category"),
                        use_container_width=True)
    with right:
        show_plotly(px.bar(menu, x="category", y="average_price", title="Average Menu Price by Category"),
                        use_container_width=True)

    st.subheader("Restaurant Details")
    st.dataframe(
        restaurants[["restaurant_name", "city", "cuisine", "rating", "average_cost", "total_orders"]]
        .sort_values("total_orders", ascending=False),
        use_container_width=True, hide_index=True
    )

except Exception as error:
    st.error("Unable to load Restaurant Analytics.")
    st.error(str(error))


