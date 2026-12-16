
import streamlit as st


def apply_theme():
    """Apply Zomato-inspired dark theme to the Streamlit application."""

    st.markdown(
        """
        <style>
        /* Main application */
        .stApp {
            background: #080808;
            color: #F5F5F1;
        }

        [data-testid="stHeader"] {
            background: rgba(8, 8, 8, 0.95);
        }

        [data-testid="stSidebar"] {
            background: #111111;
            border-right: 1px solid #292020;
        }

        [data-testid="stSidebar"] * {
            color: #F5F5F1;
        }

        [data-testid="stSidebarNav"] {
            padding-top: 15px;
        }

        [data-testid="stSidebarNav"] a[aria-current="page"] {
            background: #351216;
            border-left: 3px solid #E50914;
            border-radius: 5px;
        }

        /* Headings */
        h1, h2, h3 {
            color: #F5F5F1 !important;
            font-weight: 700 !important;
            letter-spacing: -0.5px;
        }

        p, label, .stMarkdown {
            color: #D0D0D0;
        }

        /* KPI metric cards */
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, #1D1516, #111111);
            border: 1px solid #542126;
            border-radius: 12px;
            padding: 18px 20px;
            box-shadow: 0 5px 18px rgba(0, 0, 0, 0.25);
        }

        [data-testid="stMetricLabel"] {
            color: #B3B3B3 !important;
            font-size: 13px !important;
        }

        [data-testid="stMetricValue"] {
            color: #FFFFFF !important;
            font-size: 27px !important;
            font-weight: 750 !important;
        }

        /* Inputs */
        .stSelectbox div[data-baseweb="select"] > div,
        .stMultiSelect div[data-baseweb="select"] > div {
            background: #191919;
            border-color: #542126;
            color: white;
            border-radius: 8px;
        }

        .stTextInput input {
            background: #191919;
            color: white;
            border: 1px solid #542126;
        }

        /* Buttons */
        .stButton > button {
            background: #E50914;
            color: white;
            border: none;
            border-radius: 8px;
            font-weight: 600;
        }

        .stButton > button:hover {
            background: #B20710;
            color: white;
            border: none;
        }

        /* Dataframes */
        [data-testid="stDataFrame"] {
            border: 1px solid #382326;
            border-radius: 10px;
            overflow: hidden;
        }

        /* Dividers */
        hr {
            border-color: #382326 !important;
        }

        /* Alerts */
        [data-testid="stAlert"] {
            background: #191315;
            border: 1px solid #542126;
            border-radius: 9px;
        }

        /* Footer */
        .zomato-footer {
            color: #888888;
            text-align: center;
            font-size: 12px;
            padding: 25px 0 10px 0;
            border-top: 1px solid #292020;
            margin-top: 35px;
        }

        /* Page width and spacing */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1500px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="zomato-footer">
            ZOMATO BUSINESS INTELLIGENCE PLATFORM
            &nbsp; | &nbsp; PostgreSQL Analytics
            &nbsp; | &nbsp; Machine Learning
        </div>
        """,
        unsafe_allow_html=True
    )


def style_plotly(fig):
    """Apply Zomato dark styling to Plotly charts."""

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#080808",
        plot_bgcolor="#111111",

        font=dict(
            family="Arial, sans-serif",
            color="#F5F5F1",
            size=12
        ),

        title_font=dict(
            color="#FFFFFF",
            size=18
        ),

        colorway=[
            "#E50914",
            "#FF6B6B",
            "#F5A623",
            "#FFFFFF",
            "#A8323E",
            "#888888"
        ],

        xaxis=dict(
            showgrid=True,
            gridcolor="#292020",
            zerolinecolor="#542126",
            color="#F5F5F1"
        ),

        yaxis=dict(
            showgrid=True,
            gridcolor="#292020",
            zerolinecolor="#542126",
            color="#F5F5F1"
        ),

        legend=dict(
            font=dict(color="#F5F5F1"),
            bgcolor="rgba(0,0,0,0)"
        ),

        margin=dict(
            l=20,
            r=20,
            t=50,
            b=20
        ),

        hoverlabel=dict(
            bgcolor="#191919",
            font_color="#FFFFFF",
            bordercolor="#E50914"
        )
    )

    return fig


def show_plotly(fig, **kwargs):
    """Display a Plotly chart with Zomato dark styling."""
    return st.plotly_chart(
        style_plotly(fig),
        **kwargs
    )
