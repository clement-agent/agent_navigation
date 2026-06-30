"""Tests du planner (logique de detour et de selection), avec faux services."""

from __future__ import annotations

from app.schemas.navigation import POICategory
from app.services.planner import NavigationPlanner


async def test_plan_selects_nearest_poi_within_budget(geocoding, routing, places):
    planner = NavigationPlanner(geocoding, routing, places)

    plan = await planner.plan(
        origin_query="Paris",
        destination_query="Lyon",
        categories=[POICategory.GAS_STATION],
        max_detour_minutes=600,
    )

    assert plan.detour_route is not None
    assert len(plan.selected) == 1
    # Le POI proche de la route doit etre prefere a celui qui est tres a l'ecart.
    assert plan.selected[0].poi.name == "Station proche"
    # Les deux candidats ont ete evalues.
    assert len(plan.candidates) == 2
    assert plan.within_budget is True
    assert plan.total_detour_minutes >= 0


async def test_plan_without_categories_has_no_detour(geocoding, routing, places):
    planner = NavigationPlanner(geocoding, routing, places)

    plan = await planner.plan("Paris", "Lyon", [], max_detour_minutes=20)

    assert plan.selected == []
    assert plan.detour_route is None
    assert plan.total_detour_minutes == 0
    assert plan.within_budget is True


async def test_plan_excludes_candidates_over_budget(geocoding, routing, places):
    planner = NavigationPlanner(geocoding, routing, places)

    plan = await planner.plan(
        "Paris", "Lyon", [POICategory.GAS_STATION], max_detour_minutes=0
    )

    # Aucun arret ne tient dans un budget de 0 minute.
    assert plan.selected == []
    assert plan.detour_route is None
    # Mais les candidats ont bien ete evalues.
    assert len(plan.candidates) == 2


async def test_plan_multi_category_orders_stops(geocoding, routing, places):
    planner = NavigationPlanner(geocoding, routing, places)

    plan = await planner.plan(
        "Paris",
        "Lyon",
        [POICategory.GAS_STATION, POICategory.RESTAURANT],
        max_detour_minutes=600,
    )

    assert {c.poi.category for c in plan.selected} == {
        POICategory.GAS_STATION,
        POICategory.RESTAURANT,
    }
    # Origine + 2 arrets + destination = 4 points dans l'itineraire de detour.
    assert len(routing.calls[-1]) == 4
