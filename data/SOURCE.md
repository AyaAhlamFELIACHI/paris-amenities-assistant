# Source des données

- **Source** : OpenStreetMap, via l'API Overpass
- **URL** : https://overpass-api.de/api/interpreter
- **Requête** : voir `download_osm.py` (restaurants, cafés, bars, fast-foods, pharmacies de Paris)
- **Date de récupération** : 13 décembre 2026 (à corriger avec la date réelle de ton téléchargement)
- **Licence** : ODbL, © contributeurs OpenStreetMap

## Colonnes
- `osm_id`, `osm_type` : identifiant OpenStreetMap
- `amenity` : type de lieu (restaurant, cafe, bar, fast_food, pharmacy)
- `name` : nom du lieu
- `cuisine` : type de cuisine (souvent vide)
- `opening_hours` : horaires (souvent vide)
- `wheelchair` : accessibilité (yes / no / limited, souvent vide)
- `postcode` : code postal (souvent vide)
- `lat`, `lon` : coordonnées

## Limites
Données saisies par des bénévoles : nombreuses valeurs manquantes, couverture inégale selon les quartiers.
Aucune donnée personnelle n'est conservée (pas de nom de contributeur).
