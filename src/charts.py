
import pandas as pd
import plotly.express as px

from src.kpis import weighted_mean


# Available dashboard metrics
METRICS = {
    "Life expectancy (years)": "lifeExp",
    "GDP per capita ($)": "gdpPercap",
    "Population": "pop"
}


# Fixed color for each continent
CONTINENT_COLORS = {
    "Africa": "#2a78d6",
    "Americas": "#e8743b",
    "Asia": "#19a979",
    "Europe": "#945ecf",
    "Oceania": "#d4a017"
}


def by_continent_over_time(df, col):
    """
    Calculate one value per year and continent.

    Population: sum
    Other metrics: population-weighted mean
    """

    if col == "pop":
        return (
            df.groupby(
                ["year", "continent"],
                as_index=False
            )["pop"].sum()
        )

    result = (
        df.groupby(["year", "continent"])
        .apply(
            lambda group: weighted_mean(group, col),
            include_groups=False
        )
        .rename(col)
        .reset_index()
    )

    return result


def create_bubble_chart(d, metric_year):
    """
    Create the GDP vs life expectancy bubble chart.
    """

    fig = px.scatter(
        d,
        x="gdpPercap",
        y="lifeExp",
        size="pop",
        color="continent",
        color_discrete_map=CONTINENT_COLORS,
        hover_name="country",
        log_x=True,
        size_max=50,
        custom_data=["country"],
        labels={
            "gdpPercap": "GDP per capita ($)",
            "lifeExp": "Life expectancy (years)",
            "pop": "Population",
            "continent": "Continent"
        },
        title=f"GDP vs Life Expectancy - {metric_year}"
    )

    fig.update_layout(
        height=500,
        legend_title="Continent"
    )

    return fig


def create_top_countries_chart(d, metric, top_n):
    """
    Display the top N countries for the selected metric.
    """

    top = (
        d.nlargest(top_n, metric)
        .sort_values(metric, ascending=True)
    )

    fig = px.bar(
        top,
        x=metric,
        y="country",
        orientation="h",
        color="continent",
        color_discrete_map=CONTINENT_COLORS,
        hover_name="country",
        title=f"Top {top_n} Countries",
        labels={
            metric: metric,
            "country": "Country",
            "continent": "Continent"
        }
    )

    fig.update_layout(
        height=500,
        showlegend=True
    )

    return fig


def create_evolution_chart(evo, metric, year):
    """
    Display the evolution of a metric by continent.
    """

    fig = px.line(
        evo,
        x="year",
        y=metric,
        color="continent",
        color_discrete_map=CONTINENT_COLORS,
        markers=True,
        title=f"{metric} by Continent (1952–2007)",
        labels={
            "year": "Year",
            metric: metric,
            "continent": "Continent"
        }
    )

    # Mark the selected year
    fig.add_vline(
        x=year,
        line_dash="dot",
        line_color="black"
    )

    fig.update_layout(height=500)

    return fig
