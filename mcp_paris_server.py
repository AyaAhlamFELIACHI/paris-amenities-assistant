import os
import duckdb
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("paris-amenities")

# Chemin relatif au fichier (jamais en dur) ; "/" pour que DuckDB l'accepte sous Windows
CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "data", "paris_amenities_clean.csv").replace("\\", "/")

# Liste blanche : un nom de colonne ne peut pas être passé en paramètre lié (?)
COLONNES_OK = {"amenity", "cuisine", "postcode", "wheelchair"}


def _con():
    """Connexion DuckDB en mémoire avec une vue 'lieux' sur le CSV nettoyé."""
    con = duckdb.connect()
    con.execute(
        f"CREATE VIEW lieux AS SELECT * FROM read_csv('{CSV}', "
        "header=true, auto_detect=true, types={'postcode': 'VARCHAR'})"
    )
    return con


@mcp.tool()
def describe_dataset() -> str:
    """Décrit le jeu de données : nombre de lignes, colonnes et types de lieux.
    À appeler en premier."""
    try:
        con = _con()
        n = con.execute("SELECT COUNT(*) FROM lieux").fetchone()[0]
        types = con.execute(
            "SELECT amenity, COUNT(*) FROM lieux GROUP BY 1 ORDER BY 2 DESC"
        ).fetchall()
        return (f"{n} lieux à Paris (OpenStreetMap). Colonnes : amenity, name, "
                f"cuisine, postcode, wheelchair, lat, lon. Types : {types}")
    except Exception as e:
        return f"Erreur : {e}"


@mcp.tool()
def count_by(column: str, amenity: str = "") -> str:
    """Compte les lieux par valeur d'une colonne (amenity, cuisine, postcode,
    wheelchair). Le paramètre amenity est optionnel : restaurant, cafe, bar,
    fast_food ou pharmacy. Les valeurs manquantes sont ignorées."""
    try:
        if column not in COLONNES_OK:
            return f"Colonne invalide. Choix possibles : {sorted(COLONNES_OK)}"
        sql = (f"SELECT {column}, COUNT(*) FROM lieux "
               f"WHERE (? = '' OR amenity = ?) AND {column} IS NOT NULL "
               f"GROUP BY 1 ORDER BY 2 DESC LIMIT 15")
        rows = _con().execute(sql, [amenity, amenity]).fetchall()
        return f"Comptage par {column} : {rows}"
    except Exception as e:
        return f"Erreur : {e}"


@mcp.tool()
def top_postcodes(amenity: str, n: int = 5) -> str:
    """Classe les codes postaux de Paris qui ont le plus de lieux d'un type donné
    (restaurant, cafe, bar, fast_food ou pharmacy). Les lieux sans code postal
    sont ignorés."""
    try:
        rows = _con().execute(
            "SELECT postcode, COUNT(*) FROM lieux WHERE amenity = ? "
            "AND postcode IS NOT NULL GROUP BY 1 ORDER BY 2 DESC LIMIT ?",
            [amenity, n],
        ).fetchall()
        return f"Top {n} codes postaux pour '{amenity}' : {rows}"
    except Exception as e:
        return f"Erreur : {e}"


@mcp.tool()
def accessibility_rate(amenity: str = "") -> str:
    """Taux de lieux accessibles en fauteuil roulant, parmi ceux dont
    l'information est renseignée. Le paramètre amenity est optionnel."""
    try:
        total, oui, renseigne = _con().execute(
            "SELECT COUNT(*), COUNT(*) FILTER (WHERE wheelchair = 'yes'), "
            "COUNT(wheelchair) FROM lieux WHERE (? = '' OR amenity = ?)",
            [amenity, amenity],
        ).fetchone()
        if renseigne == 0:
            return "Aucune information d'accessibilité renseignée."
        return (f"{oui}/{renseigne} lieux accessibles ({100 * oui / renseigne:.1f}%) "
                f"parmi ceux renseignés ; seulement {renseigne}/{total} sont renseignés.")
    except Exception as e:
        return f"Erreur : {e}"


if __name__ == "__main__":
    mcp.run()  # transport stdio
