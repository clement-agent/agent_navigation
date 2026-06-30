"""Faux services en memoire pour les tests (aucun appel reseau).

Ils respectent les protocoles de ``app.services.interfaces`` et permettent de
tester le planner, le dispatcher et l'API de bout en bout sans toucher au
reseau, donc de maniere rapide et deterministe.
"""

from __future__ import annotations

from app.schemas.navigation import (
    GeocodeResult,
    GeoPoint,
    POI,
    POICategory,
    RouteGeometry,
)


class FakeGeocodingService:
    """Geocode depuis un dictionnaire ``label -> GeoPoint``."""

    def __init__(self, table: dict[str, GeoPoint]) -> None:
        self._table = table
        self.calls: list[str] = []

    async def geocode(self, query: str) -> GeocodeResult:
        self.calls.append(query)
        point = self._table[query.lower()]
        return GeocodeResult(query=query, location=point, label=f"{query} (fake)")


class FakeRoutingService:
    """Calcule un cout deterministe a partir de la distance haversine.

    Le detour est simule : passer par des points intermediaires augmente la
    distance totale, donc la duree, ce qui rend les tests de selection realistes.
    """

    def __init__(self, speed_kmh: float = 60.0) -> None:
        self._speed = speed_kmh
        self.calls: list[list[GeoPoint]] = []

    async def route(self, points: list[GeoPoint]) -> RouteGeometry:
        from app.core.geo import haversine_km

        self.calls.append(points)
        distance = sum(
            haversine_km(points[i], points[i + 1]) for i in range(len(points) - 1)
        )
        duration = distance / self._speed * 60.0
        return RouteGeometry(
            points=list(points), distance_km=distance, duration_minutes=duration
        )


class FakePlacesService:
    """Renvoie des POI predefinis par categorie, ignore la geolocalisation."""

    def __init__(self, table: dict[POICategory, list[POI]]) -> None:
        self._table = table
        self.calls: list[tuple[POICategory, list[GeoPoint]]] = []

    async def search(
        self,
        category: POICategory,
        centers: list[GeoPoint],
        radius_m: int = 3000,
        limit: int = 40,
    ) -> list[POI]:
        self.calls.append((category, centers))
        return list(self._table.get(category, []))
