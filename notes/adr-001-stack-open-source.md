# ADR 001 — Stack open-source (OpenStreetMap) plutôt que Google en V0

Statut : accepté — 2026-06-30

## Contexte

Le cahier des charges V0 impose une **API gratuite** et autorise une alternative
à Google Maps si nécessaire. Google Maps/Directions/Places exigent un compte de
facturation et une clé API même pour le quota gratuit, ce qui :

- ajoute une friction de configuration pour démarrer le projet ;
- complique la conteneurisation et les tests (secrets à injecter) ;
- n'est pas indispensable pour valider la logique métier du pré-MVP.

## Décision

Utiliser l'écosystème **OpenStreetMap**, sans clé API :

| Besoin        | Service            | Endpoint                                   |
| ------------- | ------------------ | ------------------------------------------ |
| Géocodage     | Nominatim          | `nominatim.openstreetmap.org/search`       |
| Itinéraires   | OSRM (démo public) | `router.project-osrm.org/route/v1/driving` |
| POI           | Overpass           | `overpass-api.de/api/interpreter`          |
| Carte (front) | Leaflet + tuiles OSM | `tile.openstreetmap.org`                 |

## Conséquences

Positives :

- Démarrage immédiat (`docker compose up`), aucune clé requise.
- Tests déterministes : les appels HTTP sont mockés (respx), pas de secret.
- Découplage : chaque service est derrière un `Protocol`
  (`GeocodingService`, `RoutingService`, `PlacesService`).

Limites (assumées en V0) :

- Les serveurs publics (OSRM démo, Overpass) ont des limites d'usage et ne sont
  pas garantis pour la production.
- La pertinence/couverture des POI dépend de la donnée OSM.

## Évolution V1

Passer à Google n'impacte que la couche adaptateur : il suffit d'écrire des
classes respectant les mêmes `Protocol` et de les brancher dans
`app/api/deps.py`. Le planner, le dispatcher et l'API restent inchangés.
