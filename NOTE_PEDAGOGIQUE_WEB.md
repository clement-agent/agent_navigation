# Note pédagogique - Comprendre ce projet web (backend + frontend)

Public cible: ingénieur data avec bonnes bases Python, debutant en dev web.

## 1) Vue d'ensemble: ce que fait l'application aujourd'hui

Le projet contient deux parties:

- Backend web: FastAPI (Python), dans `app/`
- Frontend web: une page HTML/CSS/JS simple, dans `frontend/index.html`

Aujourd'hui, le backend ne fait pas encore les vrais appels OpenAI / Google Maps / Google Places. Il expose deja un contrat API propre (schemas + route + planner), et le frontend envoie une requete a cette API puis affiche la reponse JSON.

## 2) Ordre d'execution, en partant de main.py

Point de depart quand tu lances:

```bash
uvicorn app.main:app --reload
```

Ce que cela signifie:

- `app.main`: le module Python a charger
- `app`: l'objet ASGI/FastAPI expose par ce module
- `--reload`: redemarre automatiquement le serveur quand tu modifies des fichiers

Ordre logique au demarrage:

1. Python importe `app/main.py`.
2. `FastAPI(...)` cree l'application web.
3. Le middleware CORS est ajoute.
4. Le dossier frontend est monte en statique (`/static`).
5. Le router navigation est inclus sous le prefixe `/api`.
6. Les routes `GET /` (page HTML) et `GET /health` sont disponibles.

Ordre logique quand l'utilisateur ouvre le navigateur:

1. Le navigateur demande `GET /`.
2. FastAPI renvoie `frontend/index.html`.
3. Le navigateur affiche la page.
4. Quand tu soumets le formulaire, le JavaScript fait un `POST /api/navigation/plan`.
5. FastAPI appelle la fonction de route qui declenche le planner.
6. Le planner construit un objet de plan (mock structurel pour le moment).
7. La reponse JSON revient au frontend, qui l'affiche dans le bloc `pre`.

## 3) Lecture guidee de app/main.py

Fichier: `app/main.py`

### 3.1 Imports importants et leur role

- `from fastapi import FastAPI`
  - Cree l'application web principale.

- `from fastapi.middleware.cors import CORSMiddleware`
  - Autorise (ou non) des frontends d'autres origines a appeler ton API.
  - Tres utile quand frontend et backend sont sur des ports/domaines differents.

- `from fastapi.responses import FileResponse`
  - Permet de renvoyer un fichier (ici `index.html`) en reponse HTTP.

- `from fastapi.staticfiles import StaticFiles`
  - Sert des fichiers statiques (CSS, JS, images). Ici le dossier `frontend/` est expose sous `/static`.

- `from app.api.routes.navigation import router as navigation_router`
  - Importe le routeur API defini dans `app/api/routes/navigation.py` et le renomme localement en `navigation_router`.
  - Ce routeur contient les endpoints du domaine navigation.

- `from app.core.config import settings`
  - Charge la configuration centralisee (nom app, prefixe API, cles API eventuelles, etc.).

### 3.2 Lignes structurantes a comprendre

- `app = FastAPI(title=settings.app_name)`
  - Instancie ton application et fixe son titre (visible dans docs OpenAPI/Swagger).

- `app.add_middleware(CORSMiddleware, ...)`
  - Insere une couche transversale dans le pipeline HTTP.
  - Ici, CORS est tres permissif (`*` partout): pratique en dev, a durcir en prod.

- `app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")`
  - Monte un mini-serveur de fichiers statiques a l'URL `/static`.
  - Exemple: un fichier `frontend/logo.png` serait servi sous `/static/logo.png`.

- `app.include_router(navigation_router, prefix=settings.api_prefix)`
  - Branche un ensemble de routes dans l'application.
  - Effet cumulatif des prefixes:
    - prefixe global: `/api`
    - prefixe routeur: `/navigation`
    - route locale: `/plan`
    - URL finale: `/api/navigation/plan`

- `@app.get("/")` + `return FileResponse(INDEX_FILE)`
  - Definissent la page d'entree du site.

- `@app.get("/health")`
  - Endpoint de sante simple, utile pour supervision/monitoring/deploiement.

## 4) Configuration: app/core/config.py

Fichier: `app/core/config.py`

- `@dataclass(frozen=True)` sur `Settings`
  - Regroupe les parametres de configuration de maniere lisible et immutable.

- `os.getenv(...)`
  - Lit les variables d'environnement, en mettant des valeurs par defaut.

