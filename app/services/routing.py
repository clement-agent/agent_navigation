"""Adaptateur de calcul d'itineraire base sur OSRM (serveur public de demo).

Gratuit et sans cle (``router.project-osrm.org``). On demande la geometrie
complete au format GeoJSON pour pouvoir tracer la route sur Leaflet.

Attention : OSRM attend les coordonnees au format ``lon,lat`` (et non lat,lon).
Cette inversion est confinee ici ; le reste du code manipule des
:class:`GeoPoint` non ambigus.

Pour brancher Google Directions en V1, creer une autre classe respectant le
protocole :class:`app.services.interfaces.RoutingService`.
"""

from __future__ import annotations

import httpx

from app.schemas.navigation import GeoPoint, RouteGeometry
from app.services.errors import RoutingError

OSRM_BASE_URL = "https://router.project-osrm.org/route/v1/driving/"


class OSRMRoutingService:
    """Implementation de ``RoutingService`` via OSRM."""

    def __init__(self, client: httpx.AsyncClient, base_url: str = OSRM_BASE_URL) -> None:
        self._client = client
        self._base_url = base_url

    async def route(self, points: list[GeoPoint]) -> RouteGeometry:
        if len(points) < 2:
            raise RoutingError("Au moins deux points sont requis pour un itineraire.")

        coordinates = ";".join(f"{p.lon},{p.lat}" for p in points)
        url = f"{self._base_url}{coordinates}"
        try:
            response = await self._client.get(
                url,
                params={"overview": "full", "geometries": "geojson"},
            )
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError as exc:  # pragma: no cover - branche reseau
            raise RoutingError(f"Erreur reseau lors du calcul d'itineraire: {exc}") from exc

        routes = data.get("routes") or []
        if not routes:
            raise RoutingError("Aucun itineraire trouve par OSRM.")

        best = routes[0]
        geometry = [
            GeoPoint(lat=coord[1], lon=coord[0])
            for coord in best["geometry"]["coordinates"]
        ]
        return RouteGeometry(
            points=geometry,
            distance_km=best["distance"] / 1000.0,
            duration_minutes=best["duration"] / 60.0,
        )
