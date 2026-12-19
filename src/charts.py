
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


def create_country_evolution_chart(df, country, metric):
    """
    Compare one country's evolution with its continent average.
    For population, display only the country's population.
    """

    # Get the selected country's continent
    country_info = df[df["country"] == country]

    continent = country_info["continent"].iloc[0]

    # Data for the selected country
    country_data = country_info[["year", metric]].copy()
    country_data["Series"] = country

    # Population is a total, so we do not compare it
    # with an average of the continent's population.
    if metric == "pop":

        fig = px.line(
            country_data,
            x="year",
            y=metric,
            color="Series",
            markers=True,
            title=f"{country} - Population Evolution",
            labels={
                "year": "Year",
                "pop": "Population",
                "Series": "Country"
            }
        )

    else:

        # Get all countries belonging to the same continent
        continent_data = df[
            df["continent"] == continent
        ]

        # Calculate the weighted average for each year
        continent_avg = (
            continent_data.groupby("year")
            .apply(
                lambda group: weighted_mean(group, metric),
                include_groups=False
            )
            .reset_index(name=metric)
        )

        continent_avg["Series"] = f"{continent} average"

        # Combine country and continent data
        chart_data = pd.concat(
            [
                country_data,
                continent_avg
            ],
            ignore_index=True
        )

        fig = px.line(
            chart_data,
            x="year",
            y=metric,
            color="Series",
            markers=True,
            title=f"{country} vs {continent} Average",
            labels={
                "year": "Year",
                "lifeExp": "Life Expectancy (years)",
                "gdpPercap": "GDP per Capita ($)",
                "Series": "Comparison"
            }
        )

    fig.update_layout(height=450)

    return fig


def create_comparison_chart(df, countries, metric):
    """
    Compare the evolution of multiple countries.
    """

    comparison_data = df[
        df["country"].isin(countries)
    ].copy()

    fig = px.line(
        comparison_data,
        x="year",
        y=metric,
        color="country",
        markers=True,
        title=f"Country Comparison - {metric}",
        labels={
            "year": "Year",
            "lifeExp": "Life Expectancy (years)",
            "gdpPercap": "GDP per Capita ($)",
            "pop": "Population",
            "country": "Country"
        }
    )

    fig.update_layout(height=500)

    return fig
