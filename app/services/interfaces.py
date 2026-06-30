"""Interfaces (contrats) des services, provider-agnostic.

Chaque protocole decrit *ce que* fait un service, jamais *comment*. Cela permet
de brancher en V1 des implementations Google Maps / Google Places sans toucher
au planner ni a l'API, tant que ces contrats sont respectes.
"""

from typing import Protocol

from app.schemas.navigation import (
    GeocodeResult,
    GeoPoint,
    POI,
    POICategory,
    RouteGeometry,
)


class GeocodingService(Protocol):
    """Transforme un libelle ("Paris") en coordonnees."""

    async def geocode(self, query: str) -> GeocodeResult: ...


class RoutingService(Protocol):
    """Calcule un itineraire passant par une liste ordonnee de points."""

    async def route(self, points: list[GeoPoint]) -> RouteGeometry: ...


class PlacesService(Protocol):
    """Recherche des POI d'une categorie autour d'un ou plusieurs points.

    Accepter plusieurs centres permet de couvrir tout un trajet en un seul
    appel reseau (au lieu d'un appel par point), ce qui limite la charge sur
    les serveurs publics.
    """

    async def search(
        self,
        category: POICategory,
        centers: list[GeoPoint],
        radius_m: int = 3000,
        limit: int = 40,
    ) -> list[POI]: ...
