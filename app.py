
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="World Development Dashboard",
    layout="wide"
)

df = px.data.gapminder()

st.title("World Development Dashboard")

st.write("Welcome to our interactive dashboard!")

st.dataframe(df.head())
