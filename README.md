# AI Navigation SaaS — V0 (pré-MVP)

Navigation assistée par IA. **V0** : on calcule un itinéraire et on propose des
arrêts (POI) qui minimisent le détour, le tout affiché sur une carte.

> En V0, **aucun LLM** : la question est routée vers un outil par de simples
> règles regex côté backend. La question doit donc contenir explicitement le
> **nom de l'outil** et ses **paramètres**. Le LLM viendra en V1 et produira la
> même commande interne, sans rien changer au reste du système.

## Stack (100 % gratuit, sans clé API)

| Besoin               | Service utilisé (V0)              | Équivalent V1 envisagé |
| -------------------- | --------------------------------- | ---------------------- |
| Géocodage            | Nominatim (OpenStreetMap)         | Google Geocoding       |
| Itinéraires          | OSRM (serveur public de démo)     | Google Directions      |
| Points d'intérêt     | Overpass API (OpenStreetMap)      | Google Places          |
| Carte (frontend)     | Leaflet + tuiles OSM              | idem / Google Maps JS  |
| Compréhension langage| Regex Python                      | OpenAI                 |

Le choix d'OpenStreetMap plutôt que Google est expliqué dans
[notes/adr-001-stack-open-source.md](notes/adr-001-stack-open-source.md).

## Démarrage rapide

### Option A — Docker (recommandé)

```bash
docker compose up --build
# puis ouvrir http://localhost:8000
```

### Option B — Local (venv)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
# puis ouvrir http://127.0.0.1:8000
```

## Utilisation (grammaire des commandes)

On tape la commande dans l'encart, par exemple :

```
plan from Paris to Lyon stops gas_station, restaurant detour 20
```

Outils disponibles :

| Outil     | Syntaxe                                                        | Effet                                            |
| --------- | ------------------------------------------------------------- | ------------------------------------------------ |
| `plan`    | `plan from <O> to <D> stops <c1,c2> detour <min>`             | Itinéraire + meilleurs arrêts (carte base/détour)|
| `route`   | `route from <O> to <D>`                                       | Itinéraire seul                                  |
| `places`  | `places <catégorie> near <lieu>`                              | POI autour d'un lieu                             |
| `geocode` | `geocode <lieu>`                                              | Coordonnées d'un lieu                            |

`stops` et `detour` sont optionnels (`detour` par défaut : 20 min).
Catégories : `gas_station`, `restaurant`, `cafe`, `hotel`, `parking`
(synonymes FR acceptés : essence, resto, café, hôtel…).

## Comment ça marche (pipeline `plan`)

1. **Analyse** de la question → outil + paramètres (regex).
2. **Extraction** des contraintes (origine, destination, catégories, budget détour).
3. **Itinéraire principal** origine → destination (OSRM).
4. **Recherche de POI** proches du trajet (échantillonnage de la route + Overpass).
5. **Évaluation du détour** de chaque candidat (origine → POI → destination).
6. **Meilleures options** : meilleur POI par catégorie dans le budget, puis
   itinéraire de détour recomposé et renvoyé pour affichage.

## Architecture

```
app/
  main.py                  Point d'entrée FastAPI (lifespan client HTTP, handlers d'erreurs)
  core/
    config.py              Configuration (variables d'environnement)
    geo.py                 Utilitaires géométriques purs (haversine, échantillonnage)
  schemas/navigation.py    Modèles Pydantic = contrat de données stable
  services/
    interfaces.py          Protocols provider-agnostic (clé de l'évolutivité V1)
    command_parser.py      Dispatch regex question -> Command (remplacé par LLM en V1)
    geocoding.py           Adaptateur Nominatim
    routing.py             Adaptateur OSRM
    places.py              Adaptateur Overpass
    planner.py             Orchestration des 6 étapes + logique de détour
    dispatcher.py          Aiguillage outil -> réponse unifiée
    errors.py              Exceptions métier (mappées en 400/502)
  api/
    deps.py                Injection de dépendances FastAPI
    routes/navigation.py   POST /api/navigation/ask
frontend/                  UI compilée (build de `web/`), servie en statique
web/                       Source du frontend premium (React + Vite + Tailwind + Leaflet)
tests/                     Suite TDD (pytest, couverture ≥ 80 %)
notes/                     Décisions d'architecture (ADR)
```

## Frontend (React + Tailwind + Leaflet)

Le frontend est une application **React 18 + Vite + Tailwind CSS + React-Leaflet**
au design premium (fond aurora animé, glassmorphism, animations Framer Motion,
carte sombre CARTO). Le code source vit dans [web/](web), et le **build** est
généré dans [frontend/](frontend), servi tel quel par FastAPI — aucune étape
Node n'est nécessaire pour lancer la démo.

Intégration sans toucher au backend : Vite est configuré avec `base: '/static/'`
et `build.outDir: '../frontend'`. Ainsi `frontend/index.html` est servi sur `/`
et ses assets sur `/static/...` (mount statique existant).

### Développer le frontend

```bash
cd web
npm install
npm run dev        # serveur Vite (proxy /api -> http://127.0.0.1:8000)
```

Lancer l'API en parallèle (`uvicorn app.main:app --reload`) pour que le proxy
`/api` réponde.

### Recompiler le frontend (après modification)

```bash
cd web
npm run build      # régénère frontend/index.html + frontend/assets/
```

## Tests & couverture

```bash
pip install -r requirements-dev.txt
pytest            # exécute la suite + impose une couverture ≥ 80 %
```

La couverture minimale (80 %) est imposée par `--cov-fail-under=80`
(voir [pyproject.toml](pyproject.toml)). Couverture actuelle : ~99 %.

## Préparation de la V1 (transparence du changement)

L'évolutivité repose sur les `Protocol` de `app/services/interfaces.py` :

- **Ajouter un LLM** : remplacer `parse_command` par un appel OpenAI qui produit
  la même `Command`. `ToolDispatcher` et le reste ne changent pas.
- **Passer à Google Maps/Places** : écrire de nouvelles classes respectant
  `GeocodingService` / `RoutingService` / `PlacesService`, puis les brancher
  dans `app/api/deps.py`. Aucun autre fichier à toucher.

Les variables d'environnement pour ces clés sont déjà prévues
(`OPENAI_API_KEY`, `GOOGLE_MAPS_API_KEY`, `GOOGLE_PLACES_API_KEY`).

## Versioning

[Versioning sémantique](https://semver.org/lang/fr/). Historique dans
[CHANGELOG.md](CHANGELOG.md). Version courante : voir [VERSION](VERSION).

## Note pédagogique

Pour comprendre le web pas à pas (depuis `main.py`), voir
[NOTE_PEDAGOGIQUE_WEB.md](NOTE_PEDAGOGIQUE_WEB.md).
