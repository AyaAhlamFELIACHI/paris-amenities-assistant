import os
import requests
import pandas as pd

URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
# area(id:3600007444) = ville de Paris (identifiant OpenStreetMap)
QUERY = """
[out:json][timeout:180];
area(id:3600007444)->.a;
nwr["amenity"~"^(restaurant|cafe|bar|fast_food|pharmacy)$"](area.a);
out center tags;
"""

data = None
for url in URLS:
    try:
        print("Essai :", url)
        resp = requests.post(url, data={"data": QUERY}, timeout=240,
                             headers={"User-Agent": "projet-etudiant-paris/1.0"})
        resp.raise_for_status()
        data = resp.json()
        break
    except Exception as e:
        print("Échec :", e)

if data is None:
    raise SystemExit("Aucun serveur Overpass n'a répondu, réessaie dans quelques minutes.")

rows = []
for el in data["elements"]:
    t = el.get("tags", {})
    c = el.get("center", {})
    rows.append({
        "osm_id": el["id"],
        "osm_type": el["type"],
        "amenity": t.get("amenity"),
        "name": t.get("name"),
        "cuisine": t.get("cuisine"),
        "opening_hours": t.get("opening_hours"),
        "wheelchair": t.get("wheelchair"),
        "postcode": t.get("addr:postcode"),
        "lat": el.get("lat", c.get("lat")),
        "lon": el.get("lon", c.get("lon")),
    })

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paris_amenities.csv")
pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8")
print(len(rows), "lignes enregistrées dans", out)
