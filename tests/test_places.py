"""Tests de l'adaptateur de POI Overpass (HTTP mocke via respx)."""

from __future__ import annotations

from urllib.parse import parse_qs

import httpx
import pytest
import respx

from app.schemas.navigation import GeoPoint, POICategory
from app.services.errors import PlacesError
from app.services.places import OVERPASS_URL, OverpassPlacesService

CENTERS = [GeoPoint(lat=47.0, lon=3.5), GeoPoint(lat=46.0, lon=4.0)]


async def test_search_parses_nodes_and_centers_and_skips_missing_coords():
    payload = {
        "elements": [
            {"type": "node", "lat": 47.0, "lon": 3.5, "tags": {"name": "Station A"}},
            {"type": "way", "center": {"lat": 47.1, "lon": 3.6}, "tags": {"name": "Station B"}},
            {"type": "node", "tags": {"name": "Sans coordonnees"}},
            {"type": "node", "lat": 47.2, "lon": 3.7, "tags": {}},
        ]
    }
    with respx.mock:
        respx.post(OVERPASS_URL).mock(return_value=httpx.Response(200, json=payload))
        async with httpx.AsyncClient() as client:
            service = OverpassPlacesService(client)
            results = await service.search(POICategory.GAS_STATION, CENTERS)

    names = [poi.name for poi in results]
    assert names == ["Station A", "Station B", "(sans nom)"]
    assert all(poi.category == POICategory.GAS_STATION for poi in results)


async def test_search_empty_centers_returns_empty_without_call():
    with respx.mock:
        route = respx.post(OVERPASS_URL).mock(
            return_value=httpx.Response(200, json={"elements": []})
        )
        async with httpx.AsyncClient() as client:
            service = OverpassPlacesService(client)
            results = await service.search(POICategory.CAFE, [])

    assert results == []
    assert route.call_count == 0


async def test_search_builds_union_query_for_all_centers():
    captured: dict[str, str] = {}

    def _capture(request: httpx.Request) -> httpx.Response:
        # Le corps est encode en application/x-www-form-urlencoded (data=...).
        captured["body"] = parse_qs(request.content.decode())["data"][0]
        return httpx.Response(200, json={"elements": []})

    with respx.mock:
        respx.post(OVERPASS_URL).mock(side_effect=_capture)
        async with httpx.AsyncClient() as client:
            service = OverpassPlacesService(client)
            await service.search(POICategory.HOTEL, CENTERS, radius_m=1500)

    body = captured["body"]
    assert "tourism=hotel" in body
    # Un seul appel doit contenir un "around" par centre.
    assert body.count("around:1500") == len(CENTERS)


async def test_search_retries_on_429_then_succeeds():
    responses = [
        httpx.Response(429),
        httpx.Response(
            200, json={"elements": [{"lat": 47.0, "lon": 3.5, "tags": {"name": "OK"}}]}
        ),
    ]
    with respx.mock:
        respx.post(OVERPASS_URL).mock(side_effect=responses)
        async with httpx.AsyncClient() as client:
            service = OverpassPlacesService(client, backoff_seconds=0)
            results = await service.search(POICategory.RESTAURANT, CENTERS)

    assert [poi.name for poi in results] == ["OK"]


async def test_search_raises_after_exhausting_retries():
    with respx.mock:
        respx.post(OVERPASS_URL).mock(return_value=httpx.Response(504))
        async with httpx.AsyncClient() as client:
            service = OverpassPlacesService(client, max_attempts=2, backoff_seconds=0)
            with pytest.raises(PlacesError):
                await service.search(POICategory.RESTAURANT, CENTERS)
