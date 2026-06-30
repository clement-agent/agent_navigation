# Changelog

Toutes les évolutions notables de ce projet sont documentées ici.

Le format s'inspire de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/)
et le projet suit le [versioning sémantique](https://semver.org/lang/fr/).

## [0.1.1] - 2026-06-30

### Corrigé — fiabilité de la recherche de POI (Overpass)

Validation de bout en bout contre les APIs réelles ; trois problèmes corrigés :

- **HTTP 406** : Overpass exige un en-tête `User-Agent` → ajouté.
- **HTTP 504** : la sous-requête `way(...)` faisait expirer le serveur public
  → on n'interroge plus que les **nœuds** (plus léger, suffisant en V0).
- **HTTP 429** : 8 appels Overpass par plan saturaient le quota → désormais
  **un seul appel par catégorie** (requête « union » couvrant tous les points
  du trajet) + **retry avec backoff** sur 429/504.

### Modifié

- `PlacesService.search` prend désormais une **liste de centres**
  (`centers: list[GeoPoint]`) au lieu d'un seul, pour regrouper la recherche en
  un appel. Contrat interne uniquement (aucun impact sur l'API HTTP publique).

## [0.1.0] - 2026-06-30

### Ajouté — V0 pré-MVP

- **Dispatch par regex** (sans LLM) : la question est routée vers un outil
  (`plan`, `route`, `places`, `geocode`) avec extraction des paramètres.
- **Outil `plan`** : pipeline complet en 6 étapes (géocodage → itinéraire de base
  → recherche de POI proches → évaluation du détour → sélection du meilleur POI
  par catégorie dans le budget → itinéraire de détour recomposé).
- **Adaptateurs APIs ouvertes** (gratuites, sans clé) :
  - géocodage via **Nominatim** ;
  - itinéraires via **OSRM** (serveur public) ;
  - points d'intérêt via **Overpass**.
- **API FastAPI** : `POST /api/navigation/ask`, `GET /health`, page d'accueil.
  Gestion d'erreurs métier mappée en HTTP 400 (question invalide) / 502 (API tierce).
- **Frontend** : carte **Leaflet** (tuiles OSM) affichant l'itinéraire direct
  et l'itinéraire avec détour, encart de question, exemples cliquables.
- **Interfaces `Protocol`** provider-agnostic préparant la V1 (LLM + Google).
- **Tests TDD** : suite `pytest` (≈ 99 % de couverture), seuil imposé à 80 %.
- **Docker** : `Dockerfile` + `docker-compose.yml` + `.dockerignore`.
- **Documentation** : README, notes d'architecture (ADR) dans `notes/`.

### Notes

- Aucune clé API requise pour faire tourner la V0.
- Les variables d'environnement Google/OpenAI sont déjà prévues mais inutilisées.

## [Unreleased] — pistes V1

- Remplacement du dispatch regex par un LLM (OpenAI) produisant la même `Command`.
- Adaptateurs Google Maps / Google Places (optionnels, derrière les mêmes `Protocol`).
