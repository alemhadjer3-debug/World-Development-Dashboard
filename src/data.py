
import pandas as pd
import plotly.express as px
import streamlit as st


@st.cache_data
def load_data():
    """
    Load the Gapminder dataset.
    The dataset is included in Plotly.
    """
    df = px.data.gapminder()
    return df


def filter_data(df, year=None, continents=None):
    """
    Filter the dataset by year and continents.

    If year is None, keep all years.
    If continents is empty, keep all continents.
    """

    mask = pd.Series(True, index=df.index)

    if year is not None:
        mask &= df["year"] == year

    if continents:
        mask &= df["continent"].isin(continents)

    return df[mask]
