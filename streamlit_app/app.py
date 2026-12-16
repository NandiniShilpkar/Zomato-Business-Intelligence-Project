import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
from streamlit_app.utils.theme import apply_theme

st.set_page_config(
    page_title="Zomato | Business Intelligence",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()

st.sidebar.markdown("""
# 🍽️ ZOMATO
### BUSINESS INTELLIGENCE
""")
st.sidebar.caption("ANALYTICS & INTELLIGENCE PLATFORM")

st.title("Business Intelligence Platform")
st.markdown(
    "### Understand your business. Discover insights. Make smarter decisions."
)

st.divider()

st.subheader("Your Analytics Workspace")

cards = [
    ("01", "Executive Dashboard", "Business performance and operational KPIs"),
    ("02", "Customer Analytics", "Customer demographics and feedback"),
    ("03", "Restaurant Analytics", "Restaurant and menu performance"),
    ("04", "Delivery Analytics", "Delivery operations and partners"),
    ("05", "Sales Dashboard", "Recorded order amounts and payments"),
    ("06", "ML Dashboard", "Delivery prediction model evaluation"),
]

for start in range(0, len(cards), 3):
    columns = st.columns(3)
    for col, item in zip(columns, cards[start:start + 3]):
        number, title, description = item
        with col:
            st.markdown(f"""
            <div style="
                background:linear-gradient(145deg,#201416,#111111);
                border:1px solid #542126;
                border-radius:13px;
                padding:22px;
                min-height:145px;
                margin-bottom:15px;
            ">
                <div style="color:#E50914;font-size:13px;font-weight:700">
                    DASHBOARD {number}
                </div>
                <div style="color:#FFFFFF;font-size:19px;
                    font-weight:700;margin-top:12px">
                    {title}
                </div>
                <div style="color:#B3B3B3;font-size:13px;
                    margin-top:9px">
                    {description}
                </div>
            </div>
            """, unsafe_allow_html=True)

st.info("Choose a dashboard from the navigation sidebar to explore detailed analytics.")

st.caption("Data source: PostgreSQL | Schema: analytics")
