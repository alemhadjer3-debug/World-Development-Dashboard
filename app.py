
import streamlit as st

from src.data import load_data, filter_data
from src.kpis import compute_kpis


# ----------------------------------
# 1. Page configuration
# ----------------------------------

st.set_page_config(
    page_title="World Development Dashboard",
    page_icon="🌍",
    layout="wide"
)


# ----------------------------------
# 2. Load dataset
# ----------------------------------

df = load_data()

years = sorted(df["year"].unique())
all_continents = sorted(df["continent"].unique())


# ----------------------------------
# 3. Sidebar filters
# ----------------------------------

st.sidebar.title("Dashboard Filters")

year = st.sidebar.select_slider(
    "Select Year",
    options=years,
    value=years[-1]
)

continents = st.sidebar.multiselect(
    "Select Continents",
    options=all_continents,
    default=[]
)


# ----------------------------------
# 4. Filter current data
# ----------------------------------

d = filter_data(df, year, continents)

if d.empty:
    st.warning("No data available for the selected filters.")
    st.stop()


# ----------------------------------
# 5. Calculate current KPIs
# ----------------------------------

k = compute_kpis(d)


# ----------------------------------
# 6. Calculate previous KPIs
# ----------------------------------

prev = None

if year != years[0]:

    previous_data = filter_data(
        df,
        year - 5,
        continents
    )

    prev = compute_kpis(previous_data)


# ----------------------------------
# 7. Dashboard header
# ----------------------------------

st.title(f"World Development Dashboard - {year}")

st.caption(
    f"Source: Gapminder | "
    f"{k['countries']} countries selected "
    f"out of {df['country'].nunique()}."
)


# ----------------------------------
# 8. Display KPI cards
# ----------------------------------

c1, c2, c3, c4 = st.columns(4)


# Number of countries
country_delta = None

if prev is not None:
    country_delta = (
        f"{k['countries'] - prev['countries']:+d} countries"
    )

c1.metric(
    "Number of Countries",
    f"{k['countries']}",
    country_delta
)


# Total population
population_bn = k["population"] / 1_000_000_000

population_delta = None

if prev is not None and prev["population"] != 0:
    change = (
        (k["population"] - prev["population"])
        / prev["population"]
    ) * 100

    population_delta = f"{change:+.1f}%"


c2.metric(
    "Total Population",
    f"{population_bn:.2f} bn",
    population_delta
)


# Life expectancy
life_delta = None

if prev is not None:
    life_delta = (
        f"{k['life'] - prev['life']:+.1f} years"
    )


c3.metric(
    "Life Expectancy",
    f"{k['life']:.1f} years",
    life_delta
)


# Median GDP per capita
gdp_delta = None

if prev is not None and prev["gdp"] != 0:
    change = (
        (k["gdp"] - prev["gdp"])
        / prev["gdp"]
    ) * 100

    gdp_delta = f"{change:+.1f}%"


c4.metric(
    "Median GDP per Capita",
    f"${k['gdp']:,.0f}",
    gdp_delta
)
