import streamlit as st
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="ML Dashboard | Zomato BI", page_icon="🤖", layout="wide")
st.title("🤖 Machine Learning Dashboard")
st.caption("Delivery-time prediction benchmark and model evaluation")

st.info(
    "This page presents the recorded benchmark results currently available "
    "for the delivery-time prediction experiment. It does not run live predictions."
)

from streamlit_app.utils.theme import apply_theme
from streamlit_app.utils.theme import show_plotly
apply_theme()

benchmark = pd.DataFrame([
    {"Model": "Dummy Median Baseline", "MAE (minutes)": 13.453835},
    {"Model": "Ridge Cyclical Features", "MAE (minutes)": 13.963752},
    {"Model": "Linear Regression Raw Features", "MAE (minutes)": 13.980445},
    {"Model": "Random Forest Raw Features", "MAE (minutes)": 14.886742},
    {"Model": "Random Forest Cyclical Features", "MAE (minutes)": 14.896530},
])

st.subheader("Model Benchmark — Test MAE")
st.caption("Lower MAE is better. MAE represents average absolute prediction error in minutes.")

best = benchmark.loc[benchmark["MAE (minutes)"].idxmin()]
a, b = st.columns(2)
a.metric("Best Benchmark", best["Model"])
b.metric("Best MAE", f"{best['MAE (minutes)']:.2f} minutes")

fig = px.bar(
    benchmark.sort_values("MAE (minutes)"),
    x="Model",
    y="MAE (minutes)",
    title="Test Mean Absolute Error by Model",
    labels={"MAE (minutes)": "MAE in minutes"},
)
fig.update_layout(xaxis_tickangle=-25)
show_plotly(fig, use_container_width=True)

st.subheader("Benchmark Results")
st.dataframe(benchmark, use_container_width=True, hide_index=True)

st.warning(
    "Current result: the Dummy Median Baseline has lower MAE than all tested "
    "ML models. The tested models therefore have not demonstrated an improvement "
    "over the baseline and should not be described as production-ready."
)

st.subheader("Interpretation")
st.markdown("""
- The median baseline is the strongest result in this benchmark.
- Ridge and Linear Regression have higher test error than the baseline.
- The Random Forest variants have still higher test error.
- Further feature engineering, validation and error analysis are needed before deployment.
""")

st.subheader("Prediction Scope and Limitations")
st.markdown("""
- The benchmark cohort contains delivered orders with positive recorded delivery time.
- Results are conditional on orders that were eventually delivered.
- These scores do not establish performance for cancelled or undelivered orders.
- This page displays benchmark results, not a live prediction service.
""")

st.caption("Metric: Mean Absolute Error (MAE). Unit: minutes.")

