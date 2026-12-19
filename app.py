
import streamlit as st

from src.data import load_data, filter_data
from src.kpis import compute_kpis
from src.charts import (
    METRICS,
    CONTINENT_COLORS,
    by_continent_over_time,
    create_bubble_chart,
    create_top_countries_chart,
    create_evolution_chart
)


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="World Development Dashboard",
    page_icon="🌍",
    layout="wide"
)


# ==========================================
# 2. LOAD DATA
# ==========================================

df = load_data()

years = sorted(df["year"].unique())
all_continents = sorted(df["continent"].unique())


# ==========================================
# 3. SIDEBAR FILTERS
# ==========================================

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

metric_label = st.sidebar.selectbox(
    "Select Metric",
    list(METRICS.keys())
)

metric = METRICS[metric_label]


# ==========================================
# 4. FILTER CURRENT DATA
# ==========================================

d = filter_data(df, year, continents)

if d.empty:
    st.warning("No data available for the selected filters.")
    st.stop()


# ==========================================
# 5. CALCULATE KPIs
# ==========================================

k = compute_kpis(d)

prev = None

if year != years[0]:

    previous_data = filter_data(
        df,
        year - 5,
        continents
    )

    prev = compute_kpis(previous_data)


# ==========================================
# 6. DASHBOARD HEADER
# ==========================================

st.title(f"🌍 World Development Dashboard - {year}")

st.caption(
    f"Source: Gapminder | "
    f"{k['countries']} countries selected "
    f"out of {df['country'].nunique()}."
)


# ==========================================
# 7. KPI CARDS
# ==========================================

c1, c2, c3, c4 = st.columns(4)

# Countries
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


# Population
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


# GDP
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


# ==========================================
# 8. CREATE DASHBOARD TABS
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "Overview",
    "Evolution",
    "Data"
])


# ==========================================
# TAB 1: OVERVIEW
# ==========================================

with tab1:

    left, right = st.columns([2, 1])

    # Bubble chart
    fig_bubble = create_bubble_chart(d, year)

    with left:
        st.plotly_chart(
            fig_bubble,
            use_container_width=True
        )

    # Top N countries
    with right:

        top_n = st.slider(
            "Number of countries",
            min_value=5,
            max_value=20,
            value=10
        )

        fig_top = create_top_countries_chart(
            d,
            metric,
            top_n
        )

        st.plotly_chart(
            fig_top,
            use_container_width=True
        )


# ==========================================
# TAB 2: EVOLUTION
# ==========================================

with tab2:

    # Keep all years, but apply continent filter
    evolution_data = filter_data(
        df,
        year=None,
        continents=continents
    )

    # Calculate values by continent and year
    evo = by_continent_over_time(
        evolution_data,
        metric
    )

    # Create line chart
    fig_evolution = create_evolution_chart(
        evo,
        metric,
        year
    )

    st.plotly_chart(
        fig_evolution,
        use_container_width=True
    )

    # Explain calculations
    with st.expander("How are these values calculated?"):

        if metric == "pop":
            st.write(
                "Population is calculated by summing "
                "the population of all countries "
                "within each continent for every year."
            )

        else:
            st.write(
                "Life expectancy and GDP per capita "
                "are calculated using a population-weighted "
                "mean for each continent and year."
            )


# ==========================================
# TAB 3: DATA
# ==========================================

with tab3:

    st.subheader("Filtered Dataset")

    st.write(
        f"Showing {len(d)} countries for {year}."
    )

    st.dataframe(
        d,
        use_container_width=True,
        column_config={
            "lifeExp": st.column_config.ProgressColumn(
                "Life Expectancy",
                format="%.1f years",
                min_value=0,
                max_value=100
            ),

            "pop": st.column_config.NumberColumn(
                "Population",
                format="%,d"
            ),

            "gdpPercap": st.column_config.NumberColumn(
                "GDP per Capita",
                format="$%,.2f"
            )
        }
    )

    # Download filtered data
    csv = d.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download the filtered data (CSV)",
        data=csv,
        file_name=f"gapminder_{year}.csv",
        mime="text/csv"
    )
