"""Adaptateur de geocodage base sur Nominatim (OpenStreetMap).

Gratuit et sans cle. La politique d'usage Nominatim impose un en-tete
``User-Agent`` identifiant l'application : il est donc envoye a chaque requete.

Pour brancher Google Geocoding en V1, il suffit de creer une autre classe
respectant le protocole :class:`app.services.interfaces.GeocodingService`.
"""

from __future__ import annotations

import httpx

from app.schemas.navigation import GeocodeResult, GeoPoint
from app.services.errors import GeocodingError

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
DEFAULT_USER_AGENT = "ai-navigation-saas/0.1 (pre-mvp)"


class NominatimGeocodingService:
    """Implementation de ``GeocodingService`` via Nominatim."""

    def __init__(
        self,
        client: httpx.AsyncClient,
        base_url: str = NOMINATIM_URL,
        user_agent: str = DEFAULT_USER_AGENT,
    ) -> None:
        self._client = client
        self._base_url = base_url
        self._user_agent = user_agent

    async def geocode(self, query: str) -> GeocodeResult:
        try:
            response = await self._client.get(
                self._base_url,
                params={"q": query, "format": "json", "limit": 1},
                headers={"User-Agent": self._user_agent},
            )
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError as exc:  # pragma: no cover - branche reseau
            raise GeocodingError(f"Erreur reseau lors du geocodage de '{query}': {exc}") from exc

        if not data:
            raise GeocodingError(f"Aucun resultat de geocodage pour '{query}'.")

        item = data[0]
        return GeocodeResult(
            query=query,
            location=GeoPoint(lat=float(item["lat"]), lon=float(item["lon"])),
            label=item.get("display_name", query),
        )
