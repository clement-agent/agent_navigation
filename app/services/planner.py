"""Orchestrateur metier : construit un plan d'itineraire avec arrets.

Pipeline de l'outil ``plan`` (les 6 etapes du cahier des charges) :

1. Geocoder origine et destination.
2. Calculer l'itineraire de base (origine -> destination).
3. Pour chaque categorie demandee, chercher des POI proches du trajet
   (echantillonnage de la route + recherche autour de ces points).
4. Evaluer le detour induit par chaque candidat (origine -> POI -> destination).
5. Selectionner le meilleur POI par categorie (detour minimal, dans le budget).
6. Recomposer un itineraire passant par les arrets selectionnes et renvoyer
   les deux geometries (base + detour) pour affichage carte.

Le planner ne depend que des *protocoles* de services : il est donc agnostique
du fournisseur (OSM aujourd'hui, Google demain).
"""

from __future__ import annotations

from app.core.geo import (
    min_distance_to_polyline_km,
    nearest_point_index,
    sample_points,
)
from app.schemas.navigation import (
    GeocodeResult,
    POI,
    POICandidate,
    POICategory,
    PlanResult,
    RouteGeometry,
)
from app.services.interfaces import GeocodingService, PlacesService, RoutingService


class NavigationPlanner:
    """Construit un :class:`PlanResult` a partir de libelles textuels."""

    def __init__(
        self,
        geocoding: GeocodingService,
        routing: RoutingService,
        places: PlacesService,
        *,
        sample_fractions: tuple[float, ...] = (0.2, 0.4, 0.6, 0.8),
        search_radius_m: int = 3000,
        max_candidates_per_category: int = 4,
    ) -> None:
        self._geocoding = geocoding
        self._routing = routing
        self._places = places
        self._sample_fractions = sample_fractions
        self._search_radius_m = search_radius_m
        self._max_candidates = max_candidates_per_category

    async def plan(
        self,
        origin_query: str,
        destination_query: str,
        categories: list[POICategory],
        max_detour_minutes: float,
    ) -> PlanResult:
        origin = await self._geocoding.geocode(origin_query)
        destination = await self._geocoding.geocode(destination_query)

        base_route = await self._routing.route([origin.location, destination.location])

        all_candidates: list[POICandidate] = []
        selected: list[POICandidate] = []
        for category in categories:
            candidates = await self._candidates_for_category(
                category, base_route, origin, destination
            )
            all_candidates.extend(candidates)
            affordable = [c for c in candidates if c.detour_minutes <= max_detour_minutes]
            if affordable:
                selected.append(min(affordable, key=lambda c: c.detour_minutes))

        detour_route: RouteGeometry | None = None
        total_detour = 0.0
        if selected:
            ordered = self._order_along_route(selected, base_route)
            waypoints = (
                [origin.location]
                + [c.poi.location for c in ordered]
                + [destination.location]
            )
            detour_route = await self._routing.route(waypoints)
            total_detour = max(
                0.0, detour_route.duration_minutes - base_route.duration_minutes
            )
            selected = ordered

        return PlanResult(
            origin=origin,
            destination=destination,
            base_route=base_route,
            detour_route=detour_route,
            selected=selected,
            candidates=all_candidates,
            max_detour_minutes=max_detour_minutes,
            total_detour_minutes=total_detour,
            within_budget=total_detour <= max_detour_minutes,
        )

    async def _candidates_for_category(
        self,
        category: POICategory,
        base_route: RouteGeometry,
        origin: GeocodeResult,
        destination: GeocodeResult,
    ) -> list[POICandidate]:
        """Trouve, filtre puis evalue les POI d'une categorie."""

        raw_pois = await self._collect_pois(category, base_route)
        # On garde les POI les plus proches de la route (moins de detour probable),
        # afin de limiter le nombre d'appels de routage couteux.
        raw_pois.sort(
            key=lambda poi: min_distance_to_polyline_km(poi.location, base_route.points)
        )
        nearest = raw_pois[: self._max_candidates]

        candidates: list[POICandidate] = []
        for poi in nearest:
            detour_route = await self._routing.route(
                [origin.location, poi.location, destination.location]
            )
            candidates.append(
                POICandidate(
                    poi=poi,
                    detour_minutes=max(
                        0.0, detour_route.duration_minutes - base_route.duration_minutes
                    ),
                    detour_km=max(
                        0.0, detour_route.distance_km - base_route.distance_km
                    ),
                )
            )
        candidates.sort(key=lambda c: c.detour_minutes)
        return candidates

    async def _collect_pois(
        self, category: POICategory, base_route: RouteGeometry
    ) -> list[POI]:
        """Recherche des POI autour de plusieurs points de la route, dedupliques."""

        anchors = sample_points(base_route.points, self._sample_fractions)
        seen: set[tuple[str, int, int]] = set()
        collected: list[POI] = []
        for anchor in anchors:
            found = await self._places.search(
                category, anchor, radius_m=self._search_radius_m
            )
            for poi in found:
                key = (
                    poi.name,
                    round(poi.location.lat * 1000),
                    round(poi.location.lon * 1000),
                )
                if key not in seen:
                    seen.add(key)
                    collected.append(poi)
        return collected

    @staticmethod
    def _order_along_route(
        candidates: list[POICandidate], base_route: RouteGeometry
    ) -> list[POICandidate]:
        """Ordonne les arrets selon leur progression le long de la route de base."""

        return sorted(
            candidates,
            key=lambda c: nearest_point_index(c.poi.location, base_route.points),
        )