- `settings = Settings()`
  - Instance unique reutilisee partout.

Pourquoi c'est utile:

- Evite de hardcoder des cles/secrets dans le code.
- Centralise ce qui change selon environnement (local, staging, prod).

## 5) Schemas Pydantic: app/schemas/navigation.py

Fichier: `app/schemas/navigation.py`

Ce fichier definit le "contrat de donnees" entre frontend et backend.

### 5.1 Types importants

- `POICategory(StrEnum)`
  - Enum des types de points d'interet autorises.
  - Evite les fautes de frappe de strings libres.

- `NavigationRequest`
  - Structure attendue en entree du endpoint `POST /api/navigation/plan`.
  - Champs: prompt, origin, destination, max_extra_minutes, required_poi_categories.

- `ParsedConstraint`
  - Reprend les contraintes extraites (categorie requise ou non).

- `RouteSummary`
  - Resume d'un trajet principal (distance, duree, polyline eventuelle).

- `POICandidate`
  - Donnees d'un POI candidat + cout de detour + score de pertinence.

- `NavigationAnalysis` / `NavigationPlan` / `RoutePlanResponse`
  - Assemblage global de ce que renvoie ton pipeline.

### 5.2 Pourquoi Pydantic est central

- Validation automatique des entrees/sorties.
- Messages d'erreur API explicites si payload invalide.
- Generation automatique de schema OpenAPI (docs `/docs`).

## 6) Interfaces Python: app/services/interfaces.py

Fichier: `app/services/interfaces.py`

Tu as ici des `Protocol` (typing structural) pour decrire les capacites attendues de chaque service:

- `OpenAIService.extract_navigation_intent(...)`
- `GoogleMapsService.calculate_route(...)`
- `GooglePlacesService.search_poi_near_route(...)`
- `NavigationPlanner.build_plan(...)`

Pourquoi c'est utile dans ton projet:

- Tu separes le *quoi* (contrat de methode) du *comment* (implementation concrete).
- Tu peux brancher une implementation reelle ou un mock sans changer le reste.
- Tu facilites les tests unitaires (injection de doubles de test).

## 7) Orchestration metier: app/services/planner.py

Fichier: `app/services/planner.py`

`SimpleNavigationPlanner` est l'orchestrateur actuel.

- Constructeur: accepte des services optionnels (`openai_service`, `maps_service`, `places_service`).
- `build_plan(...)`:
  - construit une `NavigationAnalysis` depuis la requete
  - transforme les categories en `ParsedConstraint`
  - retourne un `NavigationPlan` avec des notes (scaffold)

A terme, c'est ici que tu enchaines les 6 etapes metier:

1. analyse de la demande (OpenAI)
2. extraction des contraintes
3. calcul route principale (Google Maps)
4. recherche POI proches trajectoire (Google Places)
5. estimation detours
6. selection des meilleures options

## 8) Couche API: app/api/routes/navigation.py

Fichier: `app/api/routes/navigation.py`

### 8.1 Imports utiles

- `APIRouter`
  - Permet de modulariser les endpoints par domaine fonctionnel.

- `Depends`
  - Mecanisme d'injection de dependances FastAPI.

### 8.2 Ligne cle: APIRouter(prefix="/navigation", tags=["navigation"])

- `prefix`
  - Prefixe d'URL commun a toutes les routes du router.
  - Ici, toutes les routes commencent par `/navigation`.

- `tags`
  - Tag de documentation OpenAPI/Swagger.
  - Sert a grouper visuellement les endpoints dans `/docs`.

Tu parlais de "suffix" et "label":

