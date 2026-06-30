"""Tests de l'adaptateur de geocodage Nominatim (HTTP mocke via respx)."""

from __future__ import annotations

import httpx
import pytest
import respx

from app.services.errors import GeocodingError
from app.services.geocoding import NOMINATIM_URL, NominatimGeocodingService


async def test_geocode_success():
    with respx.mock:
        respx.get(NOMINATIM_URL).mock(
            return_value=httpx.Response(
                200,
                json=[{"lat": "48.8566", "lon": "2.3522", "display_name": "Paris, France"}],
            )
        )
        async with httpx.AsyncClient() as client:
            service = NominatimGeocodingService(client)
            result = await service.geocode("Paris")

    assert result.location.lat == pytest.approx(48.8566)
    assert result.location.lon == pytest.approx(2.3522)
    assert result.label == "Paris, France"


async def test_geocode_empty_result_raises():
    with respx.mock:
        respx.get(NOMINATIM_URL).mock(return_value=httpx.Response(200, json=[]))
        async with httpx.AsyncClient() as client:
            service = NominatimGeocodingService(client)
            with pytest.raises(GeocodingError):
                await service.geocode("Nowhere-xyz")


async def test_geocode_sends_user_agent_header():
    with respx.mock:
        route = respx.get(NOMINATIM_URL).mock(
            return_value=httpx.Response(
                200, json=[{"lat": "1", "lon": "2", "display_name": "X"}]
            )
        )
        async with httpx.AsyncClient() as client:
            service = NominatimGeocodingService(client, user_agent="test-agent/1.0")
            await service.geocode("X")

    assert route.calls.last.request.headers["user-agent"] == "test-agent/1.0"
