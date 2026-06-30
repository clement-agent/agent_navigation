"""Tests du dispatcher (aiguillage outil + reponse unifiee), avec faux services."""

from __future__ import annotations

import pytest

from app.schemas.navigation import ToolName
from app.services.dispatcher import ToolDispatcher
from app.services.errors import CommandParseError
from app.services.planner import NavigationPlanner


@pytest.fixture
def dispatcher(geocoding, routing, places) -> ToolDispatcher:
    planner = NavigationPlanner(geocoding, routing, places)
    return ToolDispatcher(geocoding, routing, places, planner)


async def test_dispatch_geocode(dispatcher):
    response = await dispatcher.handle("geocode Paris")
    assert response.tool == ToolName.GEOCODE
    assert response.geocode is not None
    assert response.geocode.location.lat != 0


async def test_dispatch_route(dispatcher):
    response = await dispatcher.handle("route from Paris to Lyon")
    assert response.tool == ToolName.ROUTE
    assert response.route is not None
    assert response.route.route.distance_km > 0


async def test_dispatch_places(dispatcher):
    response = await dispatcher.handle("places gas_station near Paris")
    assert response.tool == ToolName.PLACES
    assert response.places is not None
    assert len(response.places.items) == 2


async def test_dispatch_plan_success(dispatcher):
    response = await dispatcher.handle(
        "plan from Paris to Lyon stops gas_station detour 600"
    )
    assert response.tool == ToolName.PLAN
    assert response.plan is not None
    assert response.plan.selected
    assert response.message is None


async def test_dispatch_plan_no_stop_in_budget_sets_message(dispatcher):
    response = await dispatcher.handle(
        "plan from Paris to Lyon stops gas_station detour 0"
    )
    assert response.plan is not None
    assert response.plan.selected == []
    assert "Aucun arret" in response.message


async def test_dispatch_unknown_command_raises(dispatcher):
    with pytest.raises(CommandParseError):
        await dispatcher.handle("blabla")
