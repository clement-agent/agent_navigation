"""Dispatcher : transforme une question en reponse API.

Il enchaine :
1. le parsing regex (:func:`app.services.command_parser.parse_command`) ;
2. l'appel de l'outil correspondant (geocode / route / places / plan) ;
3. la construction d'une :class:`AskResponse` unifiee.

En V1, seule l'etape 1 changera (un LLM produira la :class:`Command`).
"""

from __future__ import annotations

from app.schemas.navigation import (
    AskResponse,
    Command,
    PlacesResult,
    RouteResult,
    ToolName,
)
from app.services.command_parser import parse_command
from app.services.interfaces import GeocodingService, PlacesService, RoutingService
from app.services.planner import NavigationPlanner


class ToolDispatcher:
    """Aiguille une question vers le bon outil et renvoie une reponse unifiee."""

    def __init__(
        self,
        geocoding: GeocodingService,
        routing: RoutingService,
        places: PlacesService,
        planner: NavigationPlanner,
    ) -> None:
        self._geocoding = geocoding
        self._routing = routing
        self._places = places
        self._planner = planner

    async def handle(self, question: str) -> AskResponse:
        command = parse_command(question)
        handlers = {
            ToolName.GEOCODE: self._handle_geocode,
            ToolName.ROUTE: self._handle_route,
            ToolName.PLACES: self._handle_places,
            ToolName.PLAN: self._handle_plan,
        }
        return await handlers[command.tool](command)

    async def _handle_geocode(self, command: Command) -> AskResponse:
        result = await self._geocoding.geocode(command.params["place"])
        return AskResponse(tool=command.tool, parameters=command.params, geocode=result)

    async def _handle_route(self, command: Command) -> AskResponse:
        origin = await self._geocoding.geocode(command.params["origin"])
        destination = await self._geocoding.geocode(command.params["destination"])
        route = await self._routing.route([origin.location, destination.location])
        return AskResponse(
            tool=command.tool,
            parameters=command.params,
            route=RouteResult(origin=origin, destination=destination, route=route),
        )

    async def _handle_places(self, command: Command) -> AskResponse:
        near = await self._geocoding.geocode(command.params["place"])
        items = await self._places.search(command.params["category"], [near.location])
        return AskResponse(
            tool=command.tool,
            parameters=command.params,
            places=PlacesResult(
                category=command.params["category"], near=near, items=items
            ),
        )

    async def _handle_plan(self, command: Command) -> AskResponse:
        plan = await self._planner.plan(
            origin_query=command.params["origin"],
            destination_query=command.params["destination"],
            categories=command.params["categories"],
            max_detour_minutes=command.params["max_detour_minutes"],
        )
        message = None
        if command.params["categories"] and not plan.selected:
            message = "Aucun arret trouve dans le budget de detour demande."
        elif not plan.within_budget:
            message = (
                "Les arrets selectionnes depassent le budget de detour "
                f"({plan.total_detour_minutes:.0f} min > {plan.max_detour_minutes:.0f} min)."
            )
        return AskResponse(
            tool=command.tool, parameters=command.params, plan=plan, message=message
        )
