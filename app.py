
import streamlit as st

from src.data import load_data, filter_data
from src.kpis import compute_kpis

from src.charts import (
    METRICS,
    CONTINENT_COLORS,
    by_continent_over_time,
    create_bubble_chart,
    create_top_countries_chart,
    create_evolution_chart,
    create_country_evolution_chart,
    create_comparison_chart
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

st.sidebar.markdown(
    """
    Explore the dataset using the filters below.
    """
)

st.sidebar.divider()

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

st.title("World Development Dashboard")

st.markdown(
    """
    Explore global development through population,
    economic growth, and life expectancy.

    **Dataset:** Gapminder | **Period:** 1952–2007
    """
)

st.divider()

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
        
        event = st.plotly_chart(
            fig_bubble,
            use_container_width=True,
            on_select="rerun",
            selection_mode="points",
            key="bubbles"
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


# ==========================================
# 9. IDENTIFY SELECTED COUNTRY
# ==========================================

points = event.selection.points

if points:

    country = points[0]["customdata"][0]

    # Ensure the selected country is still
    # available after changing filters
    if country not in d["country"].values:
        country = d.loc[
            d["pop"].idxmax(),
            "country"
        ]

else:

    # Default: most populated country
    country = d.loc[
        d["pop"].idxmax(),
        "country"
    ]



# ==========================================
# 10. COUNTRY DETAILS
# ==========================================

st.divider()

st.header(f"Country Details: {country}")

# Current country information
current_country = df[
    (df["country"] == country) &
    (df["year"] == year)
].iloc[0]

# Country information in 1952
baseline_country = df[
    (df["country"] == country) &
    (df["year"] == years[0])
].iloc[0]


# Calculate deltas
life_change = (
    current_country["lifeExp"] -
    baseline_country["lifeExp"]
)

if baseline_country["gdpPercap"] != 0:
    gdp_change = (
        (current_country["gdpPercap"] -
         baseline_country["gdpPercap"])
        / baseline_country["gdpPercap"]
    ) * 100
else:
    gdp_change = None

if baseline_country["pop"] != 0:
    pop_change = (
        (current_country["pop"] -
         baseline_country["pop"])
        / baseline_country["pop"]
    ) * 100
else:
    pop_change = None


# Display country KPIs
st.subheader(f"{country} in {year}")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Life Expectancy",
    f"{current_country['lifeExp']:.1f} years",
    f"{life_change:+.1f} years since 1952"
)

c2.metric(
    "GDP per Capita",
    f"${current_country['gdpPercap']:,.0f}",
    f"{gdp_change:+.1f}% since 1952"
    if gdp_change is not None else None
)

c3.metric(
    "Population",
    f"{current_country['pop'] / 1_000_000:.1f} M",
    f"{pop_change:+.1f}% since 1952"
    if pop_change is not None else None
)


# ==========================================
# 11. COUNTRY VS CONTINENT EVOLUTION
# ==========================================

st.subheader("Country Evolution")

country_fig = create_country_evolution_chart(
    df,
    country,
    metric
)

st.plotly_chart(
    country_fig,
    use_container_width=True
)


# ==========================================
# 12. COUNTRY COMPARISON
# ==========================================

st.divider()

st.header("Country Comparison")

# Initialize comparison list only once
if "compare" not in st.session_state:
    st.session_state.compare = []


# Two buttons
col1, col2 = st.columns(2)

with col1:

    if st.button(
        f"Add {country} to comparison",
        use_container_width=True
    ):

        if country not in st.session_state.compare:

            st.session_state.compare.append(country)

            st.success(
                f"{country} added to comparison!"
            )


with col2:

    if st.button(
        "Clear comparison",
        use_container_width=True
    ):

        st.session_state.compare = []


# Display selected countries
if st.session_state.compare:

    st.write(
        "Countries in comparison:",
        ", ".join(st.session_state.compare)
    )

    comparison_fig = create_comparison_chart(
        df,
        st.session_state.compare,
        metric
    )

    st.plotly_chart(
        comparison_fig,
        use_container_width=True
    )

else:

    st.info(
        "No countries added yet. "
        "Click 'Add country to comparison' to begin."
    )
