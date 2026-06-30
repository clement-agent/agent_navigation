"""Tests de l'adaptateur de routage OSRM (HTTP mocke via respx)."""

from __future__ import annotations

import httpx
import pytest
import respx

from app.schemas.navigation import GeoPoint
from app.services.errors import RoutingError
from app.services.routing import OSRM_BASE_URL, OSRMRoutingService

PARIS = GeoPoint(lat=48.8566, lon=2.3522)
LYON = GeoPoint(lat=45.7640, lon=4.8357)


async def test_route_success_parses_geometry_and_costs():
    payload = {
        "routes": [
            {
                "distance": 392000,
                "duration": 14400,
                "geometry": {"coordinates": [[2.3522, 48.8566], [4.8357, 45.7640]]},
            }
        ]
    }
    with respx.mock:
        respx.get(url__startswith=OSRM_BASE_URL).mock(
            return_value=httpx.Response(200, json=payload)
        )
        async with httpx.AsyncClient() as client:
            service = OSRMRoutingService(client)
            route = await service.route([PARIS, LYON])

    assert route.distance_km == pytest.approx(392.0)
    assert route.duration_minutes == pytest.approx(240.0)
    assert route.points[0].lat == pytest.approx(48.8566)
    assert route.points[0].lon == pytest.approx(2.3522)


async def test_route_no_route_raises():
    with respx.mock:
        respx.get(url__startswith=OSRM_BASE_URL).mock(
            return_value=httpx.Response(200, json={"routes": []})
        )
        async with httpx.AsyncClient() as client:
            service = OSRMRoutingService(client)
            with pytest.raises(RoutingError):
                await service.route([PARIS, LYON])


async def test_route_requires_two_points():
    async with httpx.AsyncClient() as client:
        service = OSRMRoutingService(client)
        with pytest.raises(RoutingError):
            await service.route([PARIS])
