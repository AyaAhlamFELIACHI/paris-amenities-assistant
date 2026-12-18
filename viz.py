import os
import duckdb
from langchain_core.tools import tool
from plotly.subplots import make_subplots
import plotly.graph_objects as go

BASE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(BASE, "data", "paris_amenities_clean.csv").replace("\\", "/")


@tool
def make_dashboard(amenity: str = "") -> str:
    """Génère un dashboard Plotly (répartition par type de lieu et top 10 des
    codes postaux). Le paramètre amenity est optionnel pour filtrer sur un type
    (restaurant, cafe, bar, fast_food, pharmacy)."""
    try:
        con = duckdb.connect()
        con.execute(
            f"CREATE VIEW lieux AS SELECT * FROM read_csv('{CSV}', "
            "header=true, auto_detect=true, types={'postcode': 'VARCHAR'})"
        )
        par_type = con.execute(
            "SELECT amenity, COUNT(*) FROM lieux GROUP BY 1 ORDER BY 2 DESC"
        ).fetchall()
        top_cp = con.execute(
            "SELECT postcode, COUNT(*) FROM lieux WHERE postcode IS NOT NULL "
            "AND (? = '' OR amenity = ?) GROUP BY 1 ORDER BY 2 DESC LIMIT 10",
            [amenity, amenity],
        ).fetchall()

        fig = make_subplots(rows=1, cols=2,
                            subplot_titles=("Lieux par type", "Top 10 codes postaux"))
        fig.add_trace(go.Bar(x=[r[0] for r in par_type], y=[r[1] for r in par_type]), 1, 1)
        fig.add_trace(go.Bar(x=[str(r[0]) for r in top_cp], y=[r[1] for r in top_cp]), 1, 2)
        fig.update_xaxes(type="category", row=1, col=2)
        fig.update_layout(showlegend=False, title="Dashboard des lieux de Paris")

        os.makedirs(os.path.join(BASE, "assets"), exist_ok=True)
        path = os.path.join(BASE, "assets", "dashboard.html")
        fig.write_html(path)
        return (f"Dashboard enregistré : {path}. Types : {par_type}. "
                f"Top codes postaux : {top_cp}")
    except Exception as e:
        return f"Erreur : {e}"
