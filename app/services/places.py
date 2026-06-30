"""Adaptateur de recherche de POI base sur l'API Overpass (OpenStreetMap).

Gratuite et sans cle. On interroge les noeuds OSM d'une categorie donnee dans
un rayon autour d'un point (``around:<rayon>,<lat>,<lon>``).

Pour brancher Google Places en V1, creer une autre classe respectant le
protocole :class:`app.services.interfaces.PlacesService`.
"""

from __future__ import annotations

import httpx

from app.schemas.navigation import POI, GeoPoint, POICategory
from app.services.errors import PlacesError

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# Categorie canonique -> tag OSM (cle, valeur).
CATEGORY_TO_OSM_TAG: dict[POICategory, tuple[str, str]] = {
    POICategory.GAS_STATION: ("amenity", "fuel"),
    POICategory.RESTAURANT: ("amenity", "restaurant"),
    POICategory.CAFE: ("amenity", "cafe"),
    POICategory.HOTEL: ("tourism", "hotel"),
    POICategory.PARKING: ("amenity", "parking"),
}


class OverpassPlacesService:
    """Implementation de ``PlacesService`` via Overpass."""

    def __init__(self, client: httpx.AsyncClient, base_url: str = OVERPASS_URL) -> None:
        self._client = client
        self._base_url = base_url

    def _build_query(
        self, category: POICategory, center: GeoPoint, radius_m: int, limit: int
    ) -> str:
        key, value = CATEGORY_TO_OSM_TAG[category]
        return (
            "[out:json][timeout:25];"
            f"(node(around:{radius_m},{center.lat},{center.lon})[{key}={value}];"
            f"way(around:{radius_m},{center.lat},{center.lon})[{key}={value}];);"
            f"out center {limit};"
        )

    async def search(
        self,
        category: POICategory,
        center: GeoPoint,
        radius_m: int = 3000,
        limit: int = 20,
    ) -> list[POI]:
        query = self._build_query(category, center, radius_m, limit)
        try:
            response = await self._client.post(self._base_url, data={"data": query})
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError as exc:  # pragma: no cover - branche reseau
            raise PlacesError(f"Erreur reseau lors de la recherche de POI: {exc}") from exc

        results: list[POI] = []
        for element in data.get("elements", []):
            lat = element.get("lat")
            lon = element.get("lon")
            if lat is None or lon is None:
                center_node = element.get("center", {})
                lat = center_node.get("lat")
                lon = center_node.get("lon")
            if lat is None or lon is None:
                continue
            name = element.get("tags", {}).get("name", "(sans nom)")
            results.append(
                POI(
                    name=name,
                    category=category,
                    location=GeoPoint(lat=lat, lon=lon),
                )
            )
        return results
