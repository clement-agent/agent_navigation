"""Fixtures partagees pour la suite de tests."""

from __future__ import annotations

import pytest

from app.schemas.navigation import GeoPoint, POI, POICategory
from tests.fakes import FakeGeocodingService, FakePlacesService, FakeRoutingService

# Coordonnees approximatives (suffisantes pour des tests deterministes).
PARIS = GeoPoint(lat=48.8566, lon=2.3522)
LYON = GeoPoint(lat=45.7640, lon=4.8357)
# Un point quasiment sur la ligne Paris-Lyon (faible detour).
ON_ROUTE = GeoPoint(lat=47.0, lon=3.5)
# Un point tres a l'ecart (gros detour).
FAR_OFF = GeoPoint(lat=47.0, lon=7.0)


@pytest.fixture
def geocoding() -> FakeGeocodingService:
    return FakeGeocodingService(
        {
            "paris": PARIS,
            "lyon": LYON,
        }
    )


@pytest.fixture
def routing() -> FakeRoutingService:
    return FakeRoutingService()


@pytest.fixture
def places() -> FakePlacesService:
    return FakePlacesService(
        {
            POICategory.GAS_STATION: [
                POI(name="Station proche", category=POICategory.GAS_STATION, location=ON_ROUTE),
                POI(name="Station loin", category=POICategory.GAS_STATION, location=FAR_OFF),
            ],
            POICategory.RESTAURANT: [
                POI(name="Resto proche", category=POICategory.RESTAURANT, location=ON_ROUTE),
            ],
        }
    )
