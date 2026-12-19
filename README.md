# World Development Dashboard

## Project Overview

The World Development Dashboard is an interactive data visualization application developed using Python and Streamlit.

It uses the Gapminder dataset to explore the relationship between population, GDP per capita, and life expectancy across countries and continents between 1952 and 2007.

The dashboard allows users to filter data, explore historical trends, visualize relationships between indicators, and compare countries interactively.

## Objectives

- Explore global development indicators.
- Analyze changes in life expectancy, population, and GDP per capita.
- Compare countries and continents.
- Identify relationships between economic development and life expectancy.
- Build interactive and linked visualizations.

## Dataset

**Source:** Gapminder (provided through Plotly).

The dataset contains:
- 142 countries.
- 5 continents.
- 12 years (1952–2007).
- 1,704 observations.

Main variables:
- `country`: Country name.
- `continent`: Continent.
- `year`: Observation year.
- `lifeExp`: Life expectancy.
- `pop`: Population.
- `gdpPercap`: GDP per capita.

## Technologies

- Python
- Pandas
- Plotly Express
- Streamlit
- Git and GitHub

## Dashboard Features

### Exercise 1 — Filters and KPIs
- Year and continent filters.
- Number of selected countries.
- Total population.
- Population-weighted life expectancy.
- Median GDP per capita.
- Comparison with the previous five-year period.

### Exercise 2 — Interactive Visualizations
- GDP versus life expectancy bubble chart.
- Top N countries bar chart.
- Historical evolution by continent.
- Interactive metric selection.
- Filtered data table.
- CSV download.

### Exercise 3 — Linked Views and Session State
- Interactive country selection.
- Country-specific KPI cards.
- Country versus continent evolution.
- Multi-country comparison.
- Persistent comparison list using Streamlit session state.

## Project Structure

```text
World-Development-Dashboard/
│
├── app.py
├── requirements.txt
├── README.md
├── answers.txt
│
├── src/
│   ├── __init__.py
│   ├── data.py
│   ├── kpis.py
│   └── charts.py
│
└── .streamlit/
    └── config.toml
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/alemhadjer3-debug/World-Development-Dashboard.git/
cd World-Development-Dashboard
```

2. Create a virtual environment:

```bash
python -m venv .venv
```

3. Activate it on Windows:

```bash
.venv\Scripts\activate
```

4. Install the dependencies:

```bash
pip install -r requirements.txt
```

5. Run the dashboard:

```bash
streamlit run app.py
```

## Team Collaboration

This project was developed collaboratively by a team of four students using GitHub for version control and code sharing.

## Conclusion

The dashboard provides an interactive way to investigate global development patterns and understand how economic indicators, population, and life expectancy have evolved across countries and continents.