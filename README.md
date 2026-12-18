# Assistant d'analyse des lieux de Paris

Un assistant conversationnel qui répond en langage naturel à des questions sur les commerces et services de Paris (données OpenStreetMap) et affiche des graphiques.

## Jeu de données
- **Source** : OpenStreetMap via l'API Overpass (voir `data/SOURCE.md`)
- **Licence** : ODbL, © contributeurs OpenStreetMap
- **Taille** : (à compléter : nombre de lignes après nettoyage) lignes, 10 colonnes
- **Colonnes principales** : `amenity` (type de lieu), `name`, `cuisine`, `postcode`, `wheelchair`, `lat`, `lon`

## Questions auxquelles le projet répond
1. Quels codes postaux ont le plus de pharmacies ?
2. Quelle est la répartition des types de lieux ?
3. Quelle part des lieux est accessible en fauteuil roulant (parmi les lieux renseignés) ?

## Architecture
![Architecture](assets/architecture.png)

Interface Streamlit (`app.py`) → agent ReAct LangGraph avec mémoire (`agent.py`) → serveur MCP FastMCP + DuckDB (`mcp_paris_server.py`) et tool local `make_dashboard` (`viz.py`).

## Installation
```
pip install -r requirements.txt
ollama pull llama3.2
python data/download_osm.py
```
Ensuite, exécuter la section 4 du notebook `notebooks/01_exploration.ipynb` pour générer `data/paris_amenities_clean.csv`.

## Lancement
```
python -m streamlit run app.py
```

## Exemples de questions testées
(à compléter avec tes vraies questions et les réponses obtenues, par exemple)
- « Combien y a-t-il de lieux de chaque type à Paris ? »
- « Quel code postal a le plus de pharmacies, et quel est leur taux d'accessibilité ? »
- « Et pour les restaurants ? » (question de suivi)
- « Donne-moi un dashboard des pharmacies »

## Limites connues
- Données saisies par des bénévoles : beaucoup de valeurs manquantes (code postal, accessibilité), couverture inégale.
- Les classements par code postal ignorent les lieux sans code postal.
- Le modèle `llama3.2` est petit : il peut choisir un mauvais outil ou répondre sans interroger les données.
