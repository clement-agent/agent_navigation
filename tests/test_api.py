"""Tests d'integration de l'API FastAPI (TestClient + dependances surchargees).

On surcharge ``get_dispatcher`` pour injecter des faux services : l'API est
ainsi testee de bout en bout sans aucun appel reseau.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_dispatcher
from app.main import app
from app.schemas.navigation import GeoPoint, POI, POICategory
from app.services.dispatcher import ToolDispatcher
from app.services.errors import RoutingError
from app.services.planner import NavigationPlanner
from tests.fakes import FakeGeocodingService, FakePlacesService, FakeRoutingService

PARIS = GeoPoint(lat=48.8566, lon=2.3522)
LYON = GeoPoint(lat=45.7640, lon=4.8357)
ON_ROUTE = GeoPoint(lat=47.0, lon=3.5)


def _fake_dispatcher() -> ToolDispatcher:
    geocoding = FakeGeocodingService({"paris": PARIS, "lyon": LYON})
    routing = FakeRoutingService()
    places = FakePlacesService(
        {
            POICategory.GAS_STATION: [
                POI(name="Station", category=POICategory.GAS_STATION, location=ON_ROUTE)
            ]
        }
    )
    planner = NavigationPlanner(geocoding, routing, places)
    return ToolDispatcher(geocoding, routing, places, planner)


@pytest.fixture
def client():
    app.dependency_overrides[get_dispatcher] = _fake_dispatcher
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_home_serves_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ask_geocode(client):
    response = client.post("/api/navigation/ask", json={"question": "geocode Paris"})
    assert response.status_code == 200
    body = response.json()
    assert body["tool"] == "geocode"
    assert body["geocode"]["location"]["lat"] == pytest.approx(48.8566)


def test_ask_plan(client):
    response = client.post(
        "/api/navigation/ask",
        json={"question": "plan from Paris to Lyon stops gas_station detour 600"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["tool"] == "plan"
    assert body["plan"]["base_route"]["points"]
    assert body["plan"]["selected"]


def test_ask_bad_question_returns_400(client):
    response = client.post("/api/navigation/ask", json={"question": "coucou"})
    assert response.status_code == 400


def test_ask_service_error_returns_502():
    class _FailingDispatcher:
        async def handle(self, question: str):
            raise RoutingError("OSRM down")

    app.dependency_overrides[get_dispatcher] = lambda: _FailingDispatcher()
    with TestClient(app) as test_client:
        response = test_client.post(
            "/api/navigation/ask", json={"question": "route from Paris to Lyon"}
        )
    app.dependency_overrides.clear()

    assert response.status_code == 502