- Dans ce code, il n'y a pas de parametres `suffix` ni `label`.
- Les equivalents conceptuels ici sont:
  - `prefix` (partie commune d'URL)
  - `tags` (etiquettes de documentation API)

### 8.3 Endpoint principal

- `@router.post("/plan", response_model=RoutePlanResponse)`
  - Route HTTP POST sous `/plan`.
  - `response_model` force/valide le format de sortie.

- `planner: SimpleNavigationPlanner = Depends(get_planner)`
  - FastAPI cree/fournit le planner automatiquement.

- `plan = await planner.build_plan(request)`
  - Appel metier asynchrone.

## 9) Frontend: frontend/index.html (concepts de base)

Fichier: `frontend/index.html`

Le frontend contient 3 couches dans le meme fichier:

- HTML: structure de la page
- CSS: style/affichage
- JS: comportement (appel API)

### 9.1 Balises HTML principales

- `body`
  - Surface visible de la page dans le navigateur.

- `main.shell`
  - Conteneur global centré, qui limite la largeur utile pour une meilleure lisibilite.

- `section.hero`
  - Bloc d'introduction en haut de page (titre + sous-texte). En design web, "hero" = zone d'accroche principale.

- `section.grid`
  - Disposition en grille des deux colonnes (formulaire a gauche, resultat a droite).

- `article.card`
  - Carte visuelle reutilisable pour encadrer un contenu.

- `form#planner-form`
  - Formulaire qui collecte les donnees utilisateur.

- `textarea`, `input`, `select`
  - Widgets de saisie.

- `pre#output`
  - Zone d'affichage du JSON de reponse en conservant les retours a la ligne.

### 9.2 CSS: role des classes/selecteurs

- `:root`
  - Variables CSS globales (`--bg`, `--accent`, etc.) pour centraliser le theme.

- `* { box-sizing: border-box; }`
  - Regle de layout qui rend les tailles plus predictibles.

- `body`
  - Definit police, couleurs globales, fond et hauteur min.

- `.shell`
  - Largeur max + centrage + padding general de la page.

- `.hero`
  - Espacement interne de la zone d'introduction.

- `h1`, `.subtitle`
  - Typographie du titre et texte descriptif.

- `.grid`
  - Grille responsive en 2 colonnes sur ecran large.

- `.card`
  - Bloc visuel (fond, bordure, rayon, ombre) pour segmenter le contenu.

- `label`
  - Mise en forme des libelles de champs.

- `input, textarea, select, button`
  - Harmonise l'apparence des controles de formulaire.

- `textarea`
  - Hauteur mini et redimensionnement vertical.

- `button` / `button:hover`
  - Style du bouton d'action + effet au survol.

- `pre`
  - Style de la zone JSON (fond sombre, police lisible, scroll).

- `.hint`
  - Texte d'aide secondaire.

- `@media (max-width: 900px)`
  - Regle responsive: passe la grille en 1 colonne sur mobile/tablette.

### 9.3 JavaScript: comment le frontend parle au backend

Sequence dans le script:

1. Recuperation des elements DOM (`form`, `output`).
2. Ecoute de l'evenement submit.
3. `event.preventDefault()` pour empecher le rechargement de page.
4. Construction du `payload` JSON a partir des champs.
5. `fetch("/api/navigation/plan", { method: "POST", ... })`.
6. Affichage de la reponse JSON dans `pre#output`.
7. Gestion simple d'erreur en `catch`.

Point important: URL relative `"/api/navigation/plan"`

- Le navigateur envoie vers le meme host/port que la page en cours.
- Comme FastAPI sert la page ET l'API, pas besoin de config front-back separee pour ce prototype.

## 10) Comment les pieces se connectent concretement

Flux complet:

1. Navigateur charge `GET /` -> backend renvoie HTML.
2. Utilisateur remplit le formulaire et clique.
3. JS frontend envoie `POST /api/navigation/plan`.
4. FastAPI matche la route via `include_router` + `prefix`.
5. FastAPI valide le JSON entrant avec `NavigationRequest`.
6. Route appelle `SimpleNavigationPlanner.build_plan`.
7. Le planner construit `NavigationPlan`.
8. FastAPI valide la sortie via `RoutePlanResponse`.
9. JSON retourne au navigateur, qui l'affiche.

## 11) Pourquoi cette architecture est evolutive (vers React/Next)

Tu peux changer le frontend sans casser le backend si tu gardes le contrat API.

- Contrat entrant: `NavigationRequest`
- Contrat sortant: `RoutePlanResponse`

Donc React/Next devra juste appeler les memes endpoints JSON, avec le meme schema.

## 12) Etapes suivantes conseillees (apprentissage progressif)

1. Ajouter une implementation concrete `OpenAIService`.
2. Ajouter une implementation concrete `GoogleMapsService`.
3. Ajouter une implementation concrete `GooglePlacesService`.
4. Completer `SimpleNavigationPlanner` avec la logique complete des 6 etapes.
5. Ecrire 2-3 tests API de bout en bout sur `POST /api/navigation/plan`.

---

Si tu veux, je peux ensuite te faire une deuxieme note courte "version terrain" avec seulement:

- les 10 lignes vitales a retenir,
- un schema mental backend/frontend,
- et un mini lexique web (route, middleware, CORS, statique, responsive, DOM, fetch).
