"""Adaptateur de recherche de POI base sur l'API Overpass (OpenStreetMap).

Gratuite et sans cle. On interroge les noeuds OSM d'une categorie donnee dans
un rayon autour d'un ou plusieurs points.

Choix de conception pour la fiabilite (V0, serveur public Overpass) :
- **un seul appel par categorie** : tous les points du trajet sont regroupes
  dans une requete "union", ce qui evite de multiplier les requetes (et donc
  les erreurs 429 Too Many Requests) ;
- **noeuds uniquement** (pas de ``way``) : bien plus leger, evite les 504 ;
- **retry avec backoff** sur 429/504 (surcharge transitoire du serveur public).

Pour brancher Google Places en V1, creer une autre classe respectant le
protocole :class:`app.services.interfaces.PlacesService`.
"""

from __future__ import annotations

import asyncio

import httpx

from app.schemas.navigation import POI, GeoPoint, POICategory
from app.services.errors import PlacesError

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
DEFAULT_USER_AGENT = "ai-navigation-saas/0.1 (pre-mvp)"
_RETRYABLE_STATUS = {429, 504}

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

    def __init__(
        self,
        client: httpx.AsyncClient,
        base_url: str = OVERPASS_URL,
        user_agent: str = DEFAULT_USER_AGENT,
        max_attempts: int = 3,
        backoff_seconds: float = 1.0,
    ) -> None:
        self._client = client
        self._base_url = base_url
        self._user_agent = user_agent
        self._max_attempts = max_attempts
        self._backoff = backoff_seconds

    def _build_query(
        self, category: POICategory, centers: list[GeoPoint], radius_m: int, limit: int
    ) -> str:
        key, value = CATEGORY_TO_OSM_TAG[category]
        # Union de plusieurs "around" -> un seul appel couvre tout le trajet.
        clauses = "".join(
            f"node(around:{radius_m},{center.lat},{center.lon})[{key}={value}];"
            for center in centers
        )
        return f"[out:json][timeout:25];({clauses});out {limit};"

    async def _post_with_retry(self, query: str) -> dict:
        for attempt in range(self._max_attempts):
            try:
                response = await self._client.post(
                    self._base_url,
                    data={"data": query},
                    headers={"User-Agent": self._user_agent},
                )
            except httpx.HTTPError as exc:  # pragma: no cover - branche reseau
                raise PlacesError(
                    f"Erreur reseau lors de la recherche de POI: {exc}"
                ) from exc

            retryable = response.status_code in _RETRYABLE_STATUS
            if retryable and attempt < self._max_attempts - 1:
                await asyncio.sleep(self._backoff * (attempt + 1))
                continue
            if retryable:
                raise PlacesError(
                    f"Serveur Overpass surcharge (HTTP {response.status_code}) "
                    "apres plusieurs tentatives. Reessayez dans un instant."
                )

            response.raise_for_status()
            return response.json()

        raise PlacesError("Recherche de POI impossible.")  # pragma: no cover

    async def search(
        self,
        category: POICategory,
        centers: list[GeoPoint],
        radius_m: int = 3000,
        limit: int = 40,
    ) -> list[POI]:
        if not centers:
            return []

        query = self._build_query(category, centers, radius_m, limit)
        data = await self._post_with_retry(query)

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
