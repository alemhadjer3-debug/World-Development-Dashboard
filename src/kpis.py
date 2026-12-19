
def weighted_mean(d, col):
    """
    Calculate the mean weighted by population.
    """
    if d.empty or d["pop"].sum() == 0:
        return 0

    return (d[col] * d["pop"]).sum() / d["pop"].sum()


def compute_kpis(d):
    """
    Calculate the four dashboard indicators.
    """

    return {
        "countries": d["country"].nunique(),

        "population": d["pop"].sum(),

        "life": weighted_mean(d, "lifeExp"),

        "gdp": d["gdpPercap"].median()
    }
