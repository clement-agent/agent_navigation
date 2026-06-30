"""Tests de l'adaptateur de POI Overpass (HTTP mocke via respx)."""

from __future__ import annotations

from urllib.parse import parse_qs

import httpx
import respx

from app.schemas.navigation import GeoPoint, POICategory
from app.services.places import OVERPASS_URL, OverpassPlacesService

CENTER = GeoPoint(lat=47.0, lon=3.5)


async def test_search_parses_nodes_and_ways_and_skips_missing_coords():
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
            results = await service.search(POICategory.GAS_STATION, CENTER)

    names = [poi.name for poi in results]
    assert names == ["Station A", "Station B", "(sans nom)"]
    assert all(poi.category == POICategory.GAS_STATION for poi in results)


async def test_search_builds_query_with_correct_osm_tag():
    captured: dict[str, str] = {}

    def _capture(request: httpx.Request) -> httpx.Response:
        # Le corps est encode en application/x-www-form-urlencoded (data=...).
        captured["body"] = parse_qs(request.content.decode())["data"][0]
        return httpx.Response(200, json={"elements": []})

    with respx.mock:
        respx.post(OVERPASS_URL).mock(side_effect=_capture)
        async with httpx.AsyncClient() as client:
            service = OverpassPlacesService(client)
            await service.search(POICategory.HOTEL, CENTER, radius_m=1500)

    assert "tourism=hotel" in captured["body"]
    assert "around:1500,47.0,3.5" in captured["body"]
