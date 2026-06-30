"""Pydantic schemas du domaine navigation (V0 pre-MVP).

Ce module definit le *contrat de donnees* echange entre le frontend et le
backend, ainsi que les structures internes manipulees par les services.

Choix de conception
--------------------
- Les coordonnees sont toujours portees par :class:`GeoPoint` (lat/lon) pour
  eviter les confusions d'ordre (OSRM utilise lon,lat, Leaflet utilise lat,lon).
- Les modeles de resultat (``*Result``) sont stables et provider-agnostic :
  ils ne dependent ni de Nominatim, ni d'OSRM, ni d'Overpass. Brancher Google
  Maps en V1 ne changera donc pas ce contrat.
"""

from enum import StrEnum

from pydantic import BaseModel, Field


class POICategory(StrEnum):
    """Categories de points d'interet supportees en V0."""

    GAS_STATION = "gas_station"
    RESTAURANT = "restaurant"
    CAFE = "cafe"
    HOTEL = "hotel"
    PARKING = "parking"


class ToolName(StrEnum):
    """Noms des outils adressables via la question utilisateur (regex V0)."""

    GEOCODE = "geocode"
    ROUTE = "route"
    PLACES = "places"
    PLAN = "plan"


class GeoPoint(BaseModel):
    """Un point geographique (latitude / longitude en degres WGS84)."""

    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)


class RouteGeometry(BaseModel):
    """Geometrie + cout d'un itineraire calcule.

    ``points`` est la polyligne (suite de :class:`GeoPoint`) directement
    consommable par Leaflet pour tracer la route sur la carte.
    """

    points: list[GeoPoint] = Field(default_factory=list)
    distance_km: float = Field(..., ge=0)
    duration_minutes: float = Field(..., ge=0)


class POI(BaseModel):
    """Un point d'interet localise."""

    name: str
    category: POICategory
    location: GeoPoint


class POICandidate(BaseModel):
    """Un POI evalue : on connait le surcout (detour) qu'il induit."""

    poi: POI
    detour_minutes: float = Field(..., ge=0)
    detour_km: float = Field(..., ge=0)


# --- Resultats par outil ----------------------------------------------------


class GeocodeResult(BaseModel):
    """Resultat de l'outil ``geocode``."""

    query: str
    location: GeoPoint
    label: str


class RouteResult(BaseModel):
    """Resultat de l'outil ``route``."""

    origin: GeocodeResult
    destination: GeocodeResult
    route: RouteGeometry


class PlacesResult(BaseModel):
    """Resultat de l'outil ``places``."""

    category: POICategory
    near: GeocodeResult
    items: list[POI] = Field(default_factory=list)


class PlanResult(BaseModel):
    """Resultat de l'outil ``plan`` (le coeur du pre-MVP).

    Contient les deux geometries a afficher sur la carte :
    - ``base_route`` : itineraire direct origine -> destination ;
    - ``detour_route`` : itineraire passant par les arrets selectionnes.
    """

    origin: GeocodeResult
    destination: GeocodeResult
    base_route: RouteGeometry
    detour_route: RouteGeometry | None = None
    selected: list[POICandidate] = Field(default_factory=list)
    candidates: list[POICandidate] = Field(default_factory=list)
    max_detour_minutes: float = Field(..., ge=0)
    total_detour_minutes: float = Field(default=0.0, ge=0)
    within_budget: bool = True


# --- Contrat API ------------------------------------------------------------


class Command(BaseModel):
    """Commande extraite d'une question par le parseur regex."""

    tool: ToolName
    params: dict


class AskRequest(BaseModel):
    """Corps de la requete ``POST /api/ask``."""

    question: str = Field(..., min_length=1, description="Question en langage (semi) naturel")


class AskResponse(BaseModel):
    """Reponse unifiee de ``POST /api/ask``.

    Un seul des champs resultat est renseigne, selon l'outil detecte.
    """

    tool: ToolName
    parameters: dict
    geocode: GeocodeResult | None = None
    route: RouteResult | None = None
    places: PlacesResult | None = None
    plan: PlanResult | None = None
    message: str | None = None
