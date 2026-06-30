"""Tests du parseur de commandes regex (dispatch V0)."""

from __future__ import annotations

import pytest

from app.schemas.navigation import POICategory, ToolName
from app.services.command_parser import (
    DEFAULT_MAX_DETOUR_MINUTES,
    normalize_category,
    parse_categories,
    parse_command,
)
from app.services.errors import CommandParseError


def test_parse_plan_full():
    cmd = parse_command("plan from Paris to Lyon stops gas_station, restaurant detour 20")
    assert cmd.tool == ToolName.PLAN
    assert cmd.params["origin"] == "Paris"
    assert cmd.params["destination"] == "Lyon"
    assert cmd.params["categories"] == [POICategory.GAS_STATION, POICategory.RESTAURANT]
    assert cmd.params["max_detour_minutes"] == 20


def test_parse_plan_defaults_without_stops_and_detour():
    cmd = parse_command("plan from Paris to Lyon")
    assert cmd.params["categories"] == []
    assert cmd.params["max_detour_minutes"] == DEFAULT_MAX_DETOUR_MINUTES


def test_parse_plan_multiword_places():
    cmd = parse_command("plan from Saint Etienne to Le Mans stops cafe detour 10")
    assert cmd.params["origin"] == "Saint Etienne"
    assert cmd.params["destination"] == "Le Mans"
    assert cmd.params["categories"] == [POICategory.CAFE]


def test_parse_plan_is_case_insensitive():
    cmd = parse_command("PLAN FROM Paris TO Lyon DETOUR 5")
    assert cmd.tool == ToolName.PLAN
    assert cmd.params["max_detour_minutes"] == 5


def test_parse_route():
    cmd = parse_command("route from Paris to Lyon")
    assert cmd.tool == ToolName.ROUTE
    assert cmd.params == {"origin": "Paris", "destination": "Lyon"}


def test_parse_places():
    cmd = parse_command("places restaurant near Dijon")
    assert cmd.tool == ToolName.PLACES
    assert cmd.params["category"] == POICategory.RESTAURANT
    assert cmd.params["place"] == "Dijon"


def test_parse_geocode():
    cmd = parse_command("geocode Lyon")
    assert cmd.tool == ToolName.GEOCODE
    assert cmd.params == {"place": "Lyon"}


def test_parse_categories_with_synonyms():
    cats = parse_categories("essence resto, café")
    assert cats == [POICategory.GAS_STATION, POICategory.RESTAURANT, POICategory.CAFE]


def test_parse_categories_dedup():
    assert parse_categories("gas_station fuel essence") == [POICategory.GAS_STATION]


def test_normalize_category_unknown_raises():
    with pytest.raises(CommandParseError):
        normalize_category("spaceport")


def test_parse_command_unknown_raises():
    with pytest.raises(CommandParseError):
        parse_command("emmene moi a Lyon stp")


def test_parse_command_empty_raises():
    with pytest.raises(CommandParseError):
        parse_command("   ")


def test_parse_plan_with_unknown_category_raises():
    with pytest.raises(CommandParseError):
        parse_command("plan from Paris to Lyon stops spaceport detour 10")
